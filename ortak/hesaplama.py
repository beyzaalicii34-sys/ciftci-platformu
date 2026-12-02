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


def basabas_verimi(maliyet_tl_dekar: float, fiyat_tl_kg: float,
                   destek_tl_kg: float = 0.0, destek_tl_dekar: float = 0.0) -> float | None:
    """Zarar etmemek için dekardan en az kaç kg alınması gerektiği (destekler dahil).

    Fiyat + kg desteği 0 ise hesaplanamaz. Dekar desteği masrafı tek başına karşılıyorsa 0 döner.
    """
    kg_basina = fiyat_tl_kg + destek_tl_kg
    if kg_basina <= 0:
        return None
    return max(0.0, (maliyet_tl_dekar - destek_tl_dekar) / kg_basina)


def basabas_piyasa_fiyati(maliyet_tl_dekar: float, verim_kg_dekar: float,
                          destek_tl_kg: float = 0.0, destek_tl_dekar: float = 0.0) -> float | None:
    """Destekler düşüldükten sonra ürünün piyasada en az kaça satılması gerektiği (TL/kg).

    Verim 0 ise hesaplanamaz. Destekler masrafı tek başına karşılıyorsa 0 döner.
    """
    if verim_kg_dekar <= 0:
        return None
    return max(0.0, (maliyet_tl_dekar - destek_tl_dekar) / verim_kg_dekar - destek_tl_kg)


def dekar_kari(maliyet_tl_dekar: float, verim_kg_dekar: float, fiyat_tl_kg: float,
               destek_tl_kg: float = 0.0, destek_tl_dekar: float = 0.0) -> float:
    """Dekar başına kâr: satış + kg desteği + dekar desteği − masraf."""
    return verim_kg_dekar * (fiyat_tl_kg + destek_tl_kg) + destek_tl_dekar - maliyet_tl_dekar


def senaryolar(maliyet_tl_dekar: float, verim_kg_dekar: float, fiyat_tl_kg: float, alan_dekar: float,
               destek_tl_kg: float = 0.0, destek_tl_dekar: float = 0.0,
               oran: float = 0.20) -> list[tuple[str, float]]:
    """'Ya şöyle olursa?' tablosu: (durum, toplam kâr/zarar) listesi.

    Fiyat düşüşü yalnız piyasa fiyatını etkiler (destek aynı kalır); verim düşüşü kg desteğini de azaltır.
    """
    yuzde = f"%{oran * 100:.0f}"

    def toplam(m: float, v: float, f: float) -> float:
        return dekar_kari(m, v, f, destek_tl_kg, destek_tl_dekar) * alan_dekar

    m, v, f = maliyet_tl_dekar, verim_kg_dekar, fiyat_tl_kg
    return [
        ("Şu anki değerlerle", toplam(m, v, f)),
        (f"Fiyat {yuzde} düşerse", toplam(m, v, f * (1 - oran))),
        (f"Verim {yuzde} düşerse", toplam(m, v * (1 - oran), f)),
        ("İkisi birden", toplam(m, v * (1 - oran), f * (1 - oran))),
        (f"Masraf {yuzde} artarsa", toplam(m * (1 + oran), v, f)),
    ]


def iscilik_dekar(kisi_gun: float, yevmiye: float) -> float:
    """Dekar başına işçilik masrafı (TL) = dekar başına kişi-gün × günlük ücret."""
    return max(kisi_gun, 0) * max(yevmiye, 0)
