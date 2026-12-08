"""Hava sayfasının akıllı takvim bölümleri ve bildirim yönetimi sayfası — internete bağlanmaz, geçici dosyalarla."""

from datetime import datetime
from pathlib import Path

import pandas as pd
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from ortak import hava
from ortak import zirai_bildirimler as zb
from testler.test_hava import ORNEK
from testler.test_hava_sayfa import KONUMLAR

KOK = Path(__file__).resolve().parent.parent
HAVA = str(KOK / "sayfalar" / "hava.py")
YONETIM = str(KOK / "sayfalar" / "bildirim_yonetimi.py")
BILDIRIMLER = ",".join(zb.SUTUNLAR) + "\n" + (
    "1,İzmir,,Elma,Elma içkurdu,ilaçlama,2026-12-03,2026-12-10,Resmî duyuru metni,https://izmir.tarimorman.gov.tr/d,2026-12-01,yayında,\n"
    "2,İzmir,,Buğday,Üst gübre (ÖRNEK),gübreleme,2026-12-03,2026-12-10,ÖRNEK VERİ — deneme,,2026-12-01,onay bekliyor,evet\n"
)
# 6 gün × 24 saat sakin hava; Cuma 4 Ara bütün gün yağmur (3 Ara Perşembe)
SAATLIK = {
    "time": [f"2026-12-{3 + g:02d}T{s:02d}:00" for g in range(6) for s in range(24)],
    "temperature_2m": [18.0] * 144, "relative_humidity_2m": [60.0] * 144,
    "precipitation": [3.0 if 24 <= i < 48 else 0.0 for i in range(144)], "precipitation_probability": [0] * 144,
    "wind_speed_10m": [5.0] * 144, "wind_gusts_10m": [10.0] * 144,
    "is_day": [1 if 7 <= i % 24 <= 17 else 0 for i in range(144)],
}


@pytest.fixture(autouse=True)
def sahte_ortam(tmp_path, monkeypatch):
    konum = tmp_path / "konumlar.csv"
    konum.write_text(KONUMLAR, encoding="utf-8")
    bildirim = tmp_path / "bildirimler.csv"
    bildirim.write_text(BILDIRIMLER, encoding="utf-8")
    monkeypatch.setattr(hava, "KONUM_DOSYASI", konum)
    monkeypatch.setattr(zb, "BILDIRIM_DOSYASI", bildirim)
    monkeypatch.setattr(hava, "tahmin_getir", lambda enlem, boylam, gun_sayisi: {**ORNEK, "hourly": SAATLIK})
    monkeypatch.setattr(hava, "yerel_simdi", lambda veri: datetime(2026, 12, 3, 5))
    monkeypatch.delenv("CIFTCI_YONETICI", raising=False)
    st.cache_data.clear()
    return bildirim


def ac(dosya=HAVA) -> AppTest:
    return AppTest.from_file(dosya, default_timeout=30).run()


def metinler(sayfa) -> str:
    return " ".join(e.value for tur in (sayfa.markdown, sayfa.error, sayfa.warning, sayfa.info, sayfa.caption)
                    for e in tur)


def test_yapilacaklar_karti_ve_yagis_uyarisi():
    sayfa = ac()
    assert not sayfa.exception
    acil = " ".join(e.value for e in sayfa.error)
    assert "Elma · Elma içkurdu — ilaçlama" in acil
    assert "Cuma 4 Ara yağış bekleniyor" in acil and "Cuma 4 Ara 07:00" not in acil
    assert "Perşembe 3 Ara 07:00" in acil
    hepsi = metinler(sayfa)
    assert "İlaç etiketindeki talimatlara" in hepsi and "https://izmir.tarimorman.gov.tr/d" in hepsi


def test_ornek_ve_onay_bekleyen_sitede_gorunmez():
    assert "Üst gübre" not in metinler(ac())


def test_yonetici_modunda_ornek_etiketli_gorunur(monkeypatch):
    monkeypatch.setenv("CIFTCI_YONETICI", "1")
    sayfa = AppTest.from_file(HAVA, default_timeout=30)
    sayfa.run()
    assert "[ÖRNEK] Buğday · Üst gübre (ÖRNEK)" in metinler(sayfa)


def test_urun_secince_suzulur_ve_bildirim_yok_mesaji():
    sayfa = ac()
    sayfa.multiselect(key="urunler").set_value(["Buğday"]).run()
    assert not sayfa.exception
    assert "girilmiş resmî zirai bildirim yok" in " ".join(i.value for i in sayfa.info)


def test_yedi_gunluk_serit_ve_kaynak_atfi_sonda():
    sayfa = ac()
    hepsi = metinler(sayfa)
    assert "ilaç: 6 saat içinde yağış" in hepsi or "ilaç: yağış" in hepsi
    assert "Zirai bildirimler" in sayfa.caption[-1].value and "Open-Meteo" in sayfa.caption[-1].value


def test_yonetim_sayfasi_kapali():
    sayfa = ac(YONETIM)
    assert not sayfa.exception
    assert "kapalı" in sayfa.warning[0].value
    assert len(sayfa.text_input) == 0


def test_yonetim_sayfasinda_ekleme_onay_bekliyor(monkeypatch, sahte_ortam):
    monkeypatch.setenv("CIFTCI_YONETICI", "1")
    sayfa = ac(YONETIM)
    assert not sayfa.exception
    sayfa.text_input[0].input("Kiraz")
    sayfa.text_input[1].input("Kiraz sineği")
    sayfa.text_input[2].input("https://izmir.tarimorman.gov.tr/k")
    sayfa.button[0].click().run()
    assert not sayfa.exception
    assert "3 numaralı" in sayfa.success[0].value
    assert "3,Ankara,,Kiraz,Kiraz sineği,ilaçlama" in sahte_ortam.read_text(encoding="utf-8")
    assert sahte_ortam.read_text(encoding="utf-8").strip().endswith("onay bekliyor,")


def test_yonetim_sayfasinda_aday_uyarilar_il_ile_suzulur(monkeypatch):
    from cekiciler import zirai_uyarilar as zu
    monkeypatch.setenv("CIFTCI_YONETICI", "1")
    monkeypatch.setattr(zu, "adaylari_oku", lambda: pd.DataFrame([
        {"il": "İzmir", "baslik": "Ureticilerimizin Dikkatine", "link": "https://izmir.tarimorman.gov.tr/a",
         "bulunma_tarihi": "2026-12-08"},
        {"il": "Manisa", "baslik": "Bag Mildiyosu Uyarisi", "link": "https://manisa.tarimorman.gov.tr/b",
         "bulunma_tarihi": "2026-12-08"}]))
    sayfa = ac(YONETIM)
    assert not sayfa.exception
    secim = sayfa.selectbox(key="aday_il")
    secim.select("Manisa").run()
    assert not sayfa.exception
    assert list(sayfa.dataframe[-1].value["il"]) == ["Manisa"]


def test_yayindaki_kartta_whatsapp_paylas_dugmesi():
    from urllib.parse import unquote
    sayfa = ac()
    assert not sayfa.exception
    linkler = [unquote(d.proto.url) for d in sayfa.get("link_button")]
    paylasimlar = [l for l in linkler if l.startswith("https://wa.me/?text=")]
    elma = [l for l in paylasimlar if "Elma · Elma içkurdu — ilaçlama" in l]
    assert len(elma) == 1 and "Resmî duyuru: https://izmir.tarimorman.gov.tr/d" in elma[0]
    assert any("Hava uyarısı" in l for l in paylasimlar)  # don/sıcak kutusu da paylaşılır
    assert "Üst gübre" not in " ".join(paylasimlar)
