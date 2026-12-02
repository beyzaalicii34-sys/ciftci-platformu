# E1 — Arazi fiyatlandırıcı

> Claude, 2 Ara 2026 · 📄 rapor (kod yok) · **Hukuki görüş değildir** · "doğrulanmadı" = kaynağın kendisi okunmadı

## Kaynaklar
| Kaynak | Durum | Kullanılabilir mi |
|---|---|---|
| **TKGM Değer Bilgi Merkezi** (yapay zekâ destekli resmî değer haritası) | Plan: İstanbul 2026 başı, 81 il 2027 ortası ([Habertürk](https://www.haberturk.com/konut-fiyatlarinda-yeni-donem-ilk-olarak-istanbul-dan-baslayacak-3794031-ekonomi)); 2025 tutanağında kurulum **%10**, hedef tutmamış ([TKGM](https://www.tkgm.gov.tr/sites/default/files/2025-07/2025%20TKGM%20YGG%20TOPLANTI%20TUTANA%C4%9EI.pdf)) | Açık veri / API **bulunamadı**. Tarım arazisini kapsayıp kapsamayacağı doğrulanmadı |
| **TKGM Parsel Sorgu** ([parselsorgu.tkgm.gov.tr](https://parselsorgu.tkgm.gov.tr)) | Parsel sınırı, alan; fiyat yok | Belgelenmiş açık API yok; [kullanım koşulları PDF'i](https://parselsorgu.tkgm.gov.tr/app/documents/parsel-sorgu-kullanim-kosullari-v.1.0.pdf) okunmadı. Üçüncü taraf eklentilerin kullandığı iç servis = izinsiz, kullanılmamalı |
| **İlan siteleri** (ör. sahibinden.com) | Kullanım koşullarına aykırı bulunan fiyat-geçmişi eklentisini engelledi, "otomatik erişim" tespiti var ([Webtekno](https://www.webtekno.com/sahibinden-com-fiyat-gecmisi-eklentisi-engelledi-h145720.html)) | **Kazıma yapılmamalı** (kurallarımız + site şartları). İlan fiyatı satış fiyatı da değil |
| Belediye emlak vergisi **arazi birim değerleri** | Belediyelerce dört yılda bir ilan edilir (Claude'un bilgisi — **doğrulanmadı**) | Piyasa değeri değil, vergi değeri; il/ilçe bazında elle derlenebilir mi araştırılmadı |

## Risk
- Yanlış değer → çiftçi alım-satımda zarar görebilir; değerleme lisanslı değerleme uzmanı işi (SPK lisansı — doğrulanmadı).
- Parsel/konum sorgusu kişisel veriyle ilişkilendirilebilir (D2).

## Öneri
- **🟡 kalsın**, şu an kod yok. Açık ve izinli bir fiyat kaynağı **yok**.
- TKGM Değer Bilgi Merkezi 81 ile yayılınca (2027 ortası hedef) yeniden bakılsın; TKGM'ye yazılı soru: *"Tarım arazisi değer haritası açık veri/API olarak paylaşılacak mı?"*
- Ara çözüm olarak E2 arazi kartı (fiyatsız) yeterli.
