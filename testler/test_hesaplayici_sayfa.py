"""Hesaplayıcı sayfası hatasız açılıyor, ÖRNEK VERİ uyarısı görünüyor ve uç durumlarda çökmüyor mu?"""

from pathlib import Path

from streamlit.testing.v1 import AppTest

SAYFA = str(Path(__file__).resolve().parent.parent / "sayfalar" / "hesaplayici.py")


def sayfayi_ac() -> AppTest:
    return AppTest.from_file(SAYFA).run()


def test_sayfa_aciliyor_ve_tek_not_kutusu_var():
    sayfa = sayfayi_ac()
    assert not sayfa.exception
    assert len(sayfa.warning) == 1  # sarı kutu kalabalığı yok: tek not
    assert "ÖRNEK VERİ" in sayfa.warning[0].value


def test_ornek_degerlerin_etiketinde_ornek_yazar():
    sayfa = sayfayi_ac()
    sayfa.selectbox[0].select("Mısır").run()
    assert "ÖRNEK" in sayfa.number_input(key="verim_Mısır").label
    assert "ÖRNEK" in sayfa.number_input(key="fiyat_Mısır").label


def test_kaynakli_degerin_etiketinde_ornek_yazmaz():
    sayfa = sayfayi_ac()  # Buğday: verim TEPGE, fiyat TMO
    assert "ÖRNEK" not in sayfa.number_input(key="verim_Buğday").label
    assert "ÖRNEK" not in sayfa.number_input(key="fiyat_Buğday").label


def test_her_urun_secilebiliyor():
    sayfa = sayfayi_ac()
    for urun in sayfa.selectbox[0].options:
        sayfa.selectbox[0].select(urun).run()
        assert not sayfa.exception, urun


def ozet_metni(sayfa: AppTest) -> str:
    """Sonuç kartındaki 'etiket — tutar' satırlarının HTML'i."""
    return " ".join(str(getattr(h, "value", "")) for h in sayfa.get("html"))


def test_bugdayda_tmo_destegi_ayri_satir():
    sayfa = sayfayi_ac()  # ilk ürün Buğday
    ozet = ozet_metni(sayfa)
    assert "TMO destek geliri" in ozet
    assert "Toplam gelir" in ozet


def test_misir_fiyatinin_kaynagi_yok_uyarisi():
    sayfa = sayfayi_ac()
    sayfa.selectbox[0].select("Mısır").run()
    uyarilar = " ".join(u.value for u in sayfa.warning)
    assert "satış fiyatı" in uyarilar
    assert "TMO 2026'da mısır alım fiyatı açıklamadı" in uyarilar
    assert "TMO destek geliri" not in ozet_metni(sayfa)


def test_kaynak_adresi_kisa_baglantiya_donusur():
    sayfa = sayfayi_ac()
    kaynaklar = sayfa.caption[-1].value
    assert "[TMO 2026 alım fiyatı" in kaynaklar
    assert "](https://www.tarimorman.gov.tr/" in kaynaklar


def test_sifir_verimde_cokmez():
    sayfa = sayfayi_ac()
    sayfa.number_input(key="verim_Buğday").set_value(0.0).run()
    assert not sayfa.exception
    assert any(m.value == "Hesaplanamaz" for m in sayfa.metric)


def test_kar_yesil_zarar_kirmizi():
    sayfa = sayfayi_ac()
    sayfa.number_input(key="fiyat_Buğday").set_value(0.0).run()
    assert not sayfa.exception
    assert any(":red[" in m.value and "zarar" in m.value for m in sayfa.markdown)

    sayfa.number_input(key="fiyat_Buğday").set_value(100.0).run()
    assert any(":green[" in m.value and "kâr" in m.value for m in sayfa.markdown)
