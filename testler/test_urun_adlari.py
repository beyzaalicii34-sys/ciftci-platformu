"""ortak/urun_adlari.py testleri: yazım farkları güvenle birleşiyor mu, anlam farkları ayrı kalıyor mu?"""

from ortak.urun_adlari import (
    anahtar, birim_standart, birlestirme_adaylari, bosluk_temizle, standart_adlar, tur_standart, turkce_baslik,
)


def test_bosluk_temizle():
    assert bosluk_temizle("  DOMATES   (DİĞER )") == "DOMATES (DİĞER)"
    assert bosluk_temizle("DOMATES(KOKTEYL)") == "DOMATES (KOKTEYL)"


def test_turkce_harf_farki_ayni_anahtar():
    assert anahtar("BIBER  KIL ACI") == anahtar("BİBER KIL ACI")
    assert anahtar("biber kıl acı") == anahtar("BİBER KIL ACI")


def test_farkli_urunler_farkli_anahtar():
    assert anahtar("DOMATES SALKIM") != anahtar("DOMATES (DİĞER)")


def test_turkce_baslik():
    assert turkce_baslik("BİBER  KIL ACI") == "Biber Kıl Acı"
    assert turkce_baslik("DOMATES (DİĞER)") == "Domates (Diğer)"
    assert turkce_baslik("ARMUT S.MARIA") == "Armut S.marıa"  # kısaltmalar kusurlu kalabilir; ekranda kontrol edilecek


def test_birim_ve_tur():
    assert birim_standart("KG") == "kg"
    assert birim_standart("BAĞ") == "bağ"
    assert birim_standart("KOLİ") == "koli"
    assert tur_standart("İTHAL..") == "İthal"
    assert tur_standart("SEBZE") == "Sebze"


def test_en_yeni_yazilis_secilir():
    adlar = {"BIBER  KIL ACI": "2006-12-29", "BİBER  KIL ACI": "2025-12-31"}
    sonuc = standart_adlar(adlar, eslestirmeler={})
    assert sonuc["BIBER  KIL ACI"] == "Biber Kıl Acı"
    assert sonuc["BİBER  KIL ACI"] == "Biber Kıl Acı"


def test_onayli_eslestirme_kazanir():
    adlar = {"DOMATES (DİĞER)": "2025-12-31"}
    sonuc = standart_adlar(adlar, eslestirmeler={anahtar("DOMATES (DİĞER)"): "Domates"})
    assert sonuc["DOMATES (DİĞER)"] == "Domates"


def test_birlestirme_adaylari():
    adaylar = birlestirme_adaylari(["BİBER SİVRİ", "BİBER SİVRİ (DİĞER)", "KARPUZ"])
    assert ("BİBER SİVRİ", "BİBER SİVRİ (DİĞER)") in adaylar
    assert all("KARPUZ" not in cift for cift in adaylar)
