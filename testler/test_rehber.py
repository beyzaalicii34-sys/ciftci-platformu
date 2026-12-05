"""ortak/rehber.py ve Rehber sayfası testleri — sahte rehber klasörüyle; ayrıca gerçek içerikte doz denetimi."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from ortak import rehber
from ortak.rehber import bos_mu, doz_bul, kayit_dozlari, rehberi_oku, tur_simgesi, urun_dosyalari

SAYFA = str(Path(__file__).resolve().parent.parent / "sayfalar" / "rehber.py")
ORNEK = """# Domates
<!-- bu açıklama görünmez -->

## Mildiyö
- tür: Hastalık (fungal)
- kaynak: Ders notu

### Belirtiler
Yapraklarda lekeler.
İkinci satır.

### Kültürel önlemler
[buraya yazılacak]

### Yanlis Baslik
bu metin hiçbir bölüme girmemeli

## Beyaz sinek
- tur: Zararlı (böcek)
- kaynak: Ders notu

### Biyolojik mücadele
Doğal düşmanlar 50 ml/da uygulanır.
"""
TASLAK = """
## Taslak kayıt
- tür: Hastalık
- kaynak: ÖRNEK VERİ — taslak
"""


@pytest.fixture
def klasor(tmp_path, monkeypatch):
    (tmp_path / "domates.md").write_text(ORNEK, encoding="utf-8")
    (tmp_path / "_sablon.md").write_text("# Şablon\n", encoding="utf-8")
    monkeypatch.setattr(rehber, "REHBER_KLASORU", tmp_path)
    return tmp_path


def test_okuma(klasor):
    urun, kayitlar, hatalar = rehberi_oku(klasor / "domates.md")
    assert urun == "Domates"
    assert [k["ad"] for k in kayitlar] == ["Mildiyö", "Beyaz sinek"]
    mildiyo = kayitlar[0]
    assert (mildiyo["tur"], mildiyo["kaynak"]) == ("Hastalık (fungal)", "Ders notu")
    assert mildiyo["bolumler"]["Belirtiler"] == "Yapraklarda lekeler.\nİkinci satır."
    assert bos_mu(mildiyo["bolumler"]["Kültürel önlemler"])
    assert "bu metin" not in str(mildiyo["bolumler"])        # tanınmayan başlığın altı alınmaz
    assert kayitlar[1]["tur"] == "Zararlı (böcek)"            # 'tur:' da kabul edilir
    assert len(hatalar) == 1 and "Yanlis Baslik" in hatalar[0] and "domates.md" in hatalar[0]


def test_sablon_listede_yok(klasor):
    assert list(urun_dosyalari()) == ["Domates"]


@pytest.mark.parametrize("metin", ["50 ml/da", "2,5 kg/ha", "100 cc/100 L su", "%25 EC", "30 g / dekar", "20 ml ilaç"])
def test_doz_yakalanir(metin):
    assert doz_bul(f"Uygulama: {metin} olarak.")


@pytest.mark.parametrize("metin", ["Yapraklarda %30 kadar sararma", "Bitkiler 50 cm aralıkla dikilir",
                                   "Sıcaklık 25 °C üstünde", "Hasat 2 hafta ertelenir"])
def test_doz_olmayan_ifade_yakalanmaz(metin):
    assert doz_bul(metin) == []


def test_kayit_dozlari(klasor):
    _, kayitlar, _ = rehberi_oku(klasor / "domates.md")
    assert kayit_dozlari(kayitlar[1]) == ["50 ml/da"]
    assert kayit_dozlari(kayitlar[0]) == []


def test_tur_simgesi():
    assert tur_simgesi("Hastalık (viral)") == "🍄"
    assert tur_simgesi("Zararlı (akar)") == "🐛"
    assert tur_simgesi("Yabancı ot") == "🌿"
    assert tur_simgesi("") == "•"


def sayfayi_ac() -> AppTest:
    return AppTest.from_file(SAYFA, default_timeout=30).run()


def test_sayfa(klasor):
    sayfa = sayfayi_ac()
    assert not sayfa.exception
    assert "ilaç adı ve dozu verilmez" in sayfa.warning[0].value
    basliklar = [e.label for e in sayfa.expander]
    assert "🍄 Mildiyö · Hastalık (fungal)" in basliklar
    assert any("Okunamayan bölümler (1)" in b for b in basliklar)
    assert "50 ml/da" in sayfa.error[0].value                 # doz uyarısı
    assert any(c.value == "Henüz yazılmadı." for c in sayfa.caption)


def test_sayfa_arama(klasor):
    sayfa = sayfayi_ac()
    sayfa.text_input[0].input("sinek").run()
    basliklar = [e.label for e in sayfa.expander]
    assert any("Beyaz sinek" in b for b in basliklar) and not any("Mildiyö" in b for b in basliklar)


def test_sayfa_html_acmaz():
    """İçerik Markdown olarak gösterilir; HTML çalıştırma seçeneği kullanılmamalı."""
    assert "unsafe_allow_html" not in Path(SAYFA).read_text(encoding="utf-8")


def test_gercek_rehber_icerigi_kurallara_uyuyor():
    """Depodaki veri/rehber/*.md: okunabilmeli ve doz içermemeli."""
    for urun, yol in urun_dosyalari().items():
        _, kayitlar, hatalar = rehberi_oku(yol)
        assert hatalar == [], (urun, hatalar)
        for kayit in kayitlar:
            assert kayit_dozlari(kayit) == [], (urun, kayit["ad"])


def test_adresle_yasakli_bolumu_acilir():
    """Ana sayfadaki 'Yasaklı ilaç' kartı rehberi ?bolum=Yasaklı ilaç ile açar."""
    from streamlit.testing.v1 import AppTest
    sayfa = AppTest.from_file(str(Path(__file__).resolve().parent.parent / "sayfalar" / "rehber.py"), default_timeout=30)
    sayfa.query_params["bolum"] = "Yasaklı ilaç"
    sayfa.run()
    assert not sayfa.exception
    assert sayfa.session_state["rehber_bolum"] == "Yasaklı ilaç"


def test_kaynaksiz_kayit_sayfada_gorunmez(klasor):
    (klasor / "domates.md").write_text(ORNEK + TASLAK, encoding="utf-8")
    sayfa = sayfayi_ac()
    assert any("Mildiyö" in e.label for e in sayfa.expander)
    assert not any("Taslak kayıt" in e.label for e in sayfa.expander)
