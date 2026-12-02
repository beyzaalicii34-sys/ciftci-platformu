"""Yevmiye verisi ve işçilik hesabı."""

from ortak.hesaplama import iscilik_dekar
from ortak.veri_okuma import yevmiyeleri_oku


def test_iscilik_dekar():
    assert iscilik_dekar(2, 1750) == 3500
    assert iscilik_dekar(-1, 1750) == 0


def test_yevmiye_dosyasi():
    tablo = yevmiyeleri_oku()
    assert list(tablo.columns) == ["il", "is", "yil", "yevmiye_tl", "aciklayan", "kaynak", "durum"]
    assert tablo["kaynak"].str.startswith("http").all()  # her satırın kaynağı var
    assert tablo["durum"].notna().all() and (tablo["yevmiye_tl"] > 0).all()


def test_devlet_fiyatlari_dosyasi():
    from ortak.veri_okuma import devlet_fiyatlarini_oku
    tablo = devlet_fiyatlarini_oku()
    assert tablo["kaynak"].str.startswith("http").all()
    assert set(tablo["durum"]) <= {"resmî duyuru", "haberden — doğrulanmadı"}
    bugday = tablo.loc[(tablo["yil"] == 2026) & (tablo["urun"] == "Ekmeklik buğday")].iloc[0]
    assert (bugday["alim_fiyati"], bugday["destekli_fiyat"]) == (16500, 19514)
