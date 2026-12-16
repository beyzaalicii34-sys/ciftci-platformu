"""Günlük anlık bildirim göndericisi: aboneleri Worker'dan alır, il/ilçe başına mesaj hazırlar, telefonlara yollar.

GitHub Actions her sabah çalıştırır (.github/workflows/bildirim.yml). Sırlar yalnız ortam değişkeninden okunur:
VAPID_OZEL_ANAHTAR, ABONE_ANAHTARI. Denemek için (gönderim ve sır yok):
    python -m ortak.bildirim_gonderici --deneme İzmir Bornova [Elma Kiraz]
"""

import json
import os
import sys
from datetime import date, datetime, timedelta, timezone

import pandas as pd
import requests
from pywebpush import WebPushException, webpush

from ortak import anlik_bildirim as ab
from ortak import gonderim_gunlugu as gg
from ortak import hava
from ortak import zirai_bildirimler as zb

GECERSIZ_ABONELIK = (404, 410)  # telefon bildirimi kapatmış ya da uygulamayı silmiş: kaydı sil
BILDIRIM_OMRU = 12 * 3600  # telefon kapalıysa en fazla 12 saat beklet; sonra eski haber olur
# VAPID gönderen kimliği: kütüphane yalnız alan adını kabul ediyor (yol olursa "Missing 'sub'" hatası verir)
GONDEREN = "https://" + ab.SITE_ADRESI.split("/")[2]


def turkiye_bugun() -> date:
    return (datetime.now(timezone.utc) + timedelta(hours=3)).date()


def _yetki(anahtar: str) -> dict:
    return {"Authorization": f"Bearer {anahtar}"}


def aboneleri_getir(adres: str, anahtar: str) -> list[dict]:
    """[{anahtar, abonelik:{endpoint, keys}, il, ilce, urunler, tarih, evet}, ...] (eski kayıtlarda bunlar yok)"""
    cevap = requests.get(f"{adres}/aboneler", headers=_yetki(anahtar), timeout=30)
    cevap.raise_for_status()
    return cevap.json()


def abonelikleri_sil(adres: str, anahtar: str, anahtarlar: list[str]) -> None:
    if anahtarlar:
        requests.post(f"{adres}/sil", json={"anahtarlar": anahtarlar}, headers=_yetki(anahtar), timeout=30).raise_for_status()


def grupla(aboneler: list[dict]) -> dict[tuple[str, str, tuple[str, ...]], list[dict]]:
    """Aynı il/ilçe ve aynı ürünleri seçenler tek mesaj paylaşır (ürün seçmeyenlerin ürün kısmı boştur)."""
    gruplar: dict[tuple[str, str, tuple[str, ...]], list[dict]] = {}
    for abone in aboneler:
        urunler = tuple(sorted(abone.get("urunler") or []))
        gruplar.setdefault((abone["il"], abone["ilce"], urunler), []).append(abone)
    return gruplar


def tahmin_al(konumlar, il: str, ilce: str) -> dict | None:
    """İlçe merkezinin tahmini; ilçe bilinmiyor ya da tahmin alınamıyorsa None (mesaj yine hava olmadan gider)."""
    satir = konumlar[(konumlar["il"] == il) & (konumlar["ilce"] == ilce)]
    if satir.empty:
        return None
    try:
        return hava.tahmin_getir(float(satir.iloc[0]["enlem"]), float(satir.iloc[0]["boylam"]), 3)
    except requests.RequestException:
        return None


def gonder(abone: dict, mesaj: dict, ozel_anahtar: str) -> bool:
    """True: gönderildi ya da geçici hata. False: abonelik artık geçersiz (silinmeli)."""
    try:
        webpush(abone["abonelik"], json.dumps(mesaj, ensure_ascii=False), vapid_private_key=ozel_anahtar,
                vapid_claims={"sub": GONDEREN}, ttl=BILDIRIM_OMRU, timeout=30)
    except WebPushException as hata:
        durum = getattr(hata.response, "status_code", None)
        return durum not in GECERSIZ_ABONELIK
    return True


def gecmis_al(konumlar, il: str, ilce: str) -> pd.DataFrame:
    """İlçe merkezinin son 7 günlük hava kaydı; alınamazsa boş tablo (özet yine gider, yalnız 'kayıtlara göre' satırı olmaz)."""
    satir = konumlar[(konumlar["il"] == il) & (konumlar["ilce"] == ilce)]
    if satir.empty:
        return pd.DataFrame()
    try:
        return hava.tahmini_oku(hava.gecmis_getir(float(satir.iloc[0]["enlem"]), float(satir.iloc[0]["boylam"])))
    except requests.RequestException:
        return pd.DataFrame()


def ozetleri_gonder(aboneler: list[dict], konumlar, ozel_anahtar: str, bugun: date, gunluk: pd.DataFrame) -> tuple[int, list[str]]:
    """Pazar sabahı: son 7 günde uyarı alan her aboneye kendi özeti. (gönderilen, silinecek anahtarlar)"""
    gonderilen, silinecek = 0, []
    gecmisler: dict[tuple[str, str], pd.DataFrame] = {}
    for abone in aboneler:
        il, ilce = abone["il"], abone["ilce"]
        bas = gg.ozet_araligi(bugun, abone.get("tarih"))
        olaylar = gg.yerin_olaylari(gunluk, il, ilce, abone.get("urunler"), bas, bugun)
        if not olaylar:
            continue
        if (il, ilce) not in gecmisler:
            gecmisler[(il, ilce)] = gecmis_al(konumlar, il, ilce)
        mesaj = gg.ozet_mesaji(olaylar, gecmisler[(il, ilce)], ilce or il,
                               gg.evet_sayisi(abone.get("evet"), bas, bugun))
        if mesaj is None:
            continue
        if gonder(abone, mesaj | {"adres": ab.SITE_ADRESI}, ozel_anahtar):
            gonderilen += 1
        else:
            silinecek.append(abone["anahtar"])
    return gonderilen, silinecek


def calistir(adres: str, anahtar: str, ozel_anahtar: str, bugun: date) -> tuple[int, int]:
    """(gönderilen, silinen) sayısı. Kişiye ait bilgi yazdırılmaz; yalnız sayılar."""
    konumlar = hava.konumlari_oku()
    zirai, _ = zb.bildirimleri_oku()
    duyurular = ab.duyurulari_oku()
    aboneler = aboneleri_getir(adres, anahtar)
    gonderilmis = gg.gonderilenler(gg.oku())
    gonderilen, silinecek, olaylar = 0, [], []
    tahminler: dict[tuple[str, str], dict | None] = {}  # her ilçe için tek hava isteği
    for (il, ilce, urunler), grup in grupla(aboneler).items():
        if (il, ilce) not in tahminler:
            tahminler[(il, ilce)] = tahmin_al(konumlar, il, ilce)
        mesaj, yeni_olaylar = ab.gunun_paketi(il, ilce, bugun, tahminler[(il, ilce)], zirai, duyurular,
                                              list(urunler), gonderilmis)
        if not mesaj:
            continue
        olaylar += yeni_olaylar
        for abone in grup:
            if gonder(abone, mesaj, ozel_anahtar):
                gonderilen += 1
            else:
                silinecek.append(abone["anahtar"])
    gg.ekle(olaylar)
    if gg.ozet_zamani_mi(bugun):
        gecerli = [a for a in aboneler if a["anahtar"] not in set(silinecek)]
        ozet_sayisi, ozet_silinecek = ozetleri_gonder(gecerli, konumlar, ozel_anahtar, bugun, gg.oku())
        gonderilen += ozet_sayisi
        silinecek += ozet_silinecek
    abonelikleri_sil(adres, anahtar, silinecek)
    return gonderilen, len(silinecek)


def deneme(il: str, ilce: str, urunler: list[str] | None = None) -> None:
    """Gönderim yapmadan bu il/ilçe (ve ürünler) için bugünkü mesajı ekrana yazar."""
    zirai, _ = zb.bildirimleri_oku()
    mesaj = ab.gunun_mesaji(il, ilce, turkiye_bugun(), tahmin_al(hava.konumlari_oku(), il, ilce), zirai,
                            ab.duyurulari_oku(), urunler)
    print(json.dumps(mesaj, ensure_ascii=False, indent=2) if mesaj else "Bugün bu yer için bildirim yok.")


def main(argumanlar: list[str]) -> int:
    if argumanlar[:1] == ["--deneme"] and len(argumanlar) >= 3:
        deneme(argumanlar[1], argumanlar[2], argumanlar[3:])
        return 0
    if not ab.hizmet_acik_mi():
        print("Bildirim hizmeti henüz açılmadı (ortak/anlik_bildirim.py: ABONE_ADRESI / VAPID_ACIK_ANAHTAR boş).")
        return 0
    anahtar, ozel = os.environ.get("ABONE_ANAHTARI", ""), os.environ.get("VAPID_OZEL_ANAHTAR", "")
    if not anahtar or not ozel:
        print("ABONE_ANAHTARI ya da VAPID_OZEL_ANAHTAR tanımlı değil (GitHub Secrets).")
        return 1
    gonderilen, silinen = calistir(ab.ABONE_ADRESI, anahtar, ozel, turkiye_bugun())
    print(f"Gönderilen bildirim: {gonderilen} · silinen eski abonelik: {silinen}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
