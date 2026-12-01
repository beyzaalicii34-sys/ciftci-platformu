# A3 — Diğer illerin hal fiyatları (yalnız açık veri)

> Hazırlayan: Claude, 1 Aralık 2026 · Durum: 📄 rapor (kod yok)
> **Hukuki konular avukat ya da resmî kurum görüşü yerine geçmez.** "doğrulanmadı" = kaynağın kendisi okunmadı.
> Taranan portal listesi: [Türkiye'deki Açık Veri Portalları (GitHub, Şubat 2026)](https://github.com/ozancanozdemir/Turkiye-deki-Acik-Veri-Portallari-Open-Data-Portals-in-Turkey-). Her portalda "hal" araması yapıldı (1 Aralık 2026).

## 1. Soru
İzmir dışında hangi belediyeler hal fiyatlarını **açık veri** (CSV / JSON / API) olarak, kullanım izni net biçimde yayınlıyor? Hangileri bizim ortak `fiyatlar` tablosuna eklenebilir?

## 2. Veri kaynakları

### 2a. Hal fiyatı veri seti BULUNANLAR

| İl | Veri seti | Biçim | Kapsam / güncellik | Lisans (portalın kendi metni) | Not |
|---|---|---|---|---|---|
| **Konya** | [Meyve-Sebze Hal Fiyatları](https://acikveri.konya.bel.tr/dataset/meyve-sebze-hal-fiyatlari) | **CSV** (tek dosya, ~121.840 satır) | Önizleme 2004-03-02'den başlıyor; grafikte 2010–2023. **Son güncelleme 26 Aralık 2023** → yalnız geçmiş veri | **CC BY 4.0** — *"Kaynak göstererek ticari amaçla da kullanabilirsiniz."* | Sütunlar: tarih, urun_ad, birim, tur (0 sebze / 1 meyve), en_dusuk_fiyat, en_yuksek_fiyat. **Ortalama fiyat yok.** |
| **Bursa** | [Hal Fiyatları](https://acikyesil.bursa.bel.tr/dataset/hal-fiyatlari) | **JSON** (web servisi: `bapi.bursa.bel.tr/apigateway/acikveri/hal-fiyatlari`) | *"meyve, sebze ve su ürünlerinin günlük fiyat bilgileri"*; güncelleme periyodu **"Otomatik"**; sayfa güncellemesi Haziran 2025 | Bursa Açık Veri Lisansı — *"Ticari veya ticari olmayan … kullanabilirsiniz"*, atıf zorunlu | Servis cevabı, sütunlar ve geçmiş kapsamı **doğrulanmadı** (servis çağrılmadı) |
| **Gaziantep** | [Hal Fiyatları](https://acikveri.gaziantep.bel.tr/dataset/hal-fiyatlari) | **API** (`acikveriapi.gaziantep.bel.tr/api/Hal/GunlukHalFiyatlari`) + [web servis dokümanı (PDF)](https://acikveri.gaziantep.bel.tr/dataset/e5770858-ca62-48e0-bf69-20278cd84e0f/resource/20549433-e401-4efd-8a7e-506c49f28d0c/download/gbb_web_servis_dokumani_22.04.2025.pdf) | *"hal fiyatlarının günlük durum bilgileri"*; sayfa güncellemesi Nisan 2025 | Gaziantep Açık Veri Lisansı — ticari / ticari olmayan kullanım serbest, atıf zorunlu | Servis cevabı ve geçmiş kapsamı **doğrulanmadı**; günlük (yalnız bugünü mü veriyor?) belirsiz |
| **İstanbul (İBB)** | [Hal Ürünleri ve Fiyatları Web Servisi](https://data.ibb.gov.tr/dataset/hal-urunleri-ve-fiyatlari-web-servisi) | **API** ([Swagger](https://halfiyatlaripublicdata.ibb.gov.tr/swagger/ui/index)) | Sayfa güncellemesi **4 Nisan 2022** (eski) | İBB Açık Veri Lisansı (CC BY 4.0 uyumlu) — ticari kullanım serbest; atıf: *"Atıf 4.0 Uluslararası (CC BY 4.0) kapsamında lisanslanan kamu sektörü bilgilerini içerir."* | Servisin bugün çalışıp çalışmadığı **doğrulanmadı**. Portalda ayrıca [hal tonajları](https://data.ibb.gov.tr/en/dataset/ibb-hal-tonajlari-veri-seti) var (fiyat değil). |
| **Çanakkale** | [Toptancı Hali Sebze, Meyve / Balık Hali Fiyat Listesi](https://acikveri.canakkale.bel.tr/dataset/toptanci-hali-sebze-meyve-balik-hali-fiyat-listesi) | Biçim gösterilmiyor | Açıklama yok | Çanakkale Açık Veri Lisansı (metni okunmadı) | Sayfa iki kez zaman aşımına uğradı — **doğrulanmadı** |
| İzmir (mevcut) | [Sebze ve Meyve Hal Fiyatları](https://acikveri.bizizmir.com/dataset/sebze-ve-meyve-hal-fiyatlari) | CSV + API | 2006–bugün | CC BY 4.0 | Zaten eklendi (A1). Portalda ayrıca [Balık Hal Fiyatları](https://acikveri.bizizmir.com/dataset/balik-hal-fiyatlari) var. |

### 2b. Bulunamayan / erişilemeyen portallar
| Portal | Sonuç |
|---|---|
| Ankara ([seffaf.ankara.bel.tr](https://seffaf.ankara.bel.tr/)) | Arama sayfası HTTP 404 |
| Antalya ([acikveri.antalya.bel.tr](https://acikveri.antalya.bel.tr/)) | Bağlantı reddedildi |
| Kocaeli ([veri.kocaeli.bel.tr](https://veri.kocaeli.bel.tr/)) | Sayfa yalnız tarayıcıda çalışıyor; okunamadı |
| Kayseri ([acikveri.kayseri.bel.tr](https://acikveri.kayseri.bel.tr/)) | Hal veri seti bulunamadı (farklı portal yazılımı) |
| Balıkesir, Manisa, Sakarya | Bağlantı hatası / alan adı bulunamadı |
| İlçe portalları (Kadıköy, Tuzla, Küçükçekmece, Beyoğlu, Eyüpsultan) | Hal fiyatı yok ya da erişilemedi |
| Mersin, Bursa dışı Marmara, Doğu/Güneydoğu illeri | Listede açık veri portalı yok |

## 3. Hukuki durum
- **Lisanslar:** Konya (CC BY 4.0), Bursa, Gaziantep ve İBB lisansları **ticari kullanım dahil serbest**, tek şart **kaynak göstermek**. Çanakkale'nin lisans metni okunmadı (**doğrulanmadı**).
- **robots.txt:** Konya, Bursa, Gaziantep, Çanakkale ve İBB portallarının hepsi aynı kuralları kullanıyor: **`/api/` yasak, istekler arası 10 sn (Crawl-Delay)**. İzmir'deki gibi portalın `/api/` yolunu kullanmayacağız.
- **Veri servisleri farklı sunucularda:** Bursa (`bapi.bursa.bel.tr`), Gaziantep (`acikveriapi.gaziantep.bel.tr`) ve İBB (`halfiyatlaripublicdata.ibb.gov.tr`) servisleri portal dışındaki sunucularda. **Bu sunucuların robots.txt'leri kontrol edilmedi** — kullanmadan önce bakılmalı.
- **Hal Kanunu (5957 sayılı):** Hal fiyatlarının yayımlanması belediye tarafından yapılıyor; bizim bunları kaynak göstererek göstermemiz ayrı bir izin gerektirmez gibi görünüyor (**hukuki görüş değildir, doğrulanmadı**).
- Kişisel veri yok.

## 4. Teknik seçenekler

| | A) İl başına ayrı çekici (İzmir'deki gibi) | B) Önce yalnız güncel fiyatlar (son 30 gün) |
|---|---|---|
| Ne | Her il için `cekiciler/<il>_hal.py`; hepsi aynı `fiyatlar` tablosuna, `il` sütunu farklı yazar. Ürün adları her kaynak için ayrı standartlaştırılır. Panelde **il seçimi** eklenir. | Bursa / Gaziantep / İBB servislerinden yalnız son günler; geçmiş yok. Panelde "iller arası bugünkü fiyat karşılaştırması". |
| Artı | Tam geçmiş; panelin bütün grafikleri her ilde çalışır | Hızlı; servis kapsamı sınırlı olsa da çalışır |
| Eksi | Her kaynağın biçimi farklı (Konya'da ortalama yok; Bursa/Gaziantep sütunları bilinmiyor); ürün adı eşleştirme emeği (proje sahibi onayı) | Geçmiş grafik yok; servisler geçmiş veri vermiyorsa A zaten imkânsız |
| Para | 0 | 0 |
| Zorluk | orta–zor (il başına) | orta |

**Konya'daki ortalama sorunu:** Konya yalnız en düşük ve en yüksek fiyatı veriyor. Ortalamayı (en düşük + en yüksek) ÷ 2 diye **hesaplamak**, kaynağın verdiği bir değer olmaz; panelde "hesaplanmış orta değer" diye işaretlenmeli ya da Konya'da yalnız aralık gösterilmeli — **proje sahibi kararı**.

## 5. En küçük deneme (MVP)
1. **Bursa** servisini tek bir istekle dene (önce `bapi.bursa.bel.tr/robots.txt`): cevap biçimi, sütunlar, geçmiş gün sorulabiliyor mu?
2. Uygunsa `cekiciler/bursa_hal.py` → `fiyatlar` tablosuna `il = Bursa`; panelde **il seçimi** (İzmir / Bursa).
3. Ardından **Konya CSV** (2004–2023 geçmişi) — ortalama kararıyla.
4. Gaziantep ve İBB servisleri aynı yöntemle denenir.

## 6. Önerim
- **A3 → 🟢'ye çevrilebilir**, şartıyla: (1) Bursa (ve sonra Gaziantep / İBB) servis sunucusunun robots.txt'i ve servisin cevap biçimi tek bir denemeyle doğrulanır; (2) Konya için ortalama fiyat kararı verilir.
- **Öncelik:** Bursa (güncel, otomatik güncelleniyor, lisans net) → Konya (uzun geçmiş, CC BY 4.0) → Gaziantep → İBB (eski görünüyor) → Çanakkale (sayfa yeniden denenmeli).
- Ankara, Antalya, Mersin gibi büyük haller için açık veri bulunamadı. Bu illerde belediyeye **açık veri talebi** yazılabilir (proje sahibi); sayfa kazıma kurallarımıza göre son çare.
