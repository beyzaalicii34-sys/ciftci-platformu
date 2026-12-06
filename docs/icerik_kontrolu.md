# İçerik kontrolü — proje sahibinin onayı için (3 Aralık 2026)

> Claude'un tarımsal okuması. Sahip "sormadan yap, en son bakarım" dediği için (3 Ara gece) **öneriler uygulandı**;
> eski değerler aşağıda duruyor — beğenmediğin satırı söylemen yeter, geri alınır. Hepsi sitede "ÖRNEK VERİ" olarak görünüyor.

## 1. Ekim–hasat takvimi (`veri/takvim.csv`, 121 satır)

Genel değerlendirme: aylar büyük ölçüde makul; aşağıdakiler bir ay kaymış görünüyordu.

| # | Satır | Eski | Yeni (uygulandı) | Neden |
|---|---|---|---|---|
| 1 | Pamuk · Akdeniz · Ekim | Mart–Nisan | **Nisan–Mayıs** | Çukurova'da ekim toprak ısınınca (Nisan ortası) yoğunlaşır; Mart erken. |
| 2 | Buğday · Ege · Hasat | Haziran | **Mayıs–Haziran** | Ege ovalarında hasat Mayıs sonunda başlar. |
| 3 | Buğday · Marmara · Hasat | Temmuz | **Haziran–Temmuz** | Trakya'da hasat Haziran sonunda başlar. |
| 4 | Arpa · İç Anadolu · Hasat | Temmuz | **Haziran–Temmuz** | Arpa buğdaydan önce biçilir. |
| 5 | Kiraz · Marmara · Hasat | Mayıs–Haziran | **Haziran–Temmuz** | Bursa/Tekirdağ'da kiraz Haziran'da yoğun. |
| 6 | Tütün · Ege · Hasat (kırım) | Temmuz–Ağustos | **Haziran–Ağustos** | Ege'de kırım Haziran sonunda başlar. |
| 7 | Patates (erkenci) · Ege · Dikim / Hasat | Şubat–Mart / Haziran–Temmuz | **Ocak–Şubat / Mayıs–Haziran** | Ödemiş erkencisi. |
| 8 | Domates (tarla) · Ege · Hasat | Haziran–Ekim | **Temmuz–Ekim** | Nisan–Mayıs dikilen tarla domatesi Temmuz'da gelir. |

**Eklenen 5 satır:** Yonca güz ekimi (İç Anadolu, Ağustos–Eylül) · Kiraz hasadı (Ege, Mayıs–Haziran) · Kayısı hasadı (İç Anadolu, Temmuz) · Kanola ekim (Marmara, Eylül–Ekim) ve hasat (Haziran).
Hâlâ eksik: Akdeniz muz (Anamur).

## 2. Hastalık-zararlı rehberi (`veri/rehber/`)

Eski yazılar okundu: bariz hata görülmedi. **Yeni eklenen taslaklar (kontrol et):**

- **Domates:** Fusarium solgunluğu · Kırmızı örümcek · Sarı yaprak kıvırcıklık virüsü (TYLCV)
- **Elma:** Ateş yanıklığı
- **Üzüm:** Kav hastalığı (Esca)
- **Zeytin:** Verticillium solgunluğu
- **Fındık:** Kahverengi kokarca (samuray arısı salımı bilgisi **doğrulanmadı**)
- **Patates (yeni dosya):** Mildiyö · Erken yanıklık · Patates böceği
- **Biber (yeni dosya):** Bakteriyel leke · Kök boğazı yanıklığı · Yaprak biti
- Teşhis için 2 yeni belirti: "Sarı–beyaz noktacıklar, ince ağ" ve "Yapraklar yenmiş, üstünde böcek ya da larva".
- Neden: "Su olduğu hâlde bitki soluyor" belirtisine bağlı hiç hastalık yoktu; fotoğraf modeli biber ve patatesi tanıyordu ama rehberleri yoktu.
- `domates.md` başındaki iki boş şablon kaydı (senin isteğinle) duruyor.

## 3. Bakım rehberi (`veri/bakim/`)

Eski 6 ürün okundu, bariz hata yok. Küçük not: Fındıkta "ocakta 5–7 dal" — sen bölgedeki uygulamaya göre bak.
**Yeni taslaklar:** Biber, Patates.

## 4. Hesaplayıcı — yeni ürünler (`veri/urunler.csv`, `veri/maliyetler.csv`)

| Ürün | Verim (kg/da) | Fiyat (TL/kg) | Toplam masraf (TL/da) | Not |
|---|---|---|---|---|
| Kanola (kuru) | 300 | 26 | 6.700 | kışlık |
| Kayısı (sulu) | 1.000 | 25 | 18.500 | yaş kayısı, verim veren bahçe |
| Çay (kuru) | 1.500 | 26 | 12.100 | yaş yaprak; ÇAYKUR fiyatı doğrulanmadı |

Hepsi ÖRNEK VERİ; kendi bölgendeki rakamla değiştir.

## 5. Fotoğraf sınıfları (`veri/foto_siniflar.csv`)

23 sınıfın Türkçe adları uygun görünüyor. Tek öneri: "Kırmızı örümcek" → **"İki noktalı kırmızı örümcek"** (rehberdeki adla eşleşmesi için öyle bırakılabilir de).

## Gübre–don kuralı (6 Ara 2026, sahip onayıyla değişti)
- Eski: gece en düşük ≤ 0 °C ise gübre "uygun değil".
- Yeni: gece ≤ 0 °C ama gündüz en yüksek > 0 °C ise "riskli" (yüzey donu); gündüz de ≤ 0 °C ise "uygun değil".
- Kaynak: Nitrat İyi Tarım Uygulamaları Kodu, RG 11.02.2017/29976 — "Sadece toprak yüzeyi donan ve 24 saat içinde donma ve çözülme olan arazilerde tüm gübre tipleri uygulanabilir."
