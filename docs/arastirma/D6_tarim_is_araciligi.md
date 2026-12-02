# D6 — Tarım iş aracılığı (İŞKUR izni) ve yevmiye verisi

> Claude, 2 Ara 2026 · 📄 rapor (kod yok) · **Hukuki görüş değildir** · "doğrulanmadı" = kaynağın kendisi okunmadı. D5 (amele/dayıbaşı eşleştirme) öncesi **avukat/İŞKUR görüşü** ister.

## Hukuk
- **Tarımda İş Aracılığı Yönetmeliği** (RG 27.05.2010; [alomaliye kopyası](https://www.alomaliye.com/2010/05/27/tarimda-is-araciligi-yonetmeligi/), güncel hali doğrulanmadı). Tarımda iş-işçi bulma aracılığını yalnız **İŞKUR'dan "Tarımda İş ve İşçi Bulma Aracısı Belgesi"** alan kişi yapabilir; belge devredilemez ([İŞKUR tarım aracıları](https://iskur.gov.tr/en/ozel-istihdam-burolari/tarim-aracilari/)).
- İzinsiz aracılığa **idari para cezası** var ([2026 İŞKUR cezaları](https://www.alomaliye.com/?p=176989) — tutar okunmadı).
- Tarım dışı işler için ayrı rejim: **Özel istihdam bürosu** izni (3 yıl geçerli).
- **İnternet platformu / eşleştirme sitesi için özel hüküm bulunamadı.** Çiftçi ile işçiyi buluşturan bir sitenin "aracılık" sayılıp sayılmadığı belirsiz — **doğrulanmadı**. Ücret/komisyon alınırsa risk artar.
- Ek yük: işçi adı, telefonu, konumu → kişisel veri (D2); çocuk işçilik ve SGK konuları.

## Yevmiye verisi
- **Tek resmî liste yok.** Valilik komisyonları ve ziraat odaları il/ürün bazında **tavsiye** ücret açıklıyor (çoğu haber):
  - Ordu (fındık) 1.750 TL net ([NTV](https://www.ntv.com.tr/yerel-haberler/galeri-ucretler-belli-oldu-gunluk-yevmiye-bin-750-tl-olarak-aciklandi-1728163)); Malatya (kayısı) 1.300 / ağır iş 1.750 TL ([haberler.com](https://www.haberler.com/guncel/malatya-da-ciftci-tepkili-hububat-fiyatlari-beklentiyi-karsilamadi-19936762-haberi/)); diğer iller 1.100–1.800 TL (tek kaynak, **doğrulanmadı**).
  - Sahada uygulanan ücret farklı olabiliyor (Ordu'da üretici ve işçi "uygulanamaz" demiş).
- Çalışma Bakanlığı'nın her yıl ilan etmesi talebi var; henüz düzenleme değil ([ÇSGB](https://csgb.gov.tr/haberler/bakan-isikhan-mevsimlik-tarim-isciligi-izleme-ve-degerlendirme-kurulu-toplantisina-katildi/)).

## Öneri
- **D5 eşleştirme → 🟡/🔵 kalsın.** Önce İŞKUR'a yazılı soru: *"Ücretsiz bir sitede çiftçi iş ilanı, işçi/dayıbaşı ilan verirse (komisyon yok) aracılık belgesi gerekir mi?"*
- **Yevmiye tablosu → 🟢'ye çevrilebilir (1. aşamada, üyeliksiz):** `veri/yevmiye.csv` — il, ürün/iş, yıl, TL/gün, açıklayan kurum, **kaynak bağlantısı**. Elle, yılda birkaç kez; "tavsiye ücrettir" notu. Kişisel veri yok. Hesaplayıcıdaki (B1) işçilik kalemine bağlanabilir.
- Proje sahibine soru: yevmiye tablosu ve B1 bağlantısı değerli mi?
