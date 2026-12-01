"""ortak/hesaplama.py fonksiyonlarının testleri."""

import pytest

from ortak.hesaplama import (
    basabas_fiyati, basabas_piyasa_fiyati, basabas_verimi, dekar_kari, gelir, kar, senaryolar, toplam_maliyet,
)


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
    assert basabas_piyasa_fiyati(5000, 0) is None


def test_destekli_basabas_verimi():
    # (5000 − 500 TL/da destek) ÷ (12 + 0,5 TL/kg destek) = 360 kg/da
    assert basabas_verimi(5000, 12.0, destek_tl_kg=0.5, destek_tl_dekar=500) == pytest.approx(360)


def test_piyasa_basabas_fiyati_destegi_duser():
    # (5000 − 500) ÷ 400 = 11,25 TL/kg; kg desteği 3 TL düşünce piyasada 8,25 TL/kg yeter
    assert basabas_piyasa_fiyati(5000, 400, destek_tl_kg=3, destek_tl_dekar=500) == pytest.approx(8.25)


def test_destek_masrafi_karsilarsa_basabas_sifir():
    assert basabas_piyasa_fiyati(1000, 100, destek_tl_kg=20) == 0
    assert basabas_verimi(1000, 10, destek_tl_dekar=2000) == 0


def test_dekar_kari():
    # 400 kg × (16,5 + 3) + 200 − 6900 = 1100 TL/da
    assert dekar_kari(6900, 400, 16.5, destek_tl_kg=3, destek_tl_dekar=200) == pytest.approx(1100)


def test_senaryolar():
    sonuc = dict(senaryolar(6000, 400, 20, alan_dekar=10))
    assert sonuc["Şu anki değerlerle"] == pytest.approx(20000)    # (400×20 − 6000) × 10
    assert sonuc["Fiyat %20 düşerse"] == pytest.approx(4000)      # (400×16 − 6000) × 10
    assert sonuc["Verim %20 düşerse"] == pytest.approx(4000)      # (320×20 − 6000) × 10
    assert sonuc["İkisi birden"] == pytest.approx(-8800)          # (320×16 − 6000) × 10
    assert sonuc["Masraf %20 artarsa"] == pytest.approx(8000)     # (8000 − 7200) × 10


def test_senaryoda_fiyat_dususu_destegi_etkilemez():
    sonuc = dict(senaryolar(6000, 400, 20, alan_dekar=1, destek_tl_kg=5))
    # fiyat 20→16, destek 5 kalır: 400×21 − 6000 = 2400
    assert sonuc["Fiyat %20 düşerse"] == pytest.approx(2400)
