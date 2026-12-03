"""Ürün adı standartlaştırma: yazım farklarını (boşluk, büyük/küçük, Türkçe harf) güvenle birleştirir.

Anlam gerektiren birleştirmeler (ör. "Domates (Diğer)" = "Domates Salkım" mı?) burada YAPILMAZ;
onlar proje sahibinin onayıyla veri/urun_eslestirme.csv dosyasına yazılır.
"""

import difflib
import re
from pathlib import Path

import pandas as pd

ESLESTIRME_DOSYASI = Path(__file__).resolve().parent.parent / "veri" / "urun_eslestirme.csv"

_TURKCE_KATLA = str.maketrans("ÇĞİÖŞÜ", "CGIOSU")
_BIRIMLER = {"KG": "kg", "ADET": "adet", "BAG": "bağ", "KOLI": "koli"}
_TURLER = {"SEBZE": "Sebze", "MEYVE": "Meyve", "ITHAL": "İthal"}


def tr_buyuk(metin: str) -> str:
    """Türkçe kurallarıyla büyük harf: i → İ, ı → I."""
    return metin.replace("i", "İ").replace("ı", "I").upper()


def tr_kucuk(metin: str) -> str:
    """Türkçe kurallarıyla küçük harf: I → ı, İ → i."""
    return metin.replace("I", "ı").replace("İ", "i").lower()


def bosluk_temizle(ad: str) -> str:
    """Fazla boşlukları siler, parantezlerin önüne tek boşluk koyar: 'DOMATES  (DİĞER )' → 'DOMATES (DİĞER)'."""
    ad = " ".join(str(ad).split())
    ad = re.sub(r"\s*\(\s*", " (", ad)
    ad = re.sub(r"\s*\)", ")", ad)
    ad = re.sub(r"\)(?=\w)", ") ", ad)  # '(TAZE)ADET' → '(TAZE) ADET'
    return ad.strip()


def anahtar(ad: str) -> str:
    """Karşılaştırma anahtarı: boşluk, büyük/küçük ve Türkçe harf farkı yok sayılır."""
    return tr_buyuk(bosluk_temizle(ad)).translate(_TURKCE_KATLA)


def turkce_baslik(ad: str) -> str:
    """Ekranda görünecek biçim: 'BİBER KIL ACI (DİĞER)' → 'Biber Kıl Acı (Diğer)'."""
    kucuk = tr_kucuk(bosluk_temizle(ad))
    baslik = re.sub(r"(^|[\s(/-])(\w)", lambda m: m.group(1) + tr_buyuk(m.group(2)), kucuk)
    # Roma rakamı (sınıf) büyük kalır: 'DOMATES (II)' → 'Domates (II)', 'Iı' değil
    return re.sub(r"(?<!\w)[IVX][ıvx]*(?!\w)", lambda m: tr_buyuk(m.group(0)), baslik)


def birim_standart(birim: str) -> str:
    """'KG', 'kg', 'KOLİ' → 'kg', 'koli'. Tanınmayan birim küçük harfle olduğu gibi kalır."""
    return _BIRIMLER.get(anahtar(birim), tr_kucuk(bosluk_temizle(birim)))


def tur_standart(tur: str) -> str:
    """'SEBZE', 'İTHAL..' → 'Sebze', 'İthal'."""
    temiz = anahtar(tur).strip(". ")
    return _TURLER.get(temiz, turkce_baslik(temiz))


def eslestirmeleri_oku(dosya: Path = ESLESTIRME_DOSYASI) -> dict[str, str]:
    """Onaylı eşleştirmeler: {kaynak adının anahtarı: standart ad}."""
    if not dosya.exists():
        return {}
    tablo = pd.read_csv(dosya, encoding="utf-8", dtype=str).fillna("")
    return {anahtar(k): v for k, v in zip(tablo["kaynak_ad"], tablo["standart_ad"]) if k and v}


def standart_adlar(ham_adlar_ve_son_tarih: dict[str, str], eslestirmeler: dict[str, str]) -> dict[str, str]:
    """Her ham ad için ekranda görünecek adı seçer.

    Aynı anahtara düşen yazılışlardan en son tarihlisi esas alınır (yeni yıllarda Türkçe harfler var).
    Onaylı eşleştirme varsa o kazanır.
    """
    en_yeni: dict[str, tuple[str, str]] = {}
    for ham, son_tarih in ham_adlar_ve_son_tarih.items():
        k = anahtar(ham)
        if k not in en_yeni or son_tarih > en_yeni[k][0]:
            en_yeni[k] = (son_tarih, ham)
    sonuc = {}
    for ham in ham_adlar_ve_son_tarih:
        k = anahtar(ham)
        sonuc[ham] = eslestirmeler.get(k) or turkce_baslik(en_yeni[k][1])
    return sonuc


def birlestirme_adaylari(adlar: list[str], benzerlik: float = 0.85) -> list[tuple[str, str]]:
    """Aynı ürün olabilecek ama emin olunamayan ad çiftleri (proje sahibine sorulacak).

    Aday: parantez içi atılınca aynı kalanlar ya da yazımı çok benzeyenler.
    """
    def kok(ad: str) -> str:
        return re.sub(r"\s*\(.*?\)", "", anahtar(ad)).strip()

    tekil = sorted(set(adlar))
    adaylar = []
    for i, a in enumerate(tekil):
        for b in tekil[i + 1:]:
            if kok(a) == kok(b) or difflib.SequenceMatcher(None, anahtar(a), anahtar(b)).ratio() >= benzerlik:
                adaylar.append((a, b))
    return adaylar


def adlari_birlestir(baglanti, kaynak: str) -> None:
    """Bir kaynağın veritabanındaki tüm ham adları için ekranda görünecek ortak adı yeniden hesaplar."""
    son_tarihler = dict(baglanti.execute(
        "SELECT ham_urun, MAX(tarih) FROM fiyatlar WHERE kaynak = ? GROUP BY ham_urun", (kaynak,)
    ).fetchall())
    adlar = standart_adlar(son_tarihler, eslestirmeleri_oku())
    with baglanti:
        baglanti.executemany(
            "UPDATE fiyatlar SET urun = ? WHERE kaynak = ? AND ham_urun = ?",
            [(urun, kaynak, ham) for ham, urun in adlar.items()],
        )
