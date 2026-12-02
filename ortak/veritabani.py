"""SQLite veritabanı: bağlantı, tabloların kurulumu ve ortak `fiyatlar` / `kaynaklar` tablolarına yazma.

Veritabanı dosyası: veri/islenmis/ciftci.db (git'e girmez).
"""

import sqlite3
from pathlib import Path

import pandas as pd

VT_YOLU = Path(__file__).resolve().parent.parent / "veri" / "islenmis" / "ciftci.db"

FIYAT_SUTUNLARI = [
    "il", "kaynak", "tarih", "urun", "urun_turu", "birim",
    "en_dusuk", "en_yuksek", "ortalama", "ham_urun",
]

_TABLOLAR = """
CREATE TABLE IF NOT EXISTS fiyatlar (
    il         TEXT NOT NULL,
    kaynak     TEXT NOT NULL,
    tarih      TEXT NOT NULL,          -- YYYY-AA-GG
    urun       TEXT NOT NULL,          -- standart, ekranda görünen ad
    urun_turu  TEXT NOT NULL,          -- Sebze / Meyve / İthal
    birim      TEXT NOT NULL,          -- kg / adet / bağ / koli
    en_dusuk   REAL,
    en_yuksek  REAL,
    ortalama   REAL,
    ham_urun   TEXT NOT NULL,          -- kaynaktaki orijinal ad (geri izlemek için)
    PRIMARY KEY (il, kaynak, tarih, urun_turu, ham_urun, birim)
);
CREATE INDEX IF NOT EXISTS ix_fiyatlar_urun_tarih ON fiyatlar (urun, tarih);

CREATE TABLE IF NOT EXISTS kaynaklar (
    kaynak             TEXT PRIMARY KEY,
    ad                 TEXT NOT NULL,
    adres              TEXT NOT NULL,
    lisans             TEXT NOT NULL,
    lisans_adresi      TEXT,
    kapsam             TEXT,
    son_cekilme        TEXT,           -- bizim en son indirdiğimiz zaman
    kaynak_guncelleme  TEXT            -- kaynağın kendi son güncelleme tarihi (biliniyorsa)
);
"""


BEKLEME_SN = 30  # başka bir program yazarken hata vermeden önce en fazla bu kadar bekle


def baglan(yol: Path | None = None) -> sqlite3.Connection:
    """YAZMA bağlantısı (çekiciler için): veritabanını açar, yoksa oluşturur, tabloları hazırlar.

    WAL modu: biri yazarken diğerleri okumaya devam edebilir (site, çekici çalışırken de açık kalır).
    """
    yol = yol or VT_YOLU  # çağrı anında okunur; testler VT_YOLU'nu geçici bir dosyaya çevirebilir
    yol.parent.mkdir(parents=True, exist_ok=True)
    baglanti = sqlite3.connect(yol, timeout=BEKLEME_SN)
    baglanti.execute("PRAGMA journal_mode=WAL")
    baglanti.executescript(_TABLOLAR)
    return baglanti


def oku_baglan(yol: Path | None = None) -> sqlite3.Connection:
    """OKUMA bağlantısı (site sayfaları için): hiçbir şey yazmaz, dosya yoksa oluşturmaz."""
    yol = yol or VT_YOLU
    if not yol.exists():
        raise FileNotFoundError(yol)
    return sqlite3.connect(f"{yol.resolve().as_uri()}?mode=ro", uri=True, timeout=BEKLEME_SN)


EKLE_SQL = (f"INSERT OR REPLACE INTO fiyatlar ({', '.join(FIYAT_SUTUNLARI)}) "
            f"VALUES ({', '.join('?' for _ in FIYAT_SUTUNLARI)})")


def fiyatlari_yaz(baglanti: sqlite3.Connection, tablo: pd.DataFrame) -> int:
    """Fiyat satırlarını yazar; aynı satır zaten varsa üzerine yazar (çoğalmaz). Yazılan satır sayısını döndürür."""
    with baglanti:
        imlec = baglanti.executemany(EKLE_SQL, list(tablo[FIYAT_SUTUNLARI].itertuples(index=False, name=None)))
    return imlec.rowcount


def kaynagi_yeniden_yaz(baglanti: sqlite3.Connection, kaynak: str, tablo: pd.DataFrame) -> int:
    """Kaynağın eski satırlarını silip yenilerini TEK işlemde yazar: yazma yarıda kalırsa eski veri olduğu gibi kalır."""
    with baglanti:
        baglanti.execute("DELETE FROM fiyatlar WHERE kaynak = ?", (kaynak,))
        imlec = baglanti.executemany(EKLE_SQL, list(tablo[FIYAT_SUTUNLARI].itertuples(index=False, name=None)))
    return imlec.rowcount


def kaynak_yaz(baglanti: sqlite3.Connection, bilgi: dict) -> None:
    """Bir veri kaynağının adres, lisans ve güncelleme bilgisini kaydeder."""
    alanlar = ["kaynak", "ad", "adres", "lisans", "lisans_adresi", "kapsam", "son_cekilme", "kaynak_guncelleme"]
    with baglanti:
        baglanti.execute(
            f"INSERT OR REPLACE INTO kaynaklar ({', '.join(alanlar)}) VALUES ({', '.join('?' for _ in alanlar)})",
            [bilgi.get(alan) for alan in alanlar],
        )
