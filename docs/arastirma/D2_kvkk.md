# D2 — KVKK: üyelikli topluluk aşamasında kişisel veri yükümlülükleri

> Hazırlayan: Claude, 1 Aralık 2026 · Durum: 📄 rapor (kod yok)
> ⚠️ **Bu rapor hukuki görüş değildir.** Kaynakların bir kısmı avukatlık blogları ve haber siteleridir; resmî metinler (kvkk.gov.tr, Resmî Gazete) ile ve bir avukat / KVKK uzmanıyla doğrulanmalıdır. "doğrulanmadı" = resmî metin okunmadı.

## 1. Soru
2. aşamada (üyelik, forum, ilanlar) çiftçilerin adı, telefonu, konumu gibi kişisel veriler toplanacak. 6698 sayılı KVKK'ya göre:
- Aydınlatma metni ve açık rıza ne zaman gerekir?
- VERBİS'e kayıt zorunlu mu?
- Veriler yurt dışındaki bir sunucuda tutulabilir mi?

## 2. Kaynaklar
| Kaynak | Ne söylüyor |
|---|---|
| [KVKK — Yurt Dışına Aktarım](https://www.kvkk.gov.tr/Icerik/2053/Yurtdisina-Aktarim) | 9. madde çerçevesi (resmî; ayrıntısı okunmadı) |
| [KVKK — Standart Sözleşme Bildirim Modülü duyurusu](https://www.kvkk.gov.tr/Icerik/8043/Standart-Sozlesme-Bildirim-Modulu-Hakkinda-Kamuoyu-Duyurusu) | Standart sözleşme imzadan itibaren **5 iş günü** içinde Kurum'a bildirilir (KEP, fiziki ya da bildirim modülü) — resmî, arama özetinden |
| [KVKK — Standart sözleşmelerde dikkat edilecek hususlar](https://www.kvkk.gov.tr/Icerik/8170/Yurt-Disina-Kisisel-Veri-Aktariminda-Kullanilacak-Standart-Sozlesmelerde-Dikkat-Edilmesi-Gereken-Hususlara-Iliskin-Kamuoyu-Duyurusu) | Her iki tarafın imza tarihi sözleşmede yazmalı (arama özeti) |
| [Bilal Alyar Hukuk — Yurt dışı aktarım rehberi](https://bilalalyar.av.tr/?p=101222) | Bulut sağlayıcı yurt dışındaysa 9. madde uygulanır; bildirim yükümlülüğüne aykırılığa 71.965–1.439.300 TL idari para cezası (blog, **doğrulanmadı**, tutarlar her yıl değişir) |
| [Alomaliye — 2025/1572 sayılı Kurul Kararı uygulama esasları](https://www.alomaliye.com/2026/01/13/kisisel-verileri-koruma-kurulunun-2025-1572-sayili-kararinin-uygulama-esaslari/) | VERBİS istisnası: yıllık çalışan < 50 **ve** yıllık mali bilanço < 100 milyon TL (bilanço usulü); istisna diğer KVKK yükümlülüklerini kaldırmaz (ikincil kaynak, **doğrulanmadı**) |
| [CottGroup — VERBİS istisnalarında değişiklik (Şubat 2026)](https://www.cottgroup.com/en/legislation/item/verbise-kayit-zorunlulugu-istisnalarinda-degisiklik) | 2026'da istisna kriterlerinde yeni değişiklik olduğu belirtiliyor; içerik okunamadı (**doğrulanmadı**) |

## 3. Hukuki durum (özet — doğrulanmalı)
1. **Aydınlatma yükümlülüğü (KVKK md. 10):** Veri toplanırken kim olduğumuz, hangi veriyi hangi amaçla işlediğimiz, kime aktardığımız, toplama yöntemi ve kişinin hakları (md. 11) anlatılmalı. Üyelik formunda bağlantıyla verilmeli. **Her durumda gerekli.**
2. **Açık rıza (md. 5–6):** Sözleşmenin (üyeliğin) kurulması ve ifası için *gerekli* veriler (ör. kullanıcı adı, e-posta) için genelde açık rıza gerekmez; **pazarlama e-postası/SMS, isteğe bağlı profil bilgileri, yurt dışı aktarımın bazı halleri** için gerekebilir. Açık rıza aydınlatma metniyle **birleştirilmemeli** (ayrı onay kutusu) — genel uygulama, **doğrulanmadı**.
3. **Özel nitelikli veri (md. 6):** Sağlık, din vb. Forumda kullanıcıların kendiliğinden yazabileceği bu tür bilgiler için moderasyon / uyarı gerekir. Platform bunları **kasıtlı toplamamalı**.
4. **VERBİS:** Gerçek kişi ya da küçük bir işletme olarak çalışılırsa (çalışan < 50, bilanço < 100 milyon TL — **doğrulanmadı**) ve ana faaliyet özel nitelikli veri işleme değilse kayıt istisnası **muhtemel**. Platform bir dernek/şirket üzerinden kurulursa yeniden bakılmalı. İstisna, aydınlatma ve güvenlik yükümlülüklerini **kaldırmaz**.
5. **Veri güvenliği (md. 12):** Şifrelerin özetlenerek (hash) saklanması, erişim yetkileri, yedekleme, kayıt (log) tutma. **İhlal** durumunda Kurul'a bildirim (Kurul kararıyla 72 saat — **doğrulanmadı**).
6. **Yurt dışında sunucu (md. 9, 2024 değişikliği):** Veriler yurt dışındaki bir sunucuda (ör. ABD'deki bir bulut) tutulursa bu **yurt dışına aktarım** sayılır. Yeterlilik kararı yoksa en pratik yol **standart sözleşme** (veri sorumlusu → veri işleyen modülü) ve imzadan sonra **5 iş günü içinde Kurum'a bildirim**. Büyük bulut sağlayıcılarının bu sözleşmeyi imzalayıp imzalamadığı ayrıca kontrol edilmeli (**doğrulanmadı**). **En sade yol: verileri Türkiye'deki bir sunucuda tutmak.**
7. **Çerezler:** Zorunlu olmayan çerezler (analiz, reklam) için açık rıza; KVKK'nın çerez rehberi var (okunmadı, **doğrulanmadı**).
8. **Saklama ve imha:** Üyeliği silinen kişinin verileri belirli süre sonra silinmeli; VERBİS'e kayıtlı veri sorumluları için saklama-imha politikası zorunlu (**doğrulanmadı**).

**1. aşama (bugün):** Site kişisel veri toplamıyor (hava sayfası telefonun konumunu kullanmıyor, il/ilçe seçiliyor). Barındırma (hosting) sağlayıcısının sunucu kayıtlarında IP adresi tutulabilir — sitenin yayına alındığı aşamada bakılmalı.

## 4. Teknik seçenekler
| | A) Türkiye'de barındırma | B) Yurt dışı bulut + standart sözleşme |
|---|---|---|
| Ne | Django sitesi ve veritabanı Türkiye'deki bir sağlayıcıda | Yurt dışı bulut (ör. AB/ABD), KVKK standart sözleşmesi + 5 iş günü bildirim |
| Artı | md. 9 yükü yok; en sade hukuki durum | Ucuz/ücretsiz seçenekler, kolay kurulum |
| Eksi | Seçenekler ve fiyatlar araştırılmalı | Sözleşme + bildirim + sağlayıcının imzası; hata riski ve idari para cezası |
| Maliyet | Aylık sunucu ücreti (araştırılmadı) | Değişken |

Her iki durumda da gerekenler: aydınlatma metni, (gerekiyorsa) ayrı açık rıza onayları, gizlilik/çerez politikası, şifre güvenliği, veri silme talebi yolu (md. 11 başvuruları için e-posta adresi), ihlal planı.

## 5. En küçük deneme (MVP)
2. aşamanın ilk sürümünde **en az veri**:
- Üyelik için yalnız **kullanıcı adı + e-posta + şifre** (telefon, ad-soyad, tam adres **yok**; il seçimi isteğe bağlı).
- Aydınlatma metni + kullanım koşulları sayfası; pazarlama izni yok.
- Türkiye'de barındırma.
- Bu metinler bir **avukata gözden geçirtilir** (proje sahibi).

## 6. Önerim
- D2 bir **ön şart araştırması**; 🟢'ye "çevrilecek" bir özellik değil. D1 (topluluk) planlanırken bu rapordaki kontrol listesi kullanılmalı.
- **Kesinleşmesi gerekenler (avukat / KVKK):** VERBİS istisnasının güncel eşikleri (2026 değişikliği), açık rıza gereken işlemler, bulut sağlayıcı seçiminin md. 9 sonuçları, idari para cezası tutarları.
- **Varsayılan öneri:** Türkiye'de barındırma + en az veri ilkesi + avukat onaylı aydınlatma metni.
