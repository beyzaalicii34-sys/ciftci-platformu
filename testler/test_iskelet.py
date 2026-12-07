"""İskelet testi: site hatasız açılıyor mu; eski özelliklerin hepsine ana sayfadan ve alt menüden ulaşılıyor mu?"""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from sayfalar.ana_sayfa import selam

PROJE_KOKU = Path(__file__).resolve().parent.parent

# Arayüz değişse de kaybolmaması gereken özellikler (sayfa bağlantısının yazısı)
OZELLIKLER = {"Telefona uyarı", "Hava ve don", "Kâr hesabı", "Hastalık rehberi", "Yasaklı ilaç",
              "Arazi kartı", "Yakın bayiler", "Bakım rehberi",
              "Teşhise başla"}  # Çiftçi sohbeti 5 Ara 2026 sahip kararıyla gizli
ALT_MENU = ["Ana sayfa", "Hava", "Rehber"]  # Takvim 5 Ara 2026 gizli


def _ac() -> AppTest:
    return AppTest.from_file(str(PROJE_KOKU / "uygulama.py"), default_timeout=30).run()


def test_ana_sayfa_aciliyor_tum_ozellikler_yerinde():
    uygulama = _ac()
    assert not uygulama.exception
    yazilar = [str(b.proto.label) for b in uygulama.get("page_link")]
    assert yazilar[:len(ALT_MENU)] == ALT_MENU  # Hal fiyatları ve Sohbet 5 Ara 2026 sahip kararıyla gizli
    assert OZELLIKLER <= set(yazilar), OZELLIKLER - set(yazilar)


def test_yasakli_ilac_karti_rehberin_o_bolumunu_acar():
    yasakli = next(b for b in _ac().get("page_link") if b.proto.label == "Yasaklı ilaç")
    assert yasakli.proto.query_string == "bolum=Yasakl%C4%B1+ila%C3%A7"  # "Yasaklı ilaç" adres biçiminde


def test_selam_saate_gore():
    assert (selam(8), selam(13), selam(19), selam(23), selam(3)) == \
        ("Günaydın", "İyi günler", "İyi akşamlar", "İyi geceler", "İyi geceler")
