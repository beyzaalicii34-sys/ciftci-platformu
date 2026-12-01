---
name: guvenli-kayit
description: Değişiklikleri git ile güvenli şekilde kaydet (commit) — önce sır ve büyük dosya kontrolü, sonra kullanıcı onayıyla kayıt.
---

# /guvenli-kayit

1. `git status` çalıştır. Kaydedilecek dosyaları sade dille listele.
2. Güvenlik kontrolü — bunlardan biri listede varsa DUR ve kullanıcıya söyle:
   - `.env` veya içinde şifre/anahtar/token geçen dosya
   - `.venv/`, `veri/ham/`, `veri/islenmis/`, `*.db`, `*.sqlite`
   - 5 MB'tan büyük dosya
   Gerekirse `.gitignore`'a eklemeyi öner.
3. `git diff --stat` ile özet göster.
4. Türkçe, kısa bir kayıt mesajı öner (ör. "Fiyat paneli: ürün arama eklendi").
5. Kullanıcı onaylayınca: `git add` (dosyaları tek tek ya da `git add -A`, kontrolden sonra) ve `git commit -m "..."`.
6. `git log --oneline -3` göster ve "Bu bir kayıt noktası; bir şey bozulursa buraya dönebiliriz" diye açıkla.

Asla: `--no-verify`, `push --force`, `reset --hard` kullanma; onaysız push yapma.
