# E2 — Arazi bilgi kartı (fiyatsız; kullanıcı haritada noktayı kendisi seçer)

> Claude, 2 Ara 2026 · 📄 rapor (kod yok) · "doğrulanmadı" = kaynağın kendisi okunmadı

## Kaynaklar
| Bilgi | Kaynak | Erişim | Lisans / şart |
|---|---|---|---|
| **Yükseklik, eğim, bakı** | **Open-Meteo Elevation API** ([doküman](https://open-meteo.com/en/docs/elevation-api)) — Copernicus DEM, 90 m | Ücretsiz API, anahtarsız; **B4'te zaten Open-Meteo kullanıyoruz** | CC BY 4.0; Copernicus + Open-Meteo atfı; ücretsiz sürüm **ticari olmayan** (B4 notu geçerli). Eğim/bakı, çevre noktaların yüksekliğinden hesaplanır |
| Yükseklik (30 m, daha ayrıntılı) | Copernicus DEM GLO-30 ([sayfa](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)) | Dosya indirme (büyük) | Ücretsiz-açık; ESA lisans metni okunmadı |
| **Toprak** (pH, organik madde, tuzluluk, kireç, fosfor, potasyum) | **TAGEM Ülkesel Toprak Bilgi Sistemi** ([duyuru](https://www.tarimorman.gov.tr/TAGEM/Duyuru/111/Ulkesel-Toprak-Bilgi-Sistemi)) | Portal adresi bir IP numarası (eski olabilir); WMS/WFS desteği 2017 haberinde var, **adres ve lisans bulunamadı** | doğrulanmadı |
| Toprak (dünya geneli, kaba) | SoilGrids (ISRIC) | API | CC BY 4.0 — **doğrulanmadı** (Claude'un bilgisi) |
| Yol, köy, akarsu | OpenStreetMap | API/dosya | ODbL (atıf + paylaşım şartı) — Claude'un bilgisi |
| Yeraltı suyu, DSİ sulama alanı | DSİ | **Bu turda araştırılmadı** | — |

## Hukuk / risk
- Kullanıcının işaretlediği nokta = **arazisinin konumu** → kişisel veri olabilir. 1. aşamada **saklanmaz**, yalnız sorgu için kullanılır.
- TKGM parsel sınırı kullanılmıyor (E1'de bakılacak; izin gerekir).
- Toprak değerleri tahmini/kaba; "toprak analizi yerine geçmez" notu şart.

## Teknik not
Haritada tıklayıp nokta seçmek için ya ek paket (ör. `streamlit-folium` — **yeni paket, sorulmalı**) ya da Streamlit'in kendi harita seçimi (destekliyor mu **doğrulanmadı**) gerekir. Basit başlangıç: il/ilçe seçimi (`veri/konumlar.csv` hazır) ya da enlem-boylam kutusu.

## Öneri
- **Yükseklik/eğim kartı → 🟢'ye çevrilebilir:** Open-Meteo zaten projede, ücretsiz, anahtarsız, kişisel veri saklanmıyor.
- **Toprak → 🟡 kalsın:** TAGEM'e WMS adresi ve kullanım izni yazılı sorulsun; SoilGrids lisansı okunsun.
- DSİ/yeraltı suyu → ayrı küçük araştırma.
- Proje sahibine soru (ziraat): kartta çiftçi için en değerli 3 bilgi hangisi (eğim, yükseklik, toprak pH, don riski…)?
