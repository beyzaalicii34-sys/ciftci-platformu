# Yayın planı — siteyi internete açmak

> Hazırlayan: Claude, 2 Aralık 2026. Proje sahibi B seçeneğini (kiralık sunucu, VPS) seçti.
> "doğrulanmadı" = resmî kaynaktan teyit edilmedi.

## 1. Sunucu araştırması (Kaynak – Hukuk – Öneri)

**Kaynak (fiyatlar karşılaştırma sitelerinden, sağlayıcının kendi sitesinden DOĞRULANMADI):**

| Sağlayıcı | Paket | Aylık fiyat | Not |
|---|---|---|---|
| Lunhost | PLAT-VDS 2 GB | ~94,90 TL | [karekod.org](https://www.karekod.org/blog/en-ucuz-vds-fiyatlari/), Eylül 2026 |
| Ekiphost | TR-VPS-2 | 202,99 TL + KDV | [whtop.com](https://www.whtop.com/plans/ekiphost.com/156589) |
| Natro | XCloud Medium (2 vCPU, 4 GB, 60 GB) | ~484 TL (kampanya) | [karekod.org](https://www.karekod.org/blog/en-ucuz-vds-fiyatlari/) |
| UltaHost (TR lokasyon) | 1 vCPU, 1 GB | ~5,5 USD + KDV | [valebyte.com](https://valebyte.com/ru/vps/turkey/), Kasım 2026 |

**İhtiyaç (tahmin, doğrulanmadı):** en az **2 GB RAM**, 20 GB disk (veritabanı 118 MB + ham dosyalar 36 MB), Ubuntu 24.04.

**Hukuk:** 1. aşamada kişisel veri toplanmıyor → sunucu yeri şimdilik serbest. 2. aşamada (üyelik) KVKK yurt dışı aktarım kuralları yüzünden **Türkiye'de sunucu** daha kolay (bkz. `docs/arastirma/D2_kvkk.md`). Kampanyalı "ilk ay" fiyatlarına dikkat: yenileme fiyatı farklı olabilir.

**Öneri:** Türkiye lokasyonlu, **2 vCPU / 2–4 GB RAM, Ubuntu 24.04** paket (aylık ~100–250 TL aralığı, doğrulanmadı). Satın almadan önce sağlayıcının sitesinde: yenileme fiyatı, KDV, "root erişimi" ve Ubuntu seçeneği kontrol edilir. Ayrıca bir **alan adı** (ör. `.com.tr` ya da `.com`) gerekir.

## 2. Proje sahibinin yapacakları
- Sunucu ve alan adını satın alır; alan adını sunucunun IP adresine yönlendirir (sağlayıcı panelinde "A kaydı").
- Sunucu şifresini **kimseyle ve sohbette paylaşmaz**; Claude'a yalnızca IP adresini söyler.

## 3. Kurulum adımları (sunucuda, sırayla — her adımı Claude birlikte yürütür)
1. **Güvenlik:** sistemi güncelle (`apt update && apt upgrade`), ayrı bir kullanıcı aç, SSH anahtarıyla giriş, şifreyle girişi kapat, güvenlik duvarında yalnız 22/80/443 açık (`ufw`).
2. **Kod:** proje bilgisayardan sunucuya kopyalanır (`git bundle` ya da `scp`; GitHub gerekmez). `.env`, `.venv`, `veri/ham`, `veri/islenmis` kopyalanmaz.
3. **Python:** `python3 -m venv .venv` → `pip install -r requirements.txt`. (Sunucuda Python 3.15 yoksa uygun sürüm seçilir — doğrulanmadı.)
4. **Veri:** veritabanı sunucuda yeniden kurulur: `python -m cekiciler.izmir_hal --yillar 2006-2025 --gunluk` ve `python -m cekiciler.konya_hal`. (Alternatif: `ciftci.db` dosyası `scp` ile kopyalanır.)
5. **Siteyi sürekli çalıştırma:** `systemd` hizmeti (sunucu yeniden başlasa da site kendiliğinden açılır): `streamlit run uygulama.py --server.headless true --server.address 127.0.0.1`.
6. **https (güvenli bağlantı):** Caddy sunucusu; alan adına otomatik ücretsiz sertifika alır ve isteği Streamlit'e iletir.
7. **Gece güncellemesi:** `cron` ile her gün `cekiciler/gunluk_guncelle.py` (şu an Windows Görev Zamanlayıcı için yazıldı; Linux'ta denenmeli — doğrulanmadı).
8. **Yedek:** haftalık `ciftci.db` yedeği (veritabanı yeniden kurulabildiği için basit tutulur).

## 4. Yayın öncesi son kontrol
- Proje sahibinin içerikleri: ekim–hasat takvimi (B3), hastalık-zararlı rehberi (C1), tarımsal değer kontrolü, ithal muz sorusu.
- `/kontrol-et` + güvenlik incelemesi; her sayfa telefonda (~400 px).
- Sitede reklam/abonelik **yok** (Open-Meteo ücretsiz sürüm şartı).
