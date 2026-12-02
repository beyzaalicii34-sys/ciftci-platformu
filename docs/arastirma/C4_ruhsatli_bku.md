# C4 — Ruhsatlı bitki koruma ürünü (BKÜ, "zirai ilaç") sorgulama

> Hazırlayan: Claude, 2 Aralık 2026 · Durum: 📄 rapor (kod yok)
> **Hukuki konular avukat ya da resmî kurum görüşü yerine geçmez.** "doğrulanmadı" = kaynağın kendisi okunmadı, yalnız haber ya da arama özeti görüldü.

## 1. Soru
Çiftçi bir ilacın **ruhsatlı olup olmadığını**, hangi bitki/zararlıda kullanılabileceğini, bir aktif maddenin **yasaklanıp yasaklanmadığını** sitemizden öğrenebilir mi? Bakanlığın verisi açık mı, indirilebilir mi, sitede gösterilmesi yasal mı?

## 2. Veri kaynakları

| Kaynak | Ne var | Biçim | Kullanım koşulu |
|---|---|---|---|
| **BKÜ Veri Tabanı** — [bku.tarimorman.gov.tr](https://bku.tarimorman.gov.tr/) (Bakanlık, Bitki Koruma Ürünleri Daire Başkanlığı) | Ruhsat arama ([/BKURuhsat/Index](https://bku.tarimorman.gov.tr/BKURuhsat/Index): ruhsat grubu, yıl 1999–2026, ithal/imal, durum: ruhsatlı / iptal / kısıtlı); [Arama Motoru](https://bku.tarimorman.gov.tr/Arama/Index): ürün adı, aktif madde, zararlı organizma (Türkçe/Latince), bitki adı, MRL; tavsiye arama, geçici tavsiyeler, **MRL** (kalıntı sınırı) | Yalnız **web sorgu ekranı**. Giriş gerekmiyor. Sonuç sütunları (doz, hasat öncesi bekleme süresi vb.) **görülmedi** — sonuçlar form gönderilince geliyor, form gönderilmedi | Altbilgi: *"Tüm Hakları Saklıdır © 2015-2026"*. Ayrı kullanım koşulları sayfası **bulunamadı**. **API yok, toplu indirme yok** (yasaklı listesi hariç). robots.txt yok (404) |
| **Yasaklı / kısıtlı aktif madde listesi** — [Bakanlık sayfası](https://www.tarimorman.gov.tr/Konu/934/Yasaklanan-Bitki-Koruma-Urunleri-Aktif-Madde-Listesi), BKÜ'de "2026_yili_yasakli_aktif_maddeler.xlsx" (yükleme 21.09.2026) | **258 aktif madde**; sütunlar: S. NO, AKTİF MADDE ADI, İTHALATININ / İMALATININ / KULLANIMININ SONLANDIRILMA TARİHİ | **Excel (indirilebilir)** — Claude dosyayı açıp okudu. Tarihler karışık: bazısı tam tarih (2010-12-31), bazısı yalnız yıl (1979) | Kamuya açık resmî belge; yeniden yayın şartı yazılı değil (**doğrulanmadı**). İki adresteki dosyanın aynı olduğu **doğrulanmadı** |
| **BKÜ mobil uygulaması** "Bitki Koruma Ürünleri" — [Android](https://play.google.com/store/apps/details?id=tr.gov.tarim.bku), [iOS](https://itunes.apple.com/us/app/bitki-koruma-urunleri/id1106805282?mt=8) | Ruhsat, kullanım bilgisi, aktif madde, zararlı, bitki, MRL; **çevrimdışı** çalışabiliyor (Bakanlık sayfasındaki tanıtım) | Uygulama (ücretsiz) | Mağaza sayfaları okunmadı (**doğrulanmadı**) |

## 3. Hukuki durum
**Ana mevzuat:** *Bitki Koruma Ürünlerinin Toptan ve Perakende Satılması ile Depolanması Hakkında Yönetmelik* — Resmî Gazete 13 Aralık 2025, Sayı 33106 (Resmî Gazete'nin kendisi değil, [alomaliye.com kopyası](https://www.alomaliye.com/2025/12/13/bitki-koruma-urunlerinin-toptan-ve-perakende-satilmasi-ile-depolanmasi/) okundu).

- **Madde 7(1) — en önemli kısım:** *"Bakanlıkça ruhsatlı bitki koruma ürünlerinin internet üzerinden ve sosyal iletişim araçları ile tanıtımı ve satışı yapılamaz. Tanıtım, satış, fiyat indirimi kampanyası veya başka bir amaçla ilan verilemez. Video ve görsel paylaşılamaz."*
  - Madde kimseyi ayırmıyor (yalnız firmalara değil, **herkese** yönelik okunabilir).
  - "Tanıtım" tanımlanmamış. **Ürün (marka) adlarını listeleyen bir sayfanın "tanıtım" sayılıp sayılmayacağı belirsiz.** Madde 7(5)'e göre tanıtımı yalnız ruhsat sahibi firma kendi sitesinde yapabiliyor.
  - Sonuç: Marka adı, fotoğraf, ambalaj görseli göstermek **risklidir**. **Aktif madde** düzeyinde, marka içermeyen resmî bilgi (ör. "şu aktif madde şu tarihte yasaklandı") çok daha düşük risklidir (**hukuki görüş değildir**).
- **Reçete:** Bakanlığın belirlediği ürünler reçetesiz satılamaz (Md. 5/5); reçeteyi yalnız yetki belgeli ziraat mühendisi elektronik reçete sistemiyle yazar (Md. 16, 18). Pilot olmayan illerde bu hükümlerin **1/7/2026'dan itibaren** uygulandığı yazılı (Geçici Madde 1 — **doğrulanmadı**, yalnız özetten görüldü). → Sitemiz **ilaç önerisi ya da doz veremez**; bu, C1'deki "ilaç adı/dozu yok" kuralımızla örtüşüyor.
- **BKÜ Veri Tabanını otomatik okumak:** API yok, "Tüm hakları saklıdır" yazıyor → sayfa kazıma olur; **kurallarımıza göre yapılmamalı**.
- Kişisel veri yok.

## 4. Teknik seçenekler

| | A) Yönlendirme kartı | B) Yasaklı aktif madde sorgusu | C) Ruhsatlı ürün veri tabanının kopyası |
|---|---|---|---|
| Ne | Rehber (C1) sayfasına kısa kart: "İlacınız ruhsatlı mı? Bakanlığın BKÜ Veri Tabanına / mobil uygulamasına bakın" + 3 adımlık kullanım tarifi | Resmî Excel elle `veri/yasakli_aktif_maddeler.xlsx`'e indirilir (yılda 1–2 kez). Sayfada arama kutusu: aktif madde yaz → "yasaklı mı, kullanımı hangi tarihte bitti?" + kaynak, dosya tarihi | BKÜ'deki tüm ürünler, dozlar, bitki-zararlı eşleşmeleri sitede |
| Artı | Sıfır hukuki risk, her zaman güncel, kod çok az | Marka yok, resmî ve indirilebilir dosya, çiftçi için yararlı (eski ilaç elde kaldıysa) | En kullanışlı |
| Eksi | Kullanıcı siteden ayrılır | Elle güncelleme; aktif madde adları İngilizce/Latince (ör. "Acephate") — çiftçi etiketteki adı yazmalı; karışık tarih biçimi temizlenmeli | **Kazıma gerekir**, izin yok, Madde 7 riski, doz bilgisi C1 kuralına aykırı |
| Para | 0 | 0 | 0 (ama hukuki risk) |
| Zorluk | kolay | kolay–orta | zor + yasal olarak uygun değil |

## 5. En küçük deneme (MVP)
1. **A:** `sayfalar/` rehber sayfasına BKÜ Veri Tabanı ve mobil uygulama bağlantılı bilgi kartı.
2. **B:** Yasaklı aktif madde arama kutusu (yazım hatasına dayanıklı arama), sonuçta: aktif madde, ithalat/imalat/kullanım bitiş tarihi, "Kaynak: Tarım ve Orman Bakanlığı, dosya tarihi 21.09.2026". **Marka adı yok, öneri yok.** Excel'in okunması için `openpyxl` gerekir (pandas Excel okurken kullanır) — kurulu ise yeni paket gerekmez, değilse **sorulacak**.
3. Test: Excel'deki satır sayısı, iki tarih biçiminin (tam tarih / yalnız yıl) doğru okunması, bilinen bir maddenin (ör. Acephate → kullanım sonu 31.08.2011) bulunması.

## 6. Önerim
- **A ve B → 🟢'ye çevrilebilir.** İkisi de marka içermez, kazıma gerektirmez.
- **C → yapılmasın.** Gerekirse Bakanlığa (CİMER ya da Bitki Koruma Ürünleri Daire Başkanlığı) yazılı soru: *"Ruhsatlı ürün verisini ücretsiz, reklamsız bir çiftçi sitesinde göstermek Madde 7 kapsamında tanıtım sayılır mı? Toplu veri (açık veri) verebilir misiniz?"* — proje sahibi karar verir.
- **Proje sahibine sorular (ziraat bilgisi):** (1) Çiftçi etikette aktif maddeyi hangi adla görüyor — Excel'deki İngilizce adla aynı mı? Türkçe karşılık sütunu eklemeli miyiz? (2) "Kısıtlı kullanım" bilgisi de gerekli mi?
- Not: BKÜ'deki **MRL** (kalıntı sınırı) verisi ihracat yapan üreticiler için ayrıca değerli olabilir; aynı kısıtlar geçerli (indirme yok).
