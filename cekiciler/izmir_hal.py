"""İzmir BB sebze-meyve hal fiyatlarını indirir, temizler ve ortak `fiyatlar` tablosuna yazar.

Kaynak: https://acikveri.bizizmir.com/dataset/sebze-ve-meyve-hal-fiyatlari (CC BY 4.0, atıf zorunlu)
Çalıştırma:  python -m cekiciler.izmir_hal --yillar 2006-2025 --gunluk --ozet
"""

import argparse
import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd

from ortak.ag import dosya_indir, kibar_get, windows_sertifikalarini_kullan
from ortak.urun_adlari import (
    adlari_birlestir, birim_standart, birlestirme_adaylari, bosluk_temizle, tur_standart, turkce_baslik,
)
from ortak.veritabani import FIYAT_SUTUNLARI, baglan, fiyatlari_yaz, kaynak_yaz

PROJE_KOKU = Path(__file__).resolve().parent.parent
ADRES_DOSYASI = PROJE_KOKU / "veri" / "izmir_adresler.csv"
HAM_KLASOR = PROJE_KOKU / "veri" / "ham" / "izmir"
API_ADRESI = "https://openapi.izmir.bel.tr/api/ibb/halfiyatlari/sebzemeyve/{tarih}"

IL, KAYNAK = "İzmir", "izmir_bb"
KAYNAK_BILGISI = {
    "kaynak": KAYNAK,
    "ad": "İzmir Büyükşehir Belediyesi — Sebze ve Meyve Hal Fiyatları",
    "adres": "https://acikveri.bizizmir.com/dataset/sebze-ve-meyve-hal-fiyatlari",
    "lisans": "CC BY 4.0 (İzmir BB Açık Veri Lisansı)",
    "lisans_adresi": "https://acikveri.bizizmir.com/tr/license",
}

YENIDEN_SOR_GUN = 3  # bu kadar yakın günlerde "veri yok" cevabı saklanmaz; bülten sonradan yayımlanabilir


def bos_gun_saklanir_mi(gun: date, bugun: date) -> bool:
    """Veri olmayan gün önbelleğe yazılsın mı? Eski günler (pazar, bayram) evet; son günler hayır."""
    return gun < bugun - timedelta(days=YENIDEN_SOR_GUN)


def api_gunu_indir(gun: date, yenile: bool = False) -> Path | None:
    """Güncel API'den bir günü indirir. Veri olmayan gün: eskiyse boş olarak saklanır, yakınsa None döner."""
    hedef = HAM_KLASOR / "api" / f"{gun.isoformat()}.json"
    if hedef.exists() and not yenile:
        return hedef
    cevap = kibar_get(API_ADRESI.format(tarih=gun.isoformat()))
    if cevap.status_code == 204 or not cevap.content.strip():
        if not bos_gun_saklanir_mi(gun, date.today()):
            return None  # bir sonraki çalıştırmada yeniden sorulur
        icerik = json.dumps({"BultenTarihi": None, "HalFiyatListesi": []})
    else:
        cevap.raise_for_status()
        icerik = cevap.content.decode("utf-8-sig")
    hedef.parent.mkdir(parents=True, exist_ok=True)
    hedef.write_text(icerik, encoding="utf-8")
    return hedef


# ---------------------------------------------------------------- okuma (üç biçim → aynı ham sütunlar)

HAM_SUTUNLAR = ["tarih", "urun_turu", "ham_urun", "birim", "en_dusuk", "en_yuksek", "ortalama"]


def duz_csv_oku(yol: Path) -> pd.DataFrame:
    """2006–2024 biçimi: TARIH;MAL_TURU;MAL_ADI;BIRIM;ASGARI_UCRET;AZAMI_UCRET;ORTALAMA_UCRET."""
    try:
        tablo = pd.read_csv(yol, sep=";", dtype=str, encoding="utf-8-sig")
    except UnicodeDecodeError:
        tablo = pd.read_csv(yol, sep=";", dtype=str, encoding="cp1254")
    tablo.columns = [c.strip().upper() for c in tablo.columns]
    tablo = tablo.rename(columns={
        "TARIH": "tarih", "MAL_TURU": "urun_turu", "MAL_ADI": "ham_urun", "BIRIM": "birim",
        "ASGARI_UCRET": "en_dusuk", "AZAMI_UCRET": "en_yuksek", "ORTALAMA_UCRET": "ortalama",
    })
    for sutun in ("en_dusuk", "en_yuksek", "ortalama"):
        tablo[sutun] = tablo[sutun].str.replace(",", ".", regex=False)
    return pd.DataFrame(tablo, columns=HAM_SUTUNLAR)


def _bulten_sayi(metin: str) -> str:
    """Bülten biçiminde nokta binlik, virgül ondalık: '1.250,5' → '1250.5'."""
    return metin.replace(".", "").replace(",", ".")


def bulten_oku(yol: Path) -> pd.DataFrame:
    """2025 biçimi: günlük bülten çıktısı; her satırda yan yana iki ürün. Görevli adları gibi satırlar atlanır."""
    satirlar, tarih, tur = [], None, None
    for satir in yol.read_text(encoding="cp1254").replace("\r", "").split("\n"):
        alanlar = satir.split(";")
        bas = alanlar[0].strip()
        if bas.startswith("Bülten Tarihi"):
            eslesme = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", satir)
            tarih = f"{eslesme.group(3)}-{int(eslesme.group(2)):02d}-{int(eslesme.group(1)):02d}" if eslesme else None
        elif bas.startswith("Mal Tipi"):
            tur = next((a.strip() for a in alanlar[1:] if a.strip() not in ("", ":")), None)
        elif bas.isdigit() and tarih and tur:
            for yarim in (alanlar[:11], alanlar[11:]):
                dolu = [a.strip() for a in yarim if a.strip()]
                if len(dolu) == 6:
                    _, ad, birim, en_dusuk, en_yuksek, ortalama = dolu
                    satirlar.append([tarih, tur, ad, birim, _bulten_sayi(en_dusuk),
                                     _bulten_sayi(en_yuksek), _bulten_sayi(ortalama)])
    return pd.DataFrame(satirlar, columns=HAM_SUTUNLAR)


def api_oku(yol: Path) -> pd.DataFrame:
    """Güncel API'nin JSON cevabı."""
    veri = json.loads(yol.read_text(encoding="utf-8"))
    tarih = (veri.get("BultenTarihi") or "")[:10]
    satirlar = [
        [tarih, k.get("MalTipAdi"), k.get("MalAdi"), k.get("Birim"),
         k.get("AsgariUcret"), k.get("AzamiUcret"), k.get("OrtalamaUcret")]
        for k in veri.get("HalFiyatListesi") or []
    ]
    return pd.DataFrame(satirlar, columns=HAM_SUTUNLAR)


# ---------------------------------------------------------------- temizleme

def _tarih_duzelt(seri: pd.Series) -> pd.Series:
    """Tarihleri YYYY-AA-GG yapar; '2024-01-02', '02.01.2024' ve '2024-01-02 00:00:00' biçimlerini tanır."""
    metin = seri.astype(str).str.strip().str[:19]
    iso = pd.to_datetime(metin, format="ISO8601", errors="coerce")
    gun_once = pd.to_datetime(metin, format="%d.%m.%Y", errors="coerce")
    return iso.fillna(gun_once).dt.strftime("%Y-%m-%d")


def temizle(ham: pd.DataFrame) -> pd.DataFrame:
    """Üç biçimden gelen ham tabloyu ortak `fiyatlar` sütunlarına çevirir. Tarihi/adı okunamayan satırlar atılır."""
    def metin(tablo: pd.DataFrame, ad: str) -> pd.Series:
        return pd.Series(tablo[ad]).fillna("").astype(str)

    tablo = ham.copy()
    tablo["tarih"] = _tarih_duzelt(pd.Series(tablo["tarih"]))
    tablo["ham_urun"] = metin(tablo, "ham_urun").map(bosluk_temizle)
    tablo = tablo.loc[pd.Series(tablo["tarih"]).notna() & metin(tablo, "ham_urun").ne("")].copy()
    tablo["urun_turu"] = metin(tablo, "urun_turu").map(tur_standart)
    tablo["birim"] = metin(tablo, "birim").map(birim_standart)
    for sutun in ("en_dusuk", "en_yuksek", "ortalama"):
        tablo[sutun] = pd.to_numeric(pd.Series(tablo[sutun]), errors="coerce")
    tablo["urun"] = tablo["ham_urun"].map(turkce_baslik)  # geçici; adlari_birlestir() düzeltir
    tablo["il"], tablo["kaynak"] = IL, KAYNAK
    return pd.DataFrame(tablo, columns=FIYAT_SUTUNLARI)


# ---------------------------------------------------------------- ana akış

def adresleri_oku() -> pd.DataFrame:
    return pd.read_csv(ADRES_DOSYASI, dtype={"yil": int, "adres": str, "bicim": str})


def yillari_yukle(baglanti, yillar: list[int], yenile: bool = False) -> None:
    """Seçilen yılların dosyalarını indirir (gerekirse) ve tabloya yazar."""
    adresler = adresleri_oku().set_index("yil")
    for yil in yillar:
        if yil not in adresler.index:
            print(f"{yil}: adres listesinde yok, atlandı (veri/izmir_adresler.csv)")
            continue
        satir = adresler.loc[yil]
        yol = HAM_KLASOR / f"{yil}.csv"
        indi = dosya_indir(str(satir["adres"]), yol, yenile)
        okuyucu = bulten_oku if satir["bicim"] == "bulten" else duz_csv_oku
        ham = okuyucu(yol)
        temiz = temizle(ham)
        fiyatlari_yaz(baglanti, temiz)
        print(f"{yil}: {'indirildi' if indi else 'önbellekten'} · ham {len(ham)} → yazılan {len(temiz)} satır")


def gunluk_baslangic(son_yil: int, vt_son_gun: str | None, yalniz_yeni: bool) -> date:
    """Günlük API'nin hangi günden sorulacağı. `yalniz_yeni`: veritabanındaki son günden biraz geriden başla
    (geç yayımlanan bültenler için); önbelleği olmayan sunucuda her gece bütün yılı yeniden indirmemek için."""
    yil_basi = date(son_yil + 1, 1, 1)
    if not yalniz_yeni or not vt_son_gun:
        return yil_basi
    return max(yil_basi, date.fromisoformat(vt_son_gun) - timedelta(days=YENIDEN_SOR_GUN + 4))


def gunluk_yukle(baglanti, baslangic: date, bitis: date, yenile: bool = False) -> None:
    """Yıllık dosyası olmayan günleri güncel API'den gün gün çeker."""
    gun, toplam, bekleyen = baslangic, 0, []
    while gun <= bitis:
        yol = api_gunu_indir(gun, yenile)
        if yol is None:
            bekleyen.append(gun.isoformat())
        else:
            temiz = temizle(api_oku(yol))
            if len(temiz):
                fiyatlari_yaz(baglanti, temiz)
                toplam += len(temiz)
        gun += timedelta(days=1)
    print(f"Günlük API {baslangic}…{bitis}: {toplam} satır"
          + (f" · henüz bülteni olmayan, sonra yeniden sorulacak: {', '.join(bekleyen)}" if bekleyen else ""))


def ozet(baglanti) -> None:
    """Satır, yıl, ürün sayıları; en çok kaydı olanlar; tuhaf değerler; ad birleştirme adayları."""
    sorgu = lambda sql: baglanti.execute(sql, (KAYNAK,)).fetchall()  # noqa: E731
    print("\n=== ÖZET ===")
    print("Toplam satır:", sorgu("SELECT COUNT(*) FROM fiyatlar WHERE kaynak=?")[0][0])
    print("Yıllara göre:", dict(sorgu(
        "SELECT substr(tarih,1,4), COUNT(*) FROM fiyatlar WHERE kaynak=? GROUP BY 1 ORDER BY 1")))
    print("Ürün sayısı (standart ad):", sorgu("SELECT COUNT(DISTINCT urun) FROM fiyatlar WHERE kaynak=?")[0][0])
    print("En çok kaydı olan 10 ürün:", sorgu(
        "SELECT urun, COUNT(*) n FROM fiyatlar WHERE kaynak=? GROUP BY urun ORDER BY n DESC LIMIT 10"))
    tuhaflar = {
        "fiyatı boş": "ortalama IS NULL",
        "sıfır/negatif": "MIN(IFNULL(en_dusuk,1), IFNULL(en_yuksek,1), IFNULL(ortalama,1)) <= 0",
        "en düşük > en yüksek": "en_dusuk > en_yuksek",
        "ortalama aralık dışında": "ortalama < en_dusuk OR ortalama > en_yuksek",
    }
    for ad, kosul in tuhaflar.items():
        print(f"Tuhaf — {ad}:", sorgu(f"SELECT COUNT(*) FROM fiyatlar WHERE kaynak=? AND ({kosul})")[0][0])
    adlar = [r[0] for r in sorgu("SELECT DISTINCT urun FROM fiyatlar WHERE kaynak=?")]
    adaylar = birlestirme_adaylari(adlar)
    print(f"Ad birleştirme adayı: {len(adaylar)} çift (proje sahibine sorulacak)")


def _yillari_coz(metin: str) -> list[int]:
    """'2006-2025' ya da '2006,2024,2025' → yıl listesi."""
    yillar: list[int] = []
    for parca in metin.split(","):
        if "-" in parca:
            bas, son = parca.split("-")
            yillar.extend(range(int(bas), int(son) + 1))
        elif parca.strip():
            yillar.append(int(parca))
    return yillar


def ana(argumanlar: list[str] | None = None) -> None:
    secenek = argparse.ArgumentParser(description="İzmir hal fiyatlarını indirip veritabanına yazar.")
    secenek.add_argument("--yillar", help="ör. 2006-2025 ya da 2006,2024,2025")
    secenek.add_argument("--gunluk", action="store_true", help="yıllık dosyası olmayan günleri API'den çek")
    secenek.add_argument("--yalniz-yeni", action="store_true",
                         help="günlük API'yi veritabanındaki son günden itibaren sor (sunucudaki gece görevi için)")
    secenek.add_argument("--yenile", action="store_true", help="önbellekteki dosyaları yeniden indir")
    secenek.add_argument("--ozet", action="store_true", help="sonunda özet yazdır")
    a = secenek.parse_args(argumanlar)

    windows_sertifikalarini_kullan()

    baglanti = baglan()
    if a.yillar:
        yillari_yukle(baglanti, _yillari_coz(a.yillar), a.yenile)
    if a.gunluk:
        son_yil = max(int(y) for y in adresleri_oku()["yil"].tolist())
        vt_son_gun = baglanti.execute("SELECT MAX(tarih) FROM fiyatlar WHERE kaynak=?", (KAYNAK,)).fetchone()[0]
        gunluk_yukle(baglanti, gunluk_baslangic(son_yil, vt_son_gun, a.yalniz_yeni), date.today(), a.yenile)
    adlari_birlestir(baglanti, KAYNAK)
    ilk, son = baglanti.execute("SELECT MIN(tarih), MAX(tarih) FROM fiyatlar WHERE kaynak=?", (KAYNAK,)).fetchone()
    kaynak_yaz(baglanti, {
        **KAYNAK_BILGISI,
        "kapsam": f"İzmir hali, {ilk} – {son}",
        "son_cekilme": datetime.now().isoformat(timespec="seconds"),
        "kaynak_guncelleme": son,  # verideki en son gün
    })
    if a.ozet:
        ozet(baglanti)
    baglanti.close()


if __name__ == "__main__":
    ana()
