"""Arazi kartı: bir noktanın yüksekliği, eğimi ve baktığı yön (Open-Meteo Elevation API, Copernicus DEM 90 m).

Eğim, noktanın 100 m kuzey/güney/doğu/batısındaki yüksekliklerden hesaplanır. Konum hiçbir yere kaydedilmez.
"""

import math
import re

import requests

from ortak import ag

API_ADRESI = "https://api.open-meteo.com/v1/elevation"
ARALIK_M = 100.0
# (üst sınır %, ad) — sınırlar proje sahibince kontrol edilmeli (doğrulanmadı)
EGIM_SINIFLARI = [(2, "Düz"), (6, "Hafif eğimli"), (12, "Orta eğimli"), (20, "Dik"), (float("inf"), "Çok dik")]
YONLER = ["kuzey", "kuzeydoğu", "doğu", "güneydoğu", "güney", "güneybatı", "batı", "kuzeybatı"]


def komsu_noktalar(enlem: float, boylam: float, aralik_m: float = ARALIK_M) -> list[tuple[float, float]]:
    """[merkez, kuzey, güney, doğu, batı] noktaları."""
    d_enlem = aralik_m / 111_320
    d_boylam = aralik_m / (111_320 * math.cos(math.radians(enlem)))
    return [(enlem, boylam), (enlem + d_enlem, boylam), (enlem - d_enlem, boylam),
            (enlem, boylam + d_boylam), (enlem, boylam - d_boylam)]


def yukseklikleri_getir(noktalar: list[tuple[float, float]]) -> list[float]:
    """Open-Meteo'dan noktaların yüksekliğini (m) indirir. Hata olursa requests istisnası fırlatır."""
    ag.windows_sertifikalarini_kullan()
    cevap = requests.get(API_ADRESI, timeout=20, params={
        "latitude": ",".join(f"{e:.5f}" for e, _ in noktalar),
        "longitude": ",".join(f"{b:.5f}" for _, b in noktalar),
    })
    cevap.raise_for_status()
    return [float(y) for y in cevap.json()["elevation"]]


def egim_hesapla(yukseklikler: list[float], aralik_m: float = ARALIK_M) -> dict:
    """[merkez, K, G, D, B] yüksekliklerinden eğim (%) ve yokuş aşağı yön."""
    _, kuzey, guney, dogu, bati = yukseklikler
    dz_dx = (dogu - bati) / (2 * aralik_m)    # doğuya doğru yükselme
    dz_dy = (kuzey - guney) / (2 * aralik_m)  # kuzeye doğru yükselme
    yuzde = math.hypot(dz_dx, dz_dy) * 100
    # Yokuş aşağı yön (bakı): yükselişin tersi; 0° = kuzey, saat yönünde
    aci = (math.degrees(math.atan2(-dz_dx, -dz_dy)) + 360) % 360
    return {"yukseklik": yukseklikler[0], "egim_yuzde": yuzde, "yon": YONLER[round(aci / 45) % 8]}


def egim_sinifi(yuzde: float) -> str:
    return next(ad for sinir, ad in EGIM_SINIFLARI if yuzde < sinir)


def konum_coz(metin: str) -> tuple[float, float] | None:
    """'38.4237, 27.1428' gibi metinden (enlem, boylam). Türkiye dışı ya da okunamazsa None."""
    sayilar = re.findall(r"-?\d+(?:\.\d+)?", metin.replace(",", " ").replace(";", " "))
    if len(sayilar) != 2:  # Türkçe yazım: '38,4237 27,1428' (ondalık virgül, aralarında boşluk)
        sayilar = re.findall(r"-?\d+(?:\.\d+)?", metin.replace(",", ".").replace(";", " "))
    if len(sayilar) != 2:
        return None
    enlem, boylam = float(sayilar[0]), float(sayilar[1])
    return (enlem, boylam) if 35 <= enlem <= 43 and 25 <= boylam <= 45 else None
