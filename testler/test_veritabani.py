"""ortak/veritabani.py testleri (geçici bir veritabanı dosyasıyla)."""

import sqlite3

import pandas as pd
import pytest

from ortak.veritabani import FIYAT_SUTUNLARI, baglan, fiyatlari_yaz, kaynagi_yeniden_yaz, kaynak_yaz, oku_baglan


def ornek_tablo(ortalama: float = 30.0) -> pd.DataFrame:
    return pd.DataFrame([{
        "il": "İzmir", "kaynak": "izmir_bb", "tarih": "2024-01-02", "urun": "Sarımsak Kuru",
        "urun_turu": "Sebze", "birim": "kg", "en_dusuk": 15.0, "en_yuksek": 120.0,
        "ortalama": ortalama, "ham_urun": "SARIMSAK  KURU",
    }], columns=FIYAT_SUTUNLARI)


def test_tablolar_olusur(tmp_path):
    baglanti = baglan(tmp_path / "deneme.db")
    tablolar = {s[0] for s in baglanti.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"fiyatlar", "kaynaklar"} <= tablolar


def test_ayni_satir_iki_kez_yazilinca_cogalmaz(tmp_path):
    baglanti = baglan(tmp_path / "deneme.db")
    fiyatlari_yaz(baglanti, ornek_tablo(30.0))
    fiyatlari_yaz(baglanti, ornek_tablo(67.5))  # aynı gün, aynı ürün: üzerine yazar
    satirlar = baglanti.execute("SELECT ortalama FROM fiyatlar").fetchall()
    assert satirlar == [(67.5,)]


def test_yazma_surerken_okuma_yapilabilir(tmp_path):
    """Çekici yazarken site okuyabilmeli (WAL); 'database is locked' hatası olmamalı."""
    yol = tmp_path / "deneme.db"
    yazici = baglan(yol)
    fiyatlari_yaz(yazici, ornek_tablo())
    yazici.execute("BEGIN IMMEDIATE")  # yazma kilidi alındı, işlem açık
    yazici.execute("UPDATE fiyatlar SET ortalama = 99")
    okuyucu = oku_baglan(yol)
    assert okuyucu.execute("SELECT ortalama FROM fiyatlar").fetchone() == (30.0,)  # eski değeri görür, beklemez
    yazici.commit()


def test_okuma_baglantisi_yazamaz_ve_dosya_olusturmaz(tmp_path):
    yol = tmp_path / "deneme.db"
    with pytest.raises(FileNotFoundError):
        oku_baglan(yol)
    baglan(yol).close()
    with pytest.raises(sqlite3.OperationalError):
        oku_baglan(yol).execute("DELETE FROM fiyatlar")


def test_kaynak_yaz(tmp_path):
    baglanti = baglan(tmp_path / "deneme.db")
    kaynak_yaz(baglanti, {"kaynak": "izmir_bb", "ad": "İzmir BB", "adres": "https://ornek", "lisans": "CC BY 4.0"})
    assert baglanti.execute("SELECT lisans FROM kaynaklar").fetchone() == ("CC BY 4.0",)


def test_kaynagi_yeniden_yaz_eskiyi_siler_yeniyi_yazar(tmp_path):
    baglanti = baglan(tmp_path / "deneme.db")
    fiyatlari_yaz(baglanti, ornek_tablo(30.0))
    yeni = ornek_tablo(50.0).assign(tarih="2024-01-03")
    kaynagi_yeniden_yaz(baglanti, "izmir_bb", yeni)
    assert baglanti.execute("SELECT tarih, ortalama FROM fiyatlar").fetchall() == [("2024-01-03", 50.0)]


def test_kaynagi_yeniden_yaz_yarida_kalirsa_eski_veri_kalir(tmp_path):
    baglanti = baglan(tmp_path / "deneme.db")
    fiyatlari_yaz(baglanti, ornek_tablo(30.0))
    bozuk = ornek_tablo(50.0).assign(tarih=None)  # tarih boş olamaz → yazma hata verir
    with pytest.raises(sqlite3.IntegrityError):
        kaynagi_yeniden_yaz(baglanti, "izmir_bb", bozuk)
    assert baglanti.execute("SELECT ortalama FROM fiyatlar").fetchall() == [(30.0,)]
