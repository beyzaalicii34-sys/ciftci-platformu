"""ortak/vt_indir.py ve İzmir günlük başlangıç günü testleri (internete bağlanmaz)."""

import gzip
import time
from datetime import date
from types import SimpleNamespace

from cekiciler.izmir_hal import gunluk_baslangic
from ortak import vt_indir


def test_adres_yoksa_hicbir_sey_yapmaz(tmp_path, monkeypatch):
    monkeypatch.delenv("VT_ADRESI", raising=False)
    assert vt_indir.veritabanini_hazirla(yol=tmp_path / "a.db") is False
    assert not (tmp_path / "a.db").exists()


def test_indirir_ve_acar(tmp_path, monkeypatch):
    cevap = SimpleNamespace(content=gzip.compress(b"VERI"), raise_for_status=lambda: None)
    monkeypatch.setattr(vt_indir, "kibar_get", lambda _: cevap)
    yol = tmp_path / "a.db"
    assert vt_indir.veritabanini_hazirla("https://ornek/ciftci.db.gz", yol) is True
    assert yol.read_bytes() == b"VERI"


def test_yeni_dosya_yeniden_indirilmez(tmp_path):
    yol = tmp_path / "a.db"
    yol.write_bytes(b"x")
    assert vt_indir.indirilmeli_mi(yol, time.time()) is False
    assert vt_indir.indirilmeli_mi(yol, time.time() + vt_indir.YENILEME_SN + 1) is True


def test_gunluk_baslangic():
    assert gunluk_baslangic(2025, "2026-11-30", False) == date(2026, 1, 1)
    assert gunluk_baslangic(2025, None, True) == date(2026, 1, 1)
    assert gunluk_baslangic(2025, "2026-11-30", True) == date(2026, 11, 23)
    assert gunluk_baslangic(2025, "2026-01-02", True) == date(2026, 1, 1)  # yıl başından geriye gitmez


def test_model_indirilir_bir_kez(tmp_path, monkeypatch):
    import io

    import numpy as np
    tampon = io.BytesIO()
    np.savez(tampon, yapi=np.array('{"siniflar": []}'))
    cevap = SimpleNamespace(content=tampon.getvalue(), raise_for_status=lambda: None)
    monkeypatch.setattr(vt_indir, "kibar_get", lambda _: cevap)
    yol = tmp_path / "foto_model.npz"
    assert vt_indir.modeli_hazirla("https://ornek/foto_model.npz", yol) is True
    assert vt_indir.modeli_hazirla("https://ornek/foto_model.npz", yol) is False  # zaten var


def test_bozuk_model_yerine_konmaz(tmp_path, monkeypatch):
    import pytest
    cevap = SimpleNamespace(content=b"bozuk", raise_for_status=lambda: None)
    monkeypatch.setattr(vt_indir, "kibar_get", lambda _: cevap)
    yol = tmp_path / "foto_model.npz"
    with pytest.raises(Exception):
        vt_indir.modeli_hazirla("https://ornek/foto_model.npz", yol)
    assert not yol.exists() and not list(tmp_path.iterdir())


def test_model_adresi_yoksa_hicbir_sey_yapmaz(tmp_path, monkeypatch):
    monkeypatch.delenv("MODEL_ADRESI", raising=False)
    assert vt_indir.modeli_hazirla(yol=tmp_path / "m.npz") is False
