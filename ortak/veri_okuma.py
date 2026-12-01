"""Hesaplayıcının elle hazırlanan veri dosyalarını (veri/urunler.csv, veri/maliyetler.csv) okur."""

from pathlib import Path

import pandas as pd

VERI_KLASORU = Path(__file__).resolve().parent.parent / "veri"
ORNEK_VERI = "ÖRNEK VERİ"


def urunleri_oku() -> pd.DataFrame:
    """Ürün başına varsayılan verim, satış fiyatı ve kaynakları."""
    return pd.read_csv(VERI_KLASORU / "urunler.csv", encoding="utf-8")


def maliyetleri_oku(urun: str | None = None) -> pd.DataFrame:
    """Maliyet kalemleri (TL/dekar). Ürün verilirse yalnızca o ürünün satırları döner."""
    tablo = pd.read_csv(VERI_KLASORU / "maliyetler.csv", encoding="utf-8")
    if urun is not None:
        tablo = tablo.loc[tablo["urun"].eq(urun)].reset_index(drop=True)
    return tablo
