# Proje sahibinin yapacağı işler

> Claude tutar; bir iş bitince "✅" ve tarih eklenir. Ayrıntılar: `docs/YAYIN_PLANI.md`, `docs/YOL_HARITASI.md`.

## 1. Siteyi açmak (Streamlit Cloud) — yaklaşık 5 dakika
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
- [ ] **9 ürün adı düzeltmesi** — Şeftalı, Kıvı İthal, Muz Ithal, Erik Anjelıka vb. Onay ver ya da düzelt.
- [ ] **İthal muz (Konya)** — 2009–Mayıs 2019 arasında "Kg" diye yazılmış fiyatlar koli fiyatı mı? (971 satır şimdilik alınmadı.)
- [ ] **Telefondan bak** — site açılınca her sayfaya telefondan gir.

## 3. Sonra (acelesi yok)
- [ ] A2 reel fiyat: TÜİK TÜFE Excel dosyasını `veri/ham/` klasörüne koy.
