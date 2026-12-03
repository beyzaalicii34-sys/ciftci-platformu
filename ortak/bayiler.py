"""Yakın bayiler: OpenStreetMap'te (Overpass API) ziraat bayisi, bahçe merkezi ve fidanlık arar; harita arama bağlantısı üretir.

Veri: © OpenStreetMap katkıcıları, ODbL (atıf zorunlu). Türkiye'de kayıtlı bayi az (Aralık 2026: 204 ziraat bayisi);
bu yüzden sayfada her zaman bir de harita araması bağlantısı verilir. Kullanıcının konumu kaydedilmez.
"""

import math
from urllib.parse import quote, quote_plus

# Ana sunucu sık sık dolu (502); dolunca ikinci kamu sunucusu denenir (kullanım şartları doğrulanmadı).
OVERPASS_ADRESLERI = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"]
OSM_LISANS = "https://www.openstreetmap.org/copyright"
YARICAP_KM = 50
TURLER = {"agrarian": "Ziraat bayisi", "garden_centre": "Bahçe merkezi", "plant_nursery": "Fidanlık"}
# Çoğu bayi haritada "ziraat bayisi" diye işaretlenmemiş; adında bu sözcükler geçen dükkânlar da alınır.
AD_SOZCUKLERI = "zirai|ziraat|tar[ıi]m|tohum|fidan|fide|g[üu]bre|agro|ila[çc]"


def overpass_sorgusu(enlem: float, boylam: float, yaricap_km: int = YARICAP_KM) -> str:
    """Noktanın çevresindeki bayi/fidanlık kayıtlarını isteyen Overpass sorgusu (tek istek)."""
    cevre = f"(around:{yaricap_km * 1000},{enlem:.5f},{boylam:.5f})"
    return (f'[out:json][timeout:60];(nwr["shop"~"^(agrarian|garden_centre)$"]{cevre};'
            f'nwr["shop"]["name"~"{AD_SOZCUKLERI}",i]{cevre};'
            f'nwr["landuse"="plant_nursery"]["name"]{cevre};);out center tags;')


def sorgu_adresleri(enlem: float, boylam: float) -> list[str]:
    """Aynı sorgu, sırayla denenecek sunucular için."""
    sorgu = quote(overpass_sorgusu(enlem, boylam))
    return [f"{adres}?data={sorgu}" for adres in OVERPASS_ADRESLERI]


def uzaklik_km(enlem1: float, boylam1: float, enlem2: float, boylam2: float) -> float:
    """İki nokta arası kuş uçuşu uzaklık (km)."""
    r = 6371.0
    f1, f2 = math.radians(enlem1), math.radians(enlem2)
    df, dl = f2 - f1, math.radians(boylam2 - boylam1)
    a = math.sin(df / 2) ** 2 + math.cos(f1) * math.cos(f2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def _adres(etiketler: dict) -> str:
    parcalar = [etiketler.get("addr:street", ""), etiketler.get("addr:housenumber", ""),
                etiketler.get("addr:district", "") or etiketler.get("addr:city", "")]
    return " ".join(p for p in parcalar if p).strip()


def bayileri_coz(cevap: dict, enlem: float, boylam: float) -> list[dict]:
    """Overpass cevabını yakından uzağa sıralı listeye çevirir: ad, tür, uzaklık, telefon, adres, harita bağlantısı."""
    bayiler = []
    for oge in cevap.get("elements", []):
        etiket = oge.get("tags", {})
        nokta = oge.get("center", oge)
        if "lat" not in nokta:
            continue
        tur = TURLER.get(etiket.get("shop", "")) or TURLER.get(etiket.get("landuse", ""), "Tarım dükkânı")
        bayiler.append({
            "ad": etiket.get("name", "").strip() or f"Adı yazılmamış {tur.lower()}",
            "tur": tur,
            "uzaklik_km": round(uzaklik_km(enlem, boylam, nokta["lat"], nokta["lon"]), 1),
            "telefon": etiket.get("phone") or etiket.get("contact:phone") or "",
            "adres": _adres(etiket),
            "harita": f"https://www.openstreetmap.org/{oge['type']}/{oge['id']}",
        })
    return sorted(bayiler, key=lambda b: b["uzaklik_km"])


def harita_arama_adresi(arama: str, ilce: str, il: str) -> str:
    """Google Haritalar'da '<arama> <ilçe> <il>' araması (anahtar gerekmeyen resmî bağlantı biçimi)."""
    return f"https://www.google.com/maps/search/?api=1&query={quote_plus(f'{arama} {ilce} {il}')}"
