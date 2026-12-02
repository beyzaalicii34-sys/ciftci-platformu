"""cekiciler/konya_hal.py testleri — internete bağlanmaz; gerçek dosyanın biçiminde küçük bir örnekle çalışır."""

from cekiciler.konya_hal import KAYNAK, oku, temizle
from ortak.urun_adlari import adlari_birlestir
from ortak.veritabani import baglan, fiyatlari_yaz

CSV = (
    "tarih,urun_ad,birim,tur,en_dusuk_fiyat,en_yuksek_fiyat\n"
    "2023-12-25,BİBER (Çarli),Kg,0,20,30\n"
    "2023-12-25,ARMUT( Ankara ),Kg,1,15,25\n"
    "2023-12-25,MAYDONOZ (Bağ),Demet,0,5,8\n"
    "2023-12-25,MAYDONOZ (Bağ),Demet,0,6,9\n"      # tekrar eden satır
    "2023-12-25,AYVA,Kg,1,0.55,0.30\n"             # en düşük > en yüksek
    "2023-12-25,KİVİ,Kg,1,0,10\n"                  # sıfır fiyat
    "2018-11-08,MUZ (İthal),Kg,1,130,175\n"        # koli fiyatı
    "2019-06-03,MUZ (İthal),Kg,1,11,13\n"          # gerçek kg fiyatı (kalır)
)


def _temiz(tmp_path):
    yol = tmp_path / "konya.csv"
    yol.write_text(CSV, encoding="utf-8")
    return temizle(oku(yol))


def test_sutunlar_turler_birimler(tmp_path):
    temiz, _ = _temiz(tmp_path)
    biber = temiz[temiz["ham_urun"] == "BİBER (Çarli)"].iloc[0]
    assert (biber["tarih"], biber["urun_turu"], biber["birim"], biber["en_dusuk"], biber["en_yuksek"]) == \
        ("2023-12-25", "Sebze", "kg", 20.0, 30.0)
    assert biber["il"] == "Konya" and biber["kaynak"] == KAYNAK
    assert temiz["ortalama"].isna().all()  # kaynakta ortalama yok, uydurulmaz
    assert "ARMUT (Ankara)" in set(temiz["ham_urun"])  # boşluklar düzeltildi
    assert set(temiz["birim"]) == {"kg", "demet"}


def test_hatali_satirlar_alinmaz(tmp_path):
    temiz, atilanlar = _temiz(tmp_path)
    assert len(temiz) == 4
    assert atilanlar.to_dict() == {
        "tekrar eden satır": 1, "en düşük > en yüksek": 1, "boş, sıfır ya da negatif fiyat": 1,
        "ithal muz koli fiyatı (2009–2019)": 1,
    }
    muz = temiz[temiz["ham_urun"] == "MUZ (İthal)"]
    assert list(muz["tarih"]) == ["2019-06-03"]


def test_veritabanina_yazma_ve_ad(tmp_path):
    temiz, _ = _temiz(tmp_path)
    baglanti = baglan(tmp_path / "vt.db")
    fiyatlari_yaz(baglanti, temiz)
    adlari_birlestir(baglanti, KAYNAK)
    adlar = {r[0] for r in baglanti.execute("SELECT urun FROM fiyatlar WHERE kaynak = ?", (KAYNAK,))}
    assert {"Biber (Çarli)", "Armut (Ankara)", "Maydonoz (Bağ)", "Muz (İthal)"} == adlar
