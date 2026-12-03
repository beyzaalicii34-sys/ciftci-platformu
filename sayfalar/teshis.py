"""Hastalık teşhisi (belirtiden ön teşhis): ürün seç → belirtileri işaretle → "Teşhis et" → olası hastalık/zararlılar.

Fotoğrafla teşhis sonraki aşamada (docs/arastirma/C2_ucretsiz_model.md). Hiçbir şey kaydedilmez.
"""

from html import escape

import streamlit as st

from ortak import rehber, teshis
from ortak.tasarim import bolum_basligi, rozet, ust_bant
from ortak.urun_adlari import anahtar
from ortak.veri_okuma import ORNEK_VERI

GOSTERILEN_BOLUMLER = ["Belirtiler", "Kültürel önlemler", "Biyolojik mücadele", "Ne zaman uzmana gidilmeli"]

ust_bant("Hastalık teşhisi", "Belirtilerden ön teşhis")

katalog = teshis.belirtileri_oku()
adlar = dict(zip(katalog["kod"], katalog["ad"]))
# Yalnız belirti kodu yazılmış kayıtları olan ürünler
urunler = {}
for urun_adi, yol in rehber.urun_dosyalari().items():
    kayitlar = [k for k in rehber.rehberi_oku(yol)[1] if k["belirtiler"]]
    if kayitlar:
        urunler[urun_adi] = kayitlar
if not urunler:
    st.info("Teşhis için rehberde belirti kodu yazılmış kayıt yok (veri/rehber/).")
    st.stop()

# --- 1 · Ürün ---
with st.container(border=True):
    st.markdown(":material/check_circle: **1 · Ürünü seçin**")
    urun = str(st.selectbox("Ürün", sorted(urunler, key=anahtar), label_visibility="collapsed"))
kayitlar = urunler[urun]

# --- 2 · Belirtiler (yalnız bu ürünün kayıtlarında geçenler) ---
kullanilan = {k for kayit in kayitlar for k in kayit["belirtiler"]}
secilenler: set[str] = set()
with st.container(border=True):
    st.markdown(":material/search: **2 · Gördüğünüz belirtileri işaretleyin**")
    for kisim in dict.fromkeys(katalog["kisim"]):
        kodlar = [k for k in katalog.loc[katalog["kisim"].eq(kisim), "kod"] if k in kullanilan]
        if kodlar:
            secim = st.pills(kisim, kodlar, selection_mode="multi", format_func=lambda k: adlar[k],
                             key=f"belirti_{anahtar(urun)}_{anahtar(kisim)}")
            secilenler.update(secim or [])

# --- 3 · Fotoğraf (yakında) ---
with st.container(border=True):
    st.html(f'<b>3 · Fotoğraf ekle</b> {rozet()}<br><small>Fotoğrafla teşhis hazırlanıyor. '
            'Şimdilik belirtilere göre ön teşhis yapılır.</small>')

if st.button("Teşhis et", icon=":material/search:", type="primary", width="stretch", disabled=not secilenler):
    st.session_state["teshis_yapildi"] = True
if not secilenler:
    st.caption("Teşhis için en az bir belirti işaretleyin.")
    st.stop()
if not st.session_state.get("teshis_yapildi"):
    st.stop()

# --- Sonuçlar ---
sonuclar = teshis.olasi_sonuclar(kayitlar, secilenler)
bolum_basligi("Olası sorunlar", urun)
st.warning("Bu **ön teşhistir, kesin değildir.** Belirtiler başka sorunlarla karışabilir. Emin değilseniz il/ilçe "
           "tarım müdürlüğüne ya da ziraat mühendisine danışın. " + rehber.ILAC_UYARISI)
if not sonuclar:
    st.info("İşaretlediğiniz belirtilere uyan kayıt bulunamadı. Hastalık rehberine bakın ya da uzmana danışın.")
for sira, sonuc in enumerate(sonuclar):
    kayit = sonuc["kayit"]
    with st.container(border=True, key=f"bilgi_teshis_{sira}"):
        st.html(f'{rozet(urun)} {rozet("Olası " + (kayit["tur"].split(" ")[0].lower() or "sorun"))}'
                f'<div style="font-size:20px;font-weight:600;margin-top:6px">{escape(kayit["ad"])}</div>')
        st.caption(f"İşaretlediğiniz {len(secilenler)} belirtiden {len(sonuc['uyan'])} tanesi uyuyor: "
                   + ", ".join(adlar.get(k, k).lower() for k in sonuc["uyan"]))
        for bolum in GOSTERILEN_BOLUMLER:
            icerik = kayit["bolumler"].get(bolum, "")
            if not rehber.bos_mu(icerik):
                st.markdown(f"**{bolum}**  \n{icerik}")
        if kayit["kaynak"].startswith(ORNEK_VERI):
            st.caption(f"**{ORNEK_VERI}** — bu metin taslaktır, uzman kontrolünden geçmedi.")
