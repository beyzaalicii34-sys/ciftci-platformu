"""cekiciler/zirai_uyarilar.py testleri — internete çıkmaz; örnek HTML ve geçici dosya kullanır."""

from datetime import date

import pandas as pd

from cekiciler import zirai_uyarilar as zu

KOK = "https://izmir.tarimorman.gov.tr"
HTML = """
<a href="/Haber/1223/Elma-Ickurdu-Mucadelesi-Uyarisi">x</a>
<a href="https://izmir.tarimorman.gov.tr/Duyuru/55/Ureticilerimizin-Dikkatine">y</a>
<a href="/Haber/1223/Elma-Ickurdu-Mucadelesi-Uyarisi">tekrar</a>
<a href="/Duyuru/60/Zirai-Mucadele-Egitim-Sinavi">sınav</a>
<a href="/Haber/70/Bakan-Ziyareti">ilgisiz</a>
"""


def test_alt_alan_turkce_harfleri_cevirir():
    assert zu.alt_alan("Kahramanmaraş") == "kahramanmaras"
    assert zu.alt_alan("Afyonkarahisar") == "afyonkarahisar"
    assert zu.alt_alan("Iğdır") == "igdir"


def test_baslik_linkten_okunur():
    assert zu.baslik_yap("/Haber/1223/Ureticilerimizin-Dikkatine") == "Ureticilerimizin Dikkatine"


def test_yalniz_uyari_basliklari_tekrarsiz_alinir():
    adaylar = zu.adaylari_bul(HTML, KOK)
    assert adaylar == [
        ("Elma Ickurdu Mucadelesi Uyarisi", KOK + "/Haber/1223/Elma-Ickurdu-Mucadelesi-Uyarisi"),
        ("Ureticilerimizin Dikkatine", KOK + "/Duyuru/55/Ureticilerimizin-Dikkatine"),
    ]


def test_sinav_egitim_dislanir():
    assert not zu.uyari_mi("/Duyuru/60/Zirai-Mucadele-Egitim-Sinavi")


def test_kaydet_yalniz_yenileri_ekler_ilk_tarihi_korur(tmp_path):
    dosya = tmp_path / "adaylar.csv"
    ilk = pd.DataFrame([{"il": "İzmir", "baslik": "A", "link": "l1", "bulunma_tarihi": "2026-12-07"}])
    assert len(zu.kaydet(ilk, dosya)) == 1
    ikinci = pd.DataFrame([{"il": "İzmir", "baslik": "A", "link": "l1", "bulunma_tarihi": "2026-12-08"},
                           {"il": "İzmir", "baslik": "B", "link": "l2", "bulunma_tarihi": "2026-12-08"}])
    assert list(zu.kaydet(ikinci, dosya)["link"]) == ["l2"]
    tablo = zu.adaylari_oku(dosya)
    assert list(tablo["link"]) == ["l2", "l1"]  # en yeni üstte
    assert tablo.loc[tablo["link"] == "l1", "bulunma_tarihi"].item() == "2026-12-07"


def test_acilmayan_site_atlanir(monkeypatch):
    monkeypatch.setattr(zu, "windows_sertifikalarini_kullan", lambda: None)
    monkeypatch.setattr(zu, "sayfa_al", lambda adres: None if "manisa" in adres else HTML)
    tablo = zu.tara(["Manisa", "İzmir"], bugun=date(2026, 12, 8))
    assert set(tablo["il"]) == {"İzmir"}
    assert len(tablo) == 2


def test_ozet_yaz_il_baslik_ve_link_icerir():
    eklenen = pd.DataFrame([{"il": "Iğdır", "baslik": "Kayisi Sonbahar", "link": "https://x/1",
                             "bulunma_tarihi": "2026-12-08"}])
    metin = zu.ozet_yaz(eklenen)
    assert "- **Iğdır**: [Kayisi Sonbahar](https://x/1)" in metin
