"""Bakanlığın yasaklı aktif madde Excel'ini küçük bir CSV'ye çevirir → veri/yasakli_aktif_maddeler.csv

Kaynak: https://bku.tarimorman.gov.tr/AktifMadde/YasakliKisitliExcelFileList (Excel'i veri/ham/'a indirin)
Çalıştırma: python -m cekiciler.yasakli_aktif
"""

from datetime import date, datetime
from pathlib import Path

import openpyxl
import pandas as pd

PROJE_KOKU = Path(__file__).resolve().parent.parent
EXCEL_YOLU = PROJE_KOKU / "veri" / "ham" / "yasakli_aktif_maddeler.xlsx"
CIKTI = PROJE_KOKU / "veri" / "yasakli_aktif_maddeler.csv"
SUTUNLAR = ["aktif_madde", "ithalat_sonu", "imalat_sonu", "kullanim_sonu"]


def tarih_metni(deger) -> str:
    """Excel hücresini olduğu gibi metne çevirir: tarih → '31.12.2010', yıl → '1979', yazı → aynen."""
    if isinstance(deger, (datetime, date)):
        return deger.strftime("%d.%m.%Y")
    if deger is None:
        return ""
    return str(deger).strip()


def tabloyu_oku(yol: Path) -> pd.DataFrame:
    """İlk sayfadaki satırları okur (başlık satırı atlanır, adı boş satırlar atılır)."""
    sayfa = openpyxl.load_workbook(yol, read_only=True).worksheets[0]
    satirlar = [
        [str(s[1]).strip()] + [tarih_metni(d) for d in s[2:5]]
        for s in list(sayfa.iter_rows(values_only=True))[1:]
        if s[1] and str(s[1]).strip()
    ]
    return pd.DataFrame(satirlar, columns=SUTUNLAR)


def ana() -> None:
    if not EXCEL_YOLU.exists():
        print(f"Dosya yok: {EXCEL_YOLU}")
        return
    tablo = tabloyu_oku(EXCEL_YOLU)
    tablo.to_csv(CIKTI, index=False, encoding="utf-8", lineterminator="\n")
    print(f"{CIKTI.name}: {len(tablo)} aktif madde")


if __name__ == "__main__":
    ana()
