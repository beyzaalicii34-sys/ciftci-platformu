"""ortak/hava.py testleri — internete bağlanmaz; Open-Meteo cevabı biçiminde örnek veriyle çalışır."""

import pandas as pd

from ortak.hava import esikleri_oku, gun_etiketi, tahmini_oku, uyari_metni, uyarilari_bul

# Open-Meteo /v1/forecast 'daily' cevabının biçimi (değerler deneme için seçildi)
ORNEK = {"daily": {
    "time": ["2026-12-03", "2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07", "2026-12-08"],
    "temperature_2m_min": [5.0, 1.5, 0.0, -2.0, -3.4, None],
    "temperature_2m_max": [14.0, 35.0, 39.9, 40.0, 12.0, 20.0],
    "precipitation_sum": [0.0, 4.2, 0.0, 0.0, 1.0, 0.0],
    "precipitation_probability_max": [10, 70, 0, 5, 40, 0],
    "wind_speed_10m_max": [12.0, 25.0, 8.0, 10.0, 30.0, 5.0],
}}


def uyarilar_gune_gore():
    uyarilar = uyarilari_bul(tahmini_oku(ORNEK), esikleri_oku())
    return {(u["tarih"].strftime("%m-%d"), u["olcut"]): u["uyari"] for u in uyarilar}


def test_tahmini_oku():
    tablo = tahmini_oku(ORNEK)
    assert list(tablo.columns) == ["tarih", "en_dusuk", "en_yuksek", "yagis_mm", "yagis_olasiligi", "ruzgar_kmsa"]
    assert len(tablo) == 6
    assert tablo["yagis_mm"].iloc[1] == 4.2
    assert pd.isna(tablo["en_dusuk"].iloc[5])  # eksik değer çökertmez


def test_don_kademeleri_ve_sinirlar():
    u = uyarilar_gune_gore()
    assert ("12-03", "en_dusuk") not in u            # 5 °C: uyarı yok
    assert u[("12-04", "en_dusuk")] == "Don riski"   # 1,5 °C
    assert u[("12-05", "en_dusuk")] == "Hafif don"   # tam 0 °C → hafif don
    assert u[("12-06", "en_dusuk")] == "Kuvvetli don"  # tam −2 °C → kuvvetli don
    assert u[("12-07", "en_dusuk")] == "Kuvvetli don"  # −3,4 °C


def test_sicak_kademeleri_ve_sinirlar():
    u = uyarilar_gune_gore()
    assert u[("12-04", "en_yuksek")] == "Sıcak"        # tam 35 °C
    assert u[("12-05", "en_yuksek")] == "Sıcak"        # 39,9 °C
    assert u[("12-06", "en_yuksek")] == "Aşırı sıcak"  # tam 40 °C
    assert ("12-03", "en_yuksek") not in u


def test_her_gun_ve_olcut_icin_en_fazla_bir_uyari():
    uyarilar = uyarilari_bul(tahmini_oku(ORNEK), esikleri_oku())
    anahtarlar = [(u["tarih"], u["olcut"]) for u in uyarilar]
    assert len(anahtarlar) == len(set(anahtarlar))


def test_eksik_veri_uyari_uretmez():
    assert ("12-08", "en_dusuk") not in uyarilar_gune_gore()


def test_metinler():
    assert gun_etiketi(pd.Timestamp("2026-12-03")) == "Prş 3 Ara"
    uyari = {"tarih": pd.Timestamp("2026-12-07"), "uyari": "Kuvvetli don", "simge": "🥶",
             "olcut": "en_dusuk", "deger": -3.4}
    assert uyari_metni(uyari) == "🥶 Kuvvetli don: Pazartesi 7 Ara gece −3,4 °C"
    # eşik sınırında yuvarlama yanıltmasın: 0,3 °C 'Don riski'dir, '0 °C' yazılmamalı
    yakin = {**uyari, "uyari": "Don riski", "simge": "❄️", "deger": 0.3}
    assert uyari_metni(yakin).endswith("gece 0,3 °C")
