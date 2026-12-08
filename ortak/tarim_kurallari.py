"""Akıllı tarım takvimi — karar motoru: hava tahmini + zirai bildirim → ilaçlama / gübreleme uygunluğu ve öneri metni.

Kural tabanlıdır (yapay zekâ yok). Bütün eşikler veri/tarim_esikleri.csv'de; proje sahibi oradan değiştirir.
Ekrandan bağımsızdır; testler: testler/test_tarim_kurallari.py
"""

from datetime import date, datetime, timedelta
from pathlib import Path
from typing import cast

import pandas as pd

from ortak.hava import derece, gun_etiketi

ESIK_DOSYASI = Path(__file__).resolve().parent.parent / "veri" / "tarim_esikleri.csv"
UYGUN, RISKLI, UYGUN_DEGIL = "uygun", "riskli", "uygun değil"
ACIL, BU_HAFTA, BILGI = "acil", "bu hafta", "bilgi"
ONCELIK_SIRASI = {ACIL: 0, BU_HAFTA: 1, BILGI: 2}
UYARI_NOTU = ("Bu öneri bilgilendirme amaçlıdır. İlaç etiketindeki talimatlara ve "
              "İl/İlçe Tarım Müdürlüğünün duyurularına uyunuz.")


def esikleri_oku(dosya: Path = ESIK_DOSYASI) -> dict[str, float | None]:
    """{'ilac_ruzgar_uygun': 10.0, ...}; değeri boş olan kural kapalıdır (None)."""
    tablo = pd.read_csv(dosya, encoding="utf-8")
    return {s["ad"]: (None if pd.isna(s["deger"]) else float(s["deger"])) for s in tablo.to_dict("records")}


def _bos(deger) -> bool:
    return deger is None or pd.isna(deger)


def _gun(deger) -> date:
    """Timestamp / datetime / date → date."""
    return deger.date() if isinstance(deger, datetime) else deger


# --- Saat saat ilaçlama ---

def _yagisli_saat(saat: dict, esik: dict) -> bool:
    if not _bos(saat.get("yagis_mm")) and saat["yagis_mm"] >= esik["yagis_var_mm"]:
        return True
    sinir = esik.get("yagis_olasiligi_en_fazla")
    return sinir is not None and not _bos(saat.get("yagis_olasiligi")) and saat["yagis_olasiligi"] > sinir


def _saat_degerlendir(saat: dict, simdi_yagisli: bool, sonraki: list[bool], esik: dict) -> tuple[str, str]:
    """Tek saatin ilaçlama durumu ve kısa nedeni."""
    pencere = int(esik["ilac_yagissiz_saat"])
    if saat.get("gunduz") == 0:
        return UYGUN_DEGIL, "gece"
    if simdi_yagisli:
        return UYGUN_DEGIL, "yağış"
    if any(sonraki):
        return UYGUN_DEGIL, f"{pencere} saat içinde yağış"
    sicaklik, ruzgar = saat.get("sicaklik"), saat.get("ruzgar_kmsa")
    if _bos(sicaklik) or _bos(ruzgar):
        return RISKLI, "tahmin eksik"
    if sicaklik < esik["ilac_sicaklik_en_az"]:
        return UYGUN_DEGIL, "soğuk"
    if sicaklik > esik["ilac_sicaklik_en_fazla"]:
        return UYGUN_DEGIL, "sıcak"
    if ruzgar > esik["ilac_ruzgar_riskli"]:
        return UYGUN_DEGIL, "rüzgâr"
    if len(sonraki) < pencere:
        return RISKLI, "sonraki saatlerin tahmini yok"
    if ruzgar > esik["ilac_ruzgar_uygun"]:
        return RISKLI, "rüzgâr sınırda"
    hamle = esik.get("ilac_hamle_en_fazla")
    if hamle is not None and not _bos(saat.get("hamle_kmsa")) and saat["hamle_kmsa"] > hamle:
        return RISKLI, "rüzgâr hamlesi"
    return UYGUN, ""


def saatlik_ilac_durumu(saatlik: pd.DataFrame, esik: dict) -> pd.DataFrame:
    """Saatlik tabloya ilac_durum ve ilac_neden sütunlarını ekler."""
    kayitlar = saatlik.to_dict("records")
    yagisli = [_yagisli_saat(k, esik) for k in kayitlar]
    pencere = int(esik["ilac_yagissiz_saat"])
    sonuclar = [_saat_degerlendir(k, yagisli[i], yagisli[i + 1:i + 1 + pencere], esik) for i, k in enumerate(kayitlar)]
    tablo = saatlik.copy()
    tablo["ilac_durum"] = [s[0] for s in sonuclar]
    tablo["ilac_neden"] = [s[1] for s in sonuclar]
    return tablo


def uygun_araliklar(saatlik_d: pd.DataFrame, baslangic: datetime, bitis: datetime) -> list[tuple[datetime, datetime]]:
    """[baslangic, bitis) içindeki art arda 'uygun' saatler → (ilk saat, son saat + 1 saat) aralıkları."""
    secili = saatlik_d[(saatlik_d["zaman"] >= baslangic) & (saatlik_d["zaman"] < bitis)]
    araliklar: list[tuple[datetime, datetime]] = []
    for zaman, durum in zip(secili["zaman"], secili["ilac_durum"]):
        if durum != UYGUN:
            continue
        zaman = zaman.to_pydatetime()
        if araliklar and araliklar[-1][1] == zaman:
            araliklar[-1] = (araliklar[-1][0], zaman + timedelta(hours=1))
        else:
            araliklar.append((zaman, zaman + timedelta(hours=1)))
    return araliklar


def aralik_metni(aralik: tuple[datetime, datetime]) -> str:
    """'Salı 8 Ara 06:00–10:00'"""
    bas, bit = aralik
    return f"{gun_etiketi(bas, uzun=True)} {bas:%H:%M}–{'24:00' if bit.hour == 0 else f'{bit:%H:%M}'}"


# --- Gün gün özet (7 günlük şerit) ---

def _gubre_degerlendir(gun: dict, ertesi: dict | None, esik: dict) -> tuple[str, str]:
    """Gübreleme: hafif yağış öncesi uygun; sağanak öncesi ve gündüz de donan zeminde uygun değil.

    Nitrat Kodu (RG 11.02.2017/29976): yalnız yüzeyi donup 24 saatte çözülen arazide gübre uygulanabilir
    → gece don + gündüz çözülme = riskli; gündüz de don eşiğinde/altında = uygun değil.
    """
    don = not _bos(gun.get("en_dusuk")) and gun["en_dusuk"] <= esik["don_esigi"]
    if don and (_bos(gun.get("en_yuksek")) or gun["en_yuksek"] <= esik["don_esigi"]):
        return UYGUN_DEGIL, "gündüz de don, toprak donmuş kalır"
    if not _bos(gun.get("yagis_mm")) and gun["yagis_mm"] > esik["gubre_saganak"]:
        return UYGUN_DEGIL, "sağanak"
    yarin = None if ertesi is None or _bos(ertesi.get("yagis_mm")) else ertesi["yagis_mm"]
    if yarin is not None and yarin > esik["gubre_saganak"]:
        return UYGUN_DEGIL, "ertesi gün sağanak"
    if don:
        return RISKLI, "gece yüzey donu (gündüz çözülür)"
    if yarin is None:
        return RISKLI, "ertesi günün tahmini yok"
    if esik["gubre_hafif_yagis_en_az"] <= yarin <= esik["gubre_hafif_yagis_en_fazla"]:
        return UYGUN, f"ertesi gün hafif yağış ({yarin:.1f} mm)".replace(".", ",")
    return RISKLI, "ertesi gün hafif yağış beklenmiyor"


def _gunun_ilac_durumu(saatler: pd.DataFrame) -> tuple[str, str]:
    """Gün içinde uygun saat varsa uygun, yalnız riskli saat varsa riskli, yoksa uygun değil (gündüz nedenleriyle)."""
    if saatler.empty:
        return RISKLI, "saatlik tahmin yok"
    if bool((saatler["ilac_durum"] == UYGUN).any()):
        return UYGUN, ""
    if bool((saatler["ilac_durum"] == RISKLI).any()):
        nedenler = saatler.loc[saatler["ilac_durum"] == RISKLI, "ilac_neden"]
        return RISKLI, ", ".join(dict.fromkeys(nedenler))
    nedenler = saatler.loc[saatler["ilac_neden"] != "gece", "ilac_neden"]
    return UYGUN_DEGIL, ", ".join(dict.fromkeys(nedenler)) or "gece"


def gunluk_ozet(gunluk: pd.DataFrame, saatlik_d: pd.DataFrame, esik: dict) -> pd.DataFrame:
    """Her gün için: tarih, yagis_mm, en_dusuk, ilac_durum/ilac_neden, gubre_durum/gubre_neden."""
    gunler = gunluk.to_dict("records")
    satirlar = []
    for i, gun in enumerate(gunler):
        ertesi = gunler[i + 1] if i + 1 < len(gunler) else None
        saatler = cast(pd.DataFrame, saatlik_d[saatlik_d["zaman"].dt.date == _gun(gun["tarih"])]) if not saatlik_d.empty else saatlik_d
        ilac, ilac_neden = _gunun_ilac_durumu(saatler)
        gubre, gubre_neden = _gubre_degerlendir(gun, ertesi, esik)
        satirlar.append({"tarih": gun["tarih"], "yagis_mm": gun.get("yagis_mm"), "en_dusuk": gun.get("en_dusuk"),
                         "ilac_durum": ilac, "ilac_neden": ilac_neden, "gubre_durum": gubre, "gubre_neden": gubre_neden})
    return pd.DataFrame(satirlar)


# --- Öneriler ---

# Sahibin kuralı (8 Ara 2026): ilaçlamayla ilgili her öneri ve bildirimde bulunur.
ILAC_NOTU = "⚠️ Uygulamadan önce ilaç etiketini okuyun / ziraat mühendisinize danışın."


def _notla(sonuc: dict, tur: str) -> dict:
    """İlaçlama önerisinin metnine ilaç notunu ekler."""
    if tur == "ilaçlama":
        sonuc["metin"] = f"{sonuc['metin']} {ILAC_NOTU}".strip()
    return sonuc

def bildirim_basligi(bildirim: dict) -> str:
    """'Elma · Elma içkurdu — ilaçlama'"""
    konu = bildirim.get("zararli") or bildirim.get("aciklama", "")[:40]
    return f"{bildirim['urun']} · {konu} — {bildirim['islem_turu']}"


def _oncelik(bas: date, bit: date, bugun: date, ilk_yagis: date | None, esik: dict) -> str:
    if (bas - bugun).days > esik["bu_hafta_gun"]:
        return BILGI
    acil = esik["acil_gun"]
    if (bas - bugun).days <= acil and ((bit - bugun).days <= acil or (ilk_yagis and (ilk_yagis - bugun).days <= acil)):
        return ACIL
    return BU_HAFTA


def _hava_onerisi(tur: str, ozet: pd.DataFrame, saatlik_d: pd.DataFrame, bas: datetime, bit: datetime,
                  esik: dict) -> tuple[list[str], list[str], str]:
    """(en uygun zamanlar, kaçınılacak günler, gerekçe) — ilaçlama saat saat, gübreleme gün gün."""
    gunler = cast(pd.DataFrame, ozet[(ozet["tarih"] >= pd.Timestamp(bas.date())) & (ozet["tarih"] < pd.Timestamp(bit))])
    sutun = "ilac_durum" if tur == "ilaçlama" else "gubre_durum"
    kacin = [f"{gun_etiketi(g['tarih'], uzun=True)} ({g[sutun.replace('durum', 'neden')]})"
             for g in gunler.to_dict("records") if g[sutun] == UYGUN_DEGIL]
    if tur == "ilaçlama":
        araliklar = uygun_araliklar(saatlik_d, bas, bit) if not saatlik_d.empty else []
        uzunlar = [a for a in araliklar if a[1] - a[0] >= timedelta(hours=2)] or araliklar
        gerekce = (f"Yağış yok, sonraki {int(esik['ilac_yagissiz_saat'])} saat yağış beklenmiyor, "
                   f"rüzgâr ≤ {esik['ilac_ruzgar_uygun']:.0f} km/sa, "
                   f"sıcaklık {esik['ilac_sicaklik_en_az']:.0f}–{esik['ilac_sicaklik_en_fazla']:.0f} °C, gündüz.")
        return [aralik_metni(a) for a in uzunlar[:2]], kacin, gerekce
    uygunlar = [g for g in gunler.to_dict("records") if g["gubre_durum"] == UYGUN]
    gerekce = (f"Ertesi gün hafif yağış ({esik['gubre_hafif_yagis_en_az']:.0f}–{esik['gubre_hafif_yagis_en_fazla']:.0f} mm) "
               f"gübrenin toprağa karışmasına yardım eder; sağanak (> {esik['gubre_saganak']:.0f} mm) ve donmuş zemin uygun değil.")
    return [gun_etiketi(g["tarih"], uzun=True) for g in uygunlar[:2]], kacin, gerekce


def bildirim_onerisi(bildirim: dict, ozet: pd.DataFrame, saatlik_d: pd.DataFrame, simdi: datetime, esik: dict) -> dict:
    """Tek bildirim için öneri: baslik, oncelik, metin, en_uygun, kacinilacak, gerekce, kaynak_linki."""
    bugun = simdi.date()
    bas, bit = _gun(bildirim["baslangic"]), _gun(bildirim["bitis"])
    son_tahmin = _gun(ozet["tarih"].max()) if not ozet.empty else bugun
    p_bas = max(datetime.combine(bas, datetime.min.time()), simdi.replace(minute=0, second=0, microsecond=0))
    p_bit = datetime.combine(min(bit, son_tahmin) + timedelta(days=1), datetime.min.time())
    yagisli = [_gun(g["tarih"]) for g in ozet.to_dict("records")
               if not _bos(g["yagis_mm"]) and g["yagis_mm"] >= esik["yagisli_gun_mm"]
               and p_bas.date() <= _gun(g["tarih"]) < p_bit.date()]
    ilk_yagis = yagisli[0] if yagisli else None
    sonuc = {"baslik": bildirim_basligi(bildirim), "oncelik": _oncelik(bas, bit, bugun, ilk_yagis, esik),
             "en_uygun": [], "kacinilacak": [], "gerekce": "", "kaynak_linki": bildirim.get("kaynak_linki", "")}
    tur = bildirim["islem_turu"]

    if sonuc["oncelik"] == BILGI:
        sonuc["metin"] = (f"Bildirim {gun_etiketi(bas, uzun=True)} günü başlıyor. "
                          "Tarih yaklaşınca uygun gün ve saat burada gösterilecek.")
        return _notla(sonuc, tur)
    if tur not in ("ilaçlama", "gübreleme") or p_bas >= p_bit:
        sonuc["metin"] = str(bildirim.get("aciklama", "")).strip()
        return _notla(sonuc, tur)

    en_uygun, kacin, gerekce = _hava_onerisi(tur, ozet, saatlik_d, p_bas, p_bit, esik)
    sonuc.update(en_uygun=en_uygun, kacinilacak=kacin, gerekce=gerekce)
    parcalar = []
    if en_uygun:
        parcalar.append(f"En uygun zaman: {' ya da '.join(en_uygun)}.")
    else:
        parcalar.append("Tahmin süresinde uygun zaman görünmüyor. Tahmini her gün kontrol edin.")
    if ilk_yagis and en_uygun:
        parcalar.append(f"{gun_etiketi(ilk_yagis, uzun=True)} yağış bekleniyor; {tur} işini bu tarihten önce yapın.")
    if bit <= son_tahmin:
        parcalar.append(f"Bildirim {gun_etiketi(bit, uzun=True)} gününe kadar geçerli.")
    sonuc["metin"] = " ".join(parcalar)
    return _notla(sonuc, tur)


def don_onerisi(gunluk: pd.DataFrame, simdi: datetime, esik: dict) -> dict | None:
    """Gece en düşük don eşiği ve altındaysa tek kart: 'Cuma 11 Ara gecesi don riski var (−2,0 °C). ...'"""
    donlu = [g for g in gunluk.to_dict("records")
             if not _bos(g.get("en_dusuk")) and g["en_dusuk"] <= esik["don_esigi"]]
    if not donlu:
        return None
    gunler = ", ".join(f"{gun_etiketi(g['tarih'], uzun=True)} ({derece(g['en_dusuk'], ondalik=1)})" for g in donlu)
    ilk = _gun(donlu[0]["tarih"])
    return {
        "baslik": "Don riski", "oncelik": ACIL if (ilk - simdi.date()).days <= esik["acil_gun"] else BU_HAFTA,
        "metin": f"Don riski olan geceler: {gunler}. Sabah erken saatlerde önlem alın.",
        "gerekce": f"Gece en düşük sıcaklık {derece(esik['don_esigi'])} ya da altında.",
        "en_uygun": [], "kacinilacak": [], "kaynak_linki": "",
    }


def onerileri_sirala(oneriler: list[dict]) -> list[dict]:
    """Önce acil, sonra bu hafta, sonra bilgi."""
    return sorted(oneriler, key=lambda o: ONCELIK_SIRASI[o["oncelik"]])
