"""İskelet testi: site hatasız açılıyor ve ana sayfada hesaplayıcı düğmesi var mı?"""

from pathlib import Path

from streamlit.testing.v1 import AppTest

PROJE_KOKU = Path(__file__).resolve().parent.parent


def test_ana_sayfa_aciliyor():
    uygulama = AppTest.from_file(str(PROJE_KOKU / "uygulama.py")).run()
    assert not uygulama.exception
    assert uygulama.button[0].label == "💰 Bugün halde fiyat ne?"
    assert len(uygulama.button) == 6
