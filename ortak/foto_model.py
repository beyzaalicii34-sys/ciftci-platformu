"""Fotoğraf modelini yalnız numpy ile çalıştırır (onnxruntime Python 3.15'te yok).

Model dosyası (.npz) Colab'daki egitim/foto_model.ipynb ile üretilir: "yapi" (JSON metin) katman listesini,
öteki diziler ağırlıkları tutar. Pickle kullanılmaz (güvenli yükleme). Bu dosya deftere de aynen kopyalanır.
"""

import json

import numpy as np


def _dolgu(x: np.ndarray, p: int) -> np.ndarray:
    return np.pad(x, ((0, 0), (p, p), (p, p))) if p else x


def _parcalar(x: np.ndarray, k: int, adim: int, p: int):
    """Çekirdeğin her (i, j) konumu için kaydırılmış dilim: (C, Ho, Wo)."""
    xp = _dolgu(x, p)
    ho = (x.shape[1] + 2 * p - k) // adim + 1
    wo = (x.shape[2] + 2 * p - k) // adim + 1
    for i in range(k):
        for j in range(k):
            yield i, j, xp[:, i:i + adim * ho:adim, j:j + adim * wo:adim]


def evrisim(x: np.ndarray, w: np.ndarray, b: np.ndarray, adim: int = 1, dolgu: int = 0, grup: int = 1) -> np.ndarray:
    """2B evrişim (convolution). x: (C, H, W); w: (O, C/grup, k, k). Yalnız grup=1 ya da derinlemesine (grup=C)."""
    o, _, k, _ = w.shape
    if grup == 1:
        dilimler = [d for _, _, d in _parcalar(x, k, adim, dolgu)]
        c, ho, wo = dilimler[0].shape
        # (k*k, C, Ho, Wo) → (C, k, k, Ho*Wo): torch ağırlık sırası (O, C, kh, kw) ile aynı
        sutunlar = np.stack(dilimler).reshape(k, k, c, ho * wo).transpose(2, 0, 1, 3).reshape(c * k * k, ho * wo)
        cikti = (w.reshape(o, -1) @ sutunlar).reshape(o, ho, wo)
    elif grup == x.shape[0] == o:
        cikti = None
        for i, j, dilim in _parcalar(x, k, adim, dolgu):
            terim = w[:, 0, i, j, None, None] * dilim
            cikti = terim if cikti is None else cikti + terim
    else:
        raise ValueError(f"Desteklenmeyen grup sayısı: {grup}")
    return cikti + b[:, None, None]


def _etkinlestir(x: np.ndarray, akt: str | None) -> np.ndarray:
    if akt == "relu6":
        return np.clip(x, 0, 6)
    if akt is None:
        return x
    raise ValueError(f"Bilinmeyen etkinleştirme: {akt}")


def yapi_oku(agirliklar) -> dict:
    """npz içindeki "yapi" metnini sözlüğe çevirir."""
    return json.loads(str(agirliklar["yapi"]))


def calistir(yapi: dict, agirliklar, x: np.ndarray) -> np.ndarray:
    """Hazırlanmış resim (3, H, W) → sınıf puanları (logit). Katman türleri: conv, kaydet, ekle, ortalama, dogrusal."""
    x = x.astype(np.float32)
    saklanan = []
    for katman in yapi["katmanlar"]:
        tur = katman["tur"]
        if tur == "conv":
            ad = katman["ad"]
            x = evrisim(x, agirliklar[ad + "_w"], agirliklar[ad + "_b"], katman["adim"], katman["dolgu"], katman["grup"])
            x = _etkinlestir(x, katman.get("akt"))
        elif tur == "kaydet":
            saklanan.append(x)
        elif tur == "ekle":
            x = x + saklanan.pop()
        elif tur == "ortalama":
            x = x.mean(axis=(1, 2))
        elif tur == "dogrusal":
            ad = katman["ad"]
            x = agirliklar[ad + "_w"] @ x + agirliklar[ad + "_b"]
        else:
            raise ValueError(f"Bilinmeyen katman türü: {tur}")
    return x


def olasiliklar(puanlar: np.ndarray) -> np.ndarray:
    """Logit → olasılık (softmax)."""
    e = np.exp(puanlar - puanlar.max())
    return e / e.sum()
