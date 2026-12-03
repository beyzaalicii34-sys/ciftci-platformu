"""Veritabanındaki eski ürün adlarını bugünkü kurallarla düzeltir (Roma rakamı, eksik boşluk, onaylı eşleştirmeler).

Eski yıllar yeniden indirilmediği için bu düzeltme ayrıca gerekir. Kaç kez çalıştırılsa aynı sonucu verir:
    python -m cekiciler.ad_duzelt
"""

import re
import sqlite3

from ortak.urun_adlari import anahtar, eslestirmeleri_oku, turkce_baslik
from ortak.veritabani import baglan

# Yalnız bu biçim hataları olan adlara dokunulur; başka adlar olduğu gibi kalır.
_BOZUK = re.compile(r"(?<!\w)I[ıvx]+(?!\w)|\)\w")


def yeni_ad(ad: str, eslestirmeler: dict[str, str]) -> str:
    """Adın düzeltilmiş hâli; düzeltme gerekmiyorsa aynı ad."""
    if anahtar(ad) in eslestirmeler:
        return eslestirmeler[anahtar(ad)]
    return turkce_baslik(ad) if _BOZUK.search(ad) else ad


def adlari_duzelt(baglanti: sqlite3.Connection) -> dict[str, str]:
    """Değişen adları {eski: yeni} olarak döndürür ve tabloyu günceller."""
    eslestirmeler = eslestirmeleri_oku()
    degisen = {}
    for (ad,) in baglanti.execute("SELECT DISTINCT urun FROM fiyatlar").fetchall():
        yeni = yeni_ad(ad, eslestirmeler)
        if yeni != ad:
            degisen[ad] = yeni
            baglanti.execute("UPDATE fiyatlar SET urun = ? WHERE urun = ?", (yeni, ad))
    baglanti.commit()
    return degisen


if __name__ == "__main__":
    with baglan() as vt:
        for eski, yeni in adlari_duzelt(vt).items():
            print(f"{eski} → {yeni}")
