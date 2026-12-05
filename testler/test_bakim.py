"""ortak/bakim.py, veri/bakim/*.md, veri/il_bolge.csv ve Bakım rehberi sayfası testleri."""

import pytest
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

from ortak import bakim, takvim
from ortak.rehber import doz_bul

SAYFA = str(Path(__file__).resolve().parent.parent / "sayfalar" / "bakim.py")


@pytest.fixture
def her_kaynak_gecerli(monkeypatch):
    """Sayfa mekaniğini gerçek veriyle denemek için kaynak kuralını geçici olarak kapatır."""
    from ortak import veri_okuma
    monkeypatch.setattr(veri_okuma, "kaynakli_mi", lambda kaynak: True)


def test_dosya_okunur_bilinmeyen_baslik_hata(tmp_path):
    yol = tmp_path / "deneme.md"
    yol.write_text("# Deneme\n- kaynak: ÖRNEK VERİ\n<!-- gizli -->\n## Sulama\nAz su.\n## Budama\n"
                   "[buraya yazılacak]\n## Çapalama\nx\n", encoding="utf-8")
    sonuc = bakim.bakim_oku(yol)
    assert (sonuc["urun"], sonuc["kaynak"]) == ("Deneme", "ÖRNEK VERİ")
    assert sonuc["bolumler"] == {"Sulama": "Az su."}  # boş bölüm görünmez
    assert "Çapalama" in sonuc["hatalar"][0]


def test_gercek_dosyalar_eksiksiz_ve_dozsuz():
    dosyalar = bakim.urun_dosyalari()
    assert len(dosyalar) >= 6
    for yol in dosyalar:
        sonuc = bakim.bakim_oku(yol)
        assert sonuc["hatalar"] == [], yol.name
        assert sonuc["kaynak"], yol.name
        # kaynakta anlatılmayan bölüm uydurulmaz, boş kalır (sitede görünmez); en az 3 bölüm dolu olmalı
        assert set(sonuc["bolumler"]) <= set(bakim.BOLUMLER) and len(sonuc["bolumler"]) >= 3, yol.name
        assert not doz_bul(" ".join(sonuc["bolumler"].values())), yol.name


def test_81_il_bolgeye_eslenir_ve_konumlarla_ayni_yazim():
    il_bolge = bakim.il_bolgeleri()
    assert len(il_bolge) == 81
    assert set(il_bolge.values()) == set(takvim.BOLGELER)
    konum_illeri = set(pd.read_csv(bakim.KOK / "konumlar.csv", encoding="utf-8")["il"])
    assert set(il_bolge) == konum_illeri


def test_sayfa_il_secince_bolge_takvimi_gorunur(her_kaynak_gecerli):
    sayfa = AppTest.from_file(SAYFA, default_timeout=30).run()
    assert not sayfa.exception
    sayfa.selectbox[0].select("Fındık").run()
    sayfa.selectbox[1].select("Ordu").run()
    assert not sayfa.exception
    yazilar = " ".join(m.value for m in sayfa.markdown)
    assert "Karadeniz bölgesinde takvim" in yazilar
    assert "Ağustos–Eylül" in yazilar
    assert not sayfa.info  # kaynaklıysa "doğrulanıyor" notu çıkmaz


def test_kaynaksiz_bakim_metni_gosterilmez(monkeypatch):
    from ortak import veri_okuma
    monkeypatch.setattr(veri_okuma, "kaynakli_mi", lambda kaynak: False)
    sayfa = AppTest.from_file(SAYFA, default_timeout=30).run()
    assert not sayfa.exception
    assert "doğrulanıyor" in sayfa.info[0].value
    assert not any(k.key and str(k.key).startswith("bakim_") and k.key != "bakim_takvim" for k in sayfa.get("flex_container"))
