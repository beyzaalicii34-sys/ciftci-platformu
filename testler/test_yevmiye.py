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
