"""Belirtiden ön teşhis: çiftçinin işaretlediği belirtileri rehberdeki kayıtların belirti kodlarıyla eşleştirir.

Belirti listesi: veri/belirtiler.csv (kod, kısım, ad). Kayıtların kodları: veri/rehber/*.md "- belirtiler:" satırı.
Sonuç kesin teşhis değildir; en çok uyan kayıtlar "olası" diye gösterilir. Hiçbir şey kaydedilmez.
"""

from pathlib import Path

import pandas as pd

BELIRTI_DOSYASI = Path(__file__).resolve().parent.parent / "veri" / "belirtiler.csv"
EN_FAZLA_SONUC = 3


def belirtileri_oku(dosya: Path | None = None) -> pd.DataFrame:
    """Belirti listesi (kod, kisim, ad), dosyadaki sırayla."""
    return pd.read_csv(dosya or BELIRTI_DOSYASI, encoding="utf-8")


def bilinmeyen_kodlar(kayitlar: list[dict], katalog: pd.DataFrame) -> list[str]:
    """Rehberde yazılmış ama belirti listesinde olmayan kodlar (yazım hatası)."""
    bilinen = set(katalog["kod"])
    return sorted({k for kayit in kayitlar for k in kayit["belirtiler"] if k not in bilinen})


def olasi_sonuclar(kayitlar: list[dict], secilenler: set[str], en_fazla: int = EN_FAZLA_SONUC) -> list[dict]:
    """En az bir belirtisi uyan kayıtlar; çok uyandan aza, eşitlikte kendi belirtilerinin çoğu uyan önce.

    Dönüş: [{'kayit', 'uyan': [kodlar], 'oran': uyan / kaydın belirti sayısı}].
    """
    sonuclar = []
    for kayit in kayitlar:
        uyan = [k for k in kayit["belirtiler"] if k in secilenler]
        if uyan:
            sonuclar.append({"kayit": kayit, "uyan": uyan, "oran": len(uyan) / len(kayit["belirtiler"])})
    sonuclar.sort(key=lambda s: (-len(s["uyan"]), -s["oran"]))
    return sonuclar[:en_fazla]
