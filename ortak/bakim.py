"""Bakım rehberi: veri/bakim/*.md dosyalarını (ürün başına) okur; il → coğrafi bölge eşleştirmesi.

İçerik proje sahibinden gelir; Claude'un yazdığı taslaklar "kaynak: ÖRNEK VERİ" ile işaretlidir.
İlaç adı ve dozu yazılmaz (hastalık rehberindeki doz denetimi burada da uygulanır).
"""

from pathlib import Path

import pandas as pd

from ortak.rehber import YAZILACAK, _YORUM

KOK = Path(__file__).resolve().parent.parent / "veri"
BAKIM_KLASORU = KOK / "bakim"
IL_BOLGE_DOSYASI = KOK / "il_bolge.csv"
BOLUMLER = ["İklim ve toprak", "Sulama", "Gübreleme", "Budama", "Hasat"]
SIMGELER = {"İklim ve toprak": ":material/wb_sunny:", "Sulama": ":material/water_drop:",
            "Gübreleme": ":material/compost:", "Budama": ":material/content_cut:", "Hasat": ":material/agriculture:"}


def urun_dosyalari(klasor: Path | None = None) -> list[Path]:
    """Sitede görünecek ürün dosyaları ('_' ile başlayan şablonlar hariç)."""
    klasor = klasor or BAKIM_KLASORU
    return sorted(p for p in klasor.glob("*.md") if not p.name.startswith("_"))


def bakim_oku(yol: Path) -> dict:
    """Bir ürün dosyası → {'urun', 'kaynak', 'bolumler': {başlık: metin}, 'hatalar': [...]}."""
    metin = _YORUM.sub("", yol.read_text(encoding="utf-8"))
    sonuc = {"urun": yol.stem.capitalize(), "kaynak": "", "bolumler": {}, "hatalar": []}
    bolum = None
    for sira, satir in enumerate(metin.splitlines(), start=1):
        temiz = satir.strip()
        if temiz.startswith("# "):
            sonuc["urun"] = temiz[2:].strip()
        elif temiz.startswith("- kaynak:") and bolum is None:
            sonuc["kaynak"] = temiz.split(":", 1)[1].strip()
        elif temiz.startswith("## "):
            bolum = temiz[3:].strip()
            if bolum not in BOLUMLER:
                sonuc["hatalar"].append(f"{sira}. satır: '{bolum}' başlığı tanınmıyor")
                bolum = None
            else:
                sonuc["bolumler"][bolum] = ""
        elif bolum:
            sonuc["bolumler"][bolum] += satir + "\n"
    sonuc["bolumler"] = {b: m.strip() for b, m in sonuc["bolumler"].items() if m.strip() not in ("", YAZILACAK)}
    return sonuc


def il_bolgeleri(dosya: Path | None = None) -> dict[str, str]:
    """{il: coğrafi bölge} (81 il)."""
    tablo = pd.read_csv(dosya or IL_BOLGE_DOSYASI, encoding="utf-8")
    return dict(zip(tablo["il"], tablo["bolge"]))
