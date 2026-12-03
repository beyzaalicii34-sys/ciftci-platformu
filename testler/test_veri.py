"""veri/urunler.csv ve veri/maliyetler.csv dosyalarının düzgün olduğunu kontrol eder."""

from ortak.veri_okuma import maliyetleri_oku, urunleri_oku

BEKLENEN_URUNLER = {
    "Buğday", "Arpa", "Mısır", "Domates", "Biber", "Pamuk",
    "Ayçiçeği", "Şeker pancarı", "Patates", "Kuru fasulye", "Nohut", "Mercimek", "Yonca",
    "Patlıcan", "Hıyar", "Karpuz", "Kavun", "Soğan",
    "Elma", "Üzüm", "Zeytin", "Fındık", "Kiraz", "Kanola", "Kayısı", "Çay",
}


def test_tum_urunler_iki_dosyada_da_var():
    assert set(urunleri_oku()["urun"]) == BEKLENEN_URUNLER
    assert set(maliyetleri_oku()["urun"]) == BEKLENEN_URUNLER


def test_her_satirin_kaynagi_dolu():
    urunler = urunleri_oku()
    assert all(urunler["verim_kaynagi"].notna())
    assert all(urunler["fiyat_kaynagi"].notna())
    assert all(maliyetleri_oku()["kaynak"].notna())


def test_sayilar_negatif_degil():
    urunler = urunleri_oku()
    assert all(urunler["verim_kg_dekar"] >= 0)
    assert all(urunler["satis_fiyati_tl_kg"] >= 0)
    assert all(maliyetleri_oku()["tutar_tl_dekar"] >= 0)


def test_destekli_fiyat_satis_fiyatindan_yuksek_ve_kaynakli():
    for satir in urunleri_oku().to_dict("records"):
        if satir["destekli_fiyat_tl_kg"] == satir["destekli_fiyat_tl_kg"]:  # NaN değilse
            assert satir["destekli_fiyat_tl_kg"] > satir["satis_fiyati_tl_kg"], satir["urun"]
            assert isinstance(satir["destek_kaynagi"], str), satir["urun"]


def test_urune_ve_sulamaya_gore_suzme():
    bugday = maliyetleri_oku("Buğday")
    assert len(bugday) == 20  # kuru + sulu
    kuru = maliyetleri_oku("Buğday", "kuru")
    assert len(kuru) == 10 and set(kuru["sulama"]) == {"kuru"}


def test_her_urun_sulama_ciftinin_masrafi_var():
    """urunler.csv'deki her (ürün, sulama) için maliyetler.csv'de 10 kalem bulunmalı."""
    for satir in urunleri_oku().to_dict("records"):
        assert len(maliyetleri_oku(satir["urun"], satir["sulama"])) == 10, (satir["urun"], satir["sulama"])


def test_sulama_degerleri_gecerli():
    assert set(urunleri_oku()["sulama"]) <= {"kuru", "sulu"}
    assert set(maliyetleri_oku()["sulama"]) <= {"kuru", "sulu"}


def test_bir_urun_bir_sulama_tek_satir():
    """Aynı ürün + sulama iki kez yazılmamalı (sayfa ilk satırı alır, ikincisi gözden kaçar)."""
    assert not urunleri_oku().duplicated(["urun", "sulama"]).any()
