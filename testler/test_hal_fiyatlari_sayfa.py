"""Hal fiyatları sayfası: sahte veritabanıyla açılıyor mu, sekmeler çalışıyor mu, veri yoksa çökmeden uyarıyor mu?"""

from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from ortak import veritabani
from testler.test_fiyat_sorgu import sahte_vt

SAYFA = str(Path(__file__).resolve().parent.parent / "sayfalar" / "hal_fiyatlari.py")


@pytest.fixture
def sahte_veritabani(tmp_path, monkeypatch):
    yol = tmp_path / "vt.db"
    sahte_vt(yol).close()
    monkeypatch.setattr(veritabani, "VT_YOLU", yol)
    st.cache_data.clear()  # önceki testin önbelleği karışmasın
    return yol


def sayfayi_ac() -> AppTest:
    return AppTest.from_file(SAYFA, default_timeout=30).run()


def test_veri_yoksa_uyari_verir(tmp_path, monkeypatch):
    monkeypatch.setattr(veritabani, "VT_YOLU", tmp_path / "yok.db")
    st.cache_data.clear()
    sayfa = sayfayi_ac()
    assert not sayfa.exception
    assert "henüz indirilmedi" in sayfa.info[0].value


def test_sayfa_aciliyor_ve_son_fiyat_gorunuyor(sahte_veritabani):
    sayfa = sayfayi_ac()
    assert not sayfa.exception
    metinler = " ".join(m.value for m in sayfa.markdown)
    assert "TL / kg" in metinler
    assert "arttı" in metinler  # sahte veride fiyat her gün artıyor


def test_aralik_ve_yillar_degisince_cokmez(sahte_veritabani):
    sayfa = sayfayi_ac()
    for aralik in ("1 ay", "5 yıl", "Tümü"):
        sayfa.button_group(key="aralik").set_value(aralik).run()
        assert not sayfa.exception, aralik
    sayfa.multiselect[0].set_value([2025]).run()
    assert not sayfa.exception


def test_iki_urun_kiyasi(sahte_veritabani):
    sayfa = sayfayi_ac()
    sayfa.selectbox(key="ikinci_urun").select_index(0).run()
    assert not sayfa.exception


def test_kaynak_ve_lisans_atfi(sahte_veritabani):
    sayfa = sayfayi_ac()
    alt = sayfa.caption[-1].value
    assert "CC BY 4.0" in alt
    assert "nominal" in alt
