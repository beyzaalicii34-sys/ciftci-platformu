# C2 — Ücretsiz kendi modelimiz: veri setleri

> Claude, 3 Ara 2026 · 📄 rapor (kod yok) · Hukuki görüş değildir · Proje sahibi kararı (3 Ara 2026): "ücretsiz modeli yapalım, sonra ücret koyarız"
> Yalnız arama sonuçları okundu; lisans dosyalarının kendisi açılmadı → hepsi **doğrulanmadı**.

## Kaynak
| Veri seti | Ne | Lisans | Tarla fotoğrafı mı? |
|---|---|---|---|
| [PlantVillage](https://github.com/spMohanty/PlantVillage-Dataset) ([Mendeley](https://data.mendeley.com/datasets/tywbtsjrjv/1), [TF katalog](https://www.tensorflow.org/datasets/catalog/plant_village)) | ~54.300 yaprak, 38 sınıf; domates, biber, patates, elma, üzüm, mısır, kiraz, şeftali… | CC0 1.0 (herkese açık; ticari serbest) — [Meta-Album](https://meta-album.github.io/datasets/PLT_VIL.html) | **Hayır**: düz zemin, laboratuvar. Tarlada %31 |
| [PlantDoc](https://github.com/pratikkayal/PlantDoc-Dataset) ([makale](https://arxiv.org/pdf/1911.10317)) | 2.598 fotoğraf, 13 tür, 27 sınıf | CC BY 4.0 (atıfla ticari serbest) | **Evet**, ama internetten toplanmış: tek tek fotoğrafların hakkı belirsiz |
| Zeytin yaprağı setleri ([Roboflow](https://universe.roboflow.com/baraah/olive-s-leaf-diseases-dd66n), [Hugging Face](https://huggingface.co/datasets/kalil99x/olive_leaf_disease_dataset)) | Halkalı leke (kuş gözü), uyuz… | Roboflow projeleri CC BY 4.0 diyor; HF'de lisans yok | Karışık |
| Fındık | Bulunamadı | — | — |

## Hukuk / risk
- "Sonra ücret" için **ticari olmayan (NC) lisanslı setler baştan alınmaz** (ör. PlantWild CC BY-NC-ND).
- CC BY → sayfada atıf şart (adres + lisans), diğer kaynaklar gibi.
- Yanlış teşhis = yanlış ilaçlama: sonuç "olası" yazılır, ilaç adı/doz yok, tarım müdürlüğüne yönlendirme (C1, C4 kuralları).
- Fotoğraf saklanmaz; model sitede çalışır, fotoğraf dışarı gönderilmez (KVKK açısından en temiz yol).

## Öneri
1. **İlk sürüm: 5 ürün** — domates, biber, patates, üzüm, elma (iki sette de var) + zeytin (CC BY setle). Fındık yok.
2. PlantVillage + PlantDoc + zeytin seti birlikte; Google Colab'da (ücretsiz) hazır küçük bir modelin üzerine eğitim (transfer öğrenme, ör. MobileNet).
3. Sitede çalıştırmak için yeni paket: `onnxruntime` (~kurulmadı, sorulacak). Model dosyası ~10–20 MB (tahmin).
4. **Yayın şartı:** proje sahibinin 20–30 gerçek tarla fotoğrafında doğruluk proje sahibince yeterli bulunursa.
5. Proje sahibinden gereken: tarla fotoğrafları (ürün + hastalık adı bilinen), PlantDoc fotoğraf kökeni riskini kabul.
