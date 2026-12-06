# Bildirim hizmetini açma (bir kerelik)

Komutlar proje klasöründe, PowerShell'de, sanal ortam açıkken (`.\.venv\Scripts\Activate.ps1`) çalıştırılır.

1. **Anahtarlar:** `python bulut/kur.py anahtar`
   - `.env` dosyasına gizli anahtarları yazar ve GitHub Secrets'a yükler; ekrana yalnız **açık anahtarı** yazar.
   - Açık anahtarı Claude'a verin; `ortak/anlik_bildirim.py` içindeki `VAPID_ACIK_ANAHTAR`'a yazılacak.
2. **Cloudflare hesabı:** https://dash.cloudflare.com/sign-up (ücretsiz). Sonra: `cd bulut/abonelik` ve `npx wrangler login`
   (tarayıcı açılır, "Allow" deyin).
3. **Depo (KV):** `npx wrangler kv namespace create ABONELER` → çıkan `id` değerini `wrangler.toml`'daki
   `BURAYA_KV_KIMLIGI` yerine yazın (gizli değildir).
4. **Yükleme:** `cd ../..` → `python bulut/kur.py worker` → `cd bulut/abonelik` → `npx wrangler deploy`
   - Son satırdaki `https://ciftci-abonelik.<ad>.workers.dev` adresini Claude'a verin; `ABONE_ADRESI`'ne yazılacak.
5. Claude iki değeri yazıp gönderince site "Bildirimleri aç" düğmesini gösterir; her sabah 06:00'da gönderim başlar.
   Elle denemek için GitHub → Actions → "Günlük bildirim" → "Run workflow".

Duyuru eklemek: `veri/duyurular.csv`'ye satır (il = "Tümü" ya da il adı, ilçe boş = bütün il,
gonderim_tarihi = YYYY-AA-GG, durum = yayında). O sabah gönderilir.
