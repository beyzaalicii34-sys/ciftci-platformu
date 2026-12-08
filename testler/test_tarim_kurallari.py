"""ortak/tarim_kurallari.py testleri — internete bağlanmaz; hava tablolarını elle kurar."""

from datetime import datetime

import pandas as pd

from ortak import tarim_kurallari as tk

ESIK = tk.esikleri_oku()
PAZARTESI = datetime(2026, 12, 7)  # 7 Ara 2026 Pazartesi
SIMDI = PAZARTESI.replace(hour=5)


def saatlik(gun_sayisi=7, **degisiklik) -> pd.DataFrame:
    """Sakin hava: 18 °C, rüzgâr 5 km/sa, yağış yok, 07–17 gündüz. degisiklik: {(gün, saat): {alan: değer}}."""
    satirlar = []
    for gun in range(gun_sayisi):
        for saat in range(24):
            zaman = PAZARTESI + pd.Timedelta(days=gun, hours=saat)
            satir = {"zaman": zaman, "sicaklik": 18.0, "nem": 60.0, "yagis_mm": 0.0, "yagis_olasiligi": 0.0,
                     "ruzgar_kmsa": 5.0, "hamle_kmsa": 10.0, "gunduz": 1 if 7 <= saat <= 17 else 0}
            satir.update(degisiklik.get("degisim", {}).get((gun, saat), {}))
            satirlar.append(satir)
    return pd.DataFrame(satirlar)


def gunluk(yagislar=None, en_dusukler=None, gun_sayisi=7) -> pd.DataFrame:
    yagislar = yagislar or [0.0] * gun_sayisi
    en_dusukler = en_dusukler or [8.0] * gun_sayisi
    return pd.DataFrame({"tarih": pd.date_range(PAZARTESI, periods=gun_sayisi, freq="D"),
                         "en_dusuk": en_dusukler, "en_yuksek": [20.0] * gun_sayisi, "yagis_mm": yagislar})


def bildirim(tur="ilaçlama", baslangic="2026-12-07", bitis="2026-12-20") -> dict:
    return {"urun": "Elma", "zararli": "Elma içkurdu", "islem_turu": tur, "aciklama": "Deneme",
            "baslangic": pd.Timestamp(baslangic), "bitis": pd.Timestamp(bitis), "kaynak_linki": "https://ornek.gov.tr"}


def oneri(gunluk_t, saatlik_t, b=None):
    saatlik_d = tk.saatlik_ilac_durumu(saatlik_t, ESIK)
    ozet = tk.gunluk_ozet(gunluk_t, saatlik_d, ESIK)
    return tk.bildirim_onerisi(b or bildirim(), ozet, saatlik_d, SIMDI, ESIK), ozet


def test_esik_dosyasinda_gereken_her_ad_var():
    for ad in ("ilac_ruzgar_uygun", "ilac_ruzgar_riskli", "ilac_sicaklik_en_az", "ilac_sicaklik_en_fazla",
               "ilac_yagissiz_saat", "yagis_var_mm", "gubre_hafif_yagis_en_az", "gubre_hafif_yagis_en_fazla",
               "gubre_saganak", "don_esigi", "yagisli_gun_mm", "acil_gun", "bu_hafta_gun"):
        assert ESIK[ad] is not None, ad


def test_gunesli_gunler_ilaclamaya_uygun():
    sonuc, ozet = oneri(gunluk(), saatlik())
    assert bool((ozet["ilac_durum"] == tk.UYGUN).all())
    assert sonuc["en_uygun"][0] == "Pazartesi 7 Ara 07:00–18:00"
    assert sonuc["oncelik"] == tk.BU_HAFTA
    assert sonuc["kacinilacak"] == []
    assert "yağış bekleniyor" not in sonuc["metin"]


def test_gece_saatleri_uygun_degil():
    saatlik_d = tk.saatlik_ilac_durumu(saatlik(1), ESIK)
    gece = saatlik_d[saatlik_d["zaman"].dt.hour == 3].iloc[0]
    assert gece["ilac_durum"] == tk.UYGUN_DEGIL and gece["ilac_neden"] == "gece"


def test_yagistan_onceki_6_saat_uygun_degil():
    saatlik_d = tk.saatlik_ilac_durumu(saatlik(1, degisim={(0, 14): {"yagis_mm": 2.0}}), ESIK)
    durum = dict(zip(saatlik_d["zaman"].dt.hour, saatlik_d["ilac_durum"]))
    assert durum[7] == tk.UYGUN
    assert all(durum[s] == tk.UYGUN_DEGIL for s in range(8, 15))


def test_bildirim_penceresinde_yagis_one_cekilir_ve_acil():
    yagmurlu = {(1, s): {"yagis_mm": 3.0} for s in range(24)}  # Salı bütün gün yağmur
    sonuc, _ = oneri(gunluk(yagislar=[0, 15, 0, 0, 0, 0, 0]), saatlik(degisim=yagmurlu))
    assert sonuc["oncelik"] == tk.ACIL
    assert "Salı 8 Ara yağış bekleniyor" in sonuc["metin"]
    assert sonuc["en_uygun"][0].startswith("Pazartesi 7 Ara 07:00")
    assert any(k.startswith("Salı 8 Ara") for k in sonuc["kacinilacak"])


def test_sert_ruzgarda_uygun_zaman_yok():
    sert = {(g, s): {"ruzgar_kmsa": 30.0} for g in range(7) for s in range(24)}
    sonuc, ozet = oneri(gunluk(), saatlik(degisim=sert))
    assert bool((ozet["ilac_durum"] == tk.UYGUN_DEGIL).all())
    assert sonuc["en_uygun"] == []
    assert "uygun zaman görünmüyor" in sonuc["metin"]


def test_sinirdaki_ruzgar_riskli():
    sinirda = {(0, s): {"ruzgar_kmsa": 12.0} for s in range(24)}
    _, ozet = oneri(gunluk(), saatlik(degisim=sinirda))
    assert ozet.loc[0, "ilac_durum"] == tk.RISKLI and "rüzgâr" in ozet.loc[0, "ilac_neden"]


def test_sicaklik_sinirlari():
    sicak = {(0, s): {"sicaklik": 33.0} for s in range(24)}
    _, ozet = oneri(gunluk(), saatlik(degisim=sicak))
    assert ozet.loc[0, "ilac_durum"] == tk.UYGUN_DEGIL and ozet.loc[0, "ilac_neden"] == "sıcak"


def test_don_karti_ve_yuzey_donunda_gubre_riskli():
    tablo = gunluk(en_dusukler=[5, 5, 5, 5, -2.0, 5, 5])
    don = tk.don_onerisi(tablo, SIMDI, ESIK)
    assert don is not None and "Cuma 11 Ara (−2,0 °C)" in don["metin"]
    assert don["oncelik"] == tk.BU_HAFTA  # 4 gün sonra (acil sınırı 3 gün)
    ozet = tk.gunluk_ozet(tablo, tk.saatlik_ilac_durumu(saatlik(), ESIK), ESIK)
    assert ozet.loc[4, "gubre_durum"] == tk.RISKLI  # gündüz 20 °C: yüzey donu çözülür (Nitrat Kodu)
    assert "yüzey donu" in ozet.loc[4, "gubre_neden"]


def test_gunduz_de_donarsa_gubre_uygun_degil():
    tablo = gunluk(en_dusukler=[-6, 5, 5, 5, 5, 5, 5], yagislar=[0, 5, 0, 0, 0, 0, 0])
    tablo.loc[0, "en_yuksek"] = -1.0
    ozet = tk.gunluk_ozet(tablo, tk.saatlik_ilac_durumu(saatlik(), ESIK), ESIK)
    assert ozet.loc[0, "gubre_durum"] == tk.UYGUN_DEGIL  # ertesi gün hafif yağış olsa da


def test_yuzey_donunda_saganak_yine_uygun_degil():
    ozet = tk.gunluk_ozet(gunluk(en_dusukler=[-1, 5, 5, 5, 5, 5, 5], yagislar=[0, 30, 0, 0, 0, 0, 0]),
                          tk.saatlik_ilac_durumu(saatlik(), ESIK), ESIK)
    assert ozet.loc[0, "gubre_durum"] == tk.UYGUN_DEGIL


def test_don_yoksa_kart_yok():
    assert tk.don_onerisi(gunluk(), SIMDI, ESIK) is None


def test_gubre_hafif_yagis_oncesi_uygun_saganak_oncesi_degil():
    ozet = tk.gunluk_ozet(gunluk(yagislar=[0, 5, 0, 25, 0, 0, 0]), tk.saatlik_ilac_durumu(saatlik(), ESIK), ESIK)
    assert ozet.loc[0, "gubre_durum"] == tk.UYGUN       # ertesi gün 5 mm
    assert ozet.loc[2, "gubre_durum"] == tk.UYGUN_DEGIL  # ertesi gün 25 mm sağanak
    assert ozet.loc[4, "gubre_durum"] == tk.RISKLI       # ertesi gün yağış yok
    assert ozet.loc[6, "gubre_durum"] == tk.RISKLI       # ertesi günün tahmini yok


def test_gubreleme_bildirimi_uygun_gunu_soyler():
    sonuc, _ = oneri(gunluk(yagislar=[0, 0, 4, 0, 0, 0, 0]), saatlik(), bildirim(tur="gübreleme"))
    assert sonuc["en_uygun"] == ["Salı 8 Ara"]


def test_uzak_bildirim_bilgi_onceligi():
    sonuc, _ = oneri(gunluk(), saatlik(), bildirim(baslangic="2026-12-28", bitis="2027-01-05"))
    assert sonuc["oncelik"] == tk.BILGI and "Pazartesi 28 Ara" in sonuc["metin"]


def test_bitisi_yakin_bildirim_acil():
    sonuc, _ = oneri(gunluk(), saatlik(), bildirim(bitis="2026-12-09"))
    assert sonuc["oncelik"] == tk.ACIL and "Çarşamba 9 Ara gününe kadar" in sonuc["metin"]


def test_diger_tur_aciklamayi_gosterir():
    sonuc, _ = oneri(gunluk(), saatlik(), bildirim(tur="diğer"))
    assert sonuc["metin"] == "Deneme" and sonuc["en_uygun"] == []


def test_saatlik_veri_yoksa_cokmez():
    sonuc, ozet = oneri(gunluk(), pd.DataFrame(columns=["zaman", "sicaklik", "yagis_mm", "ruzgar_kmsa"]))
    assert bool((ozet["ilac_durum"] == tk.RISKLI).all())
    assert sonuc["en_uygun"] == []


def test_siralama_once_acil():
    sirali = tk.onerileri_sirala([{"oncelik": tk.BILGI}, {"oncelik": tk.ACIL}, {"oncelik": tk.BU_HAFTA}])
    assert [o["oncelik"] for o in sirali] == [tk.ACIL, tk.BU_HAFTA, tk.BILGI]


def test_ilaclama_onerisinde_ilac_notu_var_gubrede_yok():
    ilac, _ = oneri(gunluk(), saatlik())
    assert ilac["metin"].endswith(tk.ILAC_NOTU)
    uzak, _ = oneri(gunluk(), saatlik(), bildirim(baslangic="2027-01-20", bitis="2027-01-30"))
    assert uzak["metin"].endswith(tk.ILAC_NOTU)  # tarihi uzak olsa da not var
    gubre, _ = oneri(gunluk(), saatlik(), bildirim(tur="gübreleme"))
    assert tk.ILAC_NOTU not in gubre["metin"]
