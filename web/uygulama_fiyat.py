"""Uygulamanın web sürümü (/uygulama/) için hal fiyatı dosyalarını her gün yeniler (site.yml çalıştırır).

Kaynaklar (açık veri): İzmir BB (CC BY 4.0) ve Bursa BB (Bursa Açık Veri Lisansı, atıf zorunlu).
Çıktı, uygulamanın sunucusunun /v1/fiyat cevaplarıyla aynı biçimdedir: haller.json, hal_<kod>.json, gecmis_<kod>.json.
Bir kaynak çökerse o kaynağın eski dosyası olduğu gibi kalır (uygulama bülten tarihini ve "güncel değil" uyarısını gösterir).
Biçim ve ayıklama kuralları ciftci-uygulama/sunucu/hizmetler/hal_kaynaklari.py ile aynıdır; biri değişirse öteki de değişmeli.
Çalıştırma: python -m web.uygulama_fiyat web/cikti/uygulama/veri/fiyat
"""

import json
import re
import sys
from collections.abc import Callable
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

KAYNAKLAR: dict[str, dict] = {
    "izmir": {
        "hal": "İzmir Sebze ve Meyve Hali", "il": "İzmir", "kurum": "İzmir Büyükşehir Belediyesi",
        "adres": "https://acikveri.bizizmir.com/dataset/sebze-ve-meyve-hal-fiyatlari",
        "lisans": "CC BY 4.0 (İzmir Büyükşehir Belediyesi Açık Veri Lisansı)",
        "lisans_adresi": "https://acikveri.bizizmir.com/tr/license",
        "servis": "https://openapi.izmir.bel.tr/api/ibb/halfiyatlari/sebzemeyve/{tarih}", "ortalama_var": True,
    },
    "bursa": {
        "hal": "Bursa Hali", "il": "Bursa", "kurum": "Bursa Büyükşehir Belediyesi",
        "adres": "https://acikyesil.bursa.bel.tr/dataset/hal-fiyatlari",
        "lisans": "Bursa Açık Veri Lisansı (atıf zorunlu)", "lisans_adresi": "https://acikyesil.bursa.bel.tr/license",
        "servis": "https://bapi.bursa.bel.tr/apigateway/acikveri/hal-fiyatlari", "ortalama_var": False,
    },
}
ALINAN_TURLER = {"sebze", "meyve", "ithal"}  # su ürünleri alınmaz
GECMIS_GUN = 30
_BUYUK, _KUCUK = str.maketrans("iı", "İI"), str.maketrans("İI", "iı")

Indirici = Callable[[str], tuple[int, str]]  # adres → (HTTP kodu, metin)


def turkiye_bugun() -> date:
    return (datetime.now(timezone.utc) + timedelta(hours=3)).date()


def ad_duzelt(ham: str) -> str:
    kelimeler = re.sub(r"\s+", " ", ham or "").strip().translate(_KUCUK).lower().split(" ")
    return " ".join(k[:1].translate(_BUYUK).upper() + k[1:] for k in kelimeler if k)


def sayi(deger: object) -> float | None:
    if isinstance(deger, (int, float)):
        return float(deger) if deger > 0 else None
    metin = str(deger or "").strip()
    if "," in metin:
        metin = metin.replace(".", "").replace(",", ".")
    try:
        x = float(metin)
    except ValueError:
        return None
    return x if x > 0 else None


def _satir(tarih: date, urun: str, tur: str, birim: str, dusuk, yuksek, ort) -> dict | None:
    ad = ad_duzelt(urun)
    if not ad or ad_duzelt(tur).translate(_KUCUK).lower() not in ALINAN_TURLER:
        return None
    s = {"tarih": tarih, "urun": ad[:80], "tur": ad_duzelt(tur)[:30],
         "birim": re.sub(r"[.\s]", "", (birim or "").translate(_KUCUK).lower())[:12] or "?",
         "en_dusuk": sayi(dusuk), "en_yuksek": sayi(yuksek), "ortalama": sayi(ort)}
    return s if s["en_dusuk"] or s["en_yuksek"] else None


def izmir_oku(metin: str) -> list[dict]:
    veri = json.loads(metin or "{}") or {}
    if not veri.get("BultenTarihi"):
        return []
    tarih = date.fromisoformat(str(veri["BultenTarihi"])[:10])
    sonuc = [_satir(tarih, k.get("MalAdi", ""), k.get("MalTipAdi", ""), k.get("Birim", ""),
                    k.get("AsgariUcret"), k.get("AzamiUcret"), k.get("OrtalamaUcret")) for k in veri.get("HalFiyatListesi") or []]
    return [s for s in sonuc if s]


def bursa_oku(metin: str) -> list[dict]:
    sonuc = []
    for k in json.loads(metin or "[]") or []:
        try:
            tarih = datetime.strptime(str(k.get("tarih", "")).strip(), "%d.%m.%Y").date()
        except ValueError:
            continue
        sonuc.append(_satir(tarih, k.get("urun_ad", ""), k.get("KategoriIsim", ""), k.get("br", ""), k.get("min"), k.get("max"), None))
    return [s for s in sonuc if s]


def izmir_cek(indir: Indirici, bugun: date) -> list[dict]:
    satirlar = []
    for geri in range(GECMIS_GUN, -1, -1):
        kod, metin = indir(KAYNAKLAR["izmir"]["servis"].format(tarih=(bugun - timedelta(days=geri)).isoformat()))
        if kod == 204 or (kod == 200 and not metin.strip()):
            continue  # o gün bülten yok (pazar, bayram)
        if kod != 200:
            raise RuntimeError(f"HTTP {kod}")
        satirlar += izmir_oku(metin)
    return satirlar


def bursa_cek(indir: Indirici, _bugun: date) -> list[dict]:  # Bursa tek istekte son bülteni verir
    kod, metin = indir(KAYNAKLAR["bursa"]["servis"])
    if kod != 200:
        raise RuntimeError(f"HTTP {kod}")
    return bursa_oku(metin)


CEKICILER: dict[str, Callable[[Indirici, date], list[dict]]] = {"izmir": izmir_cek, "bursa": bursa_cek}


def dosyalar(kod: str, satirlar: list[dict], bugun: date) -> tuple[dict, dict, dict]:
    """(hal bilgisi, son bülten listesi, ürün|birim → 30 günlük geçmiş). Aynı gün/ürün/birim ikinci kez gelirse sonuncusu geçerli."""
    tekil = {(s["tarih"], s["urun"], s["birim"]): s for s in satirlar}
    son = max((t for t, _, _ in tekil), default=None)
    k = KAYNAKLAR[kod]
    bilgi = {"kod": kod, "hal": k["hal"], "il": k["il"], "kurum": k["kurum"], "adres": k["adres"], "lisans": k["lisans"],
             "lisans_adresi": k["lisans_adresi"], "ortalama_var": k["ortalama_var"],
             "son_bulten": son.isoformat() if son else None, "eski": son is None or (bugun - son).days > 3,
             "son_guncelleme": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")}
    alanlar = ("en_dusuk", "en_yuksek", "ortalama")
    fiyatlar = [{"urun": s["urun"], "tur": s["tur"], "birim": s["birim"], **{a: s[a] for a in alanlar}}
                for s in sorted(tekil.values(), key=lambda s: (s["urun"], s["birim"])) if s["tarih"] == son]
    gecmis: dict[str, dict] = {}
    for s in sorted(tekil.values(), key=lambda s: s["tarih"]):
        if son and s["tarih"] > son - timedelta(days=GECMIS_GUN):
            g = gecmis.setdefault(f"{s['urun']}|{s['birim']}", {"urun": s["urun"], "birim": s["birim"], "gun": GECMIS_GUN, "noktalar": []})
            g["noktalar"].append({"tarih": s["tarih"].isoformat(), **{a: s[a] for a in alanlar}})
    return bilgi, {**bilgi, "fiyatlar": fiyatlar}, gecmis


def yaz(hedef: Path, ad: str, veri) -> None:
    (hedef / ad).write_text(json.dumps(veri, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def yenile(hedef: Path, indir: Indirici, bugun: date | None = None) -> dict[str, str]:
    """Her kaynağı ayrı dener; başarılıların dosyalarını yazar, haller.json'u mevcut dosyalardan yeniden kurar."""
    bugun = bugun or turkiye_bugun()
    hedef.mkdir(parents=True, exist_ok=True)
    durum: dict[str, str] = {}
    for kod, cekici in CEKICILER.items():
        try:
            satirlar = cekici(indir, bugun)
            if not satirlar:
                raise RuntimeError("boş cevap")
            bilgi, liste, gecmis = dosyalar(kod, satirlar, bugun)
            yaz(hedef, f"hal_{kod}.json", liste)
            yaz(hedef, f"gecmis_{kod}.json", gecmis)
            durum[kod] = f"tamam ({bilgi['son_bulten']}, {len(liste['fiyatlar'])} ürün)"
        except Exception as hata:  # kaynak çökerse eski dosya kalır
            durum[kod] = f"eski dosya kaldı: {type(hata).__name__}: {hata}"[:150]
    haller = []
    for kod in KAYNAKLAR:
        yol = hedef / f"hal_{kod}.json"
        if yol.exists():
            haller.append({k: v for k, v in json.loads(yol.read_text(encoding="utf-8")).items() if k != "fiyatlar"})
    yaz(hedef, "haller.json", haller)
    return durum


def _indir(adres: str) -> tuple[int, str]:
    from ortak.ag import kibar_get, windows_sertifikalarini_kullan  # robots.txt bekleme süresine uyar
    windows_sertifikalarini_kullan()
    cevap = kibar_get(adres)
    return cevap.status_code, cevap.content.decode("utf-8-sig", errors="replace")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Kullanım: python -m web.uygulama_fiyat <fiyat_klasörü>")
    for kaynak, sonuc in yenile(Path(sys.argv[1]), _indir).items():
        print(f"{kaynak}: {sonuc}")
