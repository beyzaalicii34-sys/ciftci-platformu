"""Ana sayfa: selam ve tarih, teşhis kartı, hizmet kartları (telefonda 2 sütun), bu ay tarlada yapılacaklar."""

from datetime import datetime, timedelta, timezone
from html import escape

import streamlit as st

from ortak import takvim
from ortak.anlik_bildirim import BILDIRIM_SAYFASI
from ortak.veri_okuma import kaynakli_mi
from ortak.tasarim import AY_ADLARI, bolum_basligi, rozet, simge, ust_bant

TURKIYE = timezone(timedelta(hours=3))  # Türkiye 2016'dan beri yaz-kış saati uygulamıyor; sunucu UTC olabilir
GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
VARSAYILAN_BOLGE = "Ege"
TARLA_SATIR_SAYISI = 5

# (simge, başlık, açıklama, sayfa ya da None = yakında, rehberde açılacak bölüm)
HIZMETLER = [
    # ("etiket", "Hal fiyatları", "Bugün halde fiyat ne?", "sayfalar/hal_fiyatlari.py", None),  # 5 Ara 2026: gizli (uygulama.py ile birlikte açılır)
    ("bulut", "Hava ve don", "İlaçlama, gübre zamanı ve don uyarısı", "sayfalar/hava.py", None),
    ("zil", "Telefona uyarı", "Don ve zirai uyarı sabah telefonuna", BILDIRIM_SAYFASI, None),
    ("hesap", "Kâr hesabı", "Masraf, verim, fiyat → kâr", "sayfalar/hesaplayici.py", None),
    # 5 Ara 2026: takvim kaynak bekliyor, gizli (uygulama.py ile birlikte açılır)
    # ("takvim", "Ekim takvimi", "Bölgende bu ay ne ekilir?", "sayfalar/takvim.py", None),
    ("yaprak", "Hastalık rehberi", "Belirti, önlem, uzmana ne zaman", "sayfalar/rehber.py", "Hastalık-zararlı"),
    ("yasak", "Yasaklı ilaç", "İlacım yasaklı mı?", "sayfalar/rehber.py", "Yasaklı ilaç"),
    ("dag", "Arazi kartı", "Tarlam ne kadar eğimli?", "sayfalar/arazi.py", None),
    ("konum", "Yakın bayiler", "Ziraat bayisi ve fidanlık", "sayfalar/bayiler.py", None),
    ("kitap", "Bakım rehberi", "Sulama, gübre, budama", "sayfalar/bakim.py", None),
    # ("sohbet", "Çiftçi sohbeti", "Sor, cevapla, tecrübe paylaş", "sayfalar/sohbet.py", None),  # 5 Ara 2026: gizli (uygulama.py ile birlikte açılır)
]


def selam(saat: int) -> str:
    if 5 <= saat < 11:
        return "Günaydın"
    if 11 <= saat < 17:
        return "İyi günler"
    if 17 <= saat < 22:
        return "İyi akşamlar"
    return "İyi geceler"


def hizmet_karti_html(simge_adi: str, baslik: str, aciklama: str, yakinda: bool) -> str:
    return (f'<div class="cp-hizmet">{rozet() if yakinda else ""}<div class="cp-simge">{simge(simge_adi)}</div>'
            f'<b>{escape(baslik)}</b><small>{escape(aciklama)}</small></div>')


def tarla_isleri(bolge: str, ay: int) -> tuple[list[str], bool]:
    """Takvimden 'Ekim: Buğday (Kışlık), Arpa' biçiminde, işlem başına bir satır (yalnız kaynaklı satırlar)."""
    try:
        tablo, _ = takvim.takvimi_oku()
    except FileNotFoundError:
        return [], False
    tablo = tablo.loc[tablo["kaynak"].map(kaynakli_mi)]
    isler = takvim.bu_ay_isleri(tablo, bolge, ay)
    satirlar = []
    for islem in dict.fromkeys(i["islem"] for i in isler):
        urunler = ", ".join(takvim.satir_adi(i) for i in isler if i["islem"] == islem)
        satirlar.append(f"{islem}: {urunler}")
    return satirlar, False


simdi = datetime.now(TURKIYE)
ust_bant("Çiftçi Asistanı", "Hava, takvim ve bitki sağlığı · ücretsiz", geri=False)
st.markdown(f"### {selam(simdi.hour)}")
st.caption(f"{simdi.day} {AY_ADLARI[simdi.month - 1]} {simdi.year} {GUNLER[simdi.weekday()]}")

# --- Teşhis kartı (belirtiden ön teşhis; fotoğrafla teşhis hazırlanıyor) ---
st.html(f'<div class="cp-one"><div class="cp-simge">{simge("kamera", 30)}</div><div>'
        '<b>Hastalık ve zararlı teşhisi</b>'
        '<p>Ürününüzdeki belirtileri işaretleyin; olası sorunu ve mücadele yöntemini öğrenin. '
        'Fotoğrafla teşhis yakında.</p></div></div>')
with st.container(key="ana_dugme"):
    st.page_link("sayfalar/teshis.py", label="Teşhise başla", icon=":material/search:", width="stretch")

# --- Hizmetler ---
bolum_basligi("Hizmetler")
with st.container(key="hizmetler"):
    for sira, (simge_adi, baslik, aciklama, sayfa, bolum) in enumerate(HIZMETLER):
        with st.container(key=f"kart_{sira}" if sayfa else f"yakinda_{sira}"):
            st.html(hizmet_karti_html(simge_adi, baslik, aciklama, yakinda=sayfa is None))
            if sayfa:
                st.page_link(sayfa, label=baslik, query_params={"bolum": bolum} if bolum else None)

# --- Bu ay tarlada (takvimden) ---
bolge = st.session_state.get("secili_bolge", VARSAYILAN_BOLGE)
isler, ornek = tarla_isleri(bolge, simdi.month)
if isler:  # kaynaklı takvim satırı yoksa bölüm hiç görünmez (5 Ara 2026: takvim kaynak bekliyor)
    bolum_basligi(f"{AY_ADLARI[simdi.month - 1]} ayında tarlada", bolge)
    satirlar = "".join(f'<div><span class="cp-no">{n}</span><span>{escape(metin)}</span></div>'
                       for n, metin in enumerate(isler[:TARLA_SATIR_SAYISI], start=1))
    st.html(f'<div class="cp-liste">{satirlar}</div>')
    st.caption(("**ÖRNEK VERİ** — uzman kontrolünden geçmedi. " if ornek else "")
               + "Bölgeyi Takvim sayfasında değiştirebilirsiniz.")
