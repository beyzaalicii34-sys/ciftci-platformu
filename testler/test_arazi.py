"""Arazi kartı: eğim hesabı, konum okuma, sayfa (internete çıkmadan, sahte yükseklikle)."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from ortak import arazi

SAYFA = str(Path(__file__).resolve().parent.parent / "sayfalar" / "arazi.py")


def test_egim_hesapla():
    duz = arazi.egim_hesapla([100, 100, 100, 100, 100])
    assert duz["egim_yuzde"] == 0 and arazi.egim_sinifi(0) == "Düz"
    # batı 20 m alçak, doğu 20 m yüksek → 200 m'de 40 m = %20, yokuş aşağı batı
    egimli = arazi.egim_hesapla([100, 100, 100, 120, 80])
    assert egimli["egim_yuzde"] == pytest.approx(20) and egimli["yon"] == "batı"
    assert arazi.egim_hesapla([100, 90, 110, 100, 100])["yon"] == "kuzey"


def test_egim_siniflari():
    assert [arazi.egim_sinifi(y) for y in (1, 5, 10, 15, 30)] == [
        "Düz", "Hafif eğimli", "Orta eğimli", "Dik", "Çok dik"]


def test_konum_coz():
    assert arazi.konum_coz("38.4237, 27.1428") == (38.4237, 27.1428)
    assert arazi.konum_coz("38,4237 27,1428") == (38.4237, 27.1428)
    assert arazi.konum_coz("51.5, -0.1") is None  # Türkiye dışı
    assert arazi.konum_coz("tarla") is None


def test_komsu_noktalar_100_metre():
    merkez, kuzey, *_ = arazi.komsu_noktalar(38.0, 27.0)
    assert (kuzey[0] - merkez[0]) * 111_320 == pytest.approx(100)


def test_sayfa(monkeypatch):
    monkeypatch.setattr(arazi, "yukseklikleri_getir", lambda noktalar: [250, 250, 250, 265, 235])
    at = AppTest.from_file(SAYFA, default_timeout=30).run()
    assert not at.exception
    assert [m.value for m in at.metric][:2] == ["250 m", "Dik"]
    at.text_input(key="arazi_konum").input("tarla").run()
    assert at.warning
