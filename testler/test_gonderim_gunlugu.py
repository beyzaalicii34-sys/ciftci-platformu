"""ortak/gonderim_gunlugu.py ve göndericinin pazar özeti testleri — internete çıkmaz, geçici dosya kullanır."""

from datetime import date

import pandas as pd
import pytest

from ortak import bildirim_gonderici as bg
from ortak import gonderim_gunlugu as gg

PAZAR = date(2026, 12, 13)
DON = {"tarih": pd.Timestamp("2026-12-09"), "uyari": "Hafif don", "olcut": "en_dusuk", "deger": -1.44}
ELMA = {"urun": "Elma", "zararli": "Elma içkurdu", "baslangic": "2026-12-10"}
BUGDAY = {"urun": "Buğday", "zararli": "Süne", "baslangic": "2026-12-10"}


@pytest.fixture(autouse=True)
def gecici_gunluk(tmp_path, monkeypatch):
    dosya = tmp_path / "gunluk.csv"
    monkeypatch.setattr(gg, "GUNLUK_DOSYASI", dosya)
    return dosya


def olaylar_yaz():
    gg.ekle(gg.hava_olaylari([DON], "İzmir", "Bornova", date(2026, 12, 8))
            + gg.zirai_olaylari([ELMA, BUGDAY], "İzmir", "Bornova", date(2026, 12, 10)))


def gecmis(en_dusuk_9_ara: float) -> pd.DataFrame:
    return pd.DataFrame({"tarih": pd.to_datetime(["2026-12-08", "2026-12-09"]),
                         "en_dusuk": [3.0, en_dusuk_9_ara], "en_yuksek": [12.0, 10.0]})


def test_ayni_uyari_ikinci_gun_tekrar_yazilmaz():
    gg.ekle(gg.hava_olaylari([DON], "İzmir", "Bornova", date(2026, 12, 8)))
    assert gg.ekle(gg.hava_olaylari([DON], "İzmir", "Bornova", date(2026, 12, 9))) == 0  # "yarın" → "bugün"
    assert len(gg.oku()) == 1


def test_ozet_urun_sececek_ve_gerceklesen_degeri_yazar():
    olaylar_yaz()
    olaylar = gg.yerin_olaylari(gg.oku(), "İzmir", "Bornova", ["elma"], date(2026, 12, 7), PAZAR)
    mesaj = gg.ozet_mesaji(olaylar, gecmis(-2.1), "Bornova")
    assert mesaj is not None
    assert mesaj["baslik"] == "Bornova: haftalık özet"
    assert "1 hava uyarısı, 1 zirai uyarı (Elma Elma içkurdu)" in mesaj["metin"]
    assert "Süne" not in mesaj["metin"]
    assert "Çarşamba 9 Ara gecesi hafif don uyarısı vermiştik. Tahmin −1,4 °C, kayıtlara göre −2,1 °C." in mesaj["metin"]


def test_kayit_yoksa_gerceklesen_satiri_yok_uydurulmaz():
    olaylar_yaz()
    olaylar = gg.yerin_olaylari(gg.oku(), "İzmir", "Bornova", None, date(2026, 12, 7), PAZAR)
    mesaj = gg.ozet_mesaji(olaylar, pd.DataFrame(), "Bornova")
    assert mesaj is not None and "kayıtlara göre" not in mesaj["metin"]
    assert "2 zirai uyarı" in mesaj["metin"]


def test_uyari_yoksa_ozet_gitmez_ve_baska_ilce_karismaz():
    olaylar_yaz()
    assert gg.yerin_olaylari(gg.oku(), "İzmir", "Konak", None, date(2026, 12, 7), PAZAR) == []
    assert gg.ozet_mesaji([], pd.DataFrame(), "Konak") is None


def test_ozet_abonelik_gununden_once_baslamaz():
    assert gg.ozet_araligi(PAZAR, "2026-12-11") == date(2026, 12, 11)
    assert gg.ozet_araligi(PAZAR, "") == date(2026, 12, 7)
    assert gg.ozet_araligi(PAZAR, None) == date(2026, 12, 7)


def test_ozet_yalniz_pazar():
    assert gg.ozet_zamani_mi(PAZAR)
    assert not gg.ozet_zamani_mi(date(2026, 12, 12))


def test_pazar_gunu_ozet_gonderilir(monkeypatch):
    olaylar_yaz()
    abone = {"anahtar": "a" * 64, "abonelik": {}, "il": "İzmir", "ilce": "Bornova", "urunler": [], "tarih": ""}
    yeni = {**abone, "anahtar": "b" * 64, "tarih": "2026-12-12"}  # dünkü abone: o günden beri uyarı yok
    giden = []
    monkeypatch.setattr(bg, "aboneleri_getir", lambda a, k: [abone, yeni])
    monkeypatch.setattr(bg, "tahmin_al", lambda *a: None)
    monkeypatch.setattr(bg, "gecmis_al", lambda *a: gecmis(-2.1))
    monkeypatch.setattr(bg.ab, "duyurulari_oku", lambda: [])
    monkeypatch.setattr(bg, "gonder", lambda ab_, mesaj, oz: giden.append((ab_["anahtar"], mesaj)) or True)
    monkeypatch.setattr(bg, "abonelikleri_sil", lambda *a: None)
    assert bg.calistir("https://ornek", "k", "oz", PAZAR) == (1, 0)
    assert giden[0][0] == "a" * 64 and giden[0][1]["baslik"] == "Bornova: haftalık özet"


def test_evet_sayisi_yalniz_aralikta_ve_tekrarsiz():
    assert gg.evet_sayisi(["2026-12-01", "2026-12-08", "2026-12-08", "2026-12-10"], date(2026, 12, 7), PAZAR) == 2
    assert gg.evet_sayisi(None, date(2026, 12, 7), PAZAR) == 0


def test_ozette_evet_satiri_yalniz_cevap_varsa():
    olaylar_yaz()
    olaylar = gg.yerin_olaylari(gg.oku(), "İzmir", "Bornova", None, date(2026, 12, 7), PAZAR)
    evetli = gg.ozet_mesaji(olaylar, pd.DataFrame(), "Bornova", evet=2)
    evetsiz = gg.ozet_mesaji(olaylar, pd.DataFrame(), "Bornova")
    assert evetli is not None and "Uyarılarımızla 2 kez önlem aldınız (sizin cevabınız)." in evetli["metin"]
    assert evetsiz is not None and "önlem aldınız" not in evetsiz["metin"]


def test_gec_onaylanan_zirai_bildirim_bir_kez_gider(tmp_path):
    from ortak import anlik_bildirim as ab
    from ortak import zirai_bildirimler as zb
    dosya = tmp_path / "zirai.csv"
    dosya.write_text(",".join(zb.SUTUNLAR) + "\n" + "1,Malatya,,Kayısı,Çil,ilaçlama,2026-11-11,2026-12-31,Açıklama,"
                     "https://malatya.tarimorman.gov.tr/d,2026-12-08,yayında,\n", encoding="utf-8")
    tablo = zb.bildirimleri_oku(dosya)[0]
    ilk = ab.yeni_zirai_bildirimler(tablo, "Malatya", "Battalgazi", date(2026, 12, 9), gg.gonderilenler(gg.oku()))
    assert len(ilk) == 1  # eklenme 8 Ara, onay sonrası 9 Ara'da yine gider
    gg.ekle(gg.zirai_olaylari(ilk, "Malatya", "Battalgazi", date(2026, 12, 9)))
    assert ab.yeni_zirai_bildirimler(tablo, "Malatya", "Battalgazi", date(2026, 12, 10), gg.gonderilenler(gg.oku())) == []
    assert len(ab.yeni_zirai_bildirimler(tablo, "Malatya", "Yeşilyurt", date(2026, 12, 10), gg.gonderilenler(gg.oku()))) == 1
