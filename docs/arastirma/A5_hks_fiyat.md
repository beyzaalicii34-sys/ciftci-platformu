# A5 — HKS (Hal Kayıt Sistemi) fiyat verisine yasal otomatik erişim

> Claude, 2 Ara 2026 · 📄 rapor (kod yok) · **Hukuki görüş değildir** · "doğrulanmadı" = kaynağın kendisi okunmadı

## Kaynaklar
| Kaynak | Ne var | Otomatik erişim |
|---|---|---|
| **Ticaret Bakanlığı "Meyve ve Sebze Ticareti Verileri"** ([sayfa](https://ticaret.gov.tr/istatistikler/bakanlik-istatistikleri/ic-ticaret-ve-tuketici-istatistikleri/meyve-ve-sebze-ticareti-verileri)) | "Hal Kayıt Sistemi Verileri" başlığı; içerik ve dosya biçimi **görülmedi**. Bültenlerde toplu sayılar var (kayıtlı kişi, bildirim sayısı) — ürün bazında fiyat serisi olduğu **doğrulanmadı** | Bulunamadı |
| **e-Devlet "Fiyat Bilgisi Sorgulama"** ([Ticaret Bakanlığı hizmetleri](https://turkiye.gov.tr/ticaret-bakanligi)) | Ürün bazında fiyat bakma ekranı (tek tek) | e-Devlet girişi gerekir → **otomatik okumak uygun değil** (kişisel hesap, kazıma) |
| **hal.gov.tr** (HKS) | Bildirim sistemi; kayıtlı tüccarlar için web servis var (Claude'un bilgisi — **doğrulanmadı**) | Bildirim içindir, fiyat yayını için değil |
| İl belediyeleri (İzmir — A1'de kullanılıyor; A3'teki iller) | Hal fiyatı açık verisi | ✅ Var — şu anki yolumuz |

## Not
- Bakanlık, bazı işletmelerin HKS'ye **gerçeğe aykırı düşük fiyat** girdiğini tespit etti ([NTV](https://www.ntv.com.tr/ntvpara/hallere-vergi-operasyonu-fiyatlari-sisiriyorlar-1718020)) → HKS fiyatı da tek başına güvenilir değil.

## Öneri
- **🟡 kalsın.** Yasal otomatik erişim yolu **bulunamadı**.
- Bakanlığa (CİMER ya da Bilgi Edinme) yazılı talep: *"HKS'deki il/ürün bazında günlük ortalama fiyatları açık veri (CSV/API) olarak paylaşıyor musunuz? Ücretsiz bir çiftçi sitesinde kaynak göstererek kullanabilir miyiz?"*
- O zamana kadar: belediye açık verileri (A1 İzmir + A3'teki Bursa, Konya…) devam.
