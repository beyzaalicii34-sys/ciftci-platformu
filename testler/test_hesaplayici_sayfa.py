"""Hesaplayıcı sayfası: açılıyor mu, kaynaksız değerler boş mu, sulu/kuru, destekler, senaryolar ve hal fiyatı çalışıyor mu?

Testler gerçek hal veritabanına bağlı değildir: ya veritabanı yok sayılır ya da küçük sahte bir veritabanı kullanılır.
"""

from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from ortak import veritabani
from testler.test_fiyat_sorgu import sahte_vt

SAYFA = str(Path(__file__).resolve().parent.parent / "sayfalar" / "hesaplayici.py")


@pytest.fixture(autouse=True)
def hal_verisi_yok(tmp_path, monkeypatch):
    """Varsayılan: hal veritabanı yok (gerçek dosyaya dokunulmaz)."""
    monkeypatch.setattr(veritabani, "VT_YOLU", tmp_path / "yok.db")
    st.cache_data.clear()


@pytest.fixture
def her_kaynak_gecerli(monkeypatch):
    """Sayfa mekaniğini gerçek veriyle denemek için kaynak kuralını geçici olarak kapatır."""
    from ortak import veri_okuma
    monkeypatch.setattr(veri_okuma, "kaynakli_mi", lambda kaynak: True)


def sayfayi_ac() -> AppTest:
    return AppTest.from_file(SAYFA, default_timeout=30).run()


def ozet_metni(sayfa: AppTest) -> str:
    """Sonuç ve senaryo kartlarındaki 'etiket — tutar' satırlarının HTML'i."""
    return " ".join(str(getattr(h, "value", "")) for h in sayfa.get("html"))


def test_sayfa_aciliyor_ve_tek_not_kutusu_var():
    sayfa = sayfayi_ac()
    assert not sayfa.exception
    assert len(sayfa.warning) == 1  # sarı kutu kalabalığı yok: tek not
    assert "doğrulanmadığı için boş geldi" in sayfa.warning[0].value


def test_kaynaksiz_degerler_bos_gelir_ve_etiket_uyarir():
    sayfa = sayfayi_ac()
    sayfa.selectbox[0].select("Mısır").run()
    for ad in ("verim_Mısır_sulu", "fiyat_Mısır_sulu"):
        assert "kendiniz yazın" in sayfa.number_input(key=ad).label
        assert sayfa.number_input(key=ad).value == 0


def test_kaynakli_degerin_etiketinde_ornek_yazmaz():
    sayfa = sayfayi_ac()  # Buğday, kuru: verim TEPGE, fiyat TMO
    assert "kendiniz yazın" not in sayfa.number_input(key="verim_Buğday_kuru").label
    assert "kendiniz yazın" not in sayfa.number_input(key="fiyat_Buğday_kuru").label


def test_her_urun_secilebiliyor():
    sayfa = sayfayi_ac()
    for urun in sayfa.selectbox[0].options:
        sayfa.selectbox[0].select(urun).run()
        assert not sayfa.exception, urun


def test_sulu_secilince_verim_ve_masraf_degisir(her_kaynak_gecerli):
    sayfa = sayfayi_ac()
    assert sayfa.number_input(key="verim_Buğday_kuru").value == 300
    sayfa.button_group(key="sulama_Buğday").set_value("Sulu").run()
    assert not sayfa.exception
    assert sayfa.number_input(key="verim_Buğday_sulu").value == 550
    assert any("7.700 TL / dönüm" in m.value for m in sayfa.markdown)   # 6.900 + 800 sulama


def test_tek_sulama_secenekli_urunde_dugme_yok():
    sayfa = sayfayi_ac()
    sayfa.selectbox[0].select("Domates").run()
    assert len(sayfa.button_group) == 0
    assert any("sulu tarım" in c.value for c in sayfa.caption)


def test_destekler_ayri_satirlarda():
    sayfa = sayfayi_ac()  # Buğday: TMO desteği dönüm başına 980 TL hazır gelir
    assert sayfa.number_input(key="destek_da_Buğday_kuru").value == 980
    assert any("dönüm başına 980 TL olarak" in c.value for c in sayfa.caption)  # not, CSV'deki değeri yazar
    sayfa.number_input(key="destek_kg_Buğday_kuru").set_value(0.5).run()
    ozet = ozet_metni(sayfa)
    assert "Destek (kg başına)" in ozet and "Destek (dönüm başına)" in ozet
    etiketler = [m.label for m in sayfa.metric]
    assert "Eline en az geçmeli" in etiketler and "Piyasada en az satış" in etiketler


def test_desteksiz_urunde_tek_basabas_fiyati():
    sayfa = sayfayi_ac()
    sayfa.selectbox[0].select("Pamuk").run()
    etiketler = [m.label for m in sayfa.metric]
    assert "Zarar etmemek için en az satış" in etiketler and "Piyasada en az satış" not in etiketler
    assert "Destek (kg başına)" not in ozet_metni(sayfa)


def test_senaryo_tablosu(her_kaynak_gecerli):
    sayfa = sayfayi_ac()
    ozet = ozet_metni(sayfa)
    for durum in ("Şu anki değerlerle", "Fiyat %20 düşerse", "Verim %20 düşerse", "İkisi birden", "Masraf %20 artarsa"):
        assert durum in ozet
    assert "−" in ozet  # örnek değerlerle kuru buğday zarar ediyor; işaret yazıyla da görünür


def test_misir_fiyatinin_kaynagi_yok_uyarisi():
    sayfa = sayfayi_ac()
    sayfa.selectbox[0].select("Mısır").run()
    uyarilar = " ".join(u.value for u in sayfa.warning)
    assert "satış fiyatı" in uyarilar
    assert "TMO 2026'da mısır alım fiyatı açıklamadı" in uyarilar


def test_kaynak_adresi_kisa_baglantiya_donusur():
    sayfa = sayfayi_ac()
    kaynaklar = sayfa.caption[-1].value
    assert "[TMO 2026 alım fiyatı" in kaynaklar
    assert "](https://www.tarimorman.gov.tr/" in kaynaklar


def test_sifir_verimde_cokmez():
    sayfa = sayfayi_ac()
    sayfa.number_input(key="verim_Buğday_kuru").set_value(0.0).run()
    assert not sayfa.exception
    assert any(m.value == "Hesaplanamaz" for m in sayfa.metric)


def test_kar_yesil_zarar_kirmizi(her_kaynak_gecerli):
    sayfa = sayfayi_ac()
    sayfa.number_input(key="fiyat_Buğday_kuru").set_value(0.0).run()
    assert not sayfa.exception
    assert any(":red[" in m.value and "zarar" in m.value for m in sayfa.markdown)

    sayfa.number_input(key="fiyat_Buğday_kuru").set_value(100.0).run()
    assert any(":green[" in m.value and "kâr" in m.value for m in sayfa.markdown)


def test_hal_verisi_yoksa_hal_bolumu_gorunmez():
    sayfa = sayfayi_ac()
    sayfa.selectbox[0].select("Domates").run()
    assert not sayfa.exception
    assert all("Hal fiyatından al" not in e.label for e in sayfa.expander)


def test_hal_fiyatini_kullan(tmp_path, monkeypatch):
    yol = tmp_path / "hal.db"
    sahte_vt(yol).close()  # içinde 'Domates Salkım' var
    monkeypatch.setattr(veritabani, "VT_YOLU", yol)
    st.cache_data.clear()
    sayfa = sayfayi_ac()
    sayfa.selectbox[0].select("Domates").run()
    assert any("Hal fiyatından al" in e.label for e in sayfa.expander)
    sayfa.button(key="hal_kullan_Domates_sulu").click().run()
    assert not sayfa.exception
    beklenen = round(20 + 0.01 * (698 - 15), 2)  # sahte verinin son 30 gün ortalaması
    assert sayfa.number_input(key="fiyat_Domates_sulu").value == pytest.approx(beklenen)
    assert "İzmir BB Açık Veri" in sayfa.caption[-1].value


def test_iscilik_kutusu_masrafa_eklenir():
    sayfa = sayfayi_ac()
    next(s for s in sayfa.selectbox if s.label == "Yevmiye").select_index(1).run()  # Ordu · 1750
    next(n for n in sayfa.number_input if n.label.startswith("Bir dönüm için")).set_value(2.0).run()
    assert not sayfa.exception
    assert any("3.500" in m.value and "Ek işçilik" in m.value for m in sayfa.markdown)
    assert any("doğrulanmadı" in c.value for c in sayfa.caption if "Yevmiye:" in c.value)
