"""Anlık bildirim: mesaj hazırlama, gönderici (ağ taklit edilir), anahtar üretimi ve site sayfası."""

import base64
import json
from datetime import date

import pytest
from py_vapid import Vapid02
from pywebpush import WebPushException

from bulut import kur
from ortak import anlik_bildirim as ab
from ortak import tarim_kurallari as tk
from ortak import bildirim_gonderici as bg
from ortak import zirai_bildirimler as zb
from web import uret

BUGUN = date(2026, 12, 7)
LINK = "https://izmir.tarimorman.gov.tr/duyuru"
BASLIK = "no,il,ilce,urun,zararli,islem_turu,baslangic,bitis,aciklama,kaynak_linki,eklenme_tarihi,durum,ornek\n"


def zirai_tablo(tmp_path, satirlar: str):
    dosya = tmp_path / "zirai.csv"
    dosya.write_text(BASLIK + satirlar, encoding="utf-8")
    return zb.bildirimleri_oku(dosya)[0]


def duyuru(**degisen) -> dict:
    temel = {"no": "1", "il": "İzmir", "ilce": "", "baslik": "Toplantı", "metin": "Salı 10:00",
             "gonderim_tarihi": "2026-12-07", "durum": "yayında"}
    return temel | degisen


# --- mesaj hazırlama ---

def test_bos_mesaj_gonderilmez():
    assert ab.mesaj_olustur("Bornova", []) is None


def test_uzun_mesaj_kisaltilir():
    mesaj = ab.mesaj_olustur("Bornova", ["a", "b", "c", "d", "e"])
    assert mesaj is not None
    assert mesaj["metin"] == "a\nb\nc\n+2 uyarı daha"
    assert mesaj["baslik"] == "Bornova: bugün için 5 uyarı"
    assert mesaj["adres"] == ab.SITE_ADRESI


def test_duyuru_suzme():
    duyurular = [duyuru(), duyuru(il="Tümü", baslik="Genel"), duyuru(il="Manisa"), duyuru(gonderim_tarihi="2026-12-08"),
                 duyuru(durum="onay bekliyor"), duyuru(ilce="Ödemiş"), duyuru(ilce="Bornova", metin="")]
    assert ab.gunun_duyurulari(duyurular, "İzmir", "Bornova", BUGUN) == [
        "📢 Toplantı: Salı 10:00", "📢 Genel: Salı 10:00", "📢 Toplantı"]


def test_duyuru_dosyasi_okunur(tmp_path):
    dosya = tmp_path / "d.csv"
    dosya.write_text(",".join(ab.DUYURU_SUTUNLARI) + "\n1,İzmir,,Başlık,Metin,2026-12-07,yayında\n", encoding="utf-8")
    assert ab.duyurulari_oku(dosya)[0]["baslik"] == "Başlık"
    assert ab.duyurulari_oku(tmp_path / "yok.csv") == []


def test_gercek_duyuru_dosyasinda_ornek_yok():
    """Duyurular gerçek olmalı; ÖRNEK satır gönderilirse çiftçiyi yanıltır."""
    assert all("ÖRNEK" not in d["baslik"] + d["metin"] for d in ab.duyurulari_oku())


def test_hava_yalniz_bugun_ve_yarin():
    import pandas as pd
    uyarilar = [{"tarih": pd.Timestamp(g), "uyari": "Hafif don", "simge": "🥶", "olcut": "en_dusuk", "deger": -1.0}
                for g in ("2026-12-07", "2026-12-08", "2026-12-09")]
    satirlar = ab.hava_satirlari(uyarilar, BUGUN)
    assert len(satirlar) == 2 and "Pazartesi 7 Ara" in satirlar[0]


def test_zirai_yalniz_ilk_gun_ve_yayindakiler(tmp_path):
    tablo = zirai_tablo(tmp_path,
        f"1,İzmir,,Elma,İçkurdu,ilaçlama,2026-12-07,2026-12-14,,{LINK},2026-12-01,yayında,hayır\n"
        f"2,İzmir,,Elma,Dünkü,ilaçlama,2026-12-06,2026-12-14,,{LINK},2026-12-01,yayında,hayır\n"
        f"3,İzmir,,Elma,Geç eklenen,ilaçlama,2026-12-01,2026-12-14,,{LINK},2026-12-07,yayında,hayır\n"
        "4,İzmir,,Elma,Örnek,ilaçlama,2026-12-07,2026-12-14,ÖRNEK VERİ,,2026-12-07,onay bekliyor,evet\n"
        f"5,İzmir,Ödemiş,Elma,Başka ilçe,ilaçlama,2026-12-07,2026-12-14,,{LINK},2026-12-01,yayında,hayır\n")
    secilen = ab.yeni_zirai_bildirimler(tablo, "İzmir", "Bornova", BUGUN)
    assert [k["zararli"] for k in secilen] == ["Geç eklenen", "İçkurdu"]  # başlangıca göre sıralı


def test_tahmin_yoksa_yine_mesaj_gider(tmp_path):
    tablo = zirai_tablo(tmp_path, f"1,İzmir,,Elma,İçkurdu,ilaçlama,2026-12-07,2026-12-14,,{LINK},2026-12-01,yayında,hayır\n")
    mesaj = ab.gunun_mesaji("İzmir", "Bornova", BUGUN, None, tablo, [duyuru()])
    assert mesaj is not None
    assert mesaj["metin"] == f"🌿 Elma · İçkurdu — ilaçlama {tk.ILAC_NOTU}\n📢 Toplantı: Salı 10:00"


def test_soylenecek_yoksa_mesaj_yok(tmp_path):
    assert ab.gunun_mesaji("İzmir", "Bornova", BUGUN, None, zirai_tablo(tmp_path, ""), []) is None


# --- gönderici ---

ABONE = {"anahtar": "a" * 64, "abonelik": {"endpoint": "https://fcm.googleapis.com/x", "keys": {"p256dh": "p", "auth": "q"}},
         "il": "İzmir", "ilce": "Bornova"}


class SahteCevap:
    def __init__(self, durum):
        self.status_code = durum


def test_grupla_il_ilce_ve_urune_gore():
    gruplar = bg.grupla([ABONE, ABONE | {"anahtar": "b"}, ABONE | {"ilce": "Konak"},
                         ABONE | {"urunler": ["Kiraz", "Elma"]}, ABONE | {"urunler": ["Elma", "Kiraz"]}])
    assert {k: len(v) for k, v in gruplar.items()} == {
        ("İzmir", "Bornova", ()): 2, ("İzmir", "Konak", ()): 1, ("İzmir", "Bornova", ("Elma", "Kiraz")): 2}


def test_urun_secen_yalniz_kendi_urununun_uyarisini_alir(tmp_path):
    tablo = zirai_tablo(tmp_path, f"1,İzmir,,Elma,İçkurdu,ilaçlama,2026-12-07,2026-12-14,,{LINK},2026-12-01,yayında,hayır\n"
                                  f"2,İzmir,,Buğday,Pas,ilaçlama,2026-12-07,2026-12-14,,{LINK},2026-12-01,yayında,hayır\n")
    elmaci = ab.gunun_mesaji("İzmir", "Bornova", BUGUN, None, tablo, [], ["elma"])
    assert elmaci is not None and "Elma" in elmaci["metin"] and "Buğday" not in elmaci["metin"]
    assert ab.gunun_mesaji("İzmir", "Bornova", BUGUN, None, tablo, [], ["Zeytin"]) is None
    hepsi = ab.gunun_mesaji("İzmir", "Bornova", BUGUN, None, tablo, [])
    assert hepsi is not None and "Buğday" in hepsi["metin"] and "Elma" in hepsi["metin"]


def test_urun_listesi_tekrarsiz_ve_sirali():
    assert len(ab.URUNLER) == len(set(ab.URUNLER))
    assert ab.URUNLER.index("Çilek") < ab.URUNLER.index("Domates")
    assert ab.URUNLER.index("Ceviz") < ab.URUNLER.index("Çay")  # Türkçe alfabe sırası
    assert ab.URUNLER.index("Soğan") < ab.URUNLER.index("Şeftali")


@pytest.mark.parametrize("durum,beklenen", [(410, False), (404, False), (500, True), (None, True)])
def test_gecersiz_abonelik_silinir(monkeypatch, durum, beklenen):
    def sahte_webpush(*a, **k):
        raise WebPushException("hata", response=SahteCevap(durum) if durum else None)
    monkeypatch.setattr(bg, "webpush", sahte_webpush)
    assert bg.gonder(ABONE, {"baslik": "x"}, "anahtar") is beklenen


def test_calistir_gonderir_ve_eskileri_siler(monkeypatch):
    giden, silinen = [], []
    monkeypatch.setattr(bg, "aboneleri_getir", lambda a, k: [ABONE, ABONE | {"anahtar": "b" * 64}])
    monkeypatch.setattr(bg, "tahmin_al", lambda *a: None)
    monkeypatch.setattr(bg.ab, "duyurulari_oku", lambda: [duyuru()])
    monkeypatch.setattr(bg, "gonder", lambda abone, mesaj, oz: giden.append(mesaj) or abone["anahtar"] == "a" * 64)
    monkeypatch.setattr(bg, "abonelikleri_sil", lambda a, k, liste: silinen.extend(liste))
    assert bg.calistir("https://ornek", "k", "oz", BUGUN) == (1, 1)
    assert silinen == ["b" * 64] and giden[0]["baslik"] == "Bornova: bugün için uyarı"


def test_hizmet_kapaliyken_hicbir_sey_yapmaz(monkeypatch, capsys):
    monkeypatch.setattr(ab, "ABONE_ADRESI", "")
    assert bg.main([]) == 0
    assert "henüz açılmadı" in capsys.readouterr().out


def test_sir_yoksa_hata_verir(monkeypatch):
    monkeypatch.setattr(ab, "ABONE_ADRESI", "https://ornek")
    monkeypatch.setattr(ab, "VAPID_ACIK_ANAHTAR", "x")
    monkeypatch.delenv("ABONE_ANAHTARI", raising=False)
    assert bg.main([]) == 1


# --- anahtar ve site ---

def _coz(metin: str) -> bytes:
    return base64.urlsafe_b64decode(metin + "=" * (-len(metin) % 4))


def test_vapid_anahtari_gecerli():
    ozel, acik = kur.vapid_uret()
    assert len(_coz(ozel)) == 32 and len(_coz(acik)) == 65
    Vapid02.from_string(ozel)  # pywebpush bu anahtarı okuyabilmeli


def test_bildirim_sayfasi_uretilir(tmp_path):
    uret.uret(tmp_path)
    sayfa = (tmp_path / "bildirim" / "index.html").read_text(encoding="utf-8")
    assert 'id="ac"' in sayfa and "../bildirim.js" in sayfa and "alınmaz" in sayfa
    assert (tmp_path / "sw.js").exists() and (tmp_path / "bildirim.js").exists()
    iller = json.loads((tmp_path / "bildirim" / "konumlar.json").read_text(encoding="utf-8"))
    assert len(iller) == 81 and "Bornova" in iller["İzmir"]
    assert json.loads((tmp_path / "manifest.webmanifest").read_text(encoding="utf-8"))["display"] == "standalone"
    assert 'rel="manifest"' in (tmp_path / "index.html").read_text(encoding="utf-8")
    assert "bildirim/" in (tmp_path / "sitemap.xml").read_text(encoding="utf-8")


def test_uyarili_mesajda_evet_hayir_sorusu_yalniz_duyuruda_yok(tmp_path):
    tablo = zirai_tablo(tmp_path, f"1,İzmir,,Elma,İçkurdu,ilaçlama,2026-12-07,2026-12-14,,{LINK},2026-12-01,yayında,hayır\n")
    uyarili, olaylar = ab.gunun_paketi("İzmir", "Bornova", BUGUN, None, tablo, [])
    assert uyarili is not None and len(olaylar) == 1
    assert uyarili["soru"] is True and uyarili["tarih"] == "2026-12-07" and uyarili["geri"] == ab.ABONE_ADRESI
    yalniz_duyuru, olaylar = ab.gunun_paketi("İzmir", "Bornova", BUGUN, None, zirai_tablo(tmp_path, ""), [duyuru()])
    assert yalniz_duyuru is not None and olaylar == [] and "soru" not in yalniz_duyuru


def test_vapid_gonderen_kutuphanece_kabul_edilir():
    """15-16 Ara: adresteki '/ciftci-platformu/' yolu yüzünden imza atılamıyor, bildirim gitmiyordu."""
    from py_vapid import Vapid01
    from ortak import bildirim_gonderici as bg
    v = Vapid01()
    v.generate_keys()
    v.sign({"sub": bg.GONDEREN, "aud": "https://fcm.googleapis.com"})
    assert bg.GONDEREN == "https://beyzaalicii34-sys.github.io"
