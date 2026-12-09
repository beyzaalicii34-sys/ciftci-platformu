"""ortak/zirai_bildirimler.py testleri — geçici dosyayla çalışır, gerçek veri dosyasına dokunmaz."""

from datetime import date

import pytest

from ortak import zirai_bildirimler as zb

BASLIK = ",".join(zb.SUTUNLAR) + "\n"
SATIRLAR = [
    "1,İzmir,,Elma,İçkurdu,ilaçlama,2026-12-07,2026-12-14,Açıklama,https://izmir.tarimorman.gov.tr/x,2026-12-06,yayında,hayır",
    "2,İzmir,Ödemiş,Elma,İçkurdu,ilaçlama,2026-12-07,2026-12-14,Açıklama,https://x.gov.tr,2026-12-06,yayında,",
    "3,İzmir,,Buğday,Üst gübre,gübreleme,2026-12-07,2026-12-14,ÖRNEK,,2026-12-06,onay bekliyor,evet",
    "4,İzmir,,Elma,Karaleke,ilaçlama,2026-12-07,2026-12-14,Linksiz,,2026-12-06,yayında,",
    "5,İzmir,,Elma,Eski,ilaçlama,2026-11-01,2026-11-10,Bitmiş,https://x.gov.tr,2026-12-06,yayında,",
    "6,İzmir,,Elma,Kaldırılan,ilaçlama,2026-12-07,2026-12-14,K,https://x.gov.tr,2026-12-06,kaldırıldı,",
    "7,Ankara,,Elma,Hatalı tarih,ilaçlama,07.12.2026,2026-12-14,H,https://x.gov.tr,2026-12-06,yayında,",
]
BUGUN = date(2026, 12, 7)


@pytest.fixture
def dosya(tmp_path):
    yol = tmp_path / "bildirimler.csv"
    yol.write_text(BASLIK + "\n".join(SATIRLAR) + "\n", encoding="utf-8")
    return yol


def numaralar(kayitlar):
    return [k["no"] for k in kayitlar]


def test_hatali_satir_raporlanir_cokertmez(dosya):
    tablo, sorunlar = zb.bildirimleri_oku(dosya)
    assert len(tablo) == 6
    assert sorunlar == ["8. satır: tarih YYYY-AA-GG biçiminde değil"]


def test_sitede_yalniz_yayinda_kaynakli_ornek_olmayan(dosya):
    tablo, _ = zb.bildirimleri_oku(dosya)
    assert numaralar(zb.ilgili_bildirimler(tablo, "İzmir", "Bornova", [], BUGUN, 7)) == ["1"]


def test_ilce_bildirimi_yalniz_o_ilcede(dosya):
    tablo, _ = zb.bildirimleri_oku(dosya)
    assert numaralar(zb.ilgili_bildirimler(tablo, "İzmir", "Ödemiş", [], BUGUN, 7)) == ["1", "2"]


def test_urune_gore_suzer(dosya):
    tablo, _ = zb.bildirimleri_oku(dosya)
    assert zb.ilgili_bildirimler(tablo, "İzmir", "Bornova", ["Buğday"], BUGUN, 7) == []


def test_yonetici_modunda_onay_bekleyen_ve_ornek_gorunur(dosya):
    tablo, _ = zb.bildirimleri_oku(dosya)
    assert numaralar(zb.ilgili_bildirimler(tablo, "İzmir", "Bornova", [], BUGUN, 7, tumu=True)) == ["1", "3", "4"]


def test_bildirim_yoksa_bos_liste(tmp_path):
    tablo, sorunlar = zb.bildirimleri_oku(tmp_path / "yok.csv")
    assert zb.ilgili_bildirimler(tablo, "İzmir", "Bornova", [], BUGUN, 7) == [] and sorunlar == []


def test_ekleme_onay_bekliyor_baslar_ve_yayina_alinir(dosya):
    no = zb.bildirim_ekle({"il": "Manisa", "urun": "Üzüm", "zararli": "Salkım güvesi", "islem_turu": "ilaçlama",
                           "baslangic": "2026-12-08", "bitis": "2026-12-12", "kaynak_linki": "https://x.gov.tr",
                           "durum": "yayında"}, dosya, bugun=BUGUN)
    assert no == 8
    tablo, _ = zb.bildirimleri_oku(dosya)
    assert zb.ilgili_bildirimler(tablo, "Manisa", "Salihli", [], BUGUN, 7) == []  # henüz onaylanmadı
    zb.durum_degistir(no, zb.YAYINDA, dosya)
    tablo, _ = zb.bildirimleri_oku(dosya)
    assert numaralar(zb.ilgili_bildirimler(tablo, "Manisa", "Salihli", [], BUGUN, 7)) == ["8"]


def test_gecersiz_ekleme_reddedilir(dosya):
    with pytest.raises(ValueError, match="bitiş"):
        zb.bildirim_ekle({"il": "Manisa", "urun": "Üzüm", "islem_turu": "ilaçlama",
                          "baslangic": "2026-12-12", "bitis": "2026-12-08"}, dosya)


def test_projedeki_ornek_kayitlar_sitede_gorunmez():
    tablo, sorunlar = zb.bildirimleri_oku()
    assert sorunlar == []
    for kayit in tablo.to_dict("records"):
        if zb.ornek_mi(kayit):
            assert not zb.yayinlanabilir_mi(kayit) and "ÖRNEK" in kayit["aciklama"]


def test_gercek_kayitlarin_yeri_konum_listesinde_var():
    """'Elazığ' / 'Elâzığ' gibi yazım farkı duyuruyu o ildeki herkesten gizler."""
    from ortak import hava
    konumlar = hava.konumlari_oku()
    yerler = set(zip(konumlar["il"], konumlar["ilce"])) | {(il, "") for il in konumlar["il"]}
    tablo, _ = zb.bildirimleri_oku()
    assert [k["no"] for k in tablo.to_dict("records") if (k["il"], k["ilce"]) not in yerler] == []
