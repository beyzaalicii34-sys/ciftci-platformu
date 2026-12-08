"""81 il tarım müdürlüğü sitesinin duyuru/haber listesinden zirai uyarı olabilecek başlıkları toplar → veri/zirai_adaylar.csv

Yalnız ADAY listesi çıkarır: ürün, tarih ve açıklama uydurulmaz. Proje sahibi linki açıp okur, uygunsa
yönetici sayfasındaki formdan bildirimi kendisi girer (sayfalar/bildirim_yonetimi.py).
Sayfa kazıma (API yok; 7 Ara 2026 sahip onayı). robots.txt duyuru sayfalarını yasaklamıyor. Lisans: doğrulanmadı.
Çalıştırma: python -m cekiciler.zirai_uyarilar
"""

import re
import time
from datetime import date
from pathlib import Path

import pandas as pd

from ortak.ag import kibar_get, windows_sertifikalarini_kullan

PROJE_KOKU = Path(__file__).resolve().parent.parent
KONUMLAR = PROJE_KOKU / "veri" / "konumlar.csv"
ADAY_DOSYASI = PROJE_KOKU / "veri" / "zirai_adaylar.csv"
SUTUNLAR = ["il", "baslik", "link", "bulunma_tarihi"]
SAYFALAR = ["/", "/Sayfalar/Detay.aspx?Liste=Duyuru"]

# Link adresindeki başlık ASCII ve tireli gelir (ör. /Haber/1223/Ureticilerimizin-Dikkatine).
ANAHTARLAR = ["ilacla", "zirai-mucadele", "uyari", "zararli", "hastalik", "hastaligi", "tahmin",
              "bitki-sagligi", "dikkatine", "kurdu", "sinegi", "guvesi", "mucadelesi"]
# Bu kelimeler geçen başlıklar uyarı değildir (sınav, eğitim, destek, hayvancılık, gıda...).
DISLANANLAR = ["sinav", "egitim", "recete", "su-urunleri", "hayvan", "gida", "cks", "gocer", "ihracat",
               "denetim", "imha", "destek", "bayi", "aniz", "mastitis", "sagim", "toplanti"]
_LINK = re.compile(r'href="(https?://[a-z]+\.tarimorman\.gov\.tr)?(/(?:Duyuru|Haber)/\d+/[^"#?]+)"', re.I)
_ASCII = str.maketrans("çğıöşüâîûÇĞİÖŞÜÂÎÛ", "cgiosuaiuCGIOSUAIU")


def alt_alan(il: str) -> str:
    """'Kahramanmaraş' → 'kahramanmaras' (il müdürlüğü sitesinin adı)."""
    return re.sub(r"[^a-z]", "", il.translate(_ASCII).lower())


def baslik_yap(yol: str) -> str:
    """'/Haber/1223/Ureticilerimizin-Dikkatine' → 'Ureticilerimizin Dikkatine'."""
    son = re.sub(r"%[0-9a-fA-F]{2}", "", yol.rstrip("/").split("/")[-1])
    return re.sub(r"[-_]+", " ", son).strip()


def uyari_mi(yol: str) -> bool:
    kucuk = yol.lower()
    return any(a in kucuk for a in ANAHTARLAR) and not any(d in kucuk for d in DISLANANLAR)


def adaylari_bul(html: str, kok: str) -> list[tuple[str, str]]:
    """Sayfadaki duyuru/haber linklerinden uyarı olabilecekler: [(başlık, tam link)], tekrarsız."""
    sonuc: dict[str, str] = {}
    for _, yol in _LINK.findall(html):
        if uyari_mi(yol):
            sonuc.setdefault(kok + yol, baslik_yap(yol))
    return [(b, l) for l, b in sonuc.items()]


def iller() -> list[str]:
    return list(dict.fromkeys(pd.read_csv(KONUMLAR, encoding="utf-8")["il"]))


def sayfa_al(adres: str, deneme: int = 2) -> str | None:
    """Sayfa metni; bağlantı koparsa 5 sn sonra bir kez daha dener, yine olmazsa None (çekici durmaz)."""
    for sira in range(deneme):
        try:
            cevap = kibar_get(adres)
            cevap.raise_for_status()
            return cevap.text
        except Exception:
            if sira + 1 < deneme:
                time.sleep(5)
    return None


def tara(il_listesi: list[str] | None = None, bugun: date | None = None) -> pd.DataFrame:
    """Her ilin sitesini okur; açılmayan siteyi atlar (hata çekiciyi durdurmaz)."""
    windows_sertifikalarini_kullan()
    satirlar = []
    for il in il_listesi or iller():
        kok = f"https://{alt_alan(il)}.tarimorman.gov.tr"
        for sayfa in SAYFALAR:
            cevap = sayfa_al(kok + sayfa)
            if cevap is None:
                print(f"{il}: {sayfa} açılmadı")
                continue
            for baslik, link in adaylari_bul(cevap, kok):
                satirlar.append({"il": il, "baslik": baslik, "link": link,
                                 "bulunma_tarihi": str(bugun or date.today())})
    return pd.DataFrame(satirlar, columns=SUTUNLAR).drop_duplicates("link")


def kaydet(yeni: pd.DataFrame, dosya: Path = ADAY_DOSYASI) -> pd.DataFrame:
    """Daha önce bulunmamış adayları dosyaya ekler (eski satırlar ve ilk bulunma tarihi korunur); eklenenleri döner."""
    eski = pd.read_csv(dosya, encoding="utf-8", dtype=str, keep_default_na=False) if dosya.exists() \
        else pd.DataFrame(columns=SUTUNLAR)
    eklenecek = yeni.loc[~yeni["link"].isin(eski["link"])]
    birlesik = pd.concat([eski, eklenecek], ignore_index=True)
    birlesik.loc[:, SUTUNLAR].to_csv(
        dosya, index=False, encoding="utf-8", lineterminator="\n")
    return eklenecek


def ozet_yaz(eklenen: pd.DataFrame) -> str:
    """Yeni adayları GitHub'da okunacak madde listesine çevirir (gece görevi bunu 'issue' olarak açar)."""
    satirlar = [f"- **{il}**: [{baslik}]({link})"
                for il, baslik, link in zip(eklenen["il"], eklenen["baslik"], eklenen["link"])]
    return ("Gece taramasında yeni zirai uyarı adayları bulundu. Linki açıp okuyun; uygunsa "
            "Claude'a \"şu adayı ekle\" deyin.\n\n" + "\n".join(satirlar) + "\n")


def adaylari_oku(dosya: Path = ADAY_DOSYASI) -> pd.DataFrame:
    """En yeni bulunan en üstte."""
    if not dosya.exists():
        return pd.DataFrame(columns=SUTUNLAR)
    tablo = pd.read_csv(dosya, encoding="utf-8", dtype=str, keep_default_na=False)
    return tablo.iloc[::-1].reset_index(drop=True)


if __name__ == "__main__":
    import sys
    bulunan = tara()
    eklenen = kaydet(bulunan)
    print(f"{len(bulunan)} aday bulundu, {len(eklenen)} tanesi yeni → {ADAY_DOSYASI}")
    if "--ozet" in sys.argv and len(eklenen):  # gece görevi: yeni varsa özet dosyası yaz
        Path(sys.argv[sys.argv.index("--ozet") + 1]).write_text(ozet_yaz(eklenen), encoding="utf-8")
