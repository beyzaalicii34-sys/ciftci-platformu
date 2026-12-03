"""Hastalık-zararlı rehberi: veri/rehber/*.md dosyalarını okur, bölümlere ayırır, doz gibi görünen ifadeleri bulur.

İçerik proje sahibinden gelir. Kural: ilaç adı ve dozu yazılmaz. Doz denetimi bu kuralın
yanlışlıkla delinmesini yakalamak içindir (ticari ilaç adlarını otomatik yakalamak mümkün değil).
"""

import re
from pathlib import Path

REHBER_KLASORU = Path(__file__).resolve().parent.parent / "veri" / "rehber"
ZORUNLU_BOLUMLER = ["Belirtiler", "Kültürel önlemler", "Biyolojik mücadele", "Ne zaman uzmana gidilmeli"]
BOLUMLER = ZORUNLU_BOLUMLER + ["Benzer görünen sorunlar"]
YAZILACAK = "[buraya yazılacak]"
ILAC_UYARISI = ("Bu rehberde **ilaç adı ve dozu verilmez.** İlaçlı mücadele gerekiyorsa ruhsatlı bir ürün için "
                "**ziraat mühendisine veya bayiye danışın.**")

_YORUM = re.compile(r"<!--.*?-->", re.S)
_DOZ_KALIPLARI = [
    re.compile(r"\d+(?:[.,]\d+)?\s*(?:ml|cc|g|gr|gram|kg|l|lt|litre)\s*/\s*(?:da|dekar|ha|hektar|ağaç|bitki)\b", re.I),
    re.compile(r"\d+(?:[.,]\d+)?\s*(?:ml|cc|g|gr|gram)\s*/\s*\d*\s*(?:l|lt|litre)\b", re.I),
    re.compile(r"%\s*\d+(?:[.,]\d+)?\s*(?:EC|WP|SC|WG|SL|EW|ME|OD|DF|GR)\b"),
    re.compile(r"\d+(?:[.,]\d+)?\s*(?:ml|cc|g|gr)\s+(?:ilaç|preparat)", re.I),
]


def bos_mu(metin: str) -> bool:
    """Bölüm yazılmamış mı? (boş ya da yalnızca '[buraya yazılacak]')"""
    return metin.strip() in ("", YAZILACAK)


def doz_bul(metin: str) -> list[str]:
    """Metinde doz gibi görünen ifadeler (ör. '50 ml/da', '%25 EC')."""
    return [m.group(0) for kalip in _DOZ_KALIPLARI for m in kalip.finditer(metin)]


def tur_simgesi(tur: str) -> str:
    kucuk = tur.lower()
    if "hastal" in kucuk:
        return "🍄"
    if "zararl" in kucuk:
        return "🐛"
    if "ot" in kucuk.split():
        return "🌿"
    return "•"


def rehberi_oku(yol: Path) -> tuple[str, list[dict], list[str]]:
    """Bir ürün dosyası → (ürün adı, kayıtlar, hatalar).

    Kayıt: {'ad', 'tur', 'kaynak', 'belirtiler': [teşhis kodları], 'bolumler': {bölüm adı: metin}}. Tanınmayan başlıklar hata olarak listelenir.
    """
    metin = _YORUM.sub("", yol.read_text(encoding="utf-8"))
    urun, kayitlar, hatalar = yol.stem.capitalize(), [], []
    kayit, bolum = None, None
    for sira, satir in enumerate(metin.splitlines(), start=1):
        temiz = satir.strip()
        if temiz.startswith("# "):
            urun = temiz[2:].strip()
        elif temiz.startswith("## "):
            kayit = {"ad": temiz[3:].strip(), "tur": "", "kaynak": "", "belirtiler": [], "bolumler": {}}
            kayitlar.append(kayit)
            bolum = None
        elif temiz.startswith("### "):
            ad = temiz[4:].strip()
            if kayit is None:
                hatalar.append(f"{yol.name} {sira}. satır: '{ad}' bölümü bir hastalık/zararlı başlığının (##) altında değil")
                bolum = None
            elif ad not in BOLUMLER:
                hatalar.append(f"{yol.name} {sira}. satır: '{ad}' başlığı tanınmıyor "
                               f"(olması gerekenler: {', '.join(BOLUMLER)})")
                bolum = None
            else:
                bolum = ad
                kayit["bolumler"][bolum] = ""
        elif kayit is not None and bolum is None and re.match(r"-\s*t[üu]r\s*:", temiz, re.I):
            kayit["tur"] = temiz.split(":", 1)[1].strip()
        elif kayit is not None and bolum is None and re.match(r"-\s*belirtiler\s*:", temiz, re.I):
            kayit["belirtiler"] = [k.strip() for k in temiz.split(":", 1)[1].split(",") if k.strip()]
        elif kayit is not None and bolum is None and re.match(r"-\s*kaynak\s*:", temiz, re.I):
            kayit["kaynak"] = temiz.split(":", 1)[1].strip()
        elif kayit is not None and bolum is not None:
            kayit["bolumler"][bolum] += satir + "\n"
    for kayit in kayitlar:
        kayit["bolumler"] = {ad: icerik.strip() for ad, icerik in kayit["bolumler"].items()}
    return urun, kayitlar, hatalar


def urun_dosyalari(klasor: Path | None = None) -> dict[str, Path]:
    """{ürün adı: dosya}. '_' ile başlayan dosyalar (şablon) alınmaz."""
    klasor = klasor or REHBER_KLASORU
    if not klasor.exists():
        return {}
    sonuc = {}
    for yol in sorted(klasor.glob("*.md")):
        if not yol.name.startswith("_"):
            sonuc[rehberi_oku(yol)[0]] = yol
    return sonuc


def kayit_dozlari(kayit: dict) -> list[str]:
    """Bir kaydın bütün bölümlerinde doz gibi görünen ifadeler."""
    return [doz for icerik in kayit["bolumler"].values() for doz in doz_bul(icerik)]
