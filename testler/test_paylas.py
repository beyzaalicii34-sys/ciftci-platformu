"""ortak/paylas.py testleri."""

from urllib.parse import unquote

from ortak import paylas


def test_whatsapp_linki_metni_kodlar():
    link = paylas.whatsapp_linki("Don & yağış: −1 °C\nYarın")
    assert link.startswith("https://wa.me/?text=")
    assert "&" not in link.removeprefix("https://wa.me/?text=")
    assert unquote(link.removeprefix("https://wa.me/?text=")) == "Don & yağış: −1 °C\nYarın"


def test_paylasim_metni_kaynak_ve_site_adresi():
    metin = paylas.paylasim_metni("Bornova / İzmir", "Elma · İçkurdu", "En uygun: Perşembe", "https://x.gov.tr")
    assert metin.splitlines() == ["Bornova / İzmir — Elma · İçkurdu", "En uygun: Perşembe",
                                  "Resmî duyuru: https://x.gov.tr", f"Ayrıntı: {paylas.SITE_ADRESI}"]
    assert "Resmî duyuru" not in paylas.paylasim_metni("Konak / İzmir", "Hava uyarısı", "Don")
