"""cekiciler/konumlar.py testleri — küçük sahte bir TR.zip ile (internet yok)."""

import zipfile

from cekiciler.konumlar import ad_temizle, konum_tablosu, satirlari_oku


def geoname(gid, ad, enlem, boylam, kod, admin1):
    """GeoNames 'geoname' biçiminde 19 sütunlu, sekmeyle ayrılmış tek satır."""
    alanlar = [gid, ad, ad, "", enlem, boylam, "A", kod, "TR", "", admin1, "", "", "", "0", "", "0",
               "Europe/Istanbul", "2024-01-01"]
    return "\t".join(alanlar)


def sahte_zip(yol):
    satirlar = [
        geoname("1", "İzmir", "38.5", "27.5", "ADM1", "35"),
        geoname("2", "Ödemiş İlçesi", "38.23", "27.97", "ADM2", "35"),
        geoname("3", "Bornova", "38.47", "27.22", "ADM2", "35"),
        geoname("4", "Ankara", "39.9", "32.8", "ADM1", "68"),
        geoname("5", "Polatlı", "39.58", "32.15", "ADM2", "68"),
        geoname("6", "Bir Köy", "38.0", "27.0", "PPL", "35"),       # köy: alınmaz
        geoname("7", "Eski İlçe", "38.0", "27.0", "ADM2H", "35"),   # tarihî sınır: alınmaz
    ]
    with zipfile.ZipFile(yol, "w") as arsiv:
        arsiv.writestr("TR.txt", "\n".join(satirlar) + "\n")


def test_ad_temizle():
    assert ad_temizle("Ödemiş İlçesi") == "Ödemiş"
    assert ad_temizle("İzmir Province") == "İzmir"
    assert ad_temizle("Bornova") == "Bornova"


def test_konum_tablosu(tmp_path):
    yol = tmp_path / "TR.zip"
    sahte_zip(yol)
    tablo = konum_tablosu(satirlari_oku(yol))
    assert list(tablo.columns) == ["il", "ilce", "enlem", "boylam"]
    assert len(tablo) == 3
    odemis = tablo[tablo["ilce"] == "Ödemiş"].iloc[0]
    assert (odemis["il"], odemis["enlem"], odemis["boylam"]) == ("İzmir", 38.23, 27.97)
    assert "Bir Köy" not in set(tablo["ilce"]) and "Eski İlçe" not in set(tablo["ilce"])
