# Yayın planı — siteyi internete açmak (ücretsiz yol)

> Hazırlayan: Claude, 2 Aralık 2026. Proje sahibi kararı: **para harcanmayacak** → Streamlit Community Cloud + GitHub.
> "doğrulanmadı" = resmî kaynaktan teyit edilmedi. (Önceki ücretli VPS araştırması git geçmişinde: 337b5f2.)

## Nasıl çalışır
- **Site:** Streamlit Community Cloud (ücretsiz; adres `<ad>.streamlit.app`). Kod GitHub'dan okunur.
- **Veri:** veritabanı (118 MB; sıkıştırılmış 21 MB) git'e girmez. GitHub'da **"veri" adlı sürümde (release)** `ciftci.db.gz` olarak durur.
- **Gece güncellemesi:** `.github/workflows/gece_guncelle.yml` her gün 06:30'da (Türkiye) bu dosyayı indirir, İzmir'in yeni günlerini ekler (`--yalniz-yeni`), testleri çalıştırır, dosyayı geri yükler.
- **Site açılışı:** `ortak/vt_indir.py` — `VT_ADRESI` tanımlıysa dosyayı indirir; 6 saatte bir tazeler. Kendi bilgisayarında `VT_ADRESI` yok → hiçbir şey değişmez.

## Bilinen sınırlar (doğrulanmadı)
- Kimse girmezse site uyur; ilk giren birkaç saniye–1 dakika bekler. Bellek ~1 GB.
- GitHub, 60 gün kod değişikliği olmayan depolarda zamanlanmış görevleri durdurabilir → arada bir kayıt (commit) ya da elle "Run workflow".
- Streamlit Cloud'da "Secrets" kökündeki değerler ortam değişkeni olarak da okunur (VT_ADRESI için gerekli).
- 2. aşamada (üyelik, KVKK) başka bir sunucuya taşınmak gerekir.

## Adımlar
1. ✅ Hazırlık (bu bilgisayarda): gece görevi, açılışta indirme, `--yalniz-yeni`, testler.
2. ✅ (3 Ara 2026) Proje sahibi + Claude: GitHub'da depo açılır (**herkese açık** önerilir: Actions ücretsiz). Kod gönderilir (`git push`, onayla). Sırlar zaten git dışında.
3. ✅ (3 Ara 2026; gece görevi elle denendi, başarılı) Bir kerelik: `gh release create veri veri/islenmis/ciftci.db.gz` (önce `gzip -9 -k`). Sonra "Run workflow" ile gece görevi bir kez elle denenir.
4. ⏳ Proje sahibi (bkz. `docs/BENIM_ISLERIM.md`): share.streamlit.io → GitHub ile giriş → depo, dal `main`, dosya `uygulama.py`. Python sürümü 3.15 seçilir (yoksa en yakın — doğrulanmadı). "Secrets": `VT_ADRESI = "https://github.com/<kullanıcı>/<depo>/releases/download/veri/ciftci.db.gz"`.
5. Yayın öncesi son kontrol: proje sahibinin içerikleri (B3 takvim, C1 rehber, tarımsal değerler, ithal muz), `/kontrol-et`, telefonda her sayfa, sitede reklam/abonelik yok (Open-Meteo şartı).
