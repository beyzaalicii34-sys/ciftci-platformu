"""veri/ilac_bilgileri.csv kuralı: doz ya da bekleme süresi yazılan satırda resmî kaynak linki ve kontrol eden zorunlu.

Şablon boş bırakılmıştır; değerler yalnız resmî kaynaktan (ruhsat veritabanı, il müdürlüğü duyurusu) elle doldurulur.
"""

from pathlib import Path

import pandas as pd

DOSYA = Path(__file__).resolve().parent.parent / "veri" / "ilac_bilgileri.csv"
SUTUNLAR = ["urun", "zararli", "etken_madde", "doz", "doz_birimi", "bekleme_suresi_gun",
            "kaynak_adi", "kaynak_linki", "kontrol_eden", "kontrol_tarihi"]


def test_sutunlar_dogru():
    assert list(pd.read_csv(DOSYA, encoding="utf-8").columns) == SUTUNLAR


def test_kaynaksiz_doz_ya_da_bekleme_suresi_yok():
    tablo = pd.read_csv(DOSYA, encoding="utf-8", dtype=str, keep_default_na=False)
    for no, satir in tablo.iterrows():
        if satir["doz"] or satir["bekleme_suresi_gun"] or satir["etken_madde"]:
            assert satir["kaynak_linki"].startswith("https://"), f"{no + 2}. satır: kaynak linki yok"
            assert satir["kontrol_eden"] and satir["kontrol_tarihi"], f"{no + 2}. satır: kontrol eden/tarih yok"
        if satir["bekleme_suresi_gun"]:
            assert satir["bekleme_suresi_gun"].isdigit(), f"{no + 2}. satır: bekleme süresi gün sayısı olmalı"
