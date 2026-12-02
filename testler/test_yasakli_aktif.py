"""Yasaklı aktif madde: Excel→CSV dönüşümü, Türkçe okunuşla arama, Rehber sayfasındaki sekme."""

from datetime import datetime
from pathlib import Path

import openpyxl
from streamlit.testing.v1 import AppTest

from cekiciler.yasakli_aktif import tabloyu_oku, tarih_metni
from ortak.yasakli_aktif import ara, oku, sadelestir

SAYFA = str(Path(__file__).resolve().parent.parent / "sayfalar" / "rehber.py")


def test_tarih_metni_uc_bicim():
    assert tarih_metni(datetime(2011, 8, 31)) == "31.08.2011"
    assert tarih_metni(1979) == "1979"
    assert tarih_metni(" 31.11.2020 ") == "31.11.2020"  # Bakanlık dosyasındaki yazım aynen korunur
    assert tarih_metni(None) == ""


def test_excel_okuma(tmp_path):
    kitap = openpyxl.Workbook()
    sayfa = kitap.active
    assert sayfa is not None
    sayfa.append(["S. NO", "AKTİF MADDE ADI", "İTHALAT", "İMALAT", "KULLANIM"])
    sayfa.append([1, "Acephate ", datetime(2010, 6, 30), datetime(2010, 6, 30), datetime(2011, 8, 31)])
    sayfa.append([2, None, None, None, None])
    sayfa.append([3, "Zineb", 1991, 1991, 1991])
    yol = tmp_path / "liste.xlsx"
    kitap.save(yol)
    tablo = tabloyu_oku(yol)
    assert list(tablo["aktif_madde"]) == ["Acephate", "Zineb"]
    assert tablo.iloc[0]["kullanim_sonu"] == "31.08.2011"


def test_gercek_liste():
    tablo = oku()
    assert len(tablo) == 258
    assert tablo["aktif_madde"].is_unique


def test_sadelestir_turkce_okunus():
    assert sadelestir("Acephate") == sadelestir("asefat")
    assert sadelestir("Chlorpyrifos") == sadelestir("klorpirifos")
    assert sadelestir("Endosulfan") == sadelestir("endosülfan")


def test_ara():
    tablo = oku()
    bulunan, _ = ara(tablo, "asefat")
    assert list(bulunan["aktif_madde"]) == ["Acephate"]
    assert bulunan.iloc[0]["kullanim_sonu"] == "31.08.2011"
    bos, oneriler = ara(tablo, "asefta")  # yazım hatası → öneri
    assert bos.empty and "Acephate" in oneriler
    assert ara(tablo, "as")[0].empty  # çok kısa sorgu aranmaz


def test_sayfa_sekmesi():
    at = AppTest.from_file(SAYFA, default_timeout=30)
    at.session_state["rehber_bolum"] = "Yasaklı ilaç"  # ana sayfadaki "İlacım yasaklı mı?" düğmesi gibi
    at.run()
    assert not at.exception
    at.text_input(key="yasakli_sorgu").input("asefat").run()
    assert any("Acephate" in e.value for e in at.error)
    at.text_input(key="yasakli_sorgu").input("glifosat").run()
    assert any("listesinde yok" in s.value for s in at.success)
