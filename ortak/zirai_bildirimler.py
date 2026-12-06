"""Resmî zirai bildirimler (İl/İlçe Tarım ve Orman Müdürlüğü tahmin ve erken uyarı duyuruları): okuma, süzme, ekleme.

Kayıtlar veri/zirai_bildirimler.csv'de (git'e girer). Sitede yalnız durumu "yayında", kaynak linki olan ve
ÖRNEK olmayan kayıtlar görünür. Yeni kayıt "onay bekliyor" durumunda başlar. Bildirim uydurulmaz.
"""

import os
from datetime import date
from pathlib import Path
from typing import cast

import pandas as pd

BILDIRIM_DOSYASI = Path(__file__).resolve().parent.parent / "veri" / "zirai_bildirimler.csv"
SUTUNLAR = ["no", "il", "ilce", "urun", "zararli", "islem_turu", "baslangic", "bitis",
            "aciklama", "kaynak_linki", "eklenme_tarihi", "durum", "ornek"]
ISLEM_TURLERI = ["ilaçlama", "gübreleme", "diğer"]
YAYINDA, ONAY_BEKLIYOR, KALDIRILDI = "yayında", "onay bekliyor", "kaldırıldı"
DURUMLAR = [ONAY_BEKLIYOR, YAYINDA, KALDIRILDI]


def bildirimleri_oku(dosya: Path | None = None) -> tuple[pd.DataFrame, list[str]]:
    """(geçerli kayıtlar, sorunlar). Hatalı satır sayfayı çökertmez; neden okunamadığı listelenir."""
    dosya = dosya or BILDIRIM_DOSYASI
    if not dosya.exists():
        return pd.DataFrame(columns=SUTUNLAR), []
    tablo = pd.read_csv(dosya, encoding="utf-8", dtype=str, keep_default_na=False)
    for sutun in SUTUNLAR:
        if sutun not in tablo.columns:
            tablo[sutun] = ""
    tablo["baslangic"] = pd.to_datetime(tablo["baslangic"], errors="coerce", format="%Y-%m-%d")
    tablo["bitis"] = pd.to_datetime(tablo["bitis"], errors="coerce", format="%Y-%m-%d")
    sorunlar = []
    gecerli = []
    for sira, kayit in enumerate(tablo.to_dict("records"), start=2):  # 1. satır başlık
        neden = kayit_sorunu(kayit)
        if neden:
            sorunlar.append(f"{sira}. satır: {neden}")
        gecerli.append(not neden)
    return cast(pd.DataFrame, tablo[gecerli]).reset_index(drop=True), sorunlar


def kayit_sorunu(kayit: dict) -> str:
    """Kayıt geçerliyse boş metin, değilse kısa neden."""
    for alan in ("il", "urun", "islem_turu", "durum"):
        if not str(kayit.get(alan, "")).strip():
            return f"'{alan}' boş"
    if kayit["islem_turu"] not in ISLEM_TURLERI:
        return f"işlem türü '{kayit['islem_turu']}' tanınmıyor"
    if kayit["durum"] not in DURUMLAR:
        return f"durum '{kayit['durum']}' tanınmıyor"
    if pd.isna(kayit["baslangic"]) or pd.isna(kayit["bitis"]):
        return "tarih YYYY-AA-GG biçiminde değil"
    if kayit["bitis"] < kayit["baslangic"]:
        return "bitiş tarihi başlangıçtan önce"
    return ""


def ornek_mi(kayit: dict) -> bool:
    return str(kayit.get("ornek", "")).strip().lower() in ("evet", "1", "true")


def yayinlanabilir_mi(kayit: dict) -> bool:
    """Sitede gösterilebilir mi: yayında + kaynak linki var + ÖRNEK değil."""
    link = str(kayit.get("kaynak_linki", "")).strip()
    return kayit["durum"] == YAYINDA and link.startswith(("https://", "http://")) and not ornek_mi(kayit)


def ilgili_bildirimler(tablo: pd.DataFrame, il: str, ilce: str, urunler: list[str], bugun: date,
                       gun_sayisi: int, tumu: bool = False) -> list[dict]:
    """Bu il (ve ilçe ya da il geneli), seçili ürünler ve önümüzdeki gun_sayisi gün ile çakışan bildirimler.

    tumu=True: onay bekleyen ve ÖRNEK kayıtlar da gelir (yalnız yönetici modunda); kaldırılanlar hiç gelmez.
    urunler boşsa ürüne göre süzülmez.
    """
    son = pd.Timestamp(bugun) + pd.Timedelta(days=gun_sayisi)
    sonuc = []
    for kayit in tablo.to_dict("records"):
        if kayit["il"] != il or (kayit["ilce"] and kayit["ilce"] != ilce):
            continue
        if urunler and kayit["urun"] not in urunler:
            continue
        if kayit["bitis"] < pd.Timestamp(bugun) or kayit["baslangic"] > son:
            continue
        if kayit["durum"] == KALDIRILDI or not (tumu or yayinlanabilir_mi(kayit)):
            continue
        sonuc.append(kayit)
    return sorted(sonuc, key=lambda k: k["baslangic"])


def bildirim_ekle(kayit: dict, dosya: Path | None = None, bugun: date | None = None) -> int:
    """Yeni kaydı 'onay bekliyor' olarak dosyanın sonuna ekler; kayıt numarasını döner. Geçersizse ValueError."""
    dosya = dosya or BILDIRIM_DOSYASI
    mevcut = pd.read_csv(dosya, encoding="utf-8", dtype=str, keep_default_na=False) if dosya.exists() \
        else pd.DataFrame(columns=SUTUNLAR)
    numaralar = [int(n) for n in mevcut["no"] if str(n).isdigit()]
    no = max(numaralar, default=0) + 1
    yeni = {s: str(kayit.get(s, "")).strip() for s in SUTUNLAR}
    yeni.update(no=str(no), durum=ONAY_BEKLIYOR, eklenme_tarihi=str(bugun or date.today()))
    kontrol = {**yeni, "baslangic": pd.to_datetime(yeni["baslangic"], errors="coerce", format="%Y-%m-%d"),
               "bitis": pd.to_datetime(yeni["bitis"], errors="coerce", format="%Y-%m-%d")}
    neden = kayit_sorunu(kontrol)
    if neden:
        raise ValueError(neden)
    pd.concat([mevcut, pd.DataFrame([yeni])], ignore_index=True)[SUTUNLAR].to_csv(
        dosya, index=False, encoding="utf-8", lineterminator="\n")
    return no


def durum_degistir(no: int, durum: str, dosya: Path | None = None) -> None:
    """Bir kaydın durumunu değiştirir (onay bekliyor → yayında / kaldırıldı). Kayıt silinmez."""
    if durum not in DURUMLAR:
        raise ValueError(f"durum '{durum}' tanınmıyor")
    dosya = dosya or BILDIRIM_DOSYASI
    tablo = pd.read_csv(dosya, encoding="utf-8", dtype=str, keep_default_na=False)
    secili = tablo["no"] == str(no)
    if not secili.any():
        raise ValueError(f"{no} numaralı kayıt yok")
    tablo.loc[secili, "durum"] = durum
    tablo.to_csv(dosya, index=False, encoding="utf-8", lineterminator="\n")


def yonetici_modu_acik() -> bool:
    """Yönetici sayfası ve onay bekleyen/ÖRNEK kayıtlar yalnız CIFTCI_YONETICI=1 ile açılır (sizin bilgisayarınızda).

    Sunucuda (Streamlit Cloud) bu değişken tanımlanmaz; böylece herkese açık sitede form görünmez.
    """
    return os.environ.get("CIFTCI_YONETICI") == "1"
