"""Sunucuda (Streamlit Cloud) veritabanını (ciftci.db.gz) ve fotoğraf modelini (foto_model.npz) GitHub sürümlerinden indirir.

`VT_ADRESI` / `MODEL_ADRESI` ortam değişkeni yoksa (ör. kendi bilgisayarında) hiçbir şey yapmaz.
"""

import gzip
import os
import time
from pathlib import Path

import numpy as np

from ortak.ag import kibar_get
from ortak.foto_teshis import MODEL_DOSYASI
from ortak.veritabani import VT_YOLU

YENILEME_SN = 6 * 3600  # dosya bundan eskiyse yeniden indirilir


def indirilmeli_mi(yol: Path, simdi: float, yas_sn: float = YENILEME_SN) -> bool:
    """Dosya yoksa ya da `yas_sn` saniyeden eskiyse True."""
    return not yol.exists() or simdi - yol.stat().st_mtime > yas_sn


def veritabanini_hazirla(adres: str | None = None, yol: Path | None = None) -> bool:
    """Gerekirse indirir ve açar. İndirdiyse True. Hata olursa istisna fırlatır; eski dosya olduğu gibi kalır."""
    adres = adres or os.environ.get("VT_ADRESI")
    yol = yol or VT_YOLU
    if not adres or not indirilmeli_mi(yol, time.time()):
        return False
    cevap = kibar_get(adres)
    cevap.raise_for_status()
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_suffix(yol.suffix + ".tmp")
    gecici.write_bytes(gzip.decompress(cevap.content))
    gecici.replace(yol)
    return True


def modeli_hazirla(adres: str | None = None, yol: Path | None = None) -> bool:
    """Fotoğraf modelini (foto_model.npz) `MODEL_ADRESI`'nden bir kez indirir. İndirdiyse True.

    Dosya içinde kod çalıştıramayacak biçimde (allow_pickle=False) açılabiliyorsa yerine konur; bozuksa atılır.
    """
    adres = adres or os.environ.get("MODEL_ADRESI")
    yol = yol or MODEL_DOSYASI
    if not adres or yol.exists():
        return False
    cevap = kibar_get(adres)
    cevap.raise_for_status()
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_name(yol.name + ".tmp.npz")
    gecici.write_bytes(cevap.content)
    try:
        with np.load(gecici, allow_pickle=False) as npz:
            if "yapi" not in npz.files:
                raise ValueError("model dosyasında 'yapi' yok")
    except Exception:
        gecici.unlink(missing_ok=True)
        raise
    gecici.replace(yol)
    return True
