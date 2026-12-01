"""Ekim–hasat takvimi: veri/takvim.csv'yi okur ve kontrol eder, 'bu ay' işlerini bulur, yıllık ızgarayı çizer.

İçerik proje sahibinden gelir. Hatalı satırlar sayfayı çökertmez; hangi satırın neden okunamadığı listelenir.
"""

from html import escape
from pathlib import Path

import pandas as pd

from ortak.tasarim import ANA_YESIL, SERI_RENKLERI

TAKVIM_DOSYASI = Path(__file__).resolve().parent.parent / "veri" / "takvim.csv"
BOLGELER = ["Marmara", "Ege", "Akdeniz", "İç Anadolu", "Karadeniz", "Doğu Anadolu", "Güneydoğu Anadolu"]
AY_KISA = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
AY_UZUN = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
           "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
ISLEM_RENGI = {"Ekim": ANA_YESIL, "Fide dikimi": SERI_RENKLERI[1], "Hasat": SERI_RENKLERI[2]}
ISLEM_SIMGESI = {"Ekim": "🌱", "Fide dikimi": "🌿", "Hasat": "🧺"}
DIGER_RENK, DIGER_SIMGE = "#6B706A", "•"


def _ay(deger) -> int | None:
    """'10', 10, 10.0 → 10; 1–12 dışı ya da sayı değilse None."""
    try:
        ay = int(float(deger))
    except (TypeError, ValueError):
        return None
    return ay if 1 <= ay <= 12 and float(deger) == ay else None


def takvimi_oku(dosya: Path | None = None) -> tuple[pd.DataFrame, list[str]]:
    """Geçerli satırlar ve okunamayan satırlar için açıklamalar ('3. satır: ...')."""
    ham = pd.read_csv(dosya or TAKVIM_DOSYASI, encoding="utf-8", dtype=str).fillna("")
    gecerli, hatalar = [], []
    for sira, satir in enumerate(ham.to_dict("records"), start=2):  # 1. satır başlık
        sorunlar = []
        if not satir["urun"].strip():
            sorunlar.append("ürün adı boş")
        if satir["bolge"].strip() not in BOLGELER:
            sorunlar.append(f"bölge '{satir['bolge']}' tanınmıyor")
        if not satir["islem"].strip():
            sorunlar.append("işlem boş")
        bas, bit = _ay(satir["baslangic_ay"]), _ay(satir["bitis_ay"])
        if bas is None or bit is None:
            sorunlar.append("aylar 1 ile 12 arası tam sayı olmalı")
        if sorunlar:
            hatalar.append(f"{sira}. satır: " + ", ".join(sorunlar))
            continue
        gecerli.append({**{k: str(v).strip() for k, v in satir.items()}, "baslangic_ay": bas, "bitis_ay": bit})
    sutunlar = ["urun", "tur", "bolge", "islem", "baslangic_ay", "bitis_ay", "not", "kaynak"]
    return pd.DataFrame(gecerli, columns=sutunlar), hatalar


def aylar(baslangic: int, bitis: int) -> list[int]:
    """Dönemin ayları; yılı aşabilir: (11, 2) → [11, 12, 1, 2]."""
    if baslangic <= bitis:
        return list(range(baslangic, bitis + 1))
    return list(range(baslangic, 13)) + list(range(1, bitis + 1))


def donem_metni(baslangic: int, bitis: int) -> str:
    """(11, 2) → 'Kasım–Şubat'; (6, 6) → 'Haziran'."""
    if baslangic == bitis:
        return AY_UZUN[baslangic - 1]
    return f"{AY_UZUN[baslangic - 1]}–{AY_UZUN[bitis - 1]}"


def satir_adi(satir: dict) -> str:
    """'Buğday (Kışlık)' ya da 'Pamuk'."""
    return f"{satir['urun']} ({satir['tur']})" if satir.get("tur") else satir["urun"]


def bu_ay_isleri(tablo: pd.DataFrame, bolge: str, ay: int) -> list[dict]:
    """Seçilen bölgede, verilen ayda yapılan işler (işlem ve ürün sırasıyla)."""
    satirlar = [s for s in tablo.to_dict("records")
                if s["bolge"] == bolge and ay in aylar(s["baslangic_ay"], s["bitis_ay"])]
    return sorted(satirlar, key=lambda s: (s["islem"], s["urun"]))


_IZGARA_CSS = f"""
<style>
.ct-izgara {{ display:grid; grid-template-columns: minmax(96px, 1.7fr) repeat(12, minmax(0, 1fr));
             gap:3px; align-items:center; font-size:13px; }}
.ct-ay {{ font-size:10px; color:#5B615A; text-align:center; }}
.ct-ay.ct-simdi {{ color:#202420; font-weight:700; }}
.ct-ad {{ white-space:nowrap; overflow:hidden; text-overflow:ellipsis; padding-right:4px; }}
.ct-ad small {{ display:block; font-size:11px; color:#5B615A; }}
.ct-hucre {{ height:20px; border-radius:3px; background:#EFEFEA; }}
.ct-hucre.ct-simdi {{ outline:2px solid #202420; outline-offset:-2px; }}
.ct-lejant {{ display:flex; flex-wrap:wrap; gap:12px; margin-top:10px; font-size:12px; color:#5B615A; }}
.ct-lejant span::before {{ content:""; display:inline-block; width:12px; height:12px; border-radius:2px;
                          margin-right:5px; vertical-align:-2px; background:var(--renk); }}
.ct-lejant .ct-bu-ay::before {{ background:transparent; outline:2px solid #202420; outline-offset:-2px; }}
</style>
"""


def izgara_html(tablo: pd.DataFrame, simdiki_ay: int) -> str:
    """Yıllık takvim ızgarası: her satır ürün + işlem, 12 ay kutusu; işin olduğu aylar renkli, bu ay çerçeveli."""
    parcalar = [_IZGARA_CSS, '<div class="ct-izgara"><div></div>']
    for ay in range(1, 13):
        sinif = "ct-ay ct-simdi" if ay == simdiki_ay else "ct-ay"
        parcalar.append(f'<div class="{sinif}">{AY_KISA[ay - 1]}</div>')
    for satir in tablo.sort_values(by=["urun", "tur", "baslangic_ay"]).to_dict("records"):
        renk = ISLEM_RENGI.get(satir["islem"], DIGER_RENK)
        etkin = set(aylar(satir["baslangic_ay"], satir["bitis_ay"]))
        parcalar.append(f'<div class="ct-ad" title="{escape(satir_adi(satir))}">{escape(satir_adi(satir))}'
                        f'<small>{escape(satir["islem"])}</small></div>')
        for ay in range(1, 13):
            sinif = "ct-hucre ct-simdi" if ay == simdiki_ay else "ct-hucre"
            stil = f' style="background:{renk}"' if ay in etkin else ""
            parcalar.append(f'<div class="{sinif}"{stil}></div>')
    parcalar.append("</div>")
    islemler = list(dict.fromkeys(tablo["islem"]))
    parcalar.append('<div class="ct-lejant">' + "".join(
        f'<span style="--renk:{ISLEM_RENGI.get(i, DIGER_RENK)}">{escape(i)}</span>' for i in islemler
    ) + '<span class="ct-bu-ay">Bu ay</span></div>')
    return "".join(parcalar)
