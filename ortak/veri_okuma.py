"""Hesaplayıcının elle hazırlanan veri dosyalarını (veri/urunler.csv, veri/maliyetler.csv) okur."""

from pathlib import Path

import pandas as pd

VERI_KLASORU = Path(__file__).resolve().parent.parent / "veri"
ORNEK_VERI = "ÖRNEK VERİ"


def kaynakli_mi(kaynak) -> bool:
    """Bilginin kaynağı yazılmış mı? Boş, '[...]' şablonu ya da ÖRNEK VERİ ise hayır.

    Sahip kararı (5 Ara 2026): kaynağı olmayan bilgi sitede gösterilmez; dosyada durur, kaynak bulununca açılır.
    """
    metin = kaynak.strip() if isinstance(kaynak, str) else ""
    return bool(metin) and not metin.startswith(ORNEK_VERI) and not metin.startswith("[")


def urunleri_oku() -> pd.DataFrame:
    """Ürün başına varsayılan verim, satış fiyatı ve kaynakları."""
    return pd.read_csv(VERI_KLASORU / "urunler.csv", encoding="utf-8")


def maliyetleri_oku(urun: str | None = None, sulama: str | None = None) -> pd.DataFrame:
    """Maliyet kalemleri (TL/dekar). Ürün ve/veya sulama ('kuru'/'sulu') verilirse ona göre süzülür."""
    tablo = pd.read_csv(VERI_KLASORU / "maliyetler.csv", encoding="utf-8")
    if urun is not None:
        tablo = tablo.loc[tablo["urun"].eq(urun)]
    if sulama is not None:
        tablo = tablo.loc[tablo["sulama"].eq(sulama)]
    return pd.DataFrame(tablo).reset_index(drop=True)


def yevmiyeleri_oku() -> pd.DataFrame:
    """İl ve işe göre tavsiye edilen günlük işçi ücreti (veri/yevmiye.csv; her satırda kaynak ve durum)."""
    return pd.read_csv(VERI_KLASORU / "yevmiye.csv", encoding="utf-8")


def devlet_fiyatlarini_oku() -> pd.DataFrame:
    """Devlet/kamu alım fiyatları (veri/devlet_fiyatlari.csv; her satırda kaynak ve durum)."""
    return pd.read_csv(VERI_KLASORU / "devlet_fiyatlari.csv", encoding="utf-8")
