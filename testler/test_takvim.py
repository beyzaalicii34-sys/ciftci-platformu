"""ortak/takvim.py ve Takvim sayfası testleri — küçük bir sahte takvim dosyasıyla."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from ortak import takvim
from ortak.takvim import aylar, bu_ay_isleri, donem_metni, izgara_html, satir_adi, takvimi_oku

SAYFA = str(Path(__file__).resolve().parent.parent / "sayfalar" / "takvim.py")
ORNEK = (
    "urun,tur,bolge,islem,baslangic_ay,bitis_ay,not,kaynak\n"
    "Buğday,Kışlık,Ege,Ekim,11,12,,ÖRNEK VERİ\n"
    "Buğday,Kışlık,Ege,Hasat,6,6,,ÖRNEK VERİ\n"
    "Ispanak,,Ege,Ekim,11,2,,Proje sahibi\n"          # yılı aşan dönem
    "Marul,,Ege,Hasat,1,12,,Proje sahibi\n"           # her ay: 'bu ay' testi tarihe bağlı kalmasın
    "Domates,Tarla,Ege,Fide dikimi,13,5,,x\n"         # hatalı ay
    "Kiraz,,Akdeniz Kıyı,Hasat,5,6,,x\n"               # tanınmayan bölge
    ",,Ege,Ekim,3,4,,x\n"                             # ürün adı boş
)


@pytest.fixture
def dosya(tmp_path, monkeypatch):
    yol = tmp_path / "takvim.csv"
    yol.write_text(ORNEK, encoding="utf-8")
    monkeypatch.setattr(takvim, "TAKVIM_DOSYASI", yol)
    return yol


def test_gecerli_ve_hatali_satirlar(dosya):
    tablo, hatalar = takvimi_oku(dosya)
    assert len(tablo) == 4
    assert len(hatalar) == 3
    assert hatalar[0].startswith("6. satır") and "1 ile 12" in hatalar[0]
    assert "Akdeniz Kıyı" in hatalar[1]
    assert "ürün adı boş" in hatalar[2]


def test_aylar_ve_yili_asan_donem():
    assert aylar(4, 6) == [4, 5, 6]
    assert aylar(11, 2) == [11, 12, 1, 2]
    assert aylar(6, 6) == [6]
    assert donem_metni(11, 2) == "Kasım–Şubat"
    assert donem_metni(6, 6) == "Haziran"


def test_bu_ay_isleri(dosya):
    tablo, _ = takvimi_oku(dosya)
    ocak = {(i["urun"], i["islem"]) for i in bu_ay_isleri(tablo, "Ege", 1)}
    assert ocak == {("Ispanak", "Ekim"), ("Marul", "Hasat")}  # Ispanak Kasım–Şubat → Ocak dahil
    haziran = {(i["urun"], i["islem"]) for i in bu_ay_isleri(tablo, "Ege", 6)}
    assert ("Buğday", "Hasat") in haziran and ("Ispanak", "Ekim") not in haziran
    assert bu_ay_isleri(tablo, "Karadeniz", 6) == []


def test_satir_adi():
    assert satir_adi({"urun": "Buğday", "tur": "Kışlık"}) == "Buğday (Kışlık)"
    assert satir_adi({"urun": "Pamuk", "tur": ""}) == "Pamuk"


def test_izgara_html(dosya):
    tablo, _ = takvimi_oku(dosya)
    html = izgara_html(tablo, simdiki_ay=12)
    assert html.count('class="ct-hucre') == 4 * 12          # 4 satır × 12 ay
    assert html.count("ct-hucre ct-simdi") == 4             # bu ay her satırda çerçeveli
    assert "Buğday (Kışlık)" in html and "Bu ay" in html


def test_izgara_metni_kacislanir(tmp_path):
    """CSV'ye yazılan bir HTML etiketi sayfada etiket olarak çalışmamalı."""
    yol = tmp_path / "t.csv"
    yol.write_text("urun,tur,bolge,islem,baslangic_ay,bitis_ay,not,kaynak\n<b>x</b>,,Ege,Ekim,1,2,,y\n",
                   encoding="utf-8")
    tablo, _ = takvimi_oku(yol)
    assert "<b>x</b>" not in izgara_html(tablo, 1)


def sayfayi_ac() -> AppTest:
    return AppTest.from_file(SAYFA, default_timeout=30).run()


def test_sayfa(dosya):
    sayfa = sayfayi_ac()
    assert not sayfa.exception
    assert sayfa.selectbox[0].value == "Ege"
    assert any("Marul" in m.value for m in sayfa.markdown)          # 'bu ay' kartı (Marul her ay)
    assert not any("Buğday" in m.value for m in sayfa.markdown)     # kaynaksız (ÖRNEK VERİ) satır gizli
    assert any("Okunamayan satırlar (3)" in e.label for e in sayfa.expander)


def test_sayfa_bos_bolge_ve_arama(dosya):
    sayfa = sayfayi_ac()
    sayfa.selectbox[0].select("Karadeniz").run()
    assert not sayfa.exception
    assert any("takvim kaydı henüz yok" in m.value for m in sayfa.markdown)
    sayfa.selectbox[0].select("Ege").run()
    sayfa.text_input[0].input("ıspanak yok").run()
    assert any("Aramaya uyan ürün yok" in m.value for m in sayfa.markdown)


def test_gercek_takvim_dosyasi_hatasiz():
    """Depodaki veri/takvim.csv'nin bütün satırları okunabilmeli."""
    _, hatalar = takvimi_oku()
    assert hatalar == []


def test_gercek_takvim_dosyasi_duzgun():
    """veri/takvim.csv: hatalı satır yok, her bölgede içerik var, aynı iş iki kez yazılmamış."""
    tablo, hatalar = takvimi_oku(takvim.TAKVIM_DOSYASI)
    assert hatalar == []
    assert set(tablo["bolge"]) == set(takvim.BOLGELER)
    assert not tablo.duplicated(["urun", "tur", "bolge", "islem"]).any()
