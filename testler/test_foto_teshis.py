"""ortak/foto_model.py (numpy ile model çalıştırma), ortak/foto_teshis.py ve teşhis sayfasının fotoğraf bölümü testleri.

Gerçek model gerekmez: küçük, rastgele ağırlıklı sahte bir model kullanılır.
"""

import io
import json
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from PIL import Image
from streamlit.testing.v1 import AppTest

from ortak import foto_model, foto_teshis
from ortak.urun_adlari import anahtar

KOK = Path(__file__).resolve().parent.parent
SAYFA = str(KOK / "sayfalar" / "teshis.py")
RNG = np.random.default_rng(0)


def _yavas_evrisim(x, w, b, adim, dolgu, grup):
    """Döngülerle, apaçık evrişim (karşılaştırma için)."""
    o, cg, k, _ = w.shape
    xp = np.pad(x, ((0, 0), (dolgu, dolgu), (dolgu, dolgu)))
    ho = (x.shape[1] + 2 * dolgu - k) // adim + 1
    wo = (x.shape[2] + 2 * dolgu - k) // adim + 1
    cikti = np.zeros((o, ho, wo))
    for oc in range(o):
        g = oc // (o // grup)
        for y in range(ho):
            for z in range(wo):
                parca = xp[g * cg:(g + 1) * cg, y * adim:y * adim + k, z * adim:z * adim + k]
                cikti[oc, y, z] = (parca * w[oc]).sum() + b[oc]
    return cikti


@pytest.mark.parametrize("k, adim, dolgu", [(3, 2, 1), (3, 1, 1), (1, 1, 0)])
def test_evrisim_dongulu_hesapla_ayni(k, adim, dolgu):
    x = RNG.standard_normal((4, 9, 7)).astype(np.float32)
    w, b = RNG.standard_normal((5, 4, k, k)).astype(np.float32), RNG.standard_normal(5).astype(np.float32)
    assert np.allclose(foto_model.evrisim(x, w, b, adim, dolgu), _yavas_evrisim(x, w, b, adim, dolgu, 1), atol=1e-4)


@pytest.mark.parametrize("adim", [1, 2])
def test_derinlemesine_evrisim_dongulu_hesapla_ayni(adim):
    x = RNG.standard_normal((6, 8, 8)).astype(np.float32)
    w, b = RNG.standard_normal((6, 1, 3, 3)).astype(np.float32), RNG.standard_normal(6).astype(np.float32)
    assert np.allclose(foto_model.evrisim(x, w, b, adim, 1, 6), _yavas_evrisim(x, w, b, adim, 1, 6), atol=1e-4)


def _sahte_model(yol: Path, siniflar: list[str], ornek: bool = True, bozuk: bool = False) -> Path:
    """MobileNetV2'nin küçük kopyası gibi: conv → (kaydet, 1x1, derinlemesine, 1x1, ekle) → ortalama → doğrusal."""
    a: dict[str, Any] = {
        "k0_w": RNG.standard_normal((4, 3, 3, 3)), "k0_b": RNG.standard_normal(4),
        "k1_w": RNG.standard_normal((8, 4, 1, 1)), "k1_b": RNG.standard_normal(8),
        "k2_w": RNG.standard_normal((8, 1, 3, 3)), "k2_b": RNG.standard_normal(8),
        "k3_w": RNG.standard_normal((4, 8, 1, 1)), "k3_b": RNG.standard_normal(4),
        "son_w": RNG.standard_normal((len(siniflar), 4)), "son_b": RNG.standard_normal(len(siniflar)),
    }
    a = {ad: d.astype(np.float32) for ad, d in a.items()}
    conv = lambda ad, adim, dolgu, grup, akt: {"tur": "conv", "ad": ad, "adim": adim, "dolgu": dolgu, "grup": grup,
                                              "akt": akt}
    yapi = {"surum": 1, "girdi": 32, "siniflar": siniflar, "katmanlar": [
        conv("k0", 2, 1, 1, "relu6"), {"tur": "kaydet"}, conv("k1", 1, 0, 1, "relu6"), conv("k2", 1, 1, 8, "relu6"),
        conv("k3", 1, 0, 1, None), {"tur": "ekle"}, {"tur": "ortalama"}, {"tur": "dogrusal", "ad": "son"}]}
    a["yapi"] = np.array(json.dumps(yapi))
    if ornek:
        a["ornek_girdi"] = RNG.standard_normal((3, 32, 32)).astype(np.float32)
        a["ornek_cikti"] = foto_model.calistir(yapi, a, a["ornek_girdi"]) + (1.0 if bozuk else 0.0)
    np.savez(yol, **a)
    return yol


def _jpg(genislik=60, yukseklik=40) -> bytes:
    tampon = io.BytesIO()
    Image.new("RGB", (genislik, yukseklik), (40, 160, 60)).save(tampon, "JPEG")
    return tampon.getvalue()


SINIFLAR = ["tomato_early_blight", "tomato_healthy", "apple_apple_scab", "tomato_late_blight"]


@pytest.fixture
def her_kaynak_gecerli(monkeypatch):
    """Sayfa mekaniğini gerçek veriyle denemek için kaynak kuralını geçici olarak kapatır."""
    from ortak import veri_okuma
    monkeypatch.setattr(veri_okuma, "kaynakli_mi", lambda kaynak: True)


def test_model_yukle_kendini_sinar(tmp_path):
    yapi, agirliklar = foto_teshis.model_yukle(_sahte_model(tmp_path / "m.npz", SINIFLAR))
    assert yapi["siniflar"] == SINIFLAR and "son_w" in agirliklar
    with pytest.raises(ValueError, match="uyumsuz"):
        foto_teshis.model_yukle(_sahte_model(tmp_path / "bozuk.npz", SINIFLAR, bozuk=True))


def test_fotograf_hazirlama_boyut_ve_dondurme():
    assert foto_teshis.fotografi_hazirla(_jpg(), 32).shape == (3, 32, 32)
    assert foto_teshis.fotografi_hazirla(_jpg(30, 90), 224).shape == (3, 224, 224)  # dik ve küçük fotoğraf
    with pytest.raises(foto_teshis.FotografHatasi):
        foto_teshis.fotografi_hazirla(b"resim degil")
    with pytest.raises(foto_teshis.FotografHatasi, match="büyük"):
        foto_teshis.fotografi_hazirla(b"0" * (foto_teshis.EN_BUYUK_DOSYA + 1))


def test_sonuclar_yalniz_secilen_urun_ve_siralı():
    siniflar = foto_teshis.siniflari_oku()
    yapi = {"siniflar": SINIFLAR}
    puanlar = np.array([2.0, 0.0, 9.0, 1.0])  # elma en yüksek ama domates seçili
    sonuc = foto_teshis.olasi_sonuclar(puanlar, yapi, siniflar, "Domates")
    assert [s["sinif"] for s in sonuc] == ["tomato_early_blight", "tomato_late_blight", "tomato_healthy"]
    assert sonuc[0]["durum"] == "Erken yanıklık (Alternaria)"
    assert abs(sum(s["olasilik"] for s in sonuc) - 1) < 1e-6
    assert foto_teshis.olasi_sonuclar(puanlar, yapi, siniflar, "Fındık") == []


def test_fotograftan_teshis_bastan_sona(tmp_path):
    yapi, agirliklar = foto_teshis.model_yukle(_sahte_model(tmp_path / "m.npz", SINIFLAR))
    sonuc = foto_teshis.fotograftan_teshis(_jpg(), yapi, agirliklar, foto_teshis.siniflari_oku(), "Domates")
    assert len(sonuc) == 3 and sonuc[0]["olasilik"] >= sonuc[-1]["olasilik"]


def test_sinif_tablosu_duzgun():
    siniflar = foto_teshis.siniflari_oku()
    assert siniflar["sinif"].is_unique and not siniflar.isna().any().any()
    assert siniflar["sinif"].str.fullmatch(r"[a-z0-9_]+").all()
    assert {anahtar(u) for u in siniflar["urun"]} == {anahtar(u) for u in
                                                       ["Domates", "Biber", "Patates", "Üzüm", "Elma"]}


def test_defterdeki_motor_kodla_ayni():
    """Colab defteri ortak/foto_model.py'nin kopyasını taşır; ikisi ayrışmasın."""
    defter = json.loads((KOK / "egitim" / "foto_model.ipynb").read_text(encoding="utf-8"))
    hucreler = ["".join(h["source"]) for h in defter["cells"] if h["cell_type"] == "code"]
    motor = next(h for h in hucreler if h.startswith("%%writefile foto_model.py"))
    kod = (KOK / "ortak" / "foto_model.py").read_text(encoding="utf-8")
    assert motor.split("\n", 1)[1].strip() == kod.strip()


def test_yayinda_degilse_sayfa_yakinda_der():
    sayfa = AppTest.from_file(SAYFA, default_timeout=30).run()
    assert not sayfa.exception and not sayfa.get("file_uploader")


def test_yayindaysa_sayfa_fotograf_yukleme_gosterir(tmp_path, monkeypatch, her_kaynak_gecerli):
    model = _sahte_model(tmp_path / "m.npz", SINIFLAR)
    monkeypatch.setattr(foto_teshis, "YAYINDA", True)
    monkeypatch.setattr(foto_teshis, "MODEL_DOSYASI", model)
    sayfa = AppTest.from_file(SAYFA, default_timeout=30).run()
    sayfa.selectbox[0].set_value("Domates").run()  # model domatesi biliyor
    assert not sayfa.exception
    assert sayfa.get("file_uploader")


def test_dogruluk_olcme_betigi(tmp_path):
    from egitim import dogruluk_olc
    model = _sahte_model(tmp_path / "m.npz", SINIFLAR)
    for sinif in ["tomato_early_blight", "bilinmeyen_sinif"]:
        (tmp_path / "foto" / sinif).mkdir(parents=True)
        (tmp_path / "foto" / sinif / "1.jpg").write_bytes(_jpg())
    sonuc = dogruluk_olc.olc(tmp_path / "foto", model)
    assert list(sonuc) == ["tomato_early_blight"] and sonuc["tomato_early_blight"][2] == 1
