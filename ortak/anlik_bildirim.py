"""Telefona anlık bildirim: her il/ilçe için günün mesajını hazırlar (hava uyarısı, zirai bildirim, duyuru).

Burada ağ yok (testler doğrudan dener). Gönderme işi ortak/bildirim_gonderici.py'de.
Kural: aynı şey iki kez gönderilmez — zirai bildirim ve duyuru yalnız ilk günü, hava uyarısı bugün/yarın içinse.
"""

from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from ortak import gonderim_gunlugu as gg
from ortak import hava
from ortak import tarim_kurallari as tk
from ortak import zirai_bildirimler as zb
from ortak.urun_adlari import anahtar, tr_kucuk

# Açık (gizli olmayan) ayarlar — site ve gönderici ikisi de buradan okur. Boşsa bildirim hizmeti kapalıdır.
SITE_ADRESI = "https://beyzaalicii34-sys.github.io/ciftci-platformu/"
BILDIRIM_SAYFASI = SITE_ADRESI + "bildirim/"  # il/ilçe seçip bildirimi açma sayfası
ABONE_ADRESI = "https://ciftci-abonelik.ciftci-platformu.workers.dev"  # Cloudflare Worker adresi (bulut/abonelik/KURULUM.md 4. adım)
VAPID_ACIK_ANAHTAR = "BHCuA5bkCT-Si6MpNd6hYegxgV3d5MQaCE8ALszYLAp57-HnkNTc5p754QeD8ym-g1aio6ouxcZWOa6cH2wj3KY"  # python bulut/kur.py anahtar  komutunun yazdığı açık anahtar

DUYURU_DOSYASI = Path(__file__).resolve().parent.parent / "veri" / "duyurular.csv"
DUYURU_SUTUNLARI = ["no", "il", "ilce", "baslik", "metin", "gonderim_tarihi", "durum"]
TUM_ILLER = "Tümü"
EN_FAZLA_SATIR = 3  # telefon bildirimi kısa olmalı; fazlası "+N uyarı daha" olur
_ALFABE = " abcçdefgğhıijklmnoöprsştuüvyz"  # Türkçe sıralama için
EN_FAZLA_URUN = 3  # bildirim sayfasında çiftçinin seçebileceği ürün sayısı
# Bildirim sayfasındaki ürün listesi (hesaplayıcı + bakım rehberi ürünleri). Proje sahibi kontrol edecek.
URUNLER = sorted([
    "Arpa", "Ayçiçeği", "Badem", "Biber", "Buğday", "Ceviz", "Çay", "Çilek", "Domates", "Elma", "Erik", "Fındık",
    "Havuç", "Hıyar", "İncir", "Kanola", "Karpuz", "Kavun", "Kayısı", "Kiraz", "Kuru fasulye", "Mercimek", "Mısır", "Nohut",
    "Pamuk", "Patates", "Patlıcan", "Soğan", "Şeftali", "Şeker pancarı", "Trabzon hurması", "Turunçgil", "Üzüm", "Vişne", "Yonca", "Zeytin",
], key=lambda ad: [_ALFABE.find(h) for h in tr_kucuk(ad)])


def hizmet_acik_mi() -> bool:
    return bool(ABONE_ADRESI and VAPID_ACIK_ANAHTAR)


def duyurulari_oku(dosya: Path | None = None) -> list[dict]:
    """veri/duyurular.csv → kayıt listesi. Dosya yoksa boş liste."""
    dosya = dosya or DUYURU_DOSYASI
    if not dosya.exists():
        return []
    tablo = pd.read_csv(dosya, encoding="utf-8", dtype=str, keep_default_na=False)
    return [{s: str(k.get(s, "")).strip() for s in DUYURU_SUTUNLARI} for k in tablo.to_dict("records")]


def gunun_duyurulari(duyurular: list[dict], il: str, ilce: str, bugun: date) -> list[str]:
    """Bugün gönderilecek, bu il/ilçeye (ya da "Tümü"ne) yazılmış, yayındaki duyurular."""
    satirlar = []
    for d in duyurular:
        if d["durum"] != zb.YAYINDA or d["gonderim_tarihi"] != bugun.isoformat():
            continue
        if d["il"] not in (il, TUM_ILLER) or (d["ilce"] and d["ilce"] != ilce):
            continue
        satirlar.append(f"📢 {d['baslik']}: {d['metin']}" if d["metin"] else f"📢 {d['baslik']}")
    return satirlar


def _ilk_gun(kayit: dict) -> date:
    """Zirai bildirimin gönderileceği gün: başlangıç ya da (sonradan eklendiyse) eklenme günü."""
    baslangic = date.fromisoformat(str(kayit["baslangic"])[:10])
    try:
        return max(baslangic, date.fromisoformat(str(kayit.get("eklenme_tarihi", ""))[:10]))
    except ValueError:  # eklenme tarihi boş ya da hatalı
        return baslangic


def yeni_zirai_bildirimler(tablo: pd.DataFrame, il: str, ilce: str, bugun: date,
                           gonderilenler: set[tuple[str, ...]] | None = None) -> list[dict]:
    """Yayında, kaynaklı, ÖRNEK olmayan zirai bildirimlerden bugün gönderilecekler.

    Gönderim günlüğü verildiyse: süresi içinde olup bu ilçeye henüz gitmemiş olanlar (geç onaylanan da bir kez gider).
    Verilmediyse (deneme): yalnız gönderim günü bugün olanlar.
    """
    etkin = zb.ilgili_bildirimler(tablo, il, ilce, [], bugun, 0)
    if gonderilenler is None:
        return [k for k in etkin if _ilk_gun(k) == bugun]
    return [k for k in etkin if _ilk_gun(k) <= bugun
            and gg.olay_anahtari(gg.zirai_olaylari([k], il, ilce, bugun)[0]) not in gonderilenler]


def urune_gore_suz(bildirimler: list[dict], urunler: list[str] | None) -> list[dict]:
    """Çiftçi ürün seçtiyse yalnız o ürünlerin zirai bildirimleri; seçmediyse hepsi (eski abonelikler de böyle)."""
    if not urunler:
        return bildirimler
    secili = {anahtar(u) for u in urunler}
    return [b for b in bildirimler if anahtar(str(b.get("urun", ""))) in secili]


def yakin_uyarilar(uyarilar: list[dict], bugun: date) -> list[dict]:
    """Yalnız bugün ve yarın için hava uyarıları (öbür günler sonraki sabahlarda gelir)."""
    gunler = {bugun, bugun + timedelta(days=1)}
    return [u for u in uyarilar if pd.Timestamp(u["tarih"]).date() in gunler]


def hava_satirlari(uyarilar: list[dict], bugun: date) -> list[str]:
    return [hava.uyari_metni(u) for u in yakin_uyarilar(uyarilar, bugun)]


def zirai_satirlari(bildirimler: list[dict], ham_tahmin: dict | None) -> list[str]:
    """'🌿 Elma · içkurdu — ilaçlama. En uygun zaman: ...' — tahmin varsa uygun gün/saat önerisiyle."""
    if not bildirimler:
        return []
    if not ham_tahmin:
        return [f"🌿 {tk.bildirim_basligi(b)}" + (f" {tk.ILAC_NOTU}" if b["islem_turu"] == "ilaçlama" else "")
                for b in bildirimler]
    tahmin = hava.tahmini_oku(ham_tahmin)
    simdi = hava.yerel_simdi(ham_tahmin)
    esik = tk.esikleri_oku()
    saatlik_d = tk.saatlik_ilac_durumu(hava.saatlik_oku(ham_tahmin), esik)
    ozet = tk.gunluk_ozet(tahmin, saatlik_d, esik)
    return [f"🌿 {o['baslik']}. {o['metin']}".strip()
            for o in (tk.bildirim_onerisi(b, ozet, saatlik_d, simdi, esik) for b in bildirimler)]


def mesaj_olustur(yer: str, satirlar: list[str]) -> dict | None:
    """Telefon bildirimi: {baslik, metin, adres}. Söylenecek bir şey yoksa None (boş bildirim gönderilmez)."""
    if not satirlar:
        return None
    metin = "\n".join(satirlar[:EN_FAZLA_SATIR])
    if len(satirlar) > EN_FAZLA_SATIR:
        metin += f"\n+{len(satirlar) - EN_FAZLA_SATIR} uyarı daha"
    baslik = f"{yer}: bugün için {len(satirlar)} uyarı" if len(satirlar) > 1 else f"{yer}: bugün için uyarı"
    return {"baslik": baslik, "metin": metin, "adres": SITE_ADRESI}


def gunun_mesaji(il: str, ilce: str, bugun: date, ham_tahmin: dict | None,
                 zirai_tablo: pd.DataFrame, duyurular: list[dict], urunler: list[str] | None = None) -> dict | None:
    """Bir il/ilçe için bütün parçaları birleştirir. ham_tahmin None ise (tahmin alınamadı) hava kısmı atlanır."""
    return gunun_paketi(il, ilce, bugun, ham_tahmin, zirai_tablo, duyurular, urunler)[0]


def gunun_paketi(il: str, ilce: str, bugun: date, ham_tahmin: dict | None, zirai_tablo: pd.DataFrame,
                 duyurular: list[dict], urunler: list[str] | None = None,
                 gonderilenler: set[tuple[str, ...]] | None = None) -> tuple[dict | None, list[dict]]:
    """(mesaj, gönderim günlüğü satırları). Mesaj None ise günlüğe de bir şey yazılmaz."""
    uyarilar = yakin_uyarilar(hava.uyarilari_bul(hava.tahmini_oku(ham_tahmin), hava.esikleri_oku()), bugun)         if ham_tahmin else []
    zirai = urune_gore_suz(yeni_zirai_bildirimler(zirai_tablo, il, ilce, bugun, gonderilenler), urunler)
    satirlar = [hava.uyari_metni(u) for u in uyarilar] + zirai_satirlari(zirai, ham_tahmin)         + gunun_duyurulari(duyurular, il, ilce, bugun)
    mesaj = mesaj_olustur(ilce or il, satirlar)
    if mesaj is None:
        return None, []
    olaylar = gg.hava_olaylari(uyarilar, il, ilce, bugun) + gg.zirai_olaylari(zirai, il, ilce, bugun)
    if olaylar:  # yalnız duyuru varsa "harekete geçtiniz mi" sorulmaz
        mesaj |= {"soru": True, "tarih": bugun.isoformat(), "geri": ABONE_ADRESI}
    return mesaj, olaylar
