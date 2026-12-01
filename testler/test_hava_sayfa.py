"""Hava durumu sayfası: internete bağlanmadan (tahmin sahte), küçük bir konum dosyasıyla."""

from pathlib import Path

import pytest
import requests
import streamlit as st
from streamlit.testing.v1 import AppTest

from ortak import hava
from testler.test_hava import ORNEK

SAYFA = str(Path(__file__).resolve().parent.parent / "sayfalar" / "hava.py")
KONUMLAR = "il,ilce,enlem,boylam\nİzmir,Ödemiş,38.23,27.97\nİzmir,Bornova,38.47,27.22\nAnkara,Polatlı,39.58,32.15\n"


@pytest.fixture(autouse=True)
def sahte_ortam(tmp_path, monkeypatch):
    dosya = tmp_path / "konumlar.csv"
    dosya.write_text(KONUMLAR, encoding="utf-8")
    monkeypatch.setattr(hava, "KONUM_DOSYASI", dosya)
    monkeypatch.setattr(hava, "tahmin_getir", lambda enlem, boylam, gun_sayisi: ORNEK)
    st.cache_data.clear()


def sayfayi_ac() -> AppTest:
    return AppTest.from_file(SAYFA, default_timeout=30).run()


def test_sayfa_aciliyor_ve_uyarilar_gorunuyor():
    sayfa = sayfayi_ac()
    assert not sayfa.exception
    assert sayfa.selectbox[0].value == "İzmir"
    metin = " ".join(m.value for m in sayfa.markdown)
    assert "Kuvvetli don" in metin and "Aşırı sıcak" in metin


def test_ilceler_turkce_sirali_ve_il_degisince_yenilenir():
    sayfa = sayfayi_ac()
    assert sayfa.selectbox[1].options == ["Bornova", "Ödemiş"]
    sayfa.selectbox[0].select("Ankara").run()
    assert not sayfa.exception
    assert sayfa.selectbox[1].options == ["Polatlı"]


def test_16_gun_notu():
    sayfa = sayfayi_ac()
    sayfa.button_group(key="sure").set_value("16 gün").run()
    assert not sayfa.exception
    assert any("daha belirsizdir" in c.value for c in sayfa.caption)


def test_kaynak_atfi():
    sayfa = sayfayi_ac()
    alt = sayfa.caption[-1].value
    assert "Open-Meteo" in alt and "CC BY 4.0" in alt and "GeoNames" in alt


def test_uyari_yoksa_olumlu_mesaj(monkeypatch):
    sakin = {"daily": {**ORNEK["daily"], "temperature_2m_min": [8.0] * 6, "temperature_2m_max": [20.0] * 6}}
    monkeypatch.setattr(hava, "tahmin_getir", lambda enlem, boylam, gun_sayisi: sakin)
    sayfa = sayfayi_ac()
    assert any("beklenmiyor" in m.value for m in sayfa.markdown)


def test_servis_hatasinda_cokmez(monkeypatch):
    def hata(enlem, boylam, gun_sayisi):
        raise requests.ConnectionError("bağlantı yok")
    monkeypatch.setattr(hava, "tahmin_getir", hata)
    sayfa = sayfayi_ac()
    assert not sayfa.exception
    assert "alınamadı" in sayfa.error[0].value


def test_konum_dosyasi_yoksa_bilgi_verir(tmp_path, monkeypatch):
    monkeypatch.setattr(hava, "KONUM_DOSYASI", tmp_path / "yok.csv")
    sayfa = sayfayi_ac()
    assert not sayfa.exception
    assert "hazırlanmadı" in sayfa.info[0].value
