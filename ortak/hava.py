"""Hava tahmini (Open-Meteo, CC BY 4.0, ücretsiz sürüm yalnız ticari olmayan kullanım) ve don / sıcak uyarıları.

Ekrandan bağımsızdır: tahmini indirir, tabloya çevirir, eşik dosyasına göre uyarıları bulur.
Eşikler: veri/hava_esikleri.csv (proje sahibi değiştirebilir).
"""

from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import requests

from ortak.ag import windows_sertifikalarini_kullan

API_ADRESI = "https://api.open-meteo.com/v1/forecast"
GUNLUK_ALANLAR = {
    "temperature_2m_min": "en_dusuk",
    "temperature_2m_max": "en_yuksek",
    "precipitation_sum": "yagis_mm",
    "precipitation_probability_max": "yagis_olasiligi",
    "wind_speed_10m_max": "ruzgar_kmsa",
}
SAATLIK_ALANLAR = {
    "temperature_2m": "sicaklik",
    "relative_humidity_2m": "nem",
    "precipitation": "yagis_mm",
    "precipitation_probability": "yagis_olasiligi",
    "wind_speed_10m": "ruzgar_kmsa",
    "wind_gusts_10m": "hamle_kmsa",
    "is_day": "gunduz",
}
ESIK_DOSYASI = Path(__file__).resolve().parent.parent / "veri" / "hava_esikleri.csv"
GUN_KISA = ["Pzt", "Sal", "Çar", "Prş", "Cum", "Cmt", "Paz"]
GUN_UZUN = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


def tahmin_getir(enlem: float, boylam: float, gun_sayisi: int = 7) -> dict:
    """Open-Meteo'dan günlük ve saatlik tahmini tek istekte indirir (JSON). Hata olursa requests istisnası fırlatır."""
    windows_sertifikalarini_kullan()
    cevap = requests.get(
        API_ADRESI,
        params={
            "latitude": round(enlem, 4), "longitude": round(boylam, 4),
            "daily": ",".join(GUNLUK_ALANLAR), "hourly": ",".join(SAATLIK_ALANLAR), "timezone": "Europe/Istanbul", "forecast_days": gun_sayisi,
        },
        headers={"User-Agent": "ciftci-platformu/0.1"},
        timeout=30,
    )
    cevap.raise_for_status()
    return cevap.json()


def gecmis_getir(enlem: float, boylam: float, gun_sayisi: int = 7) -> dict:
    """Son günlerin hava kaydı (Open-Meteo past_days; istasyon ölçümü değil, modelin geçmiş kaydı). tahmini_oku ile okunur."""
    windows_sertifikalarini_kullan()
    cevap = requests.get(
        API_ADRESI,
        params={"latitude": round(enlem, 4), "longitude": round(boylam, 4), "daily": ",".join(GUNLUK_ALANLAR),
                "timezone": "Europe/Istanbul", "past_days": gun_sayisi, "forecast_days": 1},
        headers={"User-Agent": "ciftci-platformu/0.1"},
        timeout=30,
    )
    cevap.raise_for_status()
    return cevap.json()


def tahmini_oku(veri: dict) -> pd.DataFrame:
    """API cevabını günlük tabloya çevirir: tarih, en_dusuk, en_yuksek, yagis_mm, yagis_olasiligi, ruzgar_kmsa."""
    gunluk = veri.get("daily") or {}
    tablo = pd.DataFrame({"tarih": pd.to_datetime(gunluk.get("time", []))})
    for api_adi, bizim_adi in GUNLUK_ALANLAR.items():
        tablo[bizim_adi] = pd.to_numeric(pd.Series(gunluk.get(api_adi, [None] * len(tablo))), errors="coerce")
    return tablo


def saatlik_oku(veri: dict) -> pd.DataFrame:
    """API cevabının saatlik kısmını tabloya çevirir: zaman + SAATLIK_ALANLAR. Saatlik kısım yoksa boş tablo."""
    saatlik = veri.get("hourly") or {}
    tablo = pd.DataFrame({"zaman": pd.to_datetime(saatlik.get("time", []))})
    for api_adi, bizim_adi in SAATLIK_ALANLAR.items():
        tablo[bizim_adi] = pd.to_numeric(pd.Series(saatlik.get(api_adi, [None] * len(tablo))), errors="coerce")
    return tablo


def yerel_simdi(veri: dict) -> datetime:
    """Konumun yerel saati (API'nin verdiği UTC farkıyla; yoksa Türkiye saati UTC+3). Saat dilimi tablosu gerektirmez."""
    fark = veri.get("utc_offset_seconds", 3 * 3600)
    return (datetime.now(timezone.utc) + timedelta(seconds=fark)).replace(tzinfo=None)


def esikleri_oku(dosya: Path = ESIK_DOSYASI) -> pd.DataFrame:
    return pd.read_csv(dosya, encoding="utf-8")


KONUM_DOSYASI = Path(__file__).resolve().parent.parent / "veri" / "konumlar.csv"


def konumlari_oku(dosya: Path | None = None) -> pd.DataFrame:
    """İl, ilçe ve ilçe merkezinin koordinatı (veri/konumlar.csv; GeoNames, CC BY 4.0)."""
    return pd.read_csv(dosya or KONUM_DOSYASI, encoding="utf-8")


def _esige_uyuyor_mu(deger: float, olcut: str, alt, ust) -> bool:
    """Don (en_dusuk): alt < değer ≤ üst.  Sıcak (en_yuksek): alt ≤ değer < üst.  Boş sınır = sınırsız."""
    alt_var, ust_var = not pd.isna(alt), not pd.isna(ust)
    if olcut == "en_dusuk":
        return (not alt_var or deger > alt) and (not ust_var or deger <= ust)
    return (not alt_var or deger >= alt) and (not ust_var or deger < ust)


def uyarilari_bul(tahmin: pd.DataFrame, esikler: pd.DataFrame) -> list[dict]:
    """Her gün ve her ölçüt (gece en düşük / gündüz en yüksek) için uyan uyarıyı bulur; tarih sırasıyla döner."""
    uyarilar = []
    for gun in tahmin.to_dict("records"):
        for esik in esikler.to_dict("records"):
            deger = gun.get(esik["olcut"])
            if deger is None or pd.isna(deger):
                continue
            if _esige_uyuyor_mu(float(deger), esik["olcut"], esik["alt_sinir"], esik["ust_sinir"]):
                uyarilar.append({
                    "tarih": gun["tarih"], "uyari": esik["uyari"], "simge": esik["simge"],
                    "olcut": esik["olcut"], "deger": float(deger),
                })
    return uyarilar


AY_KISA = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]


def gun_etiketi(tarih, uzun: bool = False) -> str:
    """Timestamp → 'Prş 4 Ara' (kısa) ya da 'Perşembe 4 Ara' (uzun)."""
    gun = (GUN_UZUN if uzun else GUN_KISA)[tarih.weekday()]
    return f"{gun} {tarih.day} {AY_KISA[tarih.month - 1]}"


def derece(deger: float, ondalik: int = 0) -> str:
    """-1.4 → '−1 °C'; ondalik=1 ile '−1,4 °C' (gerçek eksi işareti, Türkçe virgül)."""
    return f"{deger:.{ondalik}f}".replace("-", "−").replace(".", ",") + " °C"


def uyari_metni(uyari: dict) -> str:
    """'🥶 Hafif don: Perşembe 4 Ara gece −1,4 °C' (eşik sınırında yuvarlama yanıltmasın diye bir ondalık)."""
    zaman = "gece" if uyari["olcut"] == "en_dusuk" else "gündüz"
    return (f"{uyari['simge']} {uyari['uyari']}: {gun_etiketi(uyari['tarih'], uzun=True)} {zaman} "
            f"{derece(uyari['deger'], ondalik=1)}")
