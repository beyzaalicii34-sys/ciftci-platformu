"""Maliyet–kâr hesapları. Ekrandan bağımsızdır; yalnızca sayı alır, sayı döndürür.

Birimler: alan dekar, verim kg/dekar, fiyat TL/kg, maliyet TL/dekar.
"""


def toplam_maliyet(maliyet_tl_dekar: float, alan_dekar: float) -> float:
    """Dekar başına maliyeti alanla çarpar."""
    return maliyet_tl_dekar * alan_dekar


def gelir(verim_kg_dekar: float, fiyat_tl_kg: float, alan_dekar: float) -> float:
    """Toplam satış geliri: verim × fiyat × alan."""
    return verim_kg_dekar * fiyat_tl_kg * alan_dekar


def kar(toplam_gelir: float, toplam_gider: float) -> float:
    """Kâr (eksi çıkarsa zarar)."""
    return toplam_gelir - toplam_gider


def basabas_fiyati(maliyet_tl_dekar: float, verim_kg_dekar: float) -> float | None:
    """Zarar etmemek için kilonun en az kaça satılması gerektiği. Verim 0 ise hesaplanamaz."""
    if verim_kg_dekar <= 0:
        return None
    return maliyet_tl_dekar / verim_kg_dekar


def basabas_verimi(maliyet_tl_dekar: float, fiyat_tl_kg: float) -> float | None:
    """Zarar etmemek için dekardan en az kaç kg alınması gerektiği. Fiyat 0 ise hesaplanamaz."""
    if fiyat_tl_kg <= 0:
        return None
    return maliyet_tl_dekar / fiyat_tl_kg
