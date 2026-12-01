"""GeoNames Türkiye dosyasından (TR.zip) il ve ilçe merkezlerinin listesini üretir → veri/konumlar.csv

İNTERNETE BAĞLANMAZ. download.geonames.org robots.txt otomatik indirmeyi yasakladığı için TR.zip
proje sahibi tarafından tarayıcıyla elle indirilip veri/ham/ klasörüne konur:
    https://download.geonames.org/export/dump/TR.zip
Lisans: CC BY 4.0 (GeoNames, https://www.geonames.org/) — kaynak gösterilmeli.
Çalıştırma: python -m cekiciler.konumlar
"""

import csv
import io
import re
import zipfile
from pathlib import Path

import pandas as pd

PROJE_KOKU = Path(__file__).resolve().parent.parent
ZIP_YOLU = PROJE_KOKU / "veri" / "ham" / "TR.zip"
CIKTI = PROJE_KOKU / "veri" / "konumlar.csv"

# GeoNames 'geoname' tablosunun sütun sırası (readme.txt)
SUTUNLAR = ["geonameid", "name", "asciiname", "alternatenames", "latitude", "longitude", "feature_class",
            "feature_code", "country_code", "cc2", "admin1", "admin2", "admin3", "admin4", "population",
            "elevation", "dem", "timezone", "modification_date"]
_EKLER = re.compile(r"\s+(İli|Ili|Province|İlçesi|Ilçesi|District)$", re.IGNORECASE)


def ad_temizle(ad: str) -> str:
    """'Ödemiş İlçesi' → 'Ödemiş', 'İzmir Province' → 'İzmir'."""
    return _EKLER.sub("", ad.strip())


def satirlari_oku(zip_yolu: Path) -> list[dict]:
    """TR.zip içindeki TR.txt'den yalnızca il (ADM1) ve ilçe (ADM2) satırlarını okur."""
    with zipfile.ZipFile(zip_yolu) as arsiv, arsiv.open("TR.txt") as dosya:
        okuyucu = csv.reader(io.TextIOWrapper(dosya, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE)
        return [dict(zip(SUTUNLAR, s)) for s in okuyucu
                if len(s) == len(SUTUNLAR) and s[7] in ("ADM1", "ADM2") and s[8] == "TR"]


def konum_tablosu(satirlar: list[dict]) -> pd.DataFrame:
    """İlçeleri illerine bağlar: il, ilce, enlem, boylam (ilçe merkezinin noktası)."""
    iller = {s["admin1"]: ad_temizle(s["name"]) for s in satirlar if s["feature_code"] == "ADM1"}
    kayitlar = [
        {"il": iller[s["admin1"]], "ilce": ad_temizle(s["name"]),
         "enlem": round(float(s["latitude"]), 4), "boylam": round(float(s["longitude"]), 4)}
        for s in satirlar if s["feature_code"] == "ADM2" and s["admin1"] in iller
    ]
    tablo = pd.DataFrame(kayitlar, columns=["il", "ilce", "enlem", "boylam"])
    return tablo.drop_duplicates(subset=["il", "ilce"]).sort_values(by=["il", "ilce"]).reset_index(drop=True)


def ana() -> None:
    if not ZIP_YOLU.exists():
        print(f"Dosya yok: {ZIP_YOLU}\nTarayıcıyla indirin: https://download.geonames.org/export/dump/TR.zip")
        return
    tablo = konum_tablosu(satirlari_oku(ZIP_YOLU))
    tablo.to_csv(CIKTI, index=False, encoding="utf-8", lineterminator="\n")
    print(f"{CIKTI.name}: {tablo['il'].nunique()} il, {len(tablo)} ilçe")


if __name__ == "__main__":
    ana()
