"""ortak/hesaplama.py fonksiyonlarının testleri."""

import pytest

from ortak.hesaplama import basabas_fiyati, basabas_verimi, gelir, kar, toplam_maliyet


def test_toplam_maliyet_alanla_carpilir():
    assert toplam_maliyet(5000, 10) == 50000


def test_gelir():
    # 400 kg/da × 16,5 TL/kg × 10 da
    assert gelir(400, 16.5, 10) == pytest.approx(66000)


def test_kar_ve_zarar():
    assert kar(66000, 50000) == 16000
    assert kar(40000, 50000) == -10000


def test_basabas_fiyati():
    assert basabas_fiyati(5000, 400) == pytest.approx(12.5)


def test_basabas_verimi():
    assert basabas_verimi(5000, 12.5) == pytest.approx(400)


def test_sifir_verim_ve_fiyatta_hata_vermez():
    assert basabas_fiyati(5000, 0) is None
    assert basabas_verimi(5000, 0) is None
