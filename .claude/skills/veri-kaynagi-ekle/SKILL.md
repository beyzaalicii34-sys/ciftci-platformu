---
name: veri-kaynagi-ekle
description: Projeye yeni bir dış veri kaynağı (hal fiyatı, borsa, TMO vb.) ekle — önce lisans ve kapsam değerlendirmesi, onaydan sonra çekici, ortak tabloya yazma ve testler.
---

# /veri-kaynagi-ekle

## 1. Değerlendir (kod yazmadan)
Kullanıcıya şu tabloyu göster ve onay bekle:

| Alan | Değer |
|---|---|
| Kaynak adı / kurum | |
| Adres (sayfa + dosya/API) | |
| Biçim (CSV, JSON, API, PDF...) | |
| Lisans / kullanım şartı | (bulunamazsa "doğrulanmadı") |
| Kapsam (iller, yıllar, ürünler) | |
| Güncellenme sıklığı | |
| Sütunlar ve birimler | |
| Riskler (eksik yıllar, biçim değişikliği, kazıma gereği) | |

Tercih sırası: resmi API (ör. CKAN `package_show`) > doğrudan dosya bağlantısı > sayfa kazıma (son çare, önce sor).

## 2. Çekici yaz (onaydan sonra)
- `cekiciler/<kaynak_adi>.py`: indir (`veri/ham/` altına, tekrar indirmeyi önleyen önbellekle), oku, temizle, ortak `fiyatlar` tablosuna yaz.
- Kibar ol: istekler arası kısa bekleme, anlamlı `User-Agent` (kişisel bilgi içermez), zaman aşımı.
- Tarihleri `YYYY-AA-GG`, fiyatları sayı (TL), birimleri standart (kg, adet, bağ...) yap.
- Ürün adlarını `ortak/` içindeki standartlaştırma tablosundan geçir; emin olunmayan eşleştirmeleri kullanıcıya liste halinde sor.
- Kaynağın lisansını, adresini ve çekilme tarihini bir `kaynaklar` tablosuna kaydet.

## 3. Test
- `testler/test_<kaynak_adi>.py`: küçük örnek dosyayla ayrıştırma, birim/tarih dönüşümü, ürün adı eşleştirme, tabloya yazma. İnternete bağlı olmayan testler.

## 4. Özet
Satır sayısı, yıllar, ürün sayısı, en çok kaydı olan ürünler, tuhaf değerler (negatif, sıfır, en düşük > en yüksek, aşırı uç değerler).
