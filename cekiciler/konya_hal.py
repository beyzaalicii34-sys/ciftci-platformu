"""Konya BB meyve-sebze hal fiyatlarını (2004–2023, tek CSV) indirir, temizler ve ortak `fiyatlar` tablosuna yazar.

Kaynak: https://acikveri.konya.bel.tr/dataset/meyve-sebze-hal-fiyatlari (CC BY 4.0, atıf zorunlu)
Kaynak ortalama fiyat vermez: `ortalama` boş yazılır; ekranda (en düşük + en yüksek) ÷ 2 "hesaplanmış" diye gösterilir.
Çalıştırma:  python -m cekiciler.konya_hal --ozet
"""

import argparse
from datetime import datetime
from pathlib import Path

import pandas as pd

from ortak.ag import dosya_indir, windows_sertifikalarini_kullan
from ortak.urun_adlari import adlari_birlestir, anahtar, birim_standart, bosluk_temizle, turkce_baslik
from ortak.veritabani import FIYAT_SUTUNLARI, baglan, fiyatlari_yaz, kaynak_yaz

PROJE_KOKU = Path(__file__).resolve().parent.parent
HAM_DOSYA = PROJE_KOKU / "veri" / "ham" / "konya" / "hal_fiyatlari.csv"
CSV_ADRESI = ("https://acikveri.konya.bel.tr/dataset/0a341ce8-4369-4d91-93d7-a302298275ad/resource/"
              "532c336b-b3b4-42f9-ae46-44d0597e3ff9/download/hal_fiyatlari.csv")

IL, KAYNAK = "Konya", "konya_bb"
KAYNAK_BILGISI = {
    "kaynak": KAYNAK,
    "ad": "Konya Büyükşehir Belediyesi — Meyve-Sebze Hal Fiyatları",
    "adres": "https://acikveri.konya.bel.tr/dataset/meyve-sebze-hal-fiyatlari",
    "lisans": "CC BY 4.0",
    "lisans_adresi": "https://creativecommons.org/licenses/by/4.0/deed.tr",
}
TURLER = {0: "Sebze", 1: "Meyve"}

# İthal muz 2009–Mayıs 2019 arasında çoğunlukla "Kg" yazılıp 55–260 TL verilmiş; sonra birden 10–13 TL'ye iniyor.
# Büyük ihtimalle koli fiyatı (doğrulanmadı). Bu satırlar alınmaz.
MUZ_ANAHTARI = anahtar("MUZ (İthal)")
MUZ_SON_TARIH = "2019-05-15"
MUZ_SINIR_TL = 30.0


def oku(yol: Path) -> pd.DataFrame:
    """CSV: tarih, urun_ad, birim, tur (0 sebze / 1 meyve), en_dusuk_fiyat, en_yuksek_fiyat."""
    return pd.read_csv(yol, dtype={"tarih": str, "urun_ad": str, "birim": str}, encoding="utf-8-sig")


def _neden_atildi(tablo: pd.DataFrame) -> pd.Series:
    """Her satır için atılma nedeni ('' = alınır). Ham dosya olduğu gibi kalır."""
    dusuk, yuksek = tablo["en_dusuk"], tablo["en_yuksek"]
    muz_koli = (tablo["ham_urun"].map(anahtar).eq(MUZ_ANAHTARI) & tablo["tarih"].le(MUZ_SON_TARIH)
                & yuksek.gt(MUZ_SINIR_TL))
    neden = pd.Series("", index=tablo.index)
    neden[tablo.duplicated(["tarih", "ham_urun", "birim"], keep="first")] = "tekrar eden satır"
    neden[muz_koli] = "ithal muz koli fiyatı (2009–2019)"
    neden[dusuk.gt(yuksek)] = "en düşük > en yüksek"
    neden[dusuk.isna() | yuksek.isna() | dusuk.le(0) | yuksek.le(0)] = "boş, sıfır ya da negatif fiyat"
    neden[tablo["tarih"].isna() | tablo["ham_urun"].eq("")] = "tarih ya da ad okunamadı"
    return neden


def temizle(ham: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Ham tabloyu ortak `fiyatlar` sütunlarına çevirir. Dönüş: (temiz tablo, atılan satırların neden sayıları)."""
    tablo = pd.DataFrame({
        "tarih": pd.to_datetime(ham["tarih"].str.strip(), format="%Y-%m-%d", errors="coerce").dt.strftime("%Y-%m-%d"),
        "ham_urun": ham["urun_ad"].fillna("").map(bosluk_temizle),
        "birim": ham["birim"].fillna("").map(birim_standart),
        "urun_turu": pd.Series(pd.to_numeric(ham["tur"], errors="coerce")).map(TURLER).fillna("Diğer"),
        "en_dusuk": pd.to_numeric(ham["en_dusuk_fiyat"], errors="coerce"),
        "en_yuksek": pd.to_numeric(ham["en_yuksek_fiyat"], errors="coerce"),
    })
    neden = _neden_atildi(tablo)
    tablo = tablo.loc[neden.eq("")].copy()
    tablo["ortalama"] = None  # kaynakta yok; uydurulmaz
    tablo["urun"] = tablo["ham_urun"].map(turkce_baslik)  # geçici; adlari_birlestir() düzeltir
    tablo["il"], tablo["kaynak"] = IL, KAYNAK
    return pd.DataFrame(tablo, columns=FIYAT_SUTUNLARI), pd.Series(neden[neden.ne("")]).value_counts()


def ozet(baglanti, atilanlar: pd.Series) -> None:
    """Satır, yıl, ürün sayıları; en çok kaydı olanlar; atılan satırlar."""
    sorgu = lambda sql: baglanti.execute(sql, (KAYNAK,)).fetchall()  # noqa: E731
    print("\n=== ÖZET (Konya) ===")
    print("Toplam satır:", sorgu("SELECT COUNT(*) FROM fiyatlar WHERE kaynak=?")[0][0])
    print("Yıllara göre:", dict(sorgu(
        "SELECT substr(tarih,1,4), COUNT(*) FROM fiyatlar WHERE kaynak=? GROUP BY 1 ORDER BY 1")))
    print("Ürün sayısı (standart ad):", sorgu("SELECT COUNT(DISTINCT urun) FROM fiyatlar WHERE kaynak=?")[0][0])
    print("En çok kaydı olan 10 ürün:", sorgu(
        "SELECT urun, COUNT(*) n FROM fiyatlar WHERE kaynak=? GROUP BY urun ORDER BY n DESC LIMIT 10"))
    print("Alınmayan satırlar:", atilanlar.to_dict())


def ana(argumanlar: list[str] | None = None) -> None:
    secenek = argparse.ArgumentParser(description="Konya hal fiyatlarını indirip veritabanına yazar.")
    secenek.add_argument("--yenile", action="store_true", help="dosyayı yeniden indir")
    secenek.add_argument("--ozet", action="store_true", help="sonunda özet yazdır")
    a = secenek.parse_args(argumanlar)

    windows_sertifikalarini_kullan()
    indi = dosya_indir(CSV_ADRESI, HAM_DOSYA, a.yenile)
    ham = oku(HAM_DOSYA)
    temiz, atilanlar = temizle(ham)

    baglanti = baglan()
    with baglanti:  # dosya tek parça: eski Konya satırları silinip yeniden yazılır
        baglanti.execute("DELETE FROM fiyatlar WHERE kaynak = ?", (KAYNAK,))
    fiyatlari_yaz(baglanti, temiz)
    adlari_birlestir(baglanti, KAYNAK)
    ilk, son = baglanti.execute("SELECT MIN(tarih), MAX(tarih) FROM fiyatlar WHERE kaynak=?", (KAYNAK,)).fetchone()
    kaynak_yaz(baglanti, {
        **KAYNAK_BILGISI,
        "kapsam": f"Konya hali, {ilk} – {son} (kaynak artık güncellenmiyor)",
        "son_cekilme": datetime.now().isoformat(timespec="seconds"),
        "kaynak_guncelleme": son,
    })
    print(f"{'indirildi' if indi else 'önbellekten'} · ham {len(ham)} → yazılan {len(temiz)} satır")
    if a.ozet:
        ozet(baglanti, atilanlar)
    baglanti.close()


if __name__ == "__main__":
    ana()
