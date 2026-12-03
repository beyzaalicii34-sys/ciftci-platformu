"""Çiftçi sohbeti: veri/sohbet_gruplari.csv'deki WhatsApp/Telegram grup bağlantılarını okur ve denetler.

Site kişisel veri toplamaz; sohbet dış gruplarda olur. Yalnız resmî davet adresleri kabul edilir (sahte/zararlı bağlantıya karşı).
"""

from pathlib import Path

import pandas as pd

GRUP_DOSYASI = Path(__file__).resolve().parent.parent / "veri" / "sohbet_gruplari.csv"
IZINLI_ONEKLER = {
    "whatsapp": ("https://chat.whatsapp.com/",),
    "telegram": ("https://t.me/", "https://telegram.me/"),
}
TUR_SIRASI = ["Genel", "Bölge", "Ürün"]


def gecerli_baglanti(platform: str, adres: str) -> bool:
    """Adres o platformun resmî davet adresiyle mi başlıyor ve içinde boşluk/tırnak yok mu?"""
    adres = (adres or "").strip()
    if not adres or any(k in adres for k in ' "\'<>'):
        return False
    return adres.startswith(IZINLI_ONEKLER.get(platform, ())) and len(adres) > len(IZINLI_ONEKLER[platform][0])


def gruplari_oku(dosya: Path = GRUP_DOSYASI) -> list[dict]:
    """Grupları okur; geçersiz bağlantıları boş sayar. Her grup: konu, tur, aciklama, whatsapp, telegram."""
    tablo = pd.read_csv(dosya, encoding="utf-8", dtype=str, keep_default_na=False)
    gruplar = []
    for satir in tablo.to_dict("records"):
        grup = {"konu": satir["konu"].strip(), "tur": satir["tur"].strip(), "aciklama": satir["aciklama"].strip()}
        for platform in IZINLI_ONEKLER:
            adres = satir.get(platform, "").strip()
            grup[platform] = adres if gecerli_baglanti(platform, adres) else ""
        gruplar.append(grup)
    return sorted(gruplar, key=lambda g: TUR_SIRASI.index(g["tur"]) if g["tur"] in TUR_SIRASI else len(TUR_SIRASI))


def acik_grup_var_mi(gruplar: list[dict]) -> bool:
    return any(g["whatsapp"] or g["telegram"] for g in gruplar)
