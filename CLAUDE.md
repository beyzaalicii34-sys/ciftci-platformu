# Çiftçi Platformu

> TASLAK — Claude tarafından yazıldı, proje sahibi kontrol edip düzeltecek.

## Proje ne?
Türkiye'deki çiftçiler için ücretsiz bir web sitesi.
- **1. aşama (şimdi):** hal fiyatları paneli + maliyet–kâr hesaplayıcı. Streamlit ile.
- **2. aşama (sonra):** üyelikli topluluk. Kişisel veri ve KVKK nedeniyle Django'ya geçilecek.

Hedef kullanıcı: çoğunlukla telefondan giren, teknolojiyle arası çok iyi olmayan çiftçi.

## Benimle (proje sahibiyle) nasıl çalışılır
- Yazılımda yeniyim. Her adımı **sade Türkçe ile, kısaca** açıkla; teknik terimi ilk kullanışta bir cümleyle tanımla.
- Önce **plan** göster, **onayımı bekle**, sonra uygula.
- Bir görev bitmeden yenisine geçme. Bitince bana nasıl çalıştırıp göreceğimi söyle.
- Emin olmadığın şeyi "doğrulanmadı" diye işaretle. Tahmini gerçekmiş gibi sunma.
- Bir şeyi silmeden, üzerine yazmadan ya da geri almadan önce sor.
- Ziraat bilgim var; tarımsal değerleri (maliyet, verim, ürün adları) bana kontrol ettir.

## Eklentiler ve öncelik
- **Projeye özel kurallar — CLAUDE.md ve .claude/skills — genel eklentilerden önce gelir.**
- Seçim ölçütü: az token, acemi dostu, düzgün mimari, güvenli. Her mesaja yük bindiren eklenti kurulmaz.
- Kurulu eklentiler (proje kapsamı, `.claude/settings.json`):
  - `pyright-lsp` — Python hatalarını çalıştırmadan yakalar (her zaman açık, ~0 token; `npm install -g pyright` gerekir).
  - `explanatory-output-style` — **kapatıldı (2 Ara 2026, token tasarrufu)**.
- **Az token:** kısa yanıt; araştırmada az arama, sayfaları tek seferde okut; araştırma raporları kısa şablonla (Kaynak – Hukuk – Öneri, ~20–25 satır).
  - `feature-dev` — `/feature-dev` **yalnızca büyük özelliklerde** (fiyat paneli, hesaplayıcı gibi). Küçük işlerde kullanma, çok token harcar.
- Yerleşik komutlar (kurulum gerekmez, sadece çağrılınca token harcar):
  - `/security-review` — her görevin sonunda (`/kontrol-et` içinde).
  - `/code-review` — büyük bir değişiklikten sonra isteğe bağlı.
  - `/simplify` — kod karışık görünüyorsa.
- `.claude/settings.json` içindeki `permissions.deny`: Claude `.env` / `secrets.toml` okuyamaz, `git push --force`, `git reset --hard`, toplu silme çalıştıramaz. Bu kuralları gevşetme.
- feature-dev kullanılsa bile akış değişmez: plan → onayım → uygula → `/kontrol-et` → `/guvenli-kayit`.
- Bilerek kurulmayanlar: `security-guidance` (her yanıtta ayrı Opus incelemesi — çok kullanım; üyelik/KVKK aşamasında yeniden değerlendir), `claude-security` (çok ajanlı pahalı tarama), `superpowers` (her işte zorunlu akış, ~2–3k token, planlama akışımızla çakışır), `code-simplifier` (JS odaklı; yerleşik `/simplify` var), `learning-output-style` (kullanıcıdan kod yazmasını ister), `commit-commands` (`/guvenli-kayit` yeterli), `firecrawl` (açık veri kullanıyoruz; bot korumasını aşmak "saygılı veri çekme" kuralına aykırı).
- Resmî market dışındaki eklenti/beceriler: içeriği okunmadan kurulmaz; yalnızca ad + ne yaptığı + kaynak olarak önerilir.

## Teknoloji
- Python 3.15 (sanal ortam: `.venv`)
- Streamlit (arayüz), pandas (veri), plotly (grafik), requests (indirme), SQLite (veritabanı), pytest (test)
- Yeni paket eklemeden önce sor; eklenirse `requirements.txt`'e yaz.

## Klasör yapısı
```
uygulama.py        Ana sayfa (streamlit run uygulama.py)
sayfalar/          Streamlit alt sayfaları (fiyat paneli, hesaplayıcı...)
cekiciler/         Dış kaynaklardan veri indiren kodlar (ör. izmir_hal.py)
ortak/             Ortak kod: veritabanı bağlantısı, ürün adı standartlaştırma, yardımcılar
veri/              Elle düzenlenen küçük veri dosyaları (ör. maliyetler.csv) — git'e girer
veri/ham/          İndirilen ham dosyalar — git'e GİRMEZ
veri/islenmis/     SQLite veritabanı vb. — git'e GİRMEZ
testler/           pytest testleri (test_*.py)
.claude/skills/    Claude becerileri (/kontrol-et, /guvenli-kayit, /acemi-modu, /veri-kaynagi-ekle)
```

## Kod kuralları
- Dosya, fonksiyon ve değişken adları **Türkçe**, ASCII harflerle (`fiyat_getir`, `urun_adi`). Ekranda görünen metinler düzgün Türkçe (ç, ğ, ı, ö, ş, ü).
- Kısa fonksiyonlar; her dosyanın başında ne işe yaradığını anlatan 1–2 satır.
- Fiyat verisi tek ortak tabloda: `fiyatlar` (il, kaynak, tarih, urun, urun_turu, birim, en_dusuk, en_yuksek, ortalama). Her yeni kaynak bu tabloya yazar.
- Her özellik için test yaz; görev bitmeden `pytest` geçmeli.

## Veri kuralları
- **Sayı uydurma.** Kaynağı olmayan değer "ÖRNEK VERİ" diye işaretlenir ve sayfada da açıkça görünür.
- Her veri kaynağı için şunları kaydet: adres, lisans, kapsam (yıllar/iller), son güncelleme tarihi. Sayfanın altında bunu göster.
- Sadece **açık veri** ya da kullanım izni net olan kaynaklar. Sayfa kazıma (scraping) son çare. Önce API'ye bak, lisansı ve kullanım şartlarını kontrol et.
- TL fiyatlar nominaldir; yıllar arası kıyasta enflasyon notu koy.

## Güvenlik kuralları
- Şifre, API anahtarı gibi **sırlar yalnızca `.env` dosyasında** durur. `.env` asla git'e girmez. Şablonu `.env.ornek`'tir.
- Sırları koda, loglara ya da commit mesajlarına yazma.
- `.venv/`, `veri/ham/`, `veri/islenmis/`, `*.db` git'e girmez.
- Kayıttan (commit) önce `git status` ile neyin kaydedileceğini kontrol et.
- Kişisel veri (ad, telefon, konum) 1. aşamada toplanmaz.

## Telefon uyumu
- Varsayılan düzen: `layout="centered"`. Telefonda yan yana en fazla 2 sütun; karmaşık şeyler alt alta.
- Grafikler ve tablolar ekran genişliğine uysun (`width="stretch"`; eski `use_container_width` Streamlit 1.67'de kullanılmıyor); yazılar okunaklı, eksen etiketleri kısa.
- Düğmeler ve seçim kutuları büyük ve az sayıda olsun. Uzun listelerde arama olsun.
- Her yeni sayfayı dar pencerede (≈ 400 px) kontrol et.

## Sık komutlar (PowerShell)
```
.\.venv\Scripts\Activate.ps1      # sanal ortamı aç
pip install -r requirements.txt   # paketleri kur
streamlit run uygulama.py         # siteyi aç (http://localhost:8501)
pytest                            # testleri çalıştır
```
