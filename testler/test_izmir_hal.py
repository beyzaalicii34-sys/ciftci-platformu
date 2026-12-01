"""cekiciler/izmir_hal.py testleri — internete bağlanmaz; gerçek dosyalardan alınmış küçük örneklerle çalışır."""

import json
from datetime import date

import pandas as pd

from cekiciler.izmir_hal import (
    _yillari_coz, adresleri_oku, api_oku, bos_gun_saklanir_mi, bulten_oku, duz_csv_oku, temizle,
)
from ortak.veritabani import baglan, fiyatlari_yaz

DUZ_CSV = (
    "TARIH;MAL_TURU;MAL_ADI;BIRIM;ASGARI_UCRET;AZAMI_UCRET;ORTALAMA_UCRET\n"
    "2006-01-02;MEYVE;KIVI  YERLI;KG;2;4;3\n"
    "2006-01-02;SEBZE;BIBER  KIL ACI;KG;2;3;2.50\n"
    "2006-01-02;İTHAL..;MUZ;KOLİ;20;30;25\n"
)

# 2025 bülten biçimi (görevli adı satırları yerine sahte "İMZA" satırı)
BULTEN = (
    ';;;"T.C.\nİZMİR BÜYÜKŞEHİR BELEDİYE BAŞKANLIĞI\n";;;;;;;;;;;;;;\n'
    "Bülten Tarihi ;;:;;1.01.2025;;;;;;;;;;;;;\n"
    "Mal Tipi          ;;:;;SEBZE;;;;;;;;;;;;;\n"
    "S.No;Ürün Adı;;;;Birimi;Asgari Fiyatı;;Azami Fiyatı;Ort. Fiyat;;S.No;Ürün Adı;;Birimi;Asgari Fiyatı;Azami Fiyatı;Ort. Fiyat\n"
    "1;BAKLA;;;;KG;30;;60;45;;2;BİBER  DOLMA;;KG;25;60;42,5\n"
    "65;Y.TERE;;;;BAĞ;3;;7;5;;;;;;;;\n"
    ";;;;;;;;;;;;;İMZA;;;;\n"
    "Bülten Tarihi ;;:;;2.01.2025;;;;;;;;;;;;;\n"
    "Mal Tipi          ;;:;;İTHAL;;;;;;;;;;;;;\n"
    "1;ANANAS;;;;ADET;1.100;;1.300,5;1.200;;;;;;;;\n"
)

API = {"BultenTarihi": "2026-11-30T00:00:00", "HalFiyatListesi": [
    {"OrtalamaUcret": 125, "MalAdi": "ANANAS", "Birim": "ADET", "AsgariUcret": 100, "AzamiUcret": 150,
     "MalTipAdi": "İTHAL", "HalTuru": 1},
]}


def test_duz_csv(tmp_path):
    yol = tmp_path / "2006.csv"
    yol.write_text(DUZ_CSV, encoding="utf-8-sig")
    temiz = temizle(duz_csv_oku(yol))
    assert len(temiz) == 3
    biber = temiz[temiz["ham_urun"] == "BIBER KIL ACI"].iloc[0]
    assert biber["tarih"] == "2006-01-02"
    assert biber["ortalama"] == 2.5
    assert biber["birim"] == "kg"
    assert set(temiz["urun_turu"]) == {"Meyve", "Sebze", "İthal"}
    assert set(temiz["birim"]) == {"kg", "koli"}


def test_bulten_iki_sutun_ve_virgul(tmp_path):
    yol = tmp_path / "2025.csv"
    yol.write_text(BULTEN, encoding="cp1254")
    ham = bulten_oku(yol)
    assert list(ham["ham_urun"]) == ["BAKLA", "BİBER  DOLMA", "Y.TERE", "ANANAS"]
    temiz = temizle(ham)
    dolma = temiz[temiz["ham_urun"] == "BİBER DOLMA"].iloc[0]
    assert (dolma["tarih"], dolma["ortalama"], dolma["urun_turu"]) == ("2025-01-01", 42.5, "Sebze")
    ananas = temiz[temiz["ham_urun"] == "ANANAS"].iloc[0]
    assert (ananas["tarih"], ananas["en_yuksek"], ananas["urun_turu"]) == ("2025-01-02", 1300.5, "İthal")
    assert "İMZA" not in " ".join(temiz["ham_urun"])  # imza/görevli satırları alınmaz


def test_api(tmp_path):
    yol = tmp_path / "gun.json"
    yol.write_text(json.dumps(API), encoding="utf-8")
    temiz = temizle(api_oku(yol))
    assert temiz.iloc[0][["tarih", "urun", "birim", "ortalama"]].tolist() == ["2026-11-30", "Ananas", "adet", 125]


def test_bos_api_gunu(tmp_path):
    yol = tmp_path / "pazar.json"
    yol.write_text(json.dumps({"BultenTarihi": None, "HalFiyatListesi": []}), encoding="utf-8")
    assert len(temizle(api_oku(yol))) == 0


def test_tekrar_yazinca_cogalmaz(tmp_path):
    yol = tmp_path / "2006.csv"
    yol.write_text(DUZ_CSV, encoding="utf-8-sig")
    baglanti = baglan(tmp_path / "deneme.db")
    temiz = temizle(duz_csv_oku(yol))
    fiyatlari_yaz(baglanti, temiz)
    fiyatlari_yaz(baglanti, temiz)
    assert baglanti.execute("SELECT COUNT(*) FROM fiyatlar").fetchone()[0] == 3


def test_adres_listesi_tam():
    adresler = adresleri_oku()
    assert list(adresler["yil"]) == list(range(2006, 2026))
    assert set(adresler["bicim"]) == {"duz_csv", "bulten"}
    assert not adresler["adres"].str.contains("/api/").any()  # robots.txt: /api/ yasak


def test_yakin_bos_gun_saklanmaz_eski_bos_gun_saklanir():
    bugun = date(2026, 12, 1)
    assert not bos_gun_saklanir_mi(date(2026, 12, 1), bugun)    # bugün: bülten sonra çıkabilir
    assert not bos_gun_saklanir_mi(date(2026, 11, 28), bugun)   # 3 gün önce: hâlâ yeniden sorulur
    assert bos_gun_saklanir_mi(date(2026, 11, 27), bugun)       # daha eski: pazar/bayram, saklanır


def test_yillari_coz():
    assert _yillari_coz("2006-2008") == [2006, 2007, 2008]
    assert _yillari_coz("2006,2024,2025") == [2006, 2024, 2025]


def test_tarih_bicimleri():
    ham = pd.DataFrame({
        "tarih": ["2024-01-02", "02.01.2024", "2024-01-02 00:00:00"], "urun_turu": ["SEBZE"] * 3,
        "ham_urun": ["A", "B", "C"], "birim": ["KG"] * 3, "en_dusuk": ["1"] * 3, "en_yuksek": ["2"] * 3,
        "ortalama": ["1.5"] * 3,
    })
    assert set(temizle(ham)["tarih"]) == {"2024-01-02"}
