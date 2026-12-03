"""ortak/sohbet.py, veri/sohbet_gruplari.csv ve Çiftçi sohbeti sayfası testleri."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from ortak import sohbet

SAYFA = str(Path(__file__).resolve().parent.parent / "sayfalar" / "sohbet.py")


def test_yalniz_resmi_davet_adresleri_gecerli():
    assert sohbet.gecerli_baglanti("whatsapp", "https://chat.whatsapp.com/AbC123")
    assert sohbet.gecerli_baglanti("telegram", "https://t.me/ciftciler")
    assert not sohbet.gecerli_baglanti("whatsapp", "https://chat.whatsapp.com/")  # davet kodu yok
    assert not sohbet.gecerli_baglanti("whatsapp", "http://chat.whatsapp.com/AbC")  # https değil
    assert not sohbet.gecerli_baglanti("whatsapp", "https://chat.whatsapp.com.kotu.site/x")
    assert not sohbet.gecerli_baglanti("telegram", "javascript:alert(1)")
    assert not sohbet.gecerli_baglanti("telegram", 'https://t.me/a" onclick="x')
    assert not sohbet.gecerli_baglanti("signal", "https://t.me/a")


def test_gercek_dosya_okunur_ve_turler_bilinir():
    gruplar = sohbet.gruplari_oku()
    assert gruplar and gruplar[0]["tur"] == "Genel"
    assert {g["tur"] for g in gruplar} <= set(sohbet.TUR_SIRASI)
    assert all(g["konu"] and g["aciklama"] for g in gruplar)


def test_gecersiz_baglanti_bos_sayilir(tmp_path):
    dosya = tmp_path / "g.csv"
    dosya.write_text("konu,tur,whatsapp,telegram,aciklama\nEge,Bölge,https://kotu.site/x,https://t.me/ege,Açıklama\n",
                     encoding="utf-8")
    grup = sohbet.gruplari_oku(dosya)[0]
    assert (grup["whatsapp"], grup["telegram"]) == ("", "https://t.me/ege")
    assert sohbet.acik_grup_var_mi([grup])


def test_sayfa_aciliyor_grup_yoksa_yakinda_der():
    uygulama = AppTest.from_file(SAYFA, default_timeout=30).run()
    assert not uygulama.exception
    if not sohbet.acik_grup_var_mi(sohbet.gruplari_oku()):
        assert any("yakında" in i.value for i in uygulama.info)
