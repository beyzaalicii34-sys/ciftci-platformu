"""Yasaklı aktif madde listesini okur ve Türkçe okunuşa uyumlu arar ('asefat' → 'Acephate')."""

import difflib
import re
from pathlib import Path

import pandas as pd

CSV_YOLU = Path(__file__).resolve().parent.parent / "veri" / "yasakli_aktif_maddeler.csv"
KAYNAK_ADI = "T.C. Tarım ve Orman Bakanlığı, Bitki Koruma Ürünleri Daire Başkanlığı — Yasaklı Aktif Madde Listesi"
KAYNAK_ADRESI = "https://bku.tarimorman.gov.tr/AktifMadde/YasakliKisitliExcelFileList"
DOSYA_TARIHI = "21.09.2026"
BKU_ADRESI = "https://bku.tarimorman.gov.tr/"
ANDROID_ADRESI = "https://play.google.com/store/apps/details?id=tr.gov.tarim.bku"
IOS_ADRESI = "https://itunes.apple.com/us/app/bitki-koruma-urunleri/id1106805282?mt=8"

_TR = str.maketrans("çğıöşüâîûÇĞIİÖŞÜ", "cgiosuaiucgiiosu")
_SESLER = [("ph", "f"), ("th", "t"), ("ch", "k"), ("ck", "k"), ("qu", "k"), ("x", "ks"), ("y", "i"), ("w", "v")]


def sadelestir(metin: str) -> str:
    """Adı okunuşa göre sadeleştirir: Türkçe harf → ASCII, ph→f, ce/ci→se/si, çift harf → tek, sondaki 'e' atılır."""
    m = metin.translate(_TR).lower()
    for eski, yeni in _SESLER:
        m = m.replace(eski, yeni)
    m = re.sub(r"c(?=[ei])", "s", m).replace("c", "k")
    m = re.sub(r"(.)\1", r"\1", m)
    m = re.sub(r"e\b", "", m)
    return re.sub(r"[^a-z0-9]", "", m)


def oku(yol: Path = CSV_YOLU) -> pd.DataFrame:
    return pd.read_csv(yol, dtype=str, keep_default_na=False)


def ara(tablo: pd.DataFrame, sorgu: str) -> tuple[pd.DataFrame, list[str]]:
    """(eşleşen satırlar, öneriler). Eşleşme yoksa benzer adlar öneri olarak döner."""
    aranan = sadelestir(sorgu)
    if len(aranan) < 3:
        return tablo.head(0), []
    sade = tablo["aktif_madde"].map(sadelestir)
    bulunan = pd.DataFrame(tablo[sade.str.contains(aranan, regex=False)])
    if not bulunan.empty:
        return bulunan, []
    adlar = dict(zip(sade, tablo["aktif_madde"]))
    return bulunan, [adlar[a] for a in difflib.get_close_matches(aranan, list(adlar), n=3, cutoff=0.7)]
