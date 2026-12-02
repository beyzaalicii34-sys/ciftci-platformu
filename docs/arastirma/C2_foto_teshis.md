# C2 — Fotoğraftan hastalık-zararlı teşhisi

> Claude, 2 Ara 2026 · 📄 rapor (kod yok) · Hukuki görüş değildir · "doğrulanmadı" = kaynağın kendisi okunmadı

## Kaynaklar
| Seçenek | Ne | Para | Not |
|---|---|---|---|
| **Kindwise crop.health** API ([site](https://kindwise.com/crop-health)) | 23 ürün, 288 hastalık/zararlı | Kredi başına; fiyat bulunamadı (Plant.id için eski bilgi ~0,05 €/teşhis — doğrulanmadı) | Deneme kredisi isteğe bağlı |
| **Plantix** API ([site](https://plantix.net/en/b2b-solutions/api-toolkit)) | Plantix uygulamasının motoru | "İhtiyaca göre" — fiyat yok | Türkçe desteği doğrulanmadı |
| **Genel görsel yapay zekâ** (ör. Claude) | Fotoğraf + soru → açıklama | Fotoğraf başına ücret; anahtar `.env`'de | Proje sahibinin "Çiftçi Asistanı" denemesi bu yolda |
| **Kendi modelimiz** (PlantVillage vb.) | Hazır veri setiyle eğitim | 0 (ama emek çok) | PlantVillage laboratuvar fotoğrafı: testte %99, **tarla fotoğrafında %31** ([arXiv 1604.03169](https://arxiv.org/pdf/1604.03169)); gerçek koşulda %30–40 düşüş ([derleme](https://arxiv.org/pdf/2009.04365)). Lisansı doğrulanmadı; PlantWild ticari olmayan (CC BY-NC-ND) |

## Hukuk / risk
- **Yanlış teşhis → yanlış ilaçlama** riski. Sonuç "olası" diye sunulmalı, il/ilçe tarım müdürlüğüne yönlendirmeli.
- **İlaç adı/doz verilmez:** reçete zorunluluğu ve internette tanıtım yasağı (bkz. C4 raporu §3), C1 kuralı.
- **Fotoğraf kişisel veri olabilir** (yüz, EXIF'te konum). 1. aşamada saklanmamalı, EXIF silinmeli; dış API'ye gönderim = yurt dışına aktarım (bkz. D2).
- Open-Meteo'daki gibi API'lerin ticari kullanım şartı okunmalı.

## Öneri
- **🟡 kalsın.** Kendi model → yapılmasın (tarlada başarısız). 
- Denenecekse en küçük adım: kayıtsız sayfa, fotoğraf saklanmaz, sonuç = "olası hastalık + C1 rehberindeki ilgili sayfa + tarım müdürlüğü uyarısı". Önce 20–30 gerçek tarla fotoğrafıyla (proje sahibinden) Kindwise deneme kredisi ve Claude karşılaştırılsın; doğruluğu **proje sahibi** değerlendirsin.
- Karar sizde: bütçe (fotoğraf başına ücret) kabul edilebilir mi?
