"""Fotoğraftan olası hastalık: fotoğrafı hazırlar, modeli çalıştırır, sonuçları Türkçe adlarla döndürür.

Model: veri/islenmis/foto_model.npz (egitim/foto_model.ipynb üretir, git'e girmez). Sınıf adları: veri/foto_siniflar.csv.
Fotoğraf hiçbir yere kaydedilmez ya da gönderilmez. Sonuç kesin teşhis değildir.
"""

import io
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageOps

from ortak import foto_model
from ortak.urun_adlari import anahtar

KOK = Path(__file__).resolve().parent.parent
MODEL_DOSYASI = KOK / "veri" / "islenmis" / "foto_model.npz"
SINIF_DOSYASI = KOK / "veri" / "foto_siniflar.csv"

# Yayın şartı: proje sahibi tarla fotoğraflarındaki doğruluğu (egitim/dogruluk_olc.py) yeterli bulunca True yapılır.
YAYINDA = False
EN_BUYUK_DOSYA = 15 * 1024 * 1024  # bayt
EN_COK_PIKSEL = 40_000_000  # aşırı büyük (bozuk/kötü niyetli) resimleri reddet
ORTALAMA = np.array([0.485, 0.456, 0.406], dtype=np.float32)  # ImageNet; eğitimdekiyle aynı olmalı
SAPMA = np.array([0.229, 0.224, 0.225], dtype=np.float32)
GUVEN_ESIGI = 0.5  # en iyi sonuç bunun altındaysa "emin değil" uyarısı


class FotografHatasi(ValueError):
    """Fotoğraf açılamadı ya da çok büyük."""


def siniflari_oku(dosya: Path | None = None) -> pd.DataFrame:
    """Sınıf anahtarı → ürün, Türkçe durum adı (sinif, urun, durum, kontrol)."""
    return pd.read_csv(dosya or SINIF_DOSYASI, encoding="utf-8")


def model_yukle(dosya: Path | None = None) -> tuple[dict, dict]:
    """Modeli yükler ve içindeki örnekle kendini sınar. Dönüş: (yapi, agirliklar)."""
    with np.load(dosya or MODEL_DOSYASI, allow_pickle=False) as npz:
        agirliklar = {ad: npz[ad] for ad in npz.files}
    yapi = foto_model.yapi_oku(agirliklar)
    if "ornek_girdi" in agirliklar:
        beklenen = agirliklar["ornek_cikti"]
        bulunan = foto_model.calistir(yapi, agirliklar, agirliklar["ornek_girdi"])
        if not np.allclose(bulunan, beklenen, atol=1e-2, rtol=1e-3):
            raise ValueError("Model dosyası bu kodla aynı sonucu vermiyor (sürüm uyumsuz).")
    return yapi, agirliklar


def hazir_mi(dosya: Path | None = None) -> bool:
    """Bölüm sitede gösterilsin mi: yayında işaretli ve model dosyası var."""
    return YAYINDA and (dosya or MODEL_DOSYASI).exists()


def fotografi_hazirla(veri: bytes, boyut: int = 224) -> np.ndarray:
    """Fotoğraf baytları → (3, boyut, boyut) dizi. Kısa kenar boyut*256/224'e küçültülür, ortası kesilir."""
    if len(veri) > EN_BUYUK_DOSYA:
        raise FotografHatasi("Fotoğraf çok büyük (en çok 15 MB).")
    try:
        resim = Image.open(io.BytesIO(veri))
        if resim.width * resim.height > EN_COK_PIKSEL:
            raise FotografHatasi("Fotoğraf çok büyük.")
        resim = ImageOps.exif_transpose(resim).convert("RGB")  # telefonun döndürme bilgisini uygula
    except FotografHatasi:
        raise
    except Exception as hata:  # bozuk ya da resim olmayan dosya
        raise FotografHatasi("Fotoğraf açılamadı. JPG ya da PNG bir fotoğraf seçin.") from hata
    kisa = round(boyut * 256 / 224)
    oran = kisa / min(resim.size)
    resim = resim.resize((max(kisa, round(resim.width * oran)), max(kisa, round(resim.height * oran))),
                         Image.Resampling.BILINEAR)
    sol, ust = (resim.width - boyut) // 2, (resim.height - boyut) // 2
    resim = resim.crop((sol, ust, sol + boyut, ust + boyut))
    dizi = np.asarray(resim, dtype=np.float32) / 255.0
    return ((dizi - ORTALAMA) / SAPMA).transpose(2, 0, 1)


def urun_siniflari(yapi: dict, siniflar: pd.DataFrame, urun: str) -> list[int]:
    """Modelin sınıf listesinde bu ürüne ait olanların sıra numaraları."""
    bu_urun = set(siniflar.loc[siniflar["urun"].map(anahtar) == anahtar(urun), "sinif"])
    return [i for i, s in enumerate(yapi["siniflar"]) if s in bu_urun]


def olasi_sonuclar(puanlar: np.ndarray, yapi: dict, siniflar: pd.DataFrame, urun: str, en_fazla: int = 3) -> list[dict]:
    """Seçilen ürünün sınıfları arasında en olası durumlar: [{'sinif', 'durum', 'olasilik'}], büyükten küçüğe.

    Çiftçi ürünü zaten seçtiği için öteki ürünlerin sınıfları dışarıda bırakılır, olasılıklar yeniden dağıtılır.
    """
    sira = urun_siniflari(yapi, siniflar, urun)
    if not sira:
        return []
    olasilik = foto_model.olasiliklar(puanlar[sira])
    adlar = dict(zip(siniflar["sinif"], siniflar["durum"]))
    sonuclar = [{"sinif": yapi["siniflar"][i], "durum": adlar.get(yapi["siniflar"][i], yapi["siniflar"][i]),
                 "olasilik": float(p)} for i, p in zip(sira, olasilik)]
    sonuclar.sort(key=lambda s: -s["olasilik"])
    return sonuclar[:en_fazla]


def fotograftan_teshis(veri: bytes, yapi: dict, agirliklar: dict, siniflar: pd.DataFrame, urun: str) -> list[dict]:
    """Fotoğraf baytları → olası sonuçlar (bkz. olasi_sonuclar)."""
    girdi = fotografi_hazirla(veri, yapi.get("girdi", 224))
    return olasi_sonuclar(foto_model.calistir(yapi, agirliklar, girdi), yapi, siniflar, urun)
