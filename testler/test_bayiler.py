"""ortak/bayiler.py ve Yakın bayiler sayfası — internete bağlanmaz; Overpass cevabı taklit edilir."""

from pathlib import Path

import streamlit as st
from streamlit.testing.v1 import AppTest

from ortak import ag, bayiler

SAYFA = str(Path(__file__).resolve().parent.parent / "sayfalar" / "bayiler.py")
CEVAP = {"elements": [
    {"type": "node", "id": 2, "lat": 38.50, "lon": 27.10,
     "tags": {"shop": "agrarian", "name": "Uzak Tarım", "phone": "+90 232 000 00 00"}},
    {"type": "way", "id": 3, "center": {"lat": 38.42, "lon": 27.14},
     "tags": {"shop": "garden_centre", "addr:street": "Atatürk Cd.", "addr:housenumber": "5"}},
    {"type": "way", "id": 4, "tags": {"landuse": "plant_nursery", "name": "Konumsuz"}},  # merkez yok: atlanır
]}


def test_uzaklik_km():
    assert bayiler.uzaklik_km(38.0, 27.0, 38.0, 27.0) == 0
    assert 110 < bayiler.uzaklik_km(38.0, 27.0, 39.0, 27.0) < 112  # 1 enlem derecesi ≈ 111 km


def test_cevap_yakindan_uzaga_sirali():
    liste = bayiler.bayileri_coz(CEVAP, 38.42, 27.14)
    assert [b["tur"] for b in liste] == ["Bahçe merkezi", "Ziraat bayisi"]
    assert liste[0]["ad"] == "Adı yazılmamış bahçe merkezi" and liste[0]["adres"] == "Atatürk Cd. 5"
    assert liste[0]["uzaklik_km"] == 0 and liste[0]["harita"].endswith("/way/3")
    assert liste[1]["telefon"] == "+90 232 000 00 00"


def test_sorgu_ve_harita_adresi():
    assert "around:50000,38.42000,27.14000" in bayiler.overpass_sorgusu(38.42, 27.14)
    assert "zirai" in bayiler.overpass_sorgusu(38.42, 27.14)  # adında "Zirai…" geçen dükkânlar da aranır
    assert len(bayiler.sorgu_adresleri(38.42, 27.14)) == 2
    assert bayiler.harita_arama_adresi("Ziraat bayisi", "Aliağa", "İzmir").endswith(
        "query=Ziraat+bayisi+Alia%C4%9Fa+%C4%B0zmir")


class _Cevap:
    def __init__(self, veri):
        self.veri = veri

    def raise_for_status(self):
        pass

    def json(self):
        return self.veri


def test_sayfa_listeyi_gosterir(monkeypatch):
    monkeypatch.setattr(ag, "kibar_get", lambda adres: _Cevap(CEVAP))
    st.cache_data.clear()
    sayfa = AppTest.from_file(SAYFA, default_timeout=30).run()
    assert not sayfa.exception
    assert len(sayfa.get("link_button")) == 4  # bayi, fidanlık, ilaç, Tarım Kredi
    assert "Uzak Tarım" in " ".join(m.value for m in sayfa.markdown)


def test_ilk_sunucu_doluysa_ikincisi_denenir(monkeypatch):
    denenen = []

    def cevap(adres):
        denenen.append(adres)
        if len(denenen) == 1:
            raise ConnectionError("502 dolu")
        return _Cevap(CEVAP)
    monkeypatch.setattr(ag, "kibar_get", cevap)
    st.cache_data.clear()
    sayfa = AppTest.from_file(SAYFA, default_timeout=30).run()
    assert len(denenen) == 2 and "kumi" in denenen[1]
    assert "Uzak Tarım" in " ".join(m.value for m in sayfa.markdown)


def test_sunucu_cevap_vermezse_cokmez(monkeypatch):
    def hata(adres):
        raise ConnectionError("yok")
    monkeypatch.setattr(ag, "kibar_get", hata)
    st.cache_data.clear()
    sayfa = AppTest.from_file(SAYFA, default_timeout=30).run()
    assert not sayfa.exception
    assert "cevap vermiyor" in sayfa.warning[0].value
