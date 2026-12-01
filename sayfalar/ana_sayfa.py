"""Ana sayfa: üst blokta hesaplayıcıya büyük düğme, altında bölüm listesi (hesaplayıcı, hal fiyatları, hava)."""

import streamlit as st

from ortak.tasarim import ust_bant

ust_bant("Çiftçi Platformu", "Türkiye'deki çiftçiler için ücretsiz araçlar")

with st.container(border=True):
    st.markdown("#### Bu sezon kâr edecek misin?")
    st.caption("Ürününü, tarlanı ve masraflarını gir; kârını ve başabaş fiyatını hemen gör.")
    if st.button("Hesaplamaya başla", type="primary", width="stretch"):
        st.switch_page("sayfalar/hesaplayici.py")

st.caption("Bölümler")
with st.container(border=True):
    st.page_link("sayfalar/hesaplayici.py", label="Maliyet–kâr hesaplayıcı  ›", width="stretch")
    st.caption("Masraf, verim, fiyat ve TMO desteğiyle kâr hesabı")
with st.container(border=True):
    st.page_link("sayfalar/hal_fiyatlari.py", label="Hal fiyatları  ›", width="stretch")
    st.caption("İzmir hali günlük fiyatları, 2006'dan bugüne grafik ve karşılaştırma")
with st.container(border=True):
    st.page_link("sayfalar/hava.py", label="Hava durumu  ›", width="stretch")
    st.caption("İl/ilçe tahmini, don ve aşırı sıcak uyarısı")
with st.container(border=True):
    st.page_link("sayfalar/takvim.py", label="Ekim–hasat takvimi  ›", width="stretch")
    st.caption("Bölgene göre bu ay ne ekilir, ne hasat edilir")
with st.container(border=True):
    st.page_link("sayfalar/rehber.py", label="Hastalık ve zararlı rehberi  ›", width="stretch")
    st.caption("Belirtiler, kültürel ve biyolojik önlemler, ne zaman uzmana gidilmeli")
