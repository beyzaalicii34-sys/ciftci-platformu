"""egitim/foto_model.ipynb (Colab eğitim defteri) dosyasını üretir. ortak/foto_model.py değişince yeniden çalıştırın:

    python egitim/defter_uret.py
"""

import json
from pathlib import Path

import pandas as pd

KOK = Path(__file__).resolve().parent.parent
CIKTI = KOK / "egitim" / "foto_model.ipynb"

GIRIS = """# Fotoğraftan hastalık modeli — eğitim defteri (Çiftçi Platformu)

**Ne yapar:** Açık veri setlerindeki yaprak fotoğraflarıyla küçük bir model (MobileNetV2) eğitir ve sitenin
kullandığı `foto_model.npz` dosyasını üretir.

**Nasıl çalıştırılır (Google Colab, ücretsiz):**
1. Üst menü → **Çalışma zamanı → Çalışma zamanı türünü değiştir → T4 GPU** → Kaydet.
2. **Çalışma zamanı → Tümünü çalıştır.** Süre: yaklaşık 1–2 saat (tahmin, doğrulanmadı).
3. Sonda `foto_model.npz` bilgisayara iner. Proje klasöründe **`veri/islenmis/`** içine koyun.

**Veri setleri ve lisansları** (proje kuralı: yalnız açık veri; lisanslar doğrulanmadı, bkz. `docs/arastirma/C2_ucretsiz_model.md`):
- PlantVillage — CC0 1.0 (laboratuvar fotoğrafı). Her zaman kullanılır.
- PlantDoc — CC BY 4.0, tarla fotoğrafı ama internetten toplanmış (tek tek fotoğrafların hakkı belirsiz).
  **Varsayılan: kapalı.** Proje sahibi riski kabul ederse aşağıda `KULLAN_PLANTDOC = True` yapın.
- Zeytin yaprağı (Roboflow, CC BY 4.0) — Roboflow'dan elle indirilen zip yüklenir. **Varsayılan: kapalı.**
"""

AYARLAR = """# --- Ayarlar ---
KULLAN_PLANTDOC = False   # True: PlantDoc tarla fotoğrafları da eğitime girer (lisans riskini proje sahibi kabul etmeli)
KULLAN_ZEYTIN = False     # True: zeytin zip'i yüklemeniz istenir (klasör başına bir hastalık)
URUNLER = ("apple", "grape", "pepper", "potato", "tomato")  # PlantVillage'dan alınacak ürünler
EPOK = 6                  # eğitim turu sayısı
TOHUM = 42
KLASOR = "/content/veri/egitim"
TARLA_KLASORU = "/content/veri/tarla_test"   # PlantDoc'un test bölümü: tarla doğruluğunu ölçmek için
BEKLENEN = set({beklenen})  # veri/foto_siniflar.csv'deki sınıflar
"""

YARDIMCI = """import os, re, shutil, random, json
from pathlib import Path
import numpy as np
from PIL import Image

def anahtar(ad):
    \"\"\"'Pepper,_bell___Bacterial_spot' → 'pepper_bell_bacterial_spot'\"\"\"
    return re.sub(r"[^a-z0-9]+", "_", ad.lower()).strip("_")

def kaydet(resim, klasor, ad):
    os.makedirs(klasor, exist_ok=True)
    resim.convert("RGB").save(os.path.join(klasor, ad), "JPEG", quality=95)
"""

PLANTVILLAGE = """# --- PlantVillage (CC0) indir ve ürünlere göre klasörlere ayır ---
import tensorflow_datasets as tfds
kume, bilgi = tfds.load("plant_village", split="train", with_info=True, as_supervised=True)
adlar = bilgi.features["label"].names
alinan = {}
for i, (resim, etiket) in enumerate(tfds.as_numpy(kume)):
    sinif = anahtar(adlar[etiket])
    if sinif.startswith(URUNLER):
        kaydet(Image.fromarray(resim), f"{KLASOR}/{sinif}", f"pv_{i}.jpg")
        alinan[sinif] = alinan.get(sinif, 0) + 1
for sinif, sayi in sorted(alinan.items()):
    print(f"{sinif:55s} {sayi}")
eksik = set(alinan) - BEKLENEN
print("CSV'de olmayan sınıflar (veri/foto_siniflar.csv'ye eklenmeli):", eksik or "yok")
"""

PLANTDOC = """# --- PlantDoc (CC BY 4.0, isteğe bağlı): eğitim bölümü eğitime, test bölümü tarla ölçümüne ---
# Klasör adı eşleştirmesi doğrulanmadı: eşleşmeyen klasörler aşağıda yazdırılır.
PLANTDOC_ESLESME = {
    "Apple Scab Leaf": "apple_apple_scab", "Apple leaf": "apple_healthy", "Apple rust leaf": "apple_cedar_apple_rust",
    "Bell_pepper leaf": "pepper_bell_healthy", "Bell_pepper leaf spot": "pepper_bell_bacterial_spot",
    "Potato leaf early blight": "potato_early_blight", "Potato leaf late blight": "potato_late_blight",
    "Tomato Early blight leaf": "tomato_early_blight", "Tomato Septoria leaf spot": "tomato_septoria_leaf_spot",
    "Tomato leaf": "tomato_healthy", "Tomato leaf bacterial spot": "tomato_bacterial_spot",
    "Tomato leaf late blight": "tomato_late_blight", "Tomato leaf mosaic virus": "tomato_tomato_mosaic_virus",
    "Tomato leaf yellow virus": "tomato_tomato_yellow_leaf_curl_virus", "Tomato mold leaf": "tomato_leaf_mold",
    "Tomato two spotted spider mites leaf": "tomato_spider_mites_two_spotted_spider_mite",
    "grape leaf": "grape_healthy", "grape leaf black rot": "grape_black_rot",
}
if KULLAN_PLANTDOC:
    !git clone --depth 1 https://github.com/pratikkayal/PlantDoc-Dataset /content/plantdoc
    for bolum, hedef in [("train", KLASOR), ("test", TARLA_KLASORU)]:
        for klasor in sorted(Path(f"/content/plantdoc/{bolum}").iterdir()):
            sinif = PLANTDOC_ESLESME.get(klasor.name)
            if not sinif:
                print("Eşleşmedi, atlandı:", bolum, klasor.name)
                continue
            for j, dosya in enumerate(klasor.iterdir()):
                try:
                    kaydet(Image.open(dosya), f"{hedef}/{sinif}", f"pd_{j}.jpg")
                except Exception:
                    print("Açılamadı:", dosya)
else:
    print("PlantDoc kapalı (KULLAN_PLANTDOC = False).")
"""

ZEYTIN = """# --- Zeytin (isteğe bağlı): Roboflow'dan 'Folder Structure' biçiminde indirilen zip'i yükleyin ---
if KULLAN_ZEYTIN:
    from google.colab import files
    import zipfile
    zip_adi = next(iter(files.upload()))
    zipfile.ZipFile(zip_adi).extractall("/content/zeytin")
    for klasor in Path("/content/zeytin").rglob("*"):
        resimler = [d for d in klasor.glob("*") if d.suffix.lower() in (".jpg", ".jpeg", ".png")] if klasor.is_dir() else []
        if resimler:
            sinif = "olive_" + anahtar(klasor.name)
            for j, dosya in enumerate(resimler):
                kaydet(Image.open(dosya), f"{KLASOR}/{sinif}", f"zy_{klasor.parent.name}_{j}.jpg")
            print(sinif, len(resimler), "— veri/foto_siniflar.csv'ye Türkçe adıyla eklenmeli")
else:
    print("Zeytin kapalı (KULLAN_ZEYTIN = False).")
"""

VERI = """# --- Eğitim / doğrulama bölümleri ---
import torch
from torch import nn
from torchvision import datasets, transforms, models
cihaz = "cuda" if torch.cuda.is_available() else "cpu"
print("Cihaz:", cihaz, "(cpu ise: Çalışma zamanı türünü T4 GPU yapın)")
ORT, SAP = [0.485, 0.456, 0.406], [0.229, 0.224, 0.225]  # sitedeki ortak/foto_teshis.py ile aynı
egitim_donusum = transforms.Compose([
    transforms.RandomResizedCrop(224, scale=(0.4, 1.0)), transforms.RandomHorizontalFlip(),
    transforms.RandomVerticalFlip(), transforms.RandomRotation(20), transforms.ColorJitter(0.3, 0.3, 0.3, 0.05),
    transforms.ToTensor(), transforms.Normalize(ORT, SAP)])
deger_donusum = transforms.Compose([transforms.Resize(256), transforms.CenterCrop(224),
                                    transforms.ToTensor(), transforms.Normalize(ORT, SAP)])

class Bolum(torch.utils.data.Dataset):
    def __init__(self, ornekler, donusum):
        self.ornekler, self.donusum = ornekler, donusum
    def __len__(self):
        return len(self.ornekler)
    def __getitem__(self, i):
        yol, etiket = self.ornekler[i]
        return self.donusum(Image.open(yol).convert("RGB")), etiket

tum = datasets.ImageFolder(KLASOR)
siniflar = tum.classes
ornekler = list(tum.samples)
random.Random(TOHUM).shuffle(ornekler)
ayrilan = len(ornekler) // 10
egitim_k, deger_k = Bolum(ornekler[ayrilan:], egitim_donusum), Bolum(ornekler[:ayrilan], deger_donusum)
yukle = lambda k, karistir: torch.utils.data.DataLoader(k, batch_size=64, shuffle=karistir, num_workers=2)
egitim_y, deger_y = yukle(egitim_k, True), yukle(deger_k, False)
tarla = [(str(d), siniflar.index(k.name)) for k in Path(TARLA_KLASORU).glob("*") if k.name in siniflar
         for d in k.glob("*.jpg")] if Path(TARLA_KLASORU).exists() else []
tarla_y = yukle(Bolum(tarla, deger_donusum), False) if tarla else None
print(len(siniflar), "sınıf ·", len(egitim_k), "eğitim ·", len(deger_k), "doğrulama ·", len(tarla), "tarla fotoğrafı")
"""

EGITIM = """# --- Eğitim: ImageNet'te eğitilmiş MobileNetV2'yi bu sınıflara uyarla (transfer öğrenme) ---
model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.IMAGENET1K_V2)
model.classifier[1] = nn.Linear(model.last_channel, len(siniflar))
model.to(cihaz)
eniyilestirici = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
zamanlayici = torch.optim.lr_scheduler.OneCycleLR(eniyilestirici, max_lr=1e-3, total_steps=EPOK * len(egitim_y))
kayip_fn = nn.CrossEntropyLoss(label_smoothing=0.1)
olcekleyici = torch.amp.GradScaler(enabled=cihaz == "cuda")

def dogruluk(yukleyici):
    model.eval(); dogru = toplam = 0
    with torch.no_grad():
        for x, y in yukleyici:
            dogru += (model(x.to(cihaz)).argmax(1).cpu() == y).sum().item(); toplam += len(y)
    return dogru / max(toplam, 1)

for epok in range(EPOK):
    model.train()
    for x, y in egitim_y:
        x, y = x.to(cihaz), y.to(cihaz)
        with torch.autocast(cihaz, dtype=torch.float16, enabled=cihaz == "cuda"):
            kayip = kayip_fn(model(x), y)
        eniyilestirici.zero_grad()
        olcekleyici.scale(kayip).backward(); olcekleyici.step(eniyilestirici); olcekleyici.update()
        zamanlayici.step()
    metin = f"Tur {epok + 1}/{EPOK}: doğrulama %{dogruluk(deger_y) * 100:.1f}"
    if tarla_y:
        metin += f" · tarla (PlantDoc test) %{dogruluk(tarla_y) * 100:.1f}"
    print(metin)
print("Not: doğrulama laboratuvar fotoğrafıdır; tarlada doğruluk çok daha düşük olabilir.")
"""

DISA_AKTAR = """# --- Siteye aktar: BatchNorm katmanlarını evrişime katıp numpy dosyası yaz ---
from torchvision.models.mobilenetv2 import InvertedResidual
model = model.cpu().eval()
katmanlar, agirliklar = [], {}

def conv_bn(conv, bn, akt):
    olcek = bn.weight / torch.sqrt(bn.running_var + bn.eps)
    ad = f"k{len(agirliklar) // 2}"
    agirliklar[ad + "_w"] = (conv.weight * olcek[:, None, None, None]).detach().numpy().astype(np.float32)
    agirliklar[ad + "_b"] = (bn.bias - bn.running_mean * olcek).detach().numpy().astype(np.float32)
    katmanlar.append({"tur": "conv", "ad": ad, "adim": conv.stride[0], "dolgu": conv.padding[0],
                      "grup": conv.groups, "akt": akt})

for blok in model.features:
    if isinstance(blok, InvertedResidual):
        if blok.use_res_connect:
            katmanlar.append({"tur": "kaydet"})
        parcalar = list(blok.conv)  # [genişlet?, derinlemesine, 1x1 conv, BatchNorm]
        for p in parcalar[:-2]:
            conv_bn(p[0], p[1], "relu6")
        conv_bn(parcalar[-2], parcalar[-1], None)
        if blok.use_res_connect:
            katmanlar.append({"tur": "ekle"})
    else:
        conv_bn(blok[0], blok[1], "relu6")
katmanlar += [{"tur": "ortalama"}, {"tur": "dogrusal", "ad": "son"}]
agirliklar["son_w"] = model.classifier[1].weight.detach().numpy().astype(np.float32)
agirliklar["son_b"] = model.classifier[1].bias.detach().numpy().astype(np.float32)
ornek, _ = deger_k[0]
with torch.no_grad():
    agirliklar["ornek_cikti"] = model(ornek[None])[0].numpy().astype(np.float32)
agirliklar["ornek_girdi"] = ornek.numpy().astype(np.float32)
yapi = {"surum": 1, "girdi": 224, "siniflar": siniflar, "katmanlar": katmanlar,
        "not": f"MobileNetV2, {EPOK} tur, PlantDoc={KULLAN_PLANTDOC}, zeytin={KULLAN_ZEYTIN}"}
agirliklar["yapi"] = np.array(json.dumps(yapi, ensure_ascii=False))
np.savez_compressed("foto_model.npz", **agirliklar)
print("foto_model.npz:", round(os.path.getsize("foto_model.npz") / 1e6, 1), "MB")
"""

DOGRULA = """# --- Sitedeki numpy kodu PyTorch ile aynı sonucu veriyor mu? (5 fotoğraf) ---
import foto_model
with np.load("foto_model.npz", allow_pickle=False) as z:
    yuklenen = {ad: z[ad] for ad in z.files}
yapi_y = foto_model.yapi_oku(yuklenen)
for i in range(5):
    x, _ = deger_k[i]
    with torch.no_grad():
        beklenen = model(x[None])[0].numpy()
    bulunan = foto_model.calistir(yapi_y, yuklenen, x.numpy())
    assert np.allclose(bulunan, beklenen, atol=1e-2, rtol=1e-3), (i, np.abs(bulunan - beklenen).max())
print("Tamam: numpy ve PyTorch aynı sonucu veriyor.")
"""

INDIR = """# --- Dosyayı bilgisayara indir → proje klasöründe veri/islenmis/ içine koyun ---
from google.colab import files
files.download("foto_model.npz")
"""


def _hucre(tur: str, metin: str) -> dict:
    satirlar = metin.strip("\n").splitlines(keepends=True)
    hucre = {"cell_type": tur, "metadata": {}, "source": satirlar}
    if tur == "code":
        hucre.update(execution_count=None, outputs=[])
    return hucre


def defter() -> dict:
    beklenen = sorted(pd.read_csv(KOK / "veri" / "foto_siniflar.csv", encoding="utf-8")["sinif"])
    motor = "%%writefile foto_model.py\n" + (KOK / "ortak" / "foto_model.py").read_text(encoding="utf-8")
    kod = [AYARLAR.format(beklenen=beklenen), motor, YARDIMCI, PLANTVILLAGE, PLANTDOC, ZEYTIN, VERI, EGITIM,
           DISA_AKTAR, DOGRULA, INDIR]
    return {"cells": [_hucre("markdown", GIRIS)] + [_hucre("code", k) for k in kod],
            "metadata": {"accelerator": "GPU", "colab": {"provenance": []},
                         "kernelspec": {"name": "python3", "display_name": "Python 3"}},
            "nbformat": 4, "nbformat_minor": 0}


if __name__ == "__main__":
    CIKTI.write_text(json.dumps(defter(), ensure_ascii=False, indent=1), encoding="utf-8")
    print("Yazıldı:", CIKTI)
