# Proje sahibinin yapacağı işler

> Claude tutar; bir iş bitince "✅" ve tarih eklenir. Ayrıntılar: `docs/YAYIN_PLANI.md`, `docs/YOL_HARITASI.md`.

## ⭐ HAFTA SONU (5–6 Aralık 2026) — sırayla

### A. Siteyi güncelle (10 dk)
- [x] ✅ 4 Ara 2026 — Claude push etti (`405681d`). (Bilgisayarda bekleyen bütün kayıtlar GitHub'a gider.)
- [ ] 2 dk bekle → sitede sağ alt **Manage app → ⋮ → Reboot app**. (Teşhis sayfasındaki KeyError hatası bununla gitmeli.)
- [ ] Telefondan siteye gir: ana sayfa kartlarına tıkla, sayfalar açılıyor mu? Simgeler düzgün mü (yazı değil)?

### B. Çiftçi sohbeti grupları (30 dk)
- [ ] WhatsApp'ta (ve istersen Telegram'da) grupları kur: Tüm Türkiye, 7 bölge, Sebze, Meyve-bağ, Tahıl-baklagil, Zeytin. Hepsini kurmak şart değil; önce "Tüm Türkiye" yeter.
- [ ] Her grupta: Grup ayarları → **Davet bağlantısı** → kopyala. (WhatsApp'ta `https://chat.whatsapp.com/...`, Telegram'da `https://t.me/...` ile başlar.)
- [ ] Bağlantıları Claude'a yapıştır ("şu grup şu bağlantı") — Claude `veri/sohbet_gruplari.csv`'ye yazar. Başka adresler site tarafından kabul edilmez (güvenlik).
- [ ] Grup açıklamasına sayfadaki kuralları kopyala (numara/adres paylaşmayın, ilaç dozu uzmandan…). Yönetici olarak kötü içerikleri sen silersin.

### C. Fotoğraf modeli — Colab (1–2 saat, çoğu bekleme)
1. **colab.research.google.com** → Google hesabınla gir → **Dosya → Not defteri yükle** → bilgisayardan `egitim/foto_model.ipynb`.
2. Üst menü **Çalışma zamanı → Çalışma zamanı türünü değiştir → T4 GPU → Kaydet**.
3. **Çalışma zamanı → Tümünü çalıştır**. Uyarı çıkarsa "Yine de çalıştır". Bilgisayarı uyku moduna sokma, sekmeyi kapatma.
4. Bitince en altta doğruluk yüzdesi yazar ve **foto_model.npz** iner (İndirilenler klasörü). Ekranın en alt kısmının fotoğrafını Claude'a at.
5. Dosyayı proje klasöründe **`veri/islenmis/`** içine koy. Claude bilgisayarda dener, sonra GitHub'a "model" sürümü olarak yüklemeni anlatır ve Streamlit Secrets'a şu satırı eklettirir:
   `MODEL_ADRESI = "https://github.com/beyzaalicii34-sys/ciftci-platformu/releases/download/model/foto_model.npz"`
6. Hata çıkarsa hatanın fotoğrafını Claude'a at; yeniden denemek ücretsiz.
- [ ] (İsteğe bağlı, sonra) Tarladan her hastalık için 5–10 yaprak fotoğrafı: `veri/ham/tarla_foto/<sınıf>/` — modelin tarlada ne kadar doğru olduğunu ölçmek için.

### D. İçerik kontrolü (ziraat bilgin gerekiyor) — `docs/icerik_kontrolu.md`
- [ ] Takvim: Claude 8 düzeltmeyi uyguladı, 5 satır ekledi — beğenmediğini söyle, geri alınır.
- [ ] Hesaplayıcı: yeni kanola, kayısı, çay rakamları (ÖRNEK).
- [ ] Rehber + bakım: Claude'un 3 Aralık'ta eklediği yeni taslakları oku (listesi o dosyada).
- [ ] Fotoğraf sınıflarının Türkçe adları (`veri/foto_siniflar.csv`, 23 satır).

### E. Siteyi herkese açmak (5 dk)
- [ ] Siteyi aç → sağ üst **Share** → "Who can view this app" → **This app is public and searchable** seç.
- [ ] Gizli (tarayıcının özel penceresi) bir pencereden ya da telefondan, giriş yapmadan site adresini aç. Açılıyorsa herkese açık demektir.
- [ ] Site adresini Claude'a yaz (kayda geçsin).

## 1. Siteyi açmak (Streamlit Cloud) — ✅ 3 Ara 2026 açıldı (aşağıdaki adımlar kayıt için)
1. **share.streamlit.io** → "Continue with GitHub" → izinleri onayla.
2. "Create app" → "Deploy a public app from GitHub".
3. Repository `beyzaalicii34-sys/ciftci-platformu`, Branch `main`, Main file path `uygulama.py`, App URL istediğin ad.
4. "Advanced settings":
   - Python version: 3.15 varsa o, yoksa en yenisi (listede olup olmadığı doğrulanmadı).
   - Secrets kutusuna tam olarak:
     ```
     VT_ADRESI = "https://github.com/beyzaalicii34-sys/ciftci-platformu/releases/download/veri/ciftci.db.gz"
     ```
5. "Deploy". Açılınca adresi ya da hata yazısını Claude'a gönder.

## 2. Paylaşmadan önce kontrol edilecek içerikler
- [ ] **Ekim–hasat takvimi** — `veri/takvim.csv` (şimdilik 8 ÖRNEK satır; 7 bölge, ay bazında).
- [ ] **Hastalık-zararlı rehberi** — `veri/rehber/` (ürün başına dosya; şablon `_sablon.md`; ilaç adı/dozu yazılmaz).
- [ ] **Hesaplayıcı ÖRNEK değerleri** — `veri/maliyetler.csv`, `veri/urunler.csv`; özellikle sulu buğday 550 / sulu arpa 500 kg/da, sulama 800 TL/da. TEPGE rapor bağlantısı.
- [ ] **Yevmiye** — `veri/yevmiye.csv` (3 satır, haberden; doğrulanmadı).
- [ ] **Arazi sayfası eğim sınıfları** — doğru mu?
- [ ] **Hava uyarı eşikleri** — `veri/hava_esikleri.csv`.
- [x] **9 ürün adı düzeltmesi** — ✅ daha önce yapılmış (veri/urun_eslestirme.csv). 3 Ara: Konya adları da düzeltildi ("Domates (Iı)" → "(II)", "(Taze)adet" → "(Taze) Adet", "Sogan" → "Soğan").
- [ ] **İthal muz (Konya)** — 2009–Mayıs 2019 arasında "Kg" diye yazılmış fiyatlar koli fiyatı mı? (971 satır şimdilik alınmadı.)
- [ ] **Telefondan bak** — site açılınca her sayfaya telefondan gir.

## 3. Sonra (acelesi yok)
- [ ] A2 reel fiyat: TÜİK TÜFE Excel dosyasını `veri/ham/` klasörüne koy.

## Akıllı tarım takvimi (6 Ara 2026)
- [ ] `veri/tarim_esikleri.csv` eşiklerini kontrol et (hepsi "doğrulanmadı"); boş olanlar (rüzgâr hamlesi, yağış olasılığı) istersen doldur.
- [ ] Resmî bildirimleri gir: `$env:CIFTCI_YONETICI="1"; streamlit run uygulama.py` → Hava → "Bildirim yönetimi". Ekle → "yayında" yap → /guvenli-kayit.
- [ ] 5. aşama (otomatik duyuru çekme, e-posta/Telegram) için karar ver.
