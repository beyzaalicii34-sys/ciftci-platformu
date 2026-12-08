"""Gönderim günlüğü ve haftalık özet: hangi il/ilçeye hangi uyarı gitti, sonra hava gerçekte ne oldu.

Günlükte kişisel bilgi yoktur (yalnız il, ilçe, ürün, uyarı). GitHub'daki "veri" sürümünde gonderim_gunlugu.csv
olarak saklanır (.github/workflows/bildirim.yml indirir/yükler). "Gerçekleşen" değerler Open-Meteo'nun geçmiş gün
kaydıdır (istasyon ölçümü değil); metinde "kayıtlara göre" denir. Kâr/zarar tutarı yazılmaz (uydurma olur).
"""

from datetime import date, timedelta
from pathlib import Path
from typing import cast

import pandas as pd

from ortak import hava
from ortak.urun_adlari import anahtar

GUNLUK_DOSYASI = Path(__file__).resolve().parent.parent / "veri" / "islenmis" / "gonderim_gunlugu.csv"
SUTUNLAR = ["gonderim", "il", "ilce", "tur", "konu", "urun", "hedef_tarih", "olcut", "tahmin"]
HAVA, ZIRAI = "hava", "zirai"
OZET_GUNU = 6  # Pazar (Pazartesi = 0)
OZET_GUN_SAYISI = 7


def hava_olaylari(uyarilar: list[dict], il: str, ilce: str, bugun: date) -> list[dict]:
    """Bugün gönderilen hava uyarıları → günlük satırları."""
    return [{"gonderim": bugun.isoformat(), "il": il, "ilce": ilce, "tur": HAVA, "konu": u["uyari"], "urun": "",
             "hedef_tarih": pd.Timestamp(u["tarih"]).date().isoformat(), "olcut": u["olcut"],
             "tahmin": round(float(u["deger"]), 1)} for u in uyarilar]


def zirai_olaylari(bildirimler: list[dict], il: str, ilce: str, bugun: date) -> list[dict]:
    """Bugün gönderilen zirai bildirimler → günlük satırları (konu: zararlı ya da açıklama)."""
    return [{"gonderim": bugun.isoformat(), "il": il, "ilce": ilce, "tur": ZIRAI,
             "konu": str(b.get("zararli") or b.get("aciklama", ""))[:60], "urun": str(b.get("urun", "")),
             "hedef_tarih": str(b["baslangic"])[:10], "olcut": "", "tahmin": None} for b in bildirimler]


def oku(dosya: Path | None = None) -> pd.DataFrame:
    dosya = dosya or GUNLUK_DOSYASI
    if not dosya.exists():
        return pd.DataFrame(columns=SUTUNLAR)
    return pd.read_csv(dosya, encoding="utf-8", dtype={"il": str, "ilce": str, "urun": str}, keep_default_na=False)


ANAHTAR = ["il", "ilce", "tur", "konu", "urun", "hedef_tarih"]  # aynı uyarıyı tanımak için


def olay_anahtari(olay: dict) -> tuple[str, ...]:
    return tuple(str(olay[s]) for s in ANAHTAR)


def gonderilenler(gunluk: pd.DataFrame) -> set[tuple[str, ...]]:
    """Günlükteki bütün uyarıların anahtarları (zirai bildirim bir ilçeye bir kez gitsin diye)."""
    return set(map(tuple, gunluk[ANAHTAR].astype(str).values.tolist())) if not gunluk.empty else set()


def ekle(olaylar: list[dict], dosya: Path | None = None) -> int:
    """Yeni olayları ekler. Aynı uyarı (yer, tür, konu, ürün, hedef gün) ikinci kez yazılmaz. Eklenen sayısını döner."""
    dosya = dosya or GUNLUK_DOSYASI
    eski = oku(dosya)
    gorulen = gonderilenler(eski)
    yeni = []
    for olay in olaylar:
        k = olay_anahtari(olay)
        if k not in gorulen:
            gorulen.add(k)
            yeni.append(olay)
    if yeni:
        dosya.parent.mkdir(parents=True, exist_ok=True)
        pd.concat([eski, pd.DataFrame(yeni, columns=SUTUNLAR)], ignore_index=True).to_csv(
            dosya, index=False, encoding="utf-8", lineterminator="\n")
    return len(yeni)


def ozet_zamani_mi(bugun: date) -> bool:
    return bugun.weekday() == OZET_GUNU


def yerin_olaylari(gunluk: pd.DataFrame, il: str, ilce: str, urunler: list[str] | None, bas: date, bit: date) -> list[dict]:
    """[bas, bit] arasında bu yere gönderilenler. Ürün seçildiyse zirai olaylar o ürünlerle süzülür."""
    if gunluk.empty:
        return []
    secim = cast(pd.DataFrame, gunluk[(gunluk["il"] == il) & (gunluk["ilce"] == ilce)
                   & (gunluk["gonderim"] >= bas.isoformat()) & (gunluk["gonderim"] <= bit.isoformat())])
    olaylar = secim.to_dict("records")
    if urunler:
        secili = {anahtar(u) for u in urunler}
        olaylar = [o for o in olaylar if o["tur"] != ZIRAI or anahtar(o["urun"]) in secili]
    return olaylar


def gerceklesen(gecmis: pd.DataFrame, olay: dict) -> float | None:
    """Uyarının hedef günü için kayıttaki değer (ör. gece en düşük). Gün henüz geçmediyse ya da kayıt yoksa None."""
    if gecmis.empty or not olay.get("olcut"):
        return None
    satir = gecmis[gecmis["tarih"].dt.date == date.fromisoformat(olay["hedef_tarih"])]
    if satir.empty or pd.isna(satir.iloc[0][olay["olcut"]]):
        return None
    return float(satir.iloc[0][olay["olcut"]])


def evet_sayisi(evet_gunleri: list[str] | None, bas: date, bit: date) -> int:
    """Çiftçinin bu aralıkta "Evet, yaptım" dediği gün sayısı."""
    return sum(bas.isoformat() <= g <= bit.isoformat() for g in set(evet_gunleri or []))


def ozet_mesaji(olaylar: list[dict], gecmis: pd.DataFrame, yer: str, evet: int = 0) -> dict | None:
    """Haftalık özet bildirimi. Bu hafta hiç uyarı gitmediyse None (boş özet gönderilmez)."""
    if not olaylar:
        return None
    hava_say = sum(o["tur"] == HAVA for o in olaylar)
    zirai = [o for o in olaylar if o["tur"] == ZIRAI]
    parcalar = []
    if hava_say:
        parcalar.append(f"{hava_say} hava uyarısı")
    if zirai:
        konular = ", ".join(dict.fromkeys(f"{o['urun']} {o['konu']}".strip() for o in zirai))
        parcalar.append(f"{len(zirai)} zirai uyarı ({konular})")
    satirlar = [f"📋 Son {OZET_GUN_SAYISI} günde sizin için: {', '.join(parcalar)}."]
    if evet:
        satirlar.append(f"👍 Uyarılarımızla {evet} kez önlem aldınız (sizin cevabınız).")
    for o in olaylar:
        deger = gerceklesen(gecmis, o) if o["tur"] == HAVA else None
        if deger is None:
            continue
        zaman = "gecesi" if o["olcut"] == "en_dusuk" else "günü"
        gun = hava.gun_etiketi(pd.Timestamp(o["hedef_tarih"]), uzun=True)
        satirlar.append(f"✅ {gun} {zaman} {o['konu'].lower()} uyarısı vermiştik. Tahmin {hava.derece(float(o['tahmin']), 1)}, "
                        f"kayıtlara göre {hava.derece(deger, 1)}.")
    return {"baslik": f"{yer}: haftalık özet", "metin": "\n".join(satirlar[:4])}


def ozet_araligi(bugun: date, abone_tarihi: str | None) -> date:
    """Özetin başladığı gün: son 7 gün, abone daha yeniyse abonelik günü."""
    bas = bugun - timedelta(days=OZET_GUN_SAYISI - 1)
    try:
        return max(bas, date.fromisoformat(abone_tarihi or ""))
    except ValueError:
        return bas
