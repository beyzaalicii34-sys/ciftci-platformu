# Veri kaynağı araştırması — 1. Aşama (fiyat paneli)

> Hazırlayan: Claude (sohbet tarafı), 1 Aralık 2026. Web'de yapılan araştırmanın özeti.
> **Durum işaretleri:** ✅ doğrulandı (sayfası açıldı/okundu) · ⚠️ kısmen · ❓ doğrulanmadı.
> Kod yazmadan önce `/veri-kaynagi-ekle` becerisinin 1. adımındaki tabloyla tekrar kontrol edilmeli.

---

## 1. İzmir Büyükşehir — Sebze ve Meyve Hal Fiyatları (ANA KAYNAK) ✅

| Alan | Değer |
|---|---|
| Kurum | İzmir Büyükşehir Belediyesi Açık Veri Portalı (CKAN) |
| Veri seti sayfası | https://acikveri.bizizmir.com/dataset/sebze-ve-meyve-hal-fiyatlari |
| Lisans | "İzmir Büyükşehir Belediyesi Açık Veri Lisansı". Portal altbilgisinde aksi belirtilmedikçe **CC BY 4.0** yazıyor → kaynak gösterilerek kullanılabilir. ⚠️ Lisans metninin tamamı okunmadı; sayfanın altına "Kaynak: İzmir BB Açık Veri Portalı" yazılmalı. |
| Kapsam | **2006–2025**, her yıl için ayrı günlük CSV (21 kaynak) + güncel fiyatlar için API |
| Güncellenme | Veri seti "günlük" olarak işaretli; son güncelleme 26 Kasım 2026 görünüyor |
| Sütunlar | `TARIH` (timestamp), `MAL_TURU`, `MAL_ADI`, `BIRIM`, `ASGARI_UCRET`, `AZAMI_UCRET`, `ORTALAMA_UCRET` |
| Biçim | CSV, dosya başına ~0,8–1 MB |

### Dosya adresleri

Her yılın kaynak sayfası (sayfada "Download/İndir" bağlantısı var):

| Yıl | Kaynak sayfası (resource id) |
|---|---|
| Güncel (API) | 6457c22a-7eb5-47ec-959f-ae23eb29d502 |
| 2006 | e835ebff-854e-44fd-aa86-1c848667b0bf |
| 2007 | 7f52e6bd-5703-44dc-a6eb-5c75c5b320c9 |
| 2008 | 86e95268-d3ba-49a8-aabb-a65c34196ca0 |
| 2009 | 32a0bd10-219b-4956-81c3-c0cb685a4a40 |
| 2010 | 77bbb16c-6bb9-4170-b372-df8c0301aeb0 |
| 2011 | 3636e47f-0a36-4289-8040-ca7ed379d8b4 |
| 2012 | baead829-03bc-4fa7-957f-ee67071bffe5 |
| 2013 | cc50986f-6c8c-4675-b9ae-e00c2651d99b |
| 2014 | 7d5e0201-ded3-419a-9921-23842ab0d036 |
| 2015 | 244681aa-f233-41c6-8c3e-342950335364 |
| 2016 | f2d0e815-d460-4dc2-94c6-2e32019875d5 |
| 2017 | 64f5a293-9899-41de-9662-06af483a21de |
| 2018 | 38148e33-6d8c-4a14-a41c-f80313e9b787 |
| 2019 | acc05e47-91ba-47ce-8f09-0aa07eaad400 |
| 2020 | bcfea2e8-5032-417e-9374-21370694fd32 |
| 2021 | 6776dba0-7299-47d6-b301-db3e2f88bb53 |
| 2022 | d8830ad5-8e33-4fa1-b14f-596b17ac33ed |
| 2023 | beb5a4b9-32fe-49e8-843f-59c1aff9e362 |
| 2024 | 71ab2fea-f2f5-4401-85cf-dba09baf5135 |
| 2025 | 1e5fd494-5425-4011-bdda-3c2c25f62314 |

Kaynak sayfası adresi: `https://acikveri.bizizmir.com/dataset/sebze-ve-meyve-hal-fiyatlari/resource/<id>`

Doğrulanmış doğrudan indirme örnekleri:
- 2017: `https://acikveri.bizizmir.com/dataset/39f883f1-5627-4ec0-b424-8f65baf01969/resource/64f5a293-9899-41de-9662-06af483a21de/download/izbb-sebzemeyve-hal-fiyatlari_2017.csv`
- 2023: `https://acikveri.bizizmir.com/dataset/39f883f1-5627-4ec0-b424-8f65baf01969/resource/beb5a4b9-32fe-49e8-843f-59c1aff9e362/download/izbb-sebzemeyve-hal-fiyatlari.csv`
- 2024: `https://openfiles.izmir.bel.tr/100194/docs/izbb-sebzemeyve-hal-fiyatlari.csv` ← **farklı alan adı**

⚠️ **Dikkat:** Dosya adları yıldan yıla tutarsız (`..._2017.csv`, `...fiyatlari.csv`) ve 2024 başka sunucuda. Bu yüzden adresleri elle yazmak yerine **CKAN API'sinden** almak gerekir:
`https://acikveri.bizizmir.com/api/3/action/package_show?id=sebze-ve-meyve-hal-fiyatlari` → `result.resources[].url`
❓ Bu API adresini ben açamadım (sitenin robots ayarı benim aracımı engelledi). Bilgisayardan `requests` ile normal şekilde çalışması beklenir; ilk iş bunu dene.

### Güncel fiyat API'si ✅
- Uç nokta: `https://openapi.izmir.bel.tr/api/ibb/halfiyatlari/sebzemeyve/{yyyy-MM-dd}`
- Belge (PDF): https://openfiles.izmir.bel.tr/111324/docs/ibbapi-WebServisKullanimDokumani_1.0.pdf
- Kullanım: yıllık CSV'ler geçmiş için, bu API son günler için. ❓ Kimlik doğrulama gerekip gerekmediği PDF'te yazıyor olabilir, okunmadı.

---

## 2. Diğer illerin belediyeleri

| İl | Açık veri (CSV/API) var mı? | Ne bulundu | Durum |
|---|---|---|---|
| **İstanbul (İBB)** | Kısmen | data.ibb.gov.tr'de "Hal Ürünleri ve Fiyatları Web Servisi" veri seti var. Açıklamada ürün kategorilerini, hal türlerini ve birimleri listelediği yazıyor; fiyat döndürüp döndürmediği, lisansı ve adresi sayfada görünmüyor. Son güncelleme 4 Nisan 2022. Adres: https://data.ibb.gov.tr/dataset/hal-urunleri-ve-fiyatlari-web-servisi | ❓ İçeriği doğrulanmadı. İBB aylık özetleri basına veriyor ama bunlar açık veri değil. |
| **Ankara (ABB)** | ❓ | ABB günlük hal fiyatlarını yayımlıyor ve "Şeffaf Ankara" adında büyük bir açık veri platformu var; ama hal fiyatlarının orada CSV/API olarak bulunduğunu doğrulayamadım. | ❓ Platform içinde "hal" araması yapılmalı. |
| **Antalya** | Yok gibi | Belediye toptancı hali günlük fiyat listesi yayımlıyor (web sayfası). Antalya Ticaret Borsası aylık **hal endeksi** açıklıyor. Açık veri dosyası bulunamadı. | ❓ Kazıma gerekebilir → son çare. |
| **Bursa** | Bulunamadı | Haber sitelerinde günlük liste aktarılıyor; belediye açık veri kaynağı bulamadım. Nilüfer ilçe belediyesinin açık veri portalı var (hal verisi yok gibi). | ❓ |
| **Mersin** | Yok gibi | Belediye günlük hal bülteni yayımlıyor (Mersin merkez + Tarsus vb. ayrı). Açık veri dosyası bulunamadı. | ❓ |
| **Konya** | ❓ | Konya'nın açık veri portalı var (acikveri.konya.bel.tr) ama hal fiyatı veri seti göremedim. Belediye günlük bülten yayımlıyor. | ❓ Portalda arama yapılmalı. |

**Özet:** Şu an tarihsel ve makine tarafından okunabilir hal verisi için **yalnızca İzmir sağlam**. Diğer iller ya web sayfası/bülten yayımlıyor (kazıma gerekir, lisans belirsiz) ya da doğrulanamadı. Öneri: önce İzmir ile paneli bitir, sonra İBB web servisini ve Şeffaf Ankara'yı doğrudan dene.

---

## 3. Ticaret Bakanlığı — Hal Kayıt Sistemi (HKS)

- HKS'ye `hal.gov.tr` üzerinden erişiliyor. Bakanlığın **web servisleri bildirim yapan tüccarlar (bildirimci) içindir**; fiyat verisini dışarıya veren herkese açık bir API bulamadım. ⚠️
- e-Devlet'te "Hal Kayıt Sistemi Hizmetleri → **Fiyat Bilgisi Sorgulama**" var: tek tek elle sorgulama, toplu/otomatik indirme değil.
- Bakanlığın İstatistikler bölümünde "**Meyve ve Sebze Ticareti Verileri / Hal Kayıt Sistemi Verileri**" sayfası var (Eylül 2026 tarihli). İçeriğini ve biçimini (Excel/PDF?) okuyamadım. ❓ → https://ticaret.gov.tr/istatistikler/bakanlik-istatistikleri/ic-ticaret-ve-tuketici-istatistikleri/meyve-ve-sebze-ticareti-verileri
- **Sonuç:** Yasal ve otomatik bir HKS fiyat erişimi doğrulanamadı. e-Devlet sorgusunu otomatikleştirmek (kazıma) **yapılmamalı**. İstatistik sayfasındaki dosyalar elle incelenmeli; uygunsa dönemsel olarak indirilebilir.

---

## 4. Tarla ürünleri (buğday, arpa, mısır)

### TMO alım fiyatları ✅ (yıllık, basın duyurusu)
- Her yıl bir kez **duyuru/basın açıklaması** olarak yayımlanıyor; CSV/API yok. Elle `veri/` klasöründe küçük bir CSV olarak tutulması en doğrusu (yıl, ürün, grup, alım fiyatı, destek dahil fiyat, kaynak bağlantısı).
- **2026** (2. grup, ton başına): ekmeklik buğday 16.500 TL, makarnalık buğday 16.500 TL, arpa 12.750 TL. Desteklerle üreticinin eline geçen: buğday 19.514 TL, arpa 15.764 TL. Satış fiyatları (1 Ekim'den itibaren): buğday 18.500 TL, arpa 14.000 TL.
  Kaynak: Tarım ve Orman Bakanlığı duyurusu — https://www.tarimorman.gov.tr/Haber/7092/2026-Yili-Hububat-Alim-Ve-Satis-Fiyatlari-Belirlendi
- **2025** (karşılaştırma için): buğday 13.500 TL, arpa 11.000 TL (ton başına). ⚠️ Basın kaynağından; bakanlık duyurusundan teyit edilmeli.
- **Mısır 2026:** TMO, piyasa fiyatı üretici lehine oluştuğu için mısır alım fiyatı **açıklamadı** (TMO açıklaması, Bloomberg HT aktarımı). Yani mısırda TMO fiyatı her yıl olmayabilir → kod "bu yıl fiyat yok" durumunu desteklemeli.

### Ticaret borsaları ⚠️
- Polatlı Ticaret Borsası haftalık **"Piyasa Analiz Bülteni"** yayımlıyor (PDF). İçinde Polatlı, Konya borsası, satış salonu olan 15 borsanın ortalaması ve **TÜRİB** (Türkiye Ürün İhtisas Borsası) fiyatları var. Örnek: https://www.polatliborsa.org.tr/wp-content/uploads/2022/10/221010-piyasa-analiz-bulteni.pdf
- Biçim: **PDF** → makine okuması zor, dosya adları tarihe göre değişiyor. Lisans/kullanım şartı: bültende "bilgilerin doğruluğuna garanti verilmez, sorumluluk kabul edilmez" notu var; yeniden yayın izni ❓.
- ❓ TOBB'un borsa fiyat sorgu ekranı ve TÜRİB'in kendi istatistikleri araştırılmalı; açık veri olarak CSV/API bulamadım.
- **Öneri:** 1. aşamada tarla ürünleri için yalnızca TMO fiyatlarını (elle CSV) göster. Borsa fiyatları için önce borsalara e-posta ile veri kullanım izni sor.

---

## 5. Sonraki adımlar (öneri sırası)

1. CKAN API ile İzmir kaynak listesini çek → yıllar ve adresler tablosunu doğrula.
2. `cekiciler/izmir_hal.py` → 2006–2025 CSV'leri + güncel API.
3. Ürün adı standartlaştırma (İzmir'de aynı ürün farklı yazılabilir: "DOMATES SALKIM", "Domates (Salkım)" vb.) → belirsizleri proje sahibine sor.
4. `veri/tmo_fiyatlari.csv` → elle, kaynak bağlantılı.
5. Diğer iller: İBB web servisi ve Şeffaf Ankara'yı denemek için ayrı, küçük bir keşif görevi.
