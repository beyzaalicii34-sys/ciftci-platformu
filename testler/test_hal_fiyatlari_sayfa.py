"""Hal fiyatları sayfası: sahte veritabanıyla açılıyor mu, sekmeler çalışıyor mu, veri yoksa çökmeden uyarıyor mu?"""

from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from ortak import fiyat_sorgu, veritabani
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
    sayfa.selectbox(key="ikinci_urun_izmir_bb").select_index(0).run()
    assert not sayfa.exception


def test_tufe_yoksa_reel_dugmesi_yok(sahte_veritabani, tmp_path, monkeypatch):
    monkeypatch.setattr(fiyat_sorgu, "TUFE_DOSYASI", tmp_path / "yok.csv")
    sayfa = sayfayi_ac()
    assert not sayfa.exception
    assert len(sayfa.toggle) == 0


def test_reel_dugmesi(sahte_veritabani, tmp_path, monkeypatch):
    tufe = tmp_path / "tufe.csv"
    satirlar = ["yil,ay,endeks"] + [f"{y},{a},{100 + (y - 2025) * 12 + a}" for y in (2025, 2026) for a in range(1, 13)
                                    if (y, a) <= (2026, 10)]
    tufe.write_text("\n".join(satirlar) + "\n", encoding="utf-8")
    monkeypatch.setattr(fiyat_sorgu, "TUFE_DOSYASI", tufe)
    sayfa = sayfayi_ac()
    sayfa.toggle(key="reel").set_value(True).run()
    assert not sayfa.exception
    assert any("Ekim 2026 fiyat düzeyine" in c.value for c in sayfa.caption)
    assert "TÜİK" in sayfa.caption[-1].value


def test_kaynak_ve_lisans_atfi(sahte_veritabani):
    sayfa = sayfayi_ac()
    alt = sayfa.caption[-1].value
    assert "CC BY 4.0" in alt
    assert "o günün parasıyla" in alt


def test_konya_secilince_eski_veri_ve_hesaplanmis_uyarisi(tmp_path, monkeypatch):
    from testler.test_fiyat_sorgu import konya_ekle
    yol = tmp_path / "vt.db"
    konya_ekle(sahte_vt(yol)).close()
    monkeypatch.setattr(veritabani, "VT_YOLU", yol)
    st.cache_data.clear()
    sayfa = sayfayi_ac()
    assert not sayfa.warning  # İzmir verisi güncel
    sayfa.button_group(key="hal_il").set_value("Konya").run()
    assert not sayfa.exception
    assert "artık güncellemiyor" in sayfa.warning[0].value
    yazilar = " ".join(c.value for c in sayfa.caption)
    assert "hesaplanmış orta değer" in yazilar
    assert "bizim hesabımızdır" in sayfa.caption[-1].value
    assert sayfa.session_state["secili_il"] == "Konya"


def test_tek_hal_varsa_o_gosterilir(sahte_veritabani):
    sayfa = sayfayi_ac()
    assert sayfa.button_group(key="hal_il").value == "İzmir"


def test_canakkale_tek_gunle_cokmez(tmp_path, monkeypatch):
    """Çanakkale verisi her gün birikir; ilk günlerde tek günlük veriyle sayfa çökmemeli."""
    import pandas as pd
    from ortak.veritabani import FIYAT_SUTUNLARI, fiyatlari_yaz, kaynak_yaz
    yol = tmp_path / "vt.db"
    b = sahte_vt(yol)
    fiyatlari_yaz(b, pd.DataFrame([["Çanakkale", "canakkale_bb", "2026-11-30", "Domates", "Sebze", "kg",
                                     35.0, 100.0, None, "DOMATES"]], columns=FIYAT_SUTUNLARI))
    kaynak_yaz(b, {"kaynak": "canakkale_bb", "ad": "Çanakkale", "adres": "https://ornek",
                   "lisans": "Çanakkale Açık Veri Lisansı", "lisans_adresi": "https://ornek/lisans",
                   "kapsam": "Çanakkale hali", "son_cekilme": "2026-11-30T10:00:00", "kaynak_guncelleme": "2026-11-30"})
    b.close()
    monkeypatch.setattr(veritabani, "VT_YOLU", yol)
    st.cache_data.clear()
    sayfa = sayfayi_ac()
    sayfa.button_group(key="hal_il").set_value("Çanakkale").run()
    assert not sayfa.exception
    yazilar = " ".join(c.value for c in sayfa.caption)
    assert "her gün kaydediliyor" in yazilar
    assert "67,50" in " ".join(m.value for m in sayfa.markdown)  # (35 + 100) ÷ 2
    for aralik in ("6 ay", "Tümü"):
        sayfa.button_group(key="aralik").set_value(aralik).run()
        assert not sayfa.exception, aralik
