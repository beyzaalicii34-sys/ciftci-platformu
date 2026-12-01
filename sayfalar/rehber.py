"""Hastalık-zararlı rehberi (fotoğrafsız): ürün seç → hastalık ve zararlılar; belirtiler, önlemler, ne zaman uzmana.

İçerik: veri/rehber/*.md (proje sahibi yazar). İlaç adı ve dozu verilmez.
"""

import streamlit as st

from ortak import rehber
from ortak.tasarim import ust_bant

ILAC_UYARISI = ("Bu rehberde **ilaç adı ve dozu verilmez.** İlaçlı mücadele gerekiyorsa ruhsatlı bir ürün için "
                "**ziraat mühendisine veya bayiye danışın.**")

ust_bant("Hastalık ve zararlı rehberi", "Belirtiler, önlemler ve ne zaman uzmana gidilmeli")

dosyalar = rehber.urun_dosyalari()
if not dosyalar:
    st.info("Rehber içeriği henüz yazılmadı (veri/rehber/).")
    st.stop()

with st.container(border=True):
    urun = st.selectbox("Ürün", list(dosyalar))
    arama = st.text_input("Hastalık / zararlı ara", placeholder="ör. mildiyö")

_, kayitlar, hatalar = rehber.rehberi_oku(dosyalar[urun])
if arama.strip():
    aranan = arama.strip().lower()
    kayitlar = [k for k in kayitlar if aranan in k["ad"].lower() or aranan in k["tur"].lower()]

st.warning(ILAC_UYARISI)

if not kayitlar:
    st.markdown("Aramaya uyan kayıt yok." if arama.strip() else f"{urun} için henüz kayıt yok.")

for kayit in kayitlar:
    simge = rehber.tur_simgesi(kayit["tur"])
    baslik = f"{simge} {kayit['ad']}" + (f" · {kayit['tur']}" if kayit["tur"] else "")
    with st.expander(baslik):
        dozlar = rehber.kayit_dozlari(kayit)
        if dozlar:
            st.error("Bu kayıtta doz gibi görünen bir ifade var: " + ", ".join(f"“{d}”" for d in dozlar)
                     + ". Rehberde doz yazılmamalı.")
        for bolum in rehber.BOLUMLER:
            icerik = kayit["bolumler"].get(bolum, "")
            if bolum not in rehber.ZORUNLU_BOLUMLER and rehber.bos_mu(icerik):
                continue  # isteğe bağlı bölüm boşsa hiç gösterme
            st.markdown(f"**{bolum}**")
            if rehber.bos_mu(icerik):
                st.caption("Henüz yazılmadı.")
            else:
                st.markdown(icerik)
        st.caption(f"Kaynak: {kayit['kaynak'] if kayit['kaynak'] and not rehber.bos_mu(kayit['kaynak']) else '—'}")

if hatalar:
    with st.expander(f"Okunamayan bölümler ({len(hatalar)})"):
        for hata in hatalar:
            st.caption(f"⚠️ {hata}")

st.divider()
st.caption("Genel bilgidir; teşhis yerine geçmez. Belirtiler başka sorunlarla karışabilir, "
           "emin değilseniz ziraat mühendisine danışın.")
