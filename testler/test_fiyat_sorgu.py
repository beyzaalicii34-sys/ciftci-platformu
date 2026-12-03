"""ortak/fiyat_sorgu.py testleri: küçük sahte bir veritabanıyla."""

from datetime import date

import pandas as pd
import pytest

from ortak.fiyat_sorgu import (
    aylik_ortalama, donem_ortalamasi, fiyat_serisi, hal_turleri, kaynak_son_gunu, reel_cevir, son_bulten, son_fiyat, son_gunler,
    topla, tufe_oku, urun_secenekleri,
)
from ortak.veritabani import FIYAT_SUTUNLARI, baglan, fiyatlari_yaz, kaynak_yaz

KAYNAK = "izmir_bb"


def sahte_vt(yol):
    """İki ürün, 2025-01-01'den 2026-11-30'a her gün; domatesin fiyatı her gün 0,01 TL artar."""
    baglanti = baglan(yol)
    gunler = pd.date_range("2025-01-01", "2026-11-30", freq="D")
    satirlar = []
    for i, gun in enumerate(gunler):
        for urun, taban in (("Domates Salkım", 20.0), ("Biber Sivri", 40.0)):
            ort = taban + i * 0.01
            satirlar.append(["İzmir", KAYNAK, gun.strftime("%Y-%m-%d"), urun, "Sebze", "kg",
                             ort - 5, ort + 5, ort, urun.upper()])
    fiyatlari_yaz(baglanti, pd.DataFrame(satirlar, columns=FIYAT_SUTUNLARI))
    kaynak_yaz(baglanti, {"kaynak": KAYNAK, "ad": "İzmir BB", "adres": "https://ornek", "lisans": "CC BY 4.0",
                          "lisans_adresi": "https://ornek/lisans", "kapsam": "İzmir hali, 2025-01-01 – 2026-11-30",
                          "son_cekilme": "2026-12-01T10:00:00", "kaynak_guncelleme": "2026-11-30"})
    return baglanti


def test_urun_secenekleri(tmp_path):
    secenekler = urun_secenekleri(sahte_vt(tmp_path / "vt.db"), KAYNAK)
    assert list(secenekler["urun"]) == ["Biber Sivri", "Domates Salkım"]
    assert list(secenekler["son30"]) == [31, 31]  # son gün dahil 31 gün


def test_kaynak_son_gunu(tmp_path):
    baglanti = sahte_vt(tmp_path / "vt.db")
    assert kaynak_son_gunu(baglanti, KAYNAK) == "2026-11-30"
    assert kaynak_son_gunu(baglanti, "olmayan_kaynak") is None


def test_seri_ve_son_fiyat(tmp_path):
    seri = fiyat_serisi(sahte_vt(tmp_path / "vt.db"), KAYNAK, "Domates Salkım", "kg")
    son = son_fiyat(seri)
    assert son is not None
    assert son["tarih"] == date(2026, 11, 30)
    # 7 gün önce 0,07 TL daha ucuz → küçük bir artış
    beklenen = 0.07 / (son["ortalama"] - 0.07) * 100
    assert son["degisim_yuzde"] == pytest.approx(beklenen)


def test_bos_seride_son_fiyat_yok():
    assert son_fiyat(pd.DataFrame(columns=["tarih", "en_dusuk", "en_yuksek", "ortalama"])) is None


def test_topla_aylik(tmp_path):
    seri = fiyat_serisi(sahte_vt(tmp_path / "vt.db"), KAYNAK, "Domates Salkım", "kg")
    aylik = topla(seri, "MS")
    assert len(aylik) == 23  # Ocak 2025 – Kasım 2026
    assert topla(seri, None) is seri


def test_aylik_ortalama(tmp_path):
    seri = fiyat_serisi(sahte_vt(tmp_path / "vt.db"), KAYNAK, "Biber Sivri", "kg")
    aylik = aylik_ortalama(seri, [2025])
    assert len(aylik) == 12
    assert aylik["ay_adi"].iloc[0] == "Oca"


def test_son_bulten(tmp_path):
    gun, tablo = son_bulten(sahte_vt(tmp_path / "vt.db"), KAYNAK)
    assert gun == "2026-11-30"
    assert len(tablo) == 2


def test_hal_turleri(tmp_path):
    b = sahte_vt(tmp_path / "vt.db")
    assert hal_turleri(b, KAYNAK, "Domates") == ["Domates Salkım"]
    assert hal_turleri(b, KAYNAK, "Biber") == ["Biber Sivri"]
    assert hal_turleri(b, KAYNAK, "Dom") == []  # kelimenin yarısı eşleşmez


def test_donem_ortalamasi(tmp_path):
    b = sahte_vt(tmp_path / "vt.db")
    sonuc = donem_ortalamasi(b, KAYNAK, "Domates Salkım", "kg", gun=30)
    assert sonuc is not None
    assert sonuc["son"] == "2026-11-30" and sonuc["gun_sayisi"] == 31
    # 699 günlük seride son 31 günün ortası: 20 + 0,01 × (698 − 15)
    assert sonuc["ortalama"] == pytest.approx(20 + 0.01 * (698 - 15))
    assert donem_ortalamasi(b, KAYNAK, "Olmayan Ürün") is None


def test_reel_cevir():
    tufe = pd.DataFrame({"yil": [2025, 2025, 2026], "ay": [1, 2, 1], "endeks": [100.0, 110.0, 200.0]})
    seri = pd.DataFrame({
        "tarih": pd.to_datetime(["2024-12-15", "2025-01-10", "2025-02-10", "2026-01-05", "2026-03-01"]),
        "en_dusuk": [1.0, 5.0, 5.0, 5.0, 5.0], "en_yuksek": [2.0, 15.0, 15.0, 15.0, 15.0],
        "ortalama": [1.5, 10.0, 11.0, 10.0, 10.0],
    })
    reel, etiket = reel_cevir(seri, tufe)
    assert etiket == "Ocak 2026"
    assert len(reel) == 4                                       # 2024-12: TÜFE yok → atılır
    assert reel["ortalama"].tolist() == pytest.approx([20.0, 20.0, 10.0, 10.0])  # 10×200/100, 11×200/110, son ay ×1, sonrası ×1
    assert reel["en_dusuk"].iloc[0] == pytest.approx(10.0)


def test_tufe_dosyasi_yoksa_none(tmp_path):
    assert tufe_oku(tmp_path / "yok.csv") is None


def test_son_gunler(tmp_path):
    seri = fiyat_serisi(sahte_vt(tmp_path / "vt.db"), KAYNAK, "Domates Salkım", "kg")
    son_hafta = son_gunler(seri, 6)
    assert len(son_hafta) == 7  # 24–30 Kasım
    assert son_gunler(seri, None) is seri


def konya_ekle(baglanti, gunler=("2023-12-20", "2023-12-25")):
    """Ortalama vermeyen (Konya gibi) bir kaynak: ortalama boş, en düşük 10 / en yüksek 20."""
    satirlar = [["Konya", "konya_bb", g, "Domates (Salkım)", "Sebze", "kg", 10.0, 20.0, None, "DOMATES (Salkım)"]
                for g in gunler]
    fiyatlari_yaz(baglanti, pd.DataFrame(satirlar, columns=FIYAT_SUTUNLARI))
    kaynak_yaz(baglanti, {"kaynak": "konya_bb", "ad": "Konya BB", "adres": "https://ornek", "lisans": "CC BY 4.0",
                          "lisans_adresi": "https://ornek/lisans", "kapsam": "Konya hali",
                          "son_cekilme": "2026-12-02T10:00:00", "kaynak_guncelleme": gunler[-1]})
    return baglanti


def test_ortalama_yoksa_orta_deger_hesaplanir(tmp_path):
    b = konya_ekle(sahte_vt(tmp_path / "vt.db"))
    seri = fiyat_serisi(b, "konya_bb", "Domates (Salkım)", "kg")
    assert list(seri["ortalama"]) == [15.0, 15.0]
    assert son_bulten(b, "konya_bb")[1]["ortalama"].iloc[0] == 15.0
    assert donem_ortalamasi(b, "konya_bb", "Domates (Salkım)")["ortalama"] == 15.0
    # kaynağın verdiği ortalama varsa o kullanılır (hesaplanmaz)
    assert fiyat_serisi(b, KAYNAK, "Domates Salkım", "kg")["ortalama"].iloc[0] == 20.0
