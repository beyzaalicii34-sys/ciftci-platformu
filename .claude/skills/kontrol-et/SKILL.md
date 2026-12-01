---
name: kontrol-et
description: Bir görev bitince işin gerçekten çalıştığını kontrol et — testler, uygulamanın açılması, değişikliklerin sade özeti.
---

# /kontrol-et

Sırayla yap ve her adımın sonucunu kullanıcıya sade Türkçe ile söyle:

1. `.venv` içindeki Python ile `pytest -q` çalıştır. Başarısız test varsa çıktıyı göster, nedenini açıkla, düzeltmeyi öner (onaysız büyük değişiklik yapma).
2. Uygulamanın hatasız açıldığını doğrula: `streamlit run uygulama.py --server.headless true` arka planda başlat, `http://localhost:8501/_stcore/health` "ok" dönüyor mu bak, sonra durdur.
3. Değişen sayfalar varsa: telefon kurallarına (CLAUDE.md → Telefon uyumu) uyuyor mu, kısaca gözden geçir.
4. CLAUDE.md'deki güvenlik ve veri kurallarına aykırı bir şey var mı bak (sır, uydurma sayı, lisanssız kaynak).
5. Görev kod değiştirdiyse yerleşik `/security-review` çalıştır (yalnızca görev sonunda — her mesajda değil). Bulguları sade dille anlat; düzeltmeyi önce kullanıcıya sor.
6. Kısa özet ver:
   - Ne değişti (dosya listesi, her biri için bir cümle)
   - Ne çalışıyor / ne çalışmıyor
   - Kullanıcının kendi gözüyle kontrol etmesi gereken şey (hangi sayfayı açıp neye baksın)
