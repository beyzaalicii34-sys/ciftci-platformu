"""Hal fiyatı sorguları: ürün listesi, fiyat serisi, aylık ortalama, son fiyat ve son bülten.

Ekrandan bağımsızdır; bir SQLite bağlantısı alır, pandas tablosu ya da sözlük döndürür.
"""

import sqlite3
from datetime import timedelta
from pathlib import Path

import pandas as pd

# Kaynak ortalama vermiyorsa (ör. Konya) orta değer (en düşük + en yüksek) ÷ 2 olarak hesaplanır.
# Veritabanında boş kalır; sayfa bunu "hesaplanmış" diye belirtir.
ORTALAMA_SQL = "COALESCE(ortalama, (en_dusuk + en_yuksek) / 2.0)"

AYLAR = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]


def kaynak_son_gunu(baglanti: sqlite3.Connection, kaynak: str) -> str | None:
    """Kaynağın veritabanındaki en son günü ('YYYY-AA-GG'); hiç satırı yoksa None."""
    return baglanti.execute("SELECT MAX(tarih) FROM fiyatlar WHERE kaynak = ?", (kaynak,)).fetchone()[0]


def urun_secenekleri(baglanti: sqlite3.Connection, kaynak: str) -> pd.DataFrame:
    """Her ürün+birim için: tür, son tarih ve son 30 gündeki kayıt sayısı (varsayılan seçim için)."""
    son_gun = kaynak_son_gunu(baglanti, kaynak)
    return pd.read_sql_query(
        """
        SELECT urun, birim, MAX(urun_turu) AS urun_turu, MAX(tarih) AS son_tarih,
               SUM(tarih >= date(:son, '-30 day')) AS son30
        FROM fiyatlar WHERE kaynak = :k
        GROUP BY urun, birim ORDER BY urun, birim
        """,
        baglanti, params={"k": kaynak, "son": son_gun},
    )


def fiyat_serisi(baglanti: sqlite3.Connection, kaynak: str, urun: str, birim: str) -> pd.DataFrame:
    """Günlük seri (tarih sırasıyla). Aynı gün birden çok kayıt varsa ortalaması alınır."""
    tablo = pd.read_sql_query(
        f"""
        SELECT tarih, AVG(en_dusuk) AS en_dusuk, AVG(en_yuksek) AS en_yuksek, AVG({ORTALAMA_SQL}) AS ortalama
        FROM fiyatlar WHERE kaynak = ? AND urun = ? AND birim = ?
        GROUP BY tarih ORDER BY tarih
        """,
        baglanti, params=[kaynak, urun, birim],
    )
    tablo["tarih"] = pd.to_datetime(tablo["tarih"])
    return tablo


def son_gunler(seri: pd.DataFrame, gun_sayisi: int | None) -> pd.DataFrame:
    """Serinin son günden geriye `gun_sayisi` günlük kısmı (None ise tamamı)."""
    if gun_sayisi is None or seri.empty:
        return seri
    sinir = seri["tarih"].max() - timedelta(days=gun_sayisi)
    return pd.DataFrame(seri.loc[seri["tarih"] >= sinir])


def topla(seri: pd.DataFrame, siklik: str | None) -> pd.DataFrame:
    """Uzun aralıklarda grafiği hafifletmek için haftalık ('W') ya da aylık ('MS') ortalamaya toplar."""
    if siklik is None or seri.empty:
        return seri
    return seri.set_index("tarih").resample(siklik).mean().dropna(how="all").reset_index()


def aylik_ortalama(seri: pd.DataFrame, yillar: list[int]) -> pd.DataFrame:
    """Seçilen yıllar için ay ay ortalama fiyat: yil, ay (1–12), ay_adi, ortalama."""
    if seri.empty:
        return pd.DataFrame(columns=["yil", "ay", "ay_adi", "ortalama"])
    tablo = seri.assign(yil=seri["tarih"].dt.year, ay=seri["tarih"].dt.month)
    tablo = tablo[tablo["yil"].isin(yillar)]
    aylik = pd.DataFrame(tablo.groupby(["yil", "ay"], as_index=False)["ortalama"].mean())
    aylik["ay_adi"] = [AYLAR[int(a) - 1] for a in aylik["ay"].tolist()]
    return aylik


def son_fiyat(seri: pd.DataFrame) -> dict | None:
    """Son günün fiyatı ve bir hafta öncesine (ya da ondan önceki en yakın güne) göre değişim yüzdesi."""
    if seri.empty:
        return None
    son = seri.iloc[-1]
    once = seri[seri["tarih"] <= son["tarih"] - timedelta(days=7)]
    onceki = float(once.iloc[-1]["ortalama"]) if not once.empty else None
    degisim = (float(son["ortalama"]) - onceki) / onceki * 100 if onceki else None
    return {
        "tarih": son["tarih"].date(),
        "ortalama": float(son["ortalama"]),
        "en_dusuk": float(son["en_dusuk"]),
        "en_yuksek": float(son["en_yuksek"]),
        "degisim_yuzde": degisim,
    }


def son_bulten(baglanti: sqlite3.Connection, kaynak: str) -> tuple[str | None, pd.DataFrame]:
    """En son bülten günü ve o günün bütün ürünleri."""
    gun = kaynak_son_gunu(baglanti, kaynak)
    tablo = pd.read_sql_query(
        f"""
        SELECT urun, urun_turu, birim, en_dusuk, en_yuksek, {ORTALAMA_SQL} AS ortalama
        FROM fiyatlar WHERE kaynak = ? AND tarih = ? ORDER BY urun_turu, urun
        """,
        baglanti, params=[kaynak, gun],
    )
    return gun, tablo


def hal_turleri(baglanti: sqlite3.Connection, kaynak: str, ad_basi: str, gun: int = 365) -> list[str]:
    """Adı `ad_basi` ile başlayan, kg ile satılan ve son `gun` gün içinde işlem görmüş hal ürünleri.

    ör. 'Domates' → ['Domates Beef', 'Domates Pembe', 'Domates Salkım', ...]
    """
    satirlar = baglanti.execute(
        """
        SELECT DISTINCT urun FROM fiyatlar
        WHERE kaynak = ? AND birim = 'kg' AND (urun = ? OR urun LIKE ? || ' %')
          AND tarih >= date((SELECT MAX(tarih) FROM fiyatlar WHERE kaynak = ?), ?)
        ORDER BY urun
        """,
        (kaynak, ad_basi, ad_basi, kaynak, f"-{gun} day"),
    ).fetchall()
    return [s[0] for s in satirlar]


def donem_ortalamasi(baglanti: sqlite3.Connection, kaynak: str, urun: str, birim: str = "kg",
                     gun: int = 30) -> dict | None:
    """Kaynağın son gününden geriye `gun` günlük ortalama fiyat; o dönemde kayıt yoksa None."""
    satir = baglanti.execute(
        f"""
        SELECT AVG({ORTALAMA_SQL}), MIN(tarih), MAX(tarih), COUNT(*) FROM fiyatlar
        WHERE kaynak = ? AND urun = ? AND birim = ?
          AND tarih >= date((SELECT MAX(tarih) FROM fiyatlar WHERE kaynak = ?), ?)
        """,
        (kaynak, urun, birim, kaynak, f"-{gun} day"),
    ).fetchone()
    if not satir or not satir[3]:
        return None
    return {"ortalama": float(satir[0]), "ilk": satir[1], "son": satir[2], "gun_sayisi": int(satir[3])}


TUFE_DOSYASI = Path(__file__).resolve().parent.parent / "veri" / "tufe.csv"
AY_TAM = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
          "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def tufe_oku(dosya: Path | None = None) -> pd.DataFrame | None:
    """Aylık genel TÜFE (yil, ay, endeks). Dosya yoksa None."""
    yol = dosya or TUFE_DOSYASI
    if not yol.exists():
        return None
    return pd.read_csv(yol, encoding="utf-8")


def reel_cevir(seri: pd.DataFrame, tufe: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    """Fiyatları en son TÜFE ayının fiyat düzeyine çevirir: fiyat × (son endeks ÷ o ayın endeksi).

    Son TÜFE ayından sonraki günler son endeksle, ilk TÜFE ayından önceki günler hesaplanamaz (atılır).
    Dönüş: (çevrilmiş seri, '... fiyatlarıyla' etiketi için 'Ekim 2026').
    """
    tufe = tufe.sort_values(by=["yil", "ay"])
    son = tufe.iloc[-1]
    hedef_endeks = float(son["endeks"])
    endeksler = {(int(y), int(a)): float(e) for y, a, e in zip(tufe["yil"], tufe["ay"], tufe["endeks"])}
    son_anahtar = (int(son["yil"]), int(son["ay"]))

    def carpan(tarih) -> float | None:
        anahtar = (tarih.year, tarih.month)
        if anahtar > son_anahtar:
            return 1.0  # son endeksten sonrası: zaten bugünün fiyat düzeyine en yakın
        endeks = endeksler.get(anahtar)
        return hedef_endeks / endeks if endeks else None

    carpanlar = pd.Series([carpan(t) for t in seri["tarih"]], index=seri.index, dtype="float64")
    sonuc = seri.loc[carpanlar.notna()].copy()
    for sutun in ("en_dusuk", "en_yuksek", "ortalama"):
        if sutun in sonuc.columns:
            sonuc[sutun] = sonuc[sutun] * carpanlar[carpanlar.notna()]
    return pd.DataFrame(sonuc), f"{AY_TAM[son_anahtar[1] - 1]} {son_anahtar[0]}"


def kaynak_bilgisi(baglanti: sqlite3.Connection, kaynak: str) -> dict:
    """Sayfanın altındaki kaynak notu için adres, lisans, kapsam ve güncelleme bilgisi."""
    imlec = baglanti.execute("SELECT * FROM kaynaklar WHERE kaynak = ?", (kaynak,))
    satir = imlec.fetchone()
    return dict(zip([s[0] for s in imlec.description], satir)) if satir else {}
