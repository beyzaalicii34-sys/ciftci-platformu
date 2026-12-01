# B2 — Maliyet ve verim verisi kaynakları

> Hazırlayan: Claude, 1 Aralık 2026 · Durum: 📄 rapor (kod yok)
> **Hukuki konular avukat ya da resmî kurum görüşü yerine geçmez.** "doğrulanmadı" = kaynağın kendisi okunmadı ya da yalnız ikincil kaynaktan (haber, arama özeti) görüldü.

## 1. Soru
Hesaplayıcıdaki (B1) **ÖRNEK VERİ** değerlerini (dekar başına masraf kalemleri, verim) kaynaklı değerlerle değiştirmek için:
- Ürün **verimi** (kg/da) hangi kurumdan, hangi ayrıntıda (Türkiye / il / ilçe), hangi biçimde alınabilir?
- Ürün **maliyeti** (TL/da, kalem kalem) yayımlanıyor mu; kim, hangi biçimde, ne sıklıkla?
- Bunları sitede kullanmanın koşulları neler?

## 2. Veri kaynakları

### 2a. Verim

| Kaynak | Kim | Ne var | Biçim | Kullanım koşulu | Ücret | Kapsam |
|---|---|---|---|---|---|---|
| **TÜİK Bitkisel Üretim İstatistikleri** — [veriportali.tuik.gov.tr](https://veriportali.tuik.gov.tr/) | TÜİK yayımlar; veriyi Tarım ve Orman Bakanlığı derler ([NTV haberi](https://www.ntv.com.tr/ntvpara/bitkisel-uretim-bir-onceki-yila-gore-artti,gPopr9C-QkandJFI5pbDBA)) | Ürün bazında ekilen alan ve üretim; il düzeyinde de var (akademik çalışmalarda 2004–2022 il verisi kullanılmış — [Anadolu Üni. tez](https://acikerisim.anadolu.edu.tr/bitstreams/89e54870-5814-45e2-b6bc-6b06f7cadab2/download)). Verim = üretim ÷ alan olarak hesaplanabilir. | Portal tarayıcıda çalışıyor; tablo indirme biçimi (Excel?) **doğrulanmadı** | ✅ *"kaynak gösterilmek suretiyle herhangi bir izine gerek duymaksızın yeniden kullanımı mümkündür"* ([TÜİK Yasal Uyarı](https://www.tuik.gov.tr/Kurumsal/Yasal_Uyari)) | Ücretsiz ([TÜİK](https://www.tuik.gov.tr/Kurumsal/Veri_Bilgilerin_Ucretlendirilmesi)) | Türkiye ve il; yıllık |
| **TMO istatistik tabloları** — ör. [buğday](https://alim.tmo.gov.tr/Upload/Document/istatistikler/tablolar/1bugdayeuva.pdf), [arpa](https://alim.tmo.gov.tr/Upload/Document/istatistikler/tablolar/2arpaeuva.pdf) | Toprak Mahsulleri Ofisi | Yıllara göre ekiliş, üretim, **verim (kg/da)**; buğdayda 1938'den beri (arama özeti, **doğrulanmadı**) | PDF | Okunmadı (**doğrulanmadı**) | Ücretsiz | Yalnız Türkiye geneli; hububat |
| **İl tarım müdürlüğü yayınları** — ör. [Konya 2025 ilçe istatistikleri](https://konya.tarimorman.gov.tr/Belgeler/kitap/konyatarimistilce2025.pdf) | İl Tarım ve Orman Müdürlükleri | İl/ilçe ve ürün bazında ortalama verim (kg/da), TÜİK verisine dayanıyor (arama özeti) | PDF | Bakanlık sitesi kullanım koşulları okunmadı (**doğrulanmadı**) | Ücretsiz | İle göre değişir; her il yayımlamıyor |
| **TEPGE Durum-Tahmin ve Ürün Raporları** — [rapor listesi](https://arastirma.tarimorman.gov.tr/tepge/Menu/36/Durum-Ve-Tahmin-Raporlari), ör. [Buğday 2025](https://arastirma.tarimorman.gov.tr/tepge/Belgeler/PDF%20Durum-Tahmin%20Raporları/2025%20Durum-Tahmin%20Raporları/Buğday%20Durum%20Tahmin%20Raporu%202025-428%20TEPGE.pdf), [Arpa 2025](https://arastirma.tarimorman.gov.tr/tepge/Belgeler/PDF%20Ürün%20Raporları/2025%20Ürün%20Raporu/Arpa%20Ürün%20Raporu%202025-412%20TEPGE.pdf) | Tarımsal Ekonomi ve Politika Geliştirme Enstitüsü (Bakanlık) | Ekilen alan, verim, üretim tahmini, fiyat; yorum | PDF | **doğrulanmadı** | Ücretsiz | Türkiye; ürün başına yıllık |

### 2b. Maliyet

| Kaynak | Ne var | Biçim | Durum |
|---|---|---|---|
| **Bakanlık maliyet sistemleri (TÜMSİS / TAMSİS)** | Bakanlık il müdürlükleri ürün maliyetlerini **1 dekar** için kalem kalem bu sisteme giriyor ([Ordu TÜMSİS kılavuzu](https://ordu.tarimorman.gov.tr/BelgelerArsiv/Koordinasyon/TÜMSİS%20VERİ%20GİRİŞ%20KILAVUZU.pdf)); narenciye ve ayçiçeği için maliyet çalışmaları yapılmış ([Bakanlık haberi](https://www.tarimorman.gov.tr/Haber/7302/Narenciye-Uretim-Maliyetlerinin-Belirlenmesine-Yonelik-Toplanti-Gerceklestirildi)) | Kurum içi sistem | **Açık veri olarak yayımlandığı bulunamadı.** En değerli kaynak bu, ama erişim resmî başvuru gerektirebilir (**doğrulanmadı**) |
| **İl müdürlüğü maliyet tabloları** — ör. [Tokat 2019 tüm ürünler maliyeti](https://tokat.tarimorman.gov.tr/Belgeler/2019%20Y%C4%B1l%C4%B1%20T%C3%BCm%20%C3%9Cr%C3%BCnler%20Maliyeti.pdf) | Dekar başına maliyet ve net gelir; destekler dahil değil (arama özeti) | PDF | Eski (2019); her il yayımlamıyor; yayımlayanlarda yıl düzensiz |
| **TEPGE Tarım Ürünleri Piyasaları raporları** — ör. [Buğday Temmuz 2025](https://arastirma.tarimorman.gov.tr/tepge/Belgeler/PDF%20Tarım%20Ürünleri%20Piyasaları/2025-Temmuz%20Tarım%20Ürünleri%20Raporu/Buğday%20Tarım%20Ürünleri%20Piyasaları%20Raporu%20Temmuz-2025.pdf) | Piyasa, destek ve fiyat yorumu; **buğday destekleri (mazot, gübre, sertifikalı tohum, fark ödemesi) 2024'te 314 TL/da'dan 2025'te 425 TL/da'ya** (arama özeti, **doğrulanmadı**) | PDF | Maliyet tablosu içerip içermediği **doğrulanmadı** |
| **Üretici örgütleri** — ör. Adana Çiftçiler Birliği ([Bloomberg HT](https://www.bloomberght.com/ciftci-2026-bugday-maliyetini-hesapladi-fiyat-beklentisini-acikladi-3777364)) | 2026 buğday: brüt maliyet **7.093,08 TL/da**, net **5.867,08 TL/da**, verim varsayımı **480 kg/da** (haber aktarımı, **doğrulanmadı**) | Basın açıklaması | Bölgesel (Adana, sulu olabilir); yöntem bilinmiyor |
| **TZOB** — ([Bloomberg HT](https://www.bloomberght.com/tzob-hububat-alim-fiyatlari-beklentileri-karsilamadi-3778845), [Aydınlık](https://www.aydinlik.com.tr/haber/tzobdan-2026-hububat-alim-fiyatlari-aciklamasi-beklentileri-karsilamadi-578967)) | 2026 için **dekar başına** temel destek 403 TL, planlı üretim desteği 403 TL, sertifikalı tohum 173,60 TL (haber aktarımı, **doğrulanmadı**). 2026 dekar maliyeti rakamı bulunamadı | Basın açıklaması | — |
| **Akademik çalışmalar** — ör. Konya/Cihanbeyli ([FAO AGRIS kaydı](https://agris.fao.org/search/fr/records/68cbc4e6f61e5b80b5e94353)) | İşletme anketleri; ör. ortalama 392,57 kg/da buğday | Makale | Yerel örneklem; eski fiyatlar |

### 2c. Hesaplayıcıdaki açık soruya katkı (TMO desteği kg mı, dekar mı?)
Yukarıdaki iki kaynağa göre buğday desteklerinin önemli kısmı **dekar başına** ödeniyor (TEPGE Temmuz 2025; TZOB 2026 açıklaması — ikisi de **doğrulanmadı**). Bakanlığın "desteklerle üreticinin eline geçen 19.514 TL/ton" rakamı büyük olasılıkla bu dekar desteklerinin bir verim varsayımıyla tona çevrilmesidir (**tahmin**). **Öneri:** hesaplayıcıda kg başına destek varsayılanını 0'a, dekar başına desteği kaynaklı 2026 tutarlarıyla doldurmak — proje sahibi onaylarsa.

## 3. Hukuki durum
- **TÜİK:** Kaynak gösterilerek izinsiz yeniden kullanım serbest; web verisi ücretsiz ([Yasal Uyarı](https://www.tuik.gov.tr/Kurumsal/Yasal_Uyari)). Ticari kullanım ayrıca ele alınmamış (**doğrulanmadı**).
- **Bakanlık / TEPGE / il müdürlükleri / TMO:** Sitelerin kullanım koşulları okunmadı (**doğrulanmadı**). Kamu kurumu raporlarındaki **sayısal bilgilerin** kaynak gösterilerek aktarılması yaygın uygulamadır; ancak raporun tamamını ya da tablolarını olduğu gibi kopyalamak için koşullara bakılmalı.
- **Basın açıklamaları (TZOB, çiftçi birlikleri):** Rakamlar kaynak gösterilerek aktarılabilir (genel uygulama — **hukuki görüş değildir**).
- **Kişisel veri:** Bu kaynakların hiçbiri kişisel veri içermiyor.
- **İlgili mevzuat:** 5429 sayılı Türkiye İstatistik Kanunu (resmî istatistikler); 5846 sayılı Fikir ve Sanat Eserleri Kanunu (raporların metni) — maddeleri bu araştırmada okunmadı (**doğrulanmadı**).

## 4. Teknik seçenekler

| | A) TÜİK verimi (elle indirilen tablo) | B) Elle derlenmiş, kaynaklı maliyet tablosu | C) Bakanlıktan resmî veri talebi (TAMSİS/TÜMSİS) |
|---|---|---|---|
| Ne | İl × ürün × yıl alan ve üretim → verim (kg/da). TR.zip gibi yılda bir elle indirilir, betik CSV'ye çevirir. | Her ürün için 1–2 güvenilir kaynaktan (il müdürlüğü, TEPGE, çiftçi birliği) masraf kalemleri; her satırda kaynak bağlantısı. Proje sahibi derler ya da kontrol eder. | Bakanlığa (ya da il müdürlüklerine) yazılı başvuru: il bazlı ürün maliyetleri. |
| Artı | Resmî, il bazlı, lisansı net; **hesaplayıcıda il seçimini mümkün kılar** | Hemen başlanabilir; ziraat bilgisiyle kalite kontrolü | En kapsamlı ve tutarlı veri |
| Eksi | Portalın indirme biçimi doğrulanmadı; verim ortalaması sulu/kuru ayırmayabilir (**doğrulanmadı**) | Kaynaklar dağınık, yılları farklı; bölgesel | Sonuç ve süre belirsiz; kullanım izni ayrıca gerekebilir |
| Maliyet (para) | 0 | 0 (emek: proje sahibi) | 0 (zaman) |
| Zorluk | orta | kolay (kod) / emek yoğun (içerik) | belirsiz |

## 5. En küçük deneme (MVP)
1. **Verim:** TÜİK portalından 6 ürünün (buğday, arpa, mısır, domates, biber, pamuk) **son yılın il bazlı** alan ve üretim tablosunu proje sahibi elle indirir → betik `veri/verim_il.csv` üretir → hesaplayıcıda "Türkiye ortalaması / il ortalaması" verimi kaynaklı varsayılan olur, ÖRNEK etiketi kalkar.
2. **Destek:** 2026 buğday/arpa dekar destekleri resmî kaynaktan (Bakanlık destek kararı / Resmî Gazete) doğrulanıp hesaplayıcıya girilir.
3. **Maliyet:** Proje sahibi her ürün için tek bir güvenilir kaynak seçer (örn. bir il müdürlüğü tablosu); değerler kaynak bağlantısıyla `maliyetler.csv`'ye yazılır. Kaynaksız kalemler ÖRNEK kalır.

## 6. Önerim
- **Verim → 🟢'ye çevrilebilir**, şartıyla: TÜİK portalından tablonun elle indirilebildiği (ve biçimi) bir kez doğrulanmalı. İl verimi gelirse ertelenen **"il seçimi"** de yapılabilir.
- **Destek → 🟢 (küçük iş)**, şartıyla: 2026 destek tutarları resmî metinden doğrulanmalı (haber aktarımı yeterli değil).
- **Maliyet → 🟡 kalsın**: açık, makine tarafından okunabilir ulusal bir maliyet verisi bulunamadı. Kısa vadede **B (elle, kaynaklı derleme)**; uzun vadede **C (resmî başvuru)** denenebilir — başvuruyu proje sahibi yapar.
