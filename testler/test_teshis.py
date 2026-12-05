"""ortak/teshis.py, belirti kodları ve Teşhis sayfası testleri."""

import pytest
from pathlib import Path

from streamlit.testing.v1 import AppTest

from ortak import rehber, teshis

SAYFA = str(Path(__file__).resolve().parent.parent / "sayfalar" / "teshis.py")


def _kayit(ad, kodlar):
    return {"ad": ad, "tur": "Hastalık", "kaynak": "", "belirtiler": kodlar, "bolumler": {}}


@pytest.fixture
def her_kaynak_gecerli(monkeypatch):
    """Sayfa mekaniğini gerçek veriyle denemek için kaynak kuralını geçici olarak kapatır."""
    from ortak import veri_okuma
    monkeypatch.setattr(veri_okuma, "kaynakli_mi", lambda kaynak: True)


def test_cok_uyan_once_esitlikte_orani_yuksek_once():
    kayitlar = [_kayit("A", ["x", "y", "z"]), _kayit("B", ["x", "y"]), _kayit("C", ["x"]), _kayit("D", ["q"])]
    sonuc = teshis.olasi_sonuclar(kayitlar, {"x", "y"})
    assert [s["kayit"]["ad"] for s in sonuc] == ["B", "A", "C"]  # D hiç uymuyor
    assert sonuc[0]["uyan"] == ["x", "y"] and sonuc[0]["oran"] == 1.0
    assert teshis.olasi_sonuclar(kayitlar, set()) == []


def test_rehber_belirti_satirini_okur(tmp_path):
    yol = tmp_path / "deneme.md"
    yol.write_text("# Deneme\n## Leke\n- tür: Hastalık\n- belirtiler: yaprak_sararma, meyve_curume\n"
                   "### Belirtiler\nSarı.\n", encoding="utf-8")
    _, kayitlar, hatalar = rehber.rehberi_oku(yol)
    assert hatalar == [] and kayitlar[0]["belirtiler"] == ["yaprak_sararma", "meyve_curume"]


def test_gercek_kodlarin_hepsi_belirti_listesinde():
    katalog = teshis.belirtileri_oku()
    assert katalog["kod"].is_unique
    kayitlar = [k for yol in rehber.urun_dosyalari().values() for k in rehber.rehberi_oku(yol)[1]]
    assert teshis.bilinmeyen_kodlar(kayitlar, katalog) == []
    assert sum(bool(k["belirtiler"]) for k in kayitlar) >= 15


def test_sayfa_belirti_secip_teshis(her_kaynak_gecerli):
    sayfa = AppTest.from_file(SAYFA, default_timeout=30).run()
    assert not sayfa.exception
    assert sayfa.button[0].disabled  # belirti seçilmeden teşhis yok
    sayfa.selectbox[0].select("Zeytin").run()
    sayfa.button_group(key="belirti_ZEYTIN_YAPRAK").set_value(["yaprak_halkali_leke", "yaprak_dokum"]).run()
    sayfa.button[0].click().run()
    assert not sayfa.exception
    yazilar = " ".join(h.proto.body for h in sayfa.get("html"))
    assert "Halkalı leke (Kuş gözü)" in yazilar
    assert "ön teşhistir" in sayfa.warning[0].value
