"""Web sürümü hal fiyatı yenileyici: biçim uygulamanın sunucusuyla aynı, çöken kaynak eski dosyayı silmez. İnternete çıkılmaz."""

import json
from datetime import date

from web import uygulama_fiyat as uf

BUGUN = date(2026, 12, 19)
IZMIR = {"BultenTarihi": "2026-12-18T00:00:00", "HalFiyatListesi": [
    {"MalAdi": "DOMATES  SALKIM", "MalTipAdi": "SEBZE", "Birim": "KG", "AsgariUcret": 20, "AzamiUcret": 40, "OrtalamaUcret": 30},
    {"MalAdi": "LEVREK", "MalTipAdi": "BALIK", "Birim": "KG", "AsgariUcret": 300, "AzamiUcret": 400, "OrtalamaUcret": 350},
    {"MalAdi": "ELMA", "MalTipAdi": "MEYVE", "Birim": "KG", "AsgariUcret": 0, "AzamiUcret": 0, "OrtalamaUcret": 0}]}
BURSA = [{"KategoriIsim": "Meyve", "urun_ad": "ARMUT", "min": "60,00", "max": "100,00", "tarih": "22.10.2026", "br": "Kg."}]


def sahte(adres: str) -> tuple[int, str]:
    if "izmir" in adres:
        return (200, json.dumps(IZMIR)) if adres.endswith("2026-12-18") else (204, "")
    return 200, json.dumps(BURSA)


def oku(klasor, ad):
    return json.loads((klasor / ad).read_text(encoding="utf-8"))


def test_dosyalar_sunucu_bicimiyle_yazilir(tmp_path):
    durum = uf.yenile(tmp_path, sahte, BUGUN)
    assert durum["izmir"].startswith("tamam") and durum["bursa"].startswith("tamam")
    izmir = oku(tmp_path, "hal_izmir.json")
    assert izmir["son_bulten"] == "2026-12-18" and izmir["eski"] is False
    assert izmir["fiyatlar"] == [{"urun": "Domates Salkım", "tur": "Sebze", "birim": "kg", "en_dusuk": 20.0, "en_yuksek": 40.0, "ortalama": 30.0}]
    assert oku(tmp_path, "gecmis_izmir.json")["Domates Salkım|kg"]["noktalar"][0]["tarih"] == "2026-12-18"
    bursa = oku(tmp_path, "hal_bursa.json")
    assert bursa["eski"] is True and bursa["fiyatlar"][0]["en_dusuk"] == 60.0  # 22 Ekim: güncel değil
    assert [h["kod"] for h in oku(tmp_path, "haller.json")] == ["izmir", "bursa"]
    assert "fiyatlar" not in oku(tmp_path, "haller.json")[0]


def test_coken_kaynak_eski_dosyayi_korur(tmp_path):
    uf.yenile(tmp_path, sahte, BUGUN)
    durum = uf.yenile(tmp_path, lambda adres: (500, "") if "bursa" in adres else sahte(adres), BUGUN)
    assert durum["bursa"].startswith("eski dosya kaldı")
    assert oku(tmp_path, "hal_bursa.json")["fiyatlar"]  # silinmedi
    assert len(oku(tmp_path, "haller.json")) == 2
