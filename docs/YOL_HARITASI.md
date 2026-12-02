# Yol haritası — Çiftçi Platformu

> Hazırlayan: Claude, 1 Aralık 2026. **Proje sahibi onayladı: 1 Aralık 2026** (kararlar en altta).
> Etiketler proje sahibine aittir; Claude etiket değiştirmez, yalnızca öneri yazar (bkz. "Etiket önerileri").
> "doğrulanmadı" = Claude bu bilgiyi bir kaynaktan teyit etmedi.

**Etiketler:** 🟢 ŞİMDİ (yapılır) · 🟡 ARAŞTIR (kod yok, `docs/arastirma/<ad>.md` raporu) · 🔵 SONRA (üyelik/Django ya da başka özellik bekliyor)
**Durum:** ⬜ başlamadı · 🔨 yapılıyor · ✅ bitti · 📄 rapor yazıldı
**Zorluk:** kolay / orta / zor (yazılım açısından; veri bulma ve hukuk zorluğu "Not"ta)

---

## A. Fiyat ve piyasa

| Kod | Etiket | Durum | Ne | Bağımlılık | Zorluk | Veri kaynağı |
|---|---|---|---|---|---|---|
| A1 | 🟢 | ✅ bitti (1 Ara 2026) | Hal fiyatları paneli: ürün/tarih seçimi, grafik, yıl karşılaştırma, iki ürün kıyası. Kapsam: **2006–bugün** (eldeki tüm yıllar) | — | zor | İzmir BB Açık Veri Portalı, "Sebze ve Meyve Hal Fiyatları" (yıllık CSV + güncel API). Ayrıntı: `veri/kaynak_arastirmasi.md` §1 |
| A2 | 🟢 | ⏸ ertelendi (1 Ara 2026, proje sahibi kararı) | Enflasyondan arındırılmış (reel) fiyat seçeneği | A1 | orta | TCMB EVDS (TÜFE; ücretsiz anahtar → `.env`). Araştırma: kaynak gösterilerek yayımlanabilir, ticari kullanım yazılı izne tabi; EVDS 3 API biçimi ve TÜFE baz yılı/seri kodu doğrulanmadı. Alternatif: TÜİK aylık TÜFE'yi elle CSV'ye yazmak (koşulları kontrol edilmedi) |
| A3 | 🟡 *(eskiden 🟢)* | 📄 rapor (1 Ara 2026): `docs/arastirma/A3_diger_iller_hal.md` — Konya, Bursa, Gaziantep, İBB, Çanakkale'de veri seti var; öneri: 🟢'ye çevrilebilir (Bursa → Konya). **🔨 Konya yapıldı (2 Ara 2026):** `cekiciler/konya_hal.py`, 2004–2023, 117.794 satır; Hal sayfasında il seçimi (İzmir / Konya). Orta değer (en düşük + en yüksek) ÷ 2 olarak hesaplanıp "hesaplanmış" diye gösteriliyor. Alınmayanlar: sıfır/negatif fiyat 2.479, en düşük > en yüksek 430, tekrar eden 166, ithal muz 2009–Mayıs 2019 "Kg" diye yazılmış koli fiyatı 971 (koli olduğu doğrulanmadı). **Bursa ertelendi:** servis yalnız tek gün veriyor ve son tarih 22.10.2026 (güncellenmiyor gibi). **Gaziantep ertelendi (2 Ara 2026):** servis (POST, `tarih` alanı) her denemede `404 (Not Found)` döndü; birkaç hafta sonra yeniden dene. **İBB ertelendi (2 Ara 2026):** servis açıklaması (`swagger/docs/v1`) bağlantıyı kesiyor; portal sayfası 4 Nisan 2022. **Çanakkale ertelendi (2 Ara 2026):** dosya/servis yok, yalnız web sayfası (bugünün listesi, geçmiş yok); lisans (Çanakkale Açık Veri Lisansı) ticari dahil serbest, atıf şart; robots.txt izin veriyor. Kazıma + günlük çalıştırma gerektiği için sunucu aşamasında ele alınacak (Gaziantep ve İBB yeniden denemesiyle birlikte). **Bitti ölçütü (proje sahibi kararı, 2 Ara 2026):** "açık verisi alınabilen bütün iller" — bugün İzmir + Konya; HKS/Bakanlık yolu izlenmiyor | Diğer illerin hal fiyatları (yalnız açık veri) | A1 | orta (il başına) | Şu an doğrulanmış başka il **yok**. Adaylar: İBB, Şeffaf Ankara, Konya (hepsi doğrulanmadı) |
| A4 | 🟡 | 📄 rapor (1 Ara 2026): `docs/arastirma/A4_devlet_alim_borsa.md` — öneri: devlet alım fiyatları elle, kaynaklı tablo → 🟢; borsa fiyatları 🟡 (izin gerekir). **✅ Yapıldı (2 Ara 2026):** `veri/devlet_fiyatlari.csv` (14 satır; 10 resmî, 4 haberden) + Fiyat sayfasında 🏛️ bölüm. B1: TMO desteği artık dönüm başına 980 TL (Bakanlık duyurusu) | Devlet alım ve borsa fiyatları (TMO, fındık, çay, pamuk…) | — | — | TMO/Bakanlık duyuruları (CSV/API yok), ticaret borsası bültenleri (PDF) |
| A5 | 🟡 | 📄 rapor (2 Ara 2026): `docs/arastirma/A5_hks_fiyat.md` — yasal otomatik erişim bulunamadı; Bakanlığa yazılı talep | HKS fiyat verisine yasal otomatik erişim | — | — | Ticaret Bakanlığı HKS, e-Devlet sorgusu, Bakanlık istatistik sayfası |
| A6 | 🔵 | ⬜ | Fiyat alarmı | Üyelik (D1), A1 | orta | A1 verisi |

## B. Maliyet ve planlama

| Kod | Etiket | Durum | Ne | Bağımlılık | Zorluk | Veri kaynağı |
|---|---|---|---|---|---|---|
| B1 | 🟢 | ✅ bitti (1 Ara 2026; il seçimi B2'ye ertelendi) | Maliyet–kâr hesaplayıcı | A1 (satış fiyatı), B2 (gerçek maliyetler) | orta | `veri/maliyetler.csv`, `veri/urunler.csv` (çoğu ÖRNEK VERİ); TMO 2026; TEPGE (proje sahibi bildirdi) |
| B2 | 🟡 | 📄 rapor (1 Ara 2026): `docs/arastirma/B2_maliyet_verim.md` — öneri: verim ve destek 🟢'ye çevrilebilir, maliyet 🟡 kalsın | Maliyet ve verim veri kaynakları | — | — | Ziraat odaları/TZOB, TÜİK bitkisel üretim, Bakanlık, TEPGE |
| B3 | 🟢 | ✅ bitti (1 Ara 2026) — içerik bekleniyor | Ekim–hasat takvimi (içerik proje sahibinden) | — | kolay | `veri/takvim.csv` (7 coğrafi bölge, ay bazında; şimdilik 8 ÖRNEK satır) |
| B4 | 🟢 | ✅ bitti (1 Ara 2026) | Hava durumu + don / aşırı sıcak uyarısı (il/ilçe, 7–16 gün) | — | orta | Open-Meteo (CC BY 4.0; ücretsiz sürüm yalnız ticari olmayan kullanım). **Lisans doğrulandı (2 Ara 2026):** "abonelik ya da reklam içermeyen" siteler ücretsiz sürümü kullanabilir; günde 10.000 istek; veri yanında Open-Meteo bağlantısı + lisans bağlantısı şart (hava ve arazi sayfalarına eklendi). Reklam/abonelik gelirse ücretli sürüm gerekir. Konumlar: GeoNames TR (CC BY 4.0, elle indirildi). MGM: açık API yok, ücretli |

**B4 notları:**
- ⚠️ Sitede **reklam ya da ücretli üyelik** olursa Open-Meteo ücretli planına geçmek gerekir (şartlar: "abonelik ya da reklam olan siteler ticari sayılır").
- Uyarı eşikleri `veri/hava_esikleri.csv`'de; proje sahibi değiştirebilir. Ürüne göre eşik (ör. çiçeklenme) sonraki bir iyileştirme olabilir.
- `veri/konumlar.csv` GeoNames'ten üretildi: 81 il, 974 ilçe (resmî sayı 973 olarak biliniyor — doğrulanmadı). Güncellemek için TR.zip elle indirilir, `python -m cekiciler.konumlar` çalıştırılır.

**B1'de yapılanlar:** 6 ürün, dekar (= dönüm) bazlı, düzenlenebilir masraf kalemleri, buğday/arpada sulu–kuru seçimi, destek kg başına ve dekar başına ayrı, iki başabaş fiyatı (destek dahil eline geçen / destek hariç piyasa), başabaş verimi, "Ya şöyle olursa?" senaryoları (fiyat/verim −%20, ikisi birden, masraf +%20), Domates/Biber için İzmir hal fiyatından al (son 30 gün ortalaması), masraf grafiği, ÖRNEK VERİ işaretleri, kaynaklar, testler.
**B1'den açık kalanlar:**
- İl seçimi → B2 il bazlı maliyet/verim verisi bulunca (proje sahibi kararı: ertelendi)
- ÖRNEK VERİ değerlerinin proje sahibince kontrolü (özellikle sulu buğday 550 / sulu arpa 500 kg/da, sulama 800 TL/da); TEPGE rapor bağlantısı
- TMO desteğinin ne kadarının kg, ne kadarının dekar başına ödendiği doğrulanmadı

## C. Bitki sağlığı

| Kod | Etiket | Durum | Ne | Bağımlılık | Zorluk | Veri kaynağı |
|---|---|---|---|---|---|---|
| C1 | 🟢 | ✅ bitti (1 Ara 2026) — içerik bekleniyor | Hastalık-zararlı rehberi (fotoğrafsız; ilaç adı/dozu yok) | — | kolay | `veri/rehber/*.md` (ürün başına dosya; şablon `_sablon.md`). Doz denetimi: doz gibi ifadeler sayfada uyarı + test hatası |
| C2 | 🟡 | 📄 rapor (2 Ara 2026): `docs/arastirma/C2_foto_teshis.md` — öneri: 🟡 kalsın. **Karar (2 Ara 2026): ücretli API yok → şimdilik yapılmayacak** | Fotoğraftan hastalık teşhisi | (C1 iyi bir temel) | — | Hazır API'ler, PlantVillage vb. veri setleri, genel görsel yapay zekâ |
| C3 | 🟡 | 📄 rapor (2 Ara 2026): `docs/arastirma/C3_bitki_tanima.md` — Pl@ntNet günde 500 ücretsiz; öneri: 🟢 (şartlar okunursa). **Proje sahibi (2 Ara 2026): yabancı ot tanıma değerli** | Fotoğraftan bitki türü tanıma | — | — | Pl@ntNet API vb. |
| C4 | 🟡 | 📄 rapor (2 Ara 2026): `docs/arastirma/C4_ruhsatli_bku.md` — öneri: BKÜ yönlendirme kartı + yasaklı aktif madde sorgusu 🟢; ürün veri tabanı kopyası yapılmasın. **✅ Yapıldı (2 Ara 2026):** Rehber → "Yasaklı madde" sekmesi (Türkçe okunuşla arama, BKÜ bağlantıları) | Ruhsatlı bitki koruma ürünü sorgulama | — | — | Bakanlık ruhsatlı ürün veritabanı (BKÜ) — açıklığı doğrulanmadı |

## D. Topluluk ve pazar yerleri (üyelik → Django + KVKK)

| Kod | Etiket | Durum | Ne | Bağımlılık | Zorluk | Not |
|---|---|---|---|---|---|---|
| D1 | 🔵 | ⬜ | İl/ürün bazlı forum-sohbet | D2, Django geçişi | zor | Hazırlık: Django geçiş planı |
| D2 | 🟡 | 📄 rapor (1 Ara 2026): `docs/arastirma/D2_kvkk.md` — öneri: Türkiye'de barındırma + en az veri + avukat onaylı metinler | KVKK: aydınlatma, açık rıza, VERBİS, yurt dışı sunucu | — | — | Tüm D maddelerinin ön şartı |
| D3 | 🔵 | ⬜ | Ürün ilanları / tüccar hali | D1, D2, D4 | zor | |
| D4 | 🟡 | 📄 rapor (2 Ara 2026): `docs/arastirma/D4_hal_kanunu.md` — öneri: 🟡; D3 öncesi Bakanlığa yazılı soru + avukat | Hal Kanunu: halde olmayan satışta HKS bildirimi, künye, platform sorumluluğu | — | — | D3'ün ön şartı |
| D5 | 🔵 | ⬜ | Amele/dayıbaşı eşleştirme, yevmiye | D1, D2, D6 | zor | |
| D6 | 🟡 | 📄 rapor (2 Ara 2026): `docs/arastirma/D6_tarim_is_araciligi.md` — eşleştirme 🟡 (İŞKUR'a soru); yevmiye tablosu 🟢 olabilir. **Proje sahibi (2 Ara 2026): yevmiye tablosu + B1 bağlantısı değerli**. **✅ Yapıldı (2 Ara 2026):** `veri/yevmiye.csv` (3 satır, haberden — doğrulanmadı) + Hesaplayıcı → "İşçilik hesapla" | Tarım iş aracılığı (İŞKUR izni vb.), yevmiye verisi | — | — | D5'in ön şartı |
| D7 | 🔵 | ⬜ | Arıcılar pazar yeri | D1, D2, D4 | orta | |
| D8 | 🟡 | 📄 rapor (2 Ara 2026): `docs/arastirma/D8_arici_bildirim.md` — bildirim ağı 🔵; ilan şablonu kutusu 🟢 olabilir | İlaçlama öncesi arıcıya bildirim | D1, D2 | — | Arıcı konumu hassas veri |
| D9 | 🟡 | 📄 rapor (2 Ara 2026): `docs/arastirma/D9_internet_ilac_satisi.md` — internette satış/tanıtım yasak (Md. 7); öneri: kapat, D3/D7 kurallarına yasak maddesi | İnternetten zirai ilaç satışı mevzuatı (yalnız araştırma) | — | — | Yapılmayacak; karar sonra |

## E. Arazi

| Kod | Etiket | Durum | Ne | Bağımlılık | Zorluk | Veri kaynağı |
|---|---|---|---|---|---|---|
| E1 | 🟡 | 📄 rapor (2 Ara 2026): `docs/arastirma/E1_arazi_fiyat.md` — açık fiyat kaynağı yok; 🟡 kalsın, TKGM Değer Bilgi Merkezi beklensin | Arazi fiyatlandırıcı | — | — | TKGM Değer Bilgi Merkezi, TKGM parsel servisi (izin), ilan siteleri (kullanım koşulları) |
| E2 | 🟡 | 📄 rapor (2 Ara 2026): `docs/arastirma/E2_arazi_bilgi_karti.md` — yükseklik/eğim (Open-Meteo) 🟢 olabilir; toprak 🟡 (TAGEM izni). **✅ Yapıldı (2 Ara 2026):** ⛰️ Arazi sayfası — yükseklik, eğim, yön; ilçe merkezi ya da yapıştırılan konum (kaydedilmez). Eğim sınıfları proje sahibince kontrol edilmeli | Arazi bilgi kartı (fiyatsız; kullanıcı haritada kendisi işaretler) | — | zor | Copernicus DEM, OpenStreetMap, Bakanlık toprak haritaları, DSİ, yeraltı suyu gözlem |

## F. Ayrı site

| Kod | Etiket | Durum | Ne |
|---|---|---|---|
| F1 | 🔵 | ⬜ | Doğal ürünler / geleneksel tarifler (sağlık/tedavi iddiası yok). Ana proje oturunca. |

---

## Bağımlılık özeti

```
A1 Hal paneli ──┬─> A2 Reel fiyat
                ├─> A3 Diğer iller
                ├─> B1 satış fiyatı bağlantısı
                └─> A6 Fiyat alarmı ─┐
D2 KVKK ──> D1 Topluluk (Django) ────┴─> D3, D5, D7, D8
D4 Hal Kanunu ──> D3, D7      D6 İş aracılığı ──> D5
B2 Maliyet kaynakları ──> B1 gerçek değerler
C1 Rehber ──> (C2 teşhisin sonucu rehbere bağlanabilir)
```

## Etiket önerileri ve kararlar

| Kod | Eski | Öneri | Gerekçe |
|---|---|---|---|
| A3 | 🟢 | 🟡 ✔ **kabul edildi** | Bugüne kadarki araştırmada açık veri yayınladığı **doğrulanan tek il İzmir**. Diğer illerin hepsi "doğrulanmadı" ya da "yalnızca web sayfası/bülten" (kazıma gerekir). Görevin ilk adımı zaten "hangileri yayınlıyor, listele" yani bir araştırma. En az bir il doğrulanınca 🟢'ye dönebilir. |
| B4 | 🟢 | 🟢 (şartlı) | Katılıyorum, ama Open-Meteo'nun ücretsiz sürümünün **yalnızca ticari olmayan kullanıma** izin verdiğini hatırlıyorum (doğrulanmadı). Site ücretsiz olduğu sürece sorun olmayabilir; reklam/pazar yeri gelirse "ticari" sayılabilir. Kod yazmadan önce lisans adımı şart. "Haber ver" (bildirim) kısmı üyelik ister → 1. aşamada yalnızca sayfada uyarı. |
| A2 | 🟢 | 🟢 (şartlı) | Katılıyorum. EVDS verisinin sitede **yeniden yayınlanma** koşulları doğrulanmadı; ilk adımda okunmalı. Alternatif: aylık TÜFE'yi elle güncellenen küçük bir CSV'de tutmak (anahtar gerekmez). |
| C2 | 🟡 | 🟡 | Katılıyorum. Not: proje sahibinin "Çiftçi Asistanı" deneme sayfasında yapay zekâ ile teşhis denemesi zaten var; araştırmada bu deneyim de değerlendirilebilir. |

## 🟢 özellikler için yapım sırası (✔ onaylandı)

1. **A1 Hal fiyatları paneli** — temel özellik; A2, A3, A6 ve B1'in fiyat bağlantısı buna bağlı. Veri kaynağı büyük ölçüde araştırılmış.
2. **B1 eksikleri** — sulu/kuru, il, senaryo analizi, A1'den fiyat. A1'den hemen sonra, fiyat bağlantısı kurulabilsin diye.
3. **B4 Hava ve don uyarısı** — bağımsız, çiftçi için günlük değeri yüksek; önce lisans.
4. **A2 Reel fiyat** — A1 üzerine küçük bir ek; EVDS anahtarı gerekir.
5. **B3 Ekim–hasat takvimi** — kolay; içerik proje sahibinden.
6. **C1 Hastalık-zararlı rehberi** — kolay; içerik proje sahibinden.

## Kararlar (1 Aralık 2026)

1. A3 → 🟡 ARAŞTIR.
2. Sıra: A1 → B1 → B4 → A2 → B3 → C1.
3. `/proje-mimarisi` ve `/veri-cekme-teknikleri` yazılmayacak; akış: sohbette plan → onay → uygula (`/veri-kaynagi-ekle` veri için) → `/kontrol-et` → `/guvenli-kayit`.
4. A1 kapsamı: İzmir'in eldeki tüm yılları (2006–bugün).

**A1 sonrası açık kalanlar:**
- Veri kendiliğinden güncellenmiyor: yeni günler için `python -m cekiciler.izmir_hal --gunluk` elle çalıştırılır (otomatik günlük güncelleme ayrı küçük iş).
- Onay bekleyen 9 ürün adı yazım düzeltmesi (Şeftalı, Kıvı İthal, Muz Ithal, Erik Anjelıka vb.).
- Panel gerçek telefonda denenmedi.
- Yeni yıl dosyası yayınlanınca `veri/izmir_adresler.csv`'ye satır eklenmeli.

**Durum (1 Ara 2026):** Onaylanan 🟢 listesi tamamlandı (A1, B1, B4, B3, C1). A2 ertelendi.
**Proje sahibinden içerik bekleyenler:** takvim satırları (`veri/takvim.csv`), rehber metinleri (`veri/rehber/`), hesaplayıcı ÖRNEK değerleri, TEPGE bağlantısı, 9 ürün adı düzeltmesi.
**Onaylanan toplu sıra ("hepsini yap", 1 Ara 2026):**
1. ✅ İyileştirmeler: 9 ad düzeltmesi, günlük otomatik hal güncellemesi (Görev Zamanlayıcı 11:00).
2. 🔨 A2 reel fiyat (TÜİK genel TÜFE): hesap + panel düğmesi hazır, **kaydedilmedi**; proje sahibinin TÜFE Excel'ini `veri/ham/`'a koyması bekleniyor → sonra okuyucu (`cekiciler/tufe.py`) yazılacak.
3. 🟡 Araştırma raporları: ✅ B2, ✅ A3, ✅ A4, ✅ D2, ✅ C4, ✅ C2, ✅ C3, ✅ D4, ✅ D6, ✅ D8, ✅ D9, ✅ E2, ✅ E1, ✅ A5 → **tüm araştırma raporları bitti (2 Ara 2026).**
**Karar (2 Ara 2026):** Site kullanıcıya ücretsiz kalır; önce kullanıcı çekmek hedef. Ücretli dış hizmet (ör. C2 teşhis API) şimdilik yok.
**Bekleyen kararlar:** B1'de TMO desteğini dekar başına taşımak (B2 raporu); A3'te Konya'nın ortalama fiyatı (hesapla / yalnız aralık).
