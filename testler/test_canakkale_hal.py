"""cekiciler/canakkale_hal.py testleri — internete bağlanmaz; gerçek sayfanın biçiminde küçük bir örnekle çalışır."""

from cekiciler.canakkale_hal import KAYNAK, fiyat_oku, ham_ad, sayfayi_coz, temizle


def _satir(*hucreler: str) -> str:
    return "<tr>" + "".join(f"<td>{h}</td>" for h in hucreler) + "<td><br></td></tr>"


SAYFA = (
    "<html><body><p>menü</p><table><tbody>"
    + _satir("TOPTANCI HALİ SEBZE MEYVE FİYAT LİSTESİ")
    + _satir("03.12.2026")
    + _satir("ÜRÜN ADI", "ÜRÜN CİNSİ", "BİRİM", "ASGARİ SATIŞ FİYATI", "AZAMİ SATIŞ FİYATI")
    + _satir("BİBER SİVRİ", "KIL", "Kg", "70,00TL", "75,00TL")
    + _satir("DOMATES", "DİĞER", "Kg", "35,00TL", "100,00TL")
    + _satir("MAYDANOZ", "MAYDANOZ", "Bağ", "10,00TL", "13,00TL")
    + _satir("ÇİLEK", "ÇİLEK", "Kg", "1.450,50TL", "1.500,00TL")
    + _satir("KİVİ", "KİVİ", "Kg", "---", "---")             # fiyat yok
    + _satir("AYVA", "AYVA", "Kg", "50,00TL", "40,00TL")       # en düşük > en yüksek
    + _satir("NOT: Fiyatlar günlük olarak HKS üzerinden sorgulanarak oluşturulmaktadır.")
    + _satir("ÇANAKKALE BALIK HALİ FİYAT LİSTESİ")
    + _satir("03.12.2026")
    + _satir("HAMSİ", "KG", "250,00TL", "300,00TL")
    + "</tbody></table></body></html>"
)


def test_fiyat_oku():
    assert fiyat_oku("2.000,50TL") == 2000.5
    assert fiyat_oku("35,00TL") == 35.0
    assert fiyat_oku("---") is None
    assert fiyat_oku("") is None


def test_ad_ve_cins_birlesir():
    assert ham_ad("BİBER SİVRİ", "KIL") == "BİBER SİVRİ (KIL)"
    assert ham_ad("DOMATES", "DİĞER") == "DOMATES"
    assert ham_ad("NANE", "NANE") == "NANE"
    assert ham_ad("MUZ", "MUZ YERLİ (ANAMUR)") == "MUZ YERLİ (ANAMUR)"
    assert ham_ad("ELMA STARKING", "ELMA, STARKİNG") == "ELMA STARKİNG"
    assert ham_ad("PATLICAN", "BOSTAN (TOPAK)") == "PATLICAN BOSTAN (TOPAK)"


def test_sayfa_cozulur_balik_alinmaz():
    tarih, ham = sayfayi_coz(SAYFA)
    assert tarih == "2026-12-03"
    assert "HAMSİ" not in set(ham["ham_urun"])
    assert len(ham) == 6
    maydanoz = ham.loc[ham["ham_urun"].eq("MAYDANOZ")].iloc[0]
    assert (maydanoz["birim"], maydanoz["en_dusuk"], maydanoz["en_yuksek"]) == ("bağ", 10.0, 13.0)


def test_temizle_bozuk_satirlari_atar_turu_bulur():
    tarih, ham = sayfayi_coz(SAYFA)
    assert tarih is not None
    temiz = temizle(tarih, ham, {"DOMATES": "Sebze", "CILEK": "Meyve"})
    assert set(temiz["ham_urun"]) == {"BİBER SİVRİ (KIL)", "DOMATES", "MAYDANOZ", "ÇİLEK"}
    assert set(temiz["kaynak"]) == {KAYNAK} and set(temiz["il"]) == {"Çanakkale"}
    assert temiz["ortalama"].isna().all()  # kaynak ortalama vermez; uydurulmaz
    turler = {str(ad): str(tur) for ad, tur in zip(temiz["ham_urun"], temiz["urun_turu"])}
    assert (turler["DOMATES"], turler["ÇİLEK"], turler["MAYDANOZ"]) == ("Sebze", "Meyve", "Diğer")
    assert temiz.loc[temiz["ham_urun"].eq("ÇİLEK"), "en_dusuk"].iloc[0] == 1450.5


def test_tablo_yoksa_bos_doner():
    tarih, ham = sayfayi_coz("<html><body>bakım çalışması</body></html>")
    assert tarih is None and ham.empty
