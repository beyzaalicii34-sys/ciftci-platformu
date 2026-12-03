"""Tarla fotoğraflarında modelin doğruluğunu ölçer (yayın kararı için). Fotoğraflar git'e girmez.

Fotoğrafları sınıf adıyla klasörlere koyun (adlar: veri/foto_siniflar.csv "sinif" sütunu), örnek:
    veri/ham/tarla_foto/tomato_early_blight/1.jpg
Çalıştırma:  python egitim/dogruluk_olc.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ortak import foto_teshis  # noqa: E402

KLASOR = foto_teshis.KOK / "veri" / "ham" / "tarla_foto"
UZANTILAR = {".jpg", ".jpeg", ".png", ".webp"}


def olc(klasor: Path = KLASOR, model: Path | None = None) -> dict:
    """Her sınıf klasörü için {sinif: (ilk_sirada_dogru, ilk_3te_dogru, toplam)}; bilinmeyen klasörler atlanır."""
    yapi, agirliklar = foto_teshis.model_yukle(model)
    siniflar = foto_teshis.siniflari_oku()
    urunu = dict(zip(siniflar["sinif"], siniflar["urun"]))
    sonuc = {}
    for alt in sorted(p for p in klasor.iterdir() if p.is_dir()):
        if alt.name not in urunu or alt.name not in yapi["siniflar"]:
            print(f"Atlandı (bilinmeyen sınıf adı): {alt.name}")
            continue
        bir = uc = toplam = 0
        for dosya in sorted(alt.iterdir()):
            if dosya.suffix.lower() not in UZANTILAR:
                continue
            try:
                tahmin = foto_teshis.fotograftan_teshis(dosya.read_bytes(), yapi, agirliklar, siniflar,
                                                        urunu[alt.name])
            except foto_teshis.FotografHatasi as hata:
                print(f"Açılamadı: {dosya.name} ({hata})")
                continue
            adlar = [t["sinif"] for t in tahmin]
            toplam += 1
            bir += adlar[:1] == [alt.name]
            uc += alt.name in adlar
        sonuc[alt.name] = (bir, uc, toplam)
    return sonuc


def yazdir(sonuc: dict) -> None:
    print(f"{'Sınıf':45s} {'1. sırada':>10s} {'İlk 3te':>8s} {'Fotoğraf':>9s}")
    for sinif, (bir, uc, toplam) in sonuc.items():
        print(f"{sinif:45s} {bir:>10d} {uc:>8d} {toplam:>9d}")
    toplam = sum(t for *_, t in sonuc.values())
    if toplam:
        bir = sum(b for b, _, _ in sonuc.values())
        uc = sum(u for _, u, _ in sonuc.values())
        print(f"\nToplam {toplam} fotoğraf · 1. sırada doğru %{bir / toplam * 100:.0f} · ilk 3te doğru %{uc / toplam * 100:.0f}")
        print("Not: sonuç yalnız seçilen ürünün hastalıkları arasından seçilir (sitedeki gibi).")


if __name__ == "__main__":
    if not foto_teshis.MODEL_DOSYASI.exists():
        sys.exit(f"Model yok: {foto_teshis.MODEL_DOSYASI} (Colab defterinin ürettiği dosyayı buraya koyun)")
    if not KLASOR.exists():
        sys.exit(f"Fotoğraf klasörü yok: {KLASOR}")
    yazdir(olc())
