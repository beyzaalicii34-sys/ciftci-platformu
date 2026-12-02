# C3 — Fotoğraftan bitki türü tanıma

> Claude, 2 Ara 2026 · 📄 rapor (kod yok) · Hukuki görüş değildir · "doğrulanmadı" = kaynağın kendisi okunmadı

## Kaynak
**Pl@ntNet API** ([site](https://my.plantnet.org), [şartlar](https://my.plantnet.org/terms_of_use), [kota](https://my.plantnet.org/doc/api/quota)) — Fransız araştırma kurumlarının projesi.
- **Ücretsiz: günde 500 tanıma**; bu sınır içinde ticari kullanım da serbest. Aşılırsa istek reddedilir (fatura çıkmaz), gece yarısı (UTC) sıfırlanır.
- Şartlar: kişi başına tek ücretsiz hesap, aynı anda en çok 10 istek, sayfada **Pl@ntNet'e atıf** zorunlu.
- Anahtar gerekir → `.env`'de durur.
- Türkiye florası ve Türkçe bitki adları desteği **doğrulanmadı**.
- Bu bilgiler arama özetinden; şartlar sayfası okunmadı → **doğrulanmadı**, kod öncesi okunmalı.

## Hukuk / risk
- Fotoğraf dış sunucuya (Fransa) gider → kişisel veri içeriyorsa yurt dışına aktarım (bkz. D2). Önlem: EXIF (konum) silinir, sitede saklanmaz, "yüz/insan çekmeyin" notu.
- Pl@ntNet'in gönderilen fotoğrafı saklayıp kullanıp kullanmadığı **doğrulanmadı** — şartlarda okunmalı.
- Tanıma "olası tür + güven yüzdesi" olarak sunulmalı.

## Çiftçiye yararı (proje sahibi değerlendirsin)
Çiftçi kendi ürününü zaten tanır. Asıl yarar **yabancı ot** tanımada olabilir — ama ot öldürücü (herbisit) önerisi verilemez (C4 §3).

## Öneri
- Ücretsiz ve izinli → **🟢'ye çevrilebilir**, şartıyla: önce şartlar sayfası okunur, Türkçe ad desteği denenir.
- En küçük deneme: "Bu ot/bitki ne?" sayfası — fotoğraf yükle → ilk 3 olası tür (Latince + varsa Türkçe ad, yüzde) + Pl@ntNet atfı. Günlük 500 sınırı dolunca "yarın tekrar deneyin" mesajı.
- Karar sizde: yabancı ot tanıma çiftçi için yeterince değerli mi?
