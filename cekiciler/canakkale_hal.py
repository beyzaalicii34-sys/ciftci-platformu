"""Çanakkale Belediyesi toptancı hali günlük sebze-meyve fiyat listesini (web sayfası) okuyup `fiyatlar` tablosuna yazar.

Kaynak yalnız o günün listesini gösterir, geçmiş yoktur: her gün çalıştırılırsa veri birikir (gece görevi).
Lisans: Çanakkale Açık Veri Lisansı (ticari dahil serbest, atıf zorunlu). robots.txt her şeye izin veriyor.
Sayfada ortalama yok: `ortalama` boş yazılır. Balık hali bölümü alınmaz.
Çalıştırma:  python -m cekiciler.canakkale_hal
"""

import argparse
import re
from datetime import date, datetime
from html.parser import HTMLParser
from pathlib import Path

import pandas as pd

from ortak.ag import kibar_get, windows_sertifikalarini_kullan
from ortak.urun_adlari import adlari_birlestir, anahtar, birim_standart, bosluk_temizle, turkce_baslik
from ortak.veritabani import FIYAT_SUTUNLARI, baglan, fiyatlari_yaz, kaynak_yaz

PROJE_KOKU = Path(__file__).resolve().parent.parent
HAM_KLASOR = PROJE_KOKU / "veri" / "ham" / "canakkale"
SAYFA_ADRESI = "https://www.canakkale.bel.tr/tr/sayfa/1481-hal-fiyat-listesi"

IL, KAYNAK = "Çanakkale", "canakkale_bb"
KAYNAK_BILGISI = {
    "kaynak": KAYNAK,
    "ad": "Çanakkale Belediyesi — Toptancı Hali Sebze Meyve Fiyat Listesi",
    "adres": "https://acikveri.canakkale.bel.tr/dataset/toptanci-hali-sebze-meyve-balik-hali-fiyat-listesi",
    "lisans": "Çanakkale Açık Veri Lisansı",
    "lisans_adresi": "https://acikveri.canakkale.bel.tr/license",
}
TUR_KAYNAGI = "izmir_bb"  # Çanakkale sebze/meyve ayrımı vermez; aynı adlı İzmir ürününden alınır
_TARIH = re.compile(r"^\d{2}\.\d{2}\.\d{4}$")


class _Tablo(HTMLParser):
    """Sayfadaki tablo satırlarını hücre metinleri listesi olarak toplar."""

    def __init__(self) -> None:
        super().__init__()
        self.satirlar: list[list[str]] = []
        self._satir: list[str] | None = None
        self._hucre: str | None = None

    def handle_starttag(self, tag, attrs):  # adlar HTMLParser'ınkiyle aynı olmalı
        if tag == "tr":
            self._satir = []
        elif tag in ("td", "th") and self._satir is not None:
            self._hucre = ""

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._satir is not None and self._hucre is not None:
            self._satir.append(" ".join(self._hucre.split()))
            self._hucre = None
        elif tag == "tr" and self._satir is not None:
            self.satirlar.append(self._satir)
            self._satir = None

    def handle_data(self, data):
        if self._hucre is not None:
            self._hucre += data


def fiyat_oku(metin: str) -> float | None:
    """'2.000,50TL' → 2000.5; '---' ya da boş → None."""
    temiz = metin.replace("TL", "").replace(".", "").replace(",", ".").strip()
    try:
        return float(temiz)
    except ValueError:
        return None


def ham_ad(ad: str, cins: str) -> str:
    """Ürün adı + cinsi → tek ad.

    'BİBER SİVRİ' + 'KIL' → 'BİBER SİVRİ (KIL)'; cins boş ya da 'DİĞER' ise yalnız ad;
    cins aynı kelimeyle başlıyorsa yalnız cins ('MUZ' + 'MUZ YERLİ (ANAMUR)' → 'MUZ YERLİ (ANAMUR)');
    cinste parantez varsa iç içe parantez olmasın diye boşlukla ('PATLICAN' + 'BOSTAN (TOPAK)' → 'PATLICAN BOSTAN (TOPAK)').
    """
    ad, cins = bosluk_temizle(ad), bosluk_temizle(cins.replace(",", " "))
    if not cins or anahtar(cins) == "DIGER":
        return ad
    if anahtar(cins).split(" ")[0] == anahtar(ad).split(" ")[0]:
        return cins  # cinsin yazımı çoğu zaman daha düzgün (ör. 'STARKİNG')
    return f"{ad} {cins}" if "(" in cins else f"{ad} ({cins})"


def sayfayi_coz(html: str) -> tuple[str | None, pd.DataFrame]:
    """Sebze-meyve bölümünü okur. Dönüş: (tarih 'YYYY-AA-GG' ya da None, ham satırlar)."""
    ayristirici = _Tablo()
    ayristirici.feed(html)
    tarih, kayitlar = None, []
    for satir in ayristirici.satirlar:
        hucreler = [h for h in satir if h != ""] or [""]
        if "BALIK" in anahtar(hucreler[0]):
            break  # balık hali bölümü başladı
        if tarih is None and _TARIH.match(hucreler[0]):
            tarih = datetime.strptime(hucreler[0], "%d.%m.%Y").strftime("%Y-%m-%d")
        if len(satir) >= 5 and anahtar(satir[2]) in ("KG", "ADET", "BAG"):
            kayitlar.append({"ham_urun": ham_ad(satir[0], satir[1]), "birim": birim_standart(satir[2]),
                             "en_dusuk": fiyat_oku(satir[3]), "en_yuksek": fiyat_oku(satir[4])})
    return tarih, pd.DataFrame(kayitlar, columns=["ham_urun", "birim", "en_dusuk", "en_yuksek"])


def temizle(tarih: str, ham: pd.DataFrame, turler: dict[str, str]) -> pd.DataFrame:
    """Boş/sıfır fiyatlı, en düşük > en yüksek ve tekrar eden satırları atar; ortak sütunlara çevirir."""
    tablo = ham.dropna(subset=["en_dusuk", "en_yuksek"])
    tablo = tablo.loc[tablo["en_dusuk"].gt(0) & tablo["en_dusuk"].le(tablo["en_yuksek"])]
    tablo = tablo.drop_duplicates(["ham_urun", "birim"]).copy()
    tablo["tarih"], tablo["il"], tablo["kaynak"], tablo["ortalama"] = tarih, IL, KAYNAK, None
    tablo["urun"] = tablo["ham_urun"].map(turkce_baslik)  # geçici; adlari_birlestir() düzeltir
    tablo["urun_turu"] = tablo["ham_urun"].map(lambda ad: turler.get(anahtar(ad).split(" ")[0], "Diğer"))
    return pd.DataFrame(tablo, columns=FIYAT_SUTUNLARI)


def tur_sozlugu(baglanti) -> dict[str, str]:
    """İzmir verisinden ürün adının ilk kelimesi → Sebze/Meyve (ör. 'PATLICAN' → 'Sebze')."""
    sozluk: dict[str, str] = {}
    for ad, tur in baglanti.execute(
            "SELECT DISTINCT ham_urun, urun_turu FROM fiyatlar WHERE kaynak=? AND urun_turu IN ('Sebze','Meyve')",
            (TUR_KAYNAGI,)):
        sozluk.setdefault(anahtar(ad).split(" ")[0], tur)
    return sozluk


def ana(argumanlar: list[str] | None = None) -> None:
    secenek = argparse.ArgumentParser(description="Çanakkale hal fiyat listesini (bugün) veritabanına yazar.")
    secenek.parse_args(argumanlar)

    windows_sertifikalarini_kullan()
    cevap = kibar_get(SAYFA_ADRESI)
    cevap.raise_for_status()
    cevap.encoding = "utf-8"
    tarih, ham = sayfayi_coz(cevap.text)
    if tarih is None or ham.empty:
        raise RuntimeError("Çanakkale sayfasında tarih ya da fiyat tablosu bulunamadı (sayfa düzeni değişmiş olabilir).")
    HAM_KLASOR.mkdir(parents=True, exist_ok=True)
    (HAM_KLASOR / f"{tarih}.html").write_text(cevap.text, encoding="utf-8")

    baglanti = baglan()
    temiz = temizle(tarih, ham, tur_sozlugu(baglanti))
    fiyatlari_yaz(baglanti, temiz)
    adlari_birlestir(baglanti, KAYNAK)
    ilk, son = baglanti.execute("SELECT MIN(tarih), MAX(tarih) FROM fiyatlar WHERE kaynak=?", (KAYNAK,)).fetchone()
    kaynak_yaz(baglanti, {
        **KAYNAK_BILGISI,
        "kapsam": f"Çanakkale hali, {ilk} – {son} (kaynak yalnız günün listesini verir; her gün kaydedilir)",
        "son_cekilme": datetime.now().isoformat(timespec="seconds"),
        "kaynak_guncelleme": son,
    })
    eski = " (sayfa bugünü göstermiyor)" if tarih != date.today().isoformat() else ""
    print(f"Çanakkale {tarih}{eski}: ham {len(ham)} → yazılan {len(temiz)} satır")
    baglanti.close()


if __name__ == "__main__":
    ana()
