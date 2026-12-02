"""Çiftçi Platformu — giriş dosyası: sayfa ayarları ve sayfalar arası geçiş menüsü.

Çalıştırmak için: streamlit run uygulama.py
"""

import streamlit as st

st.set_page_config(page_title="Çiftçi Platformu", page_icon="🌾", layout="centered")

sayfalar = [
    st.Page("sayfalar/ana_sayfa.py", title="Ana sayfa", icon="🏠", default=True),
    st.Page("sayfalar/hal_fiyatlari.py", title="Fiyat", icon="💰"),
    st.Page("sayfalar/hesaplayici.py", title="Kâr", icon="🧮"),
    st.Page("sayfalar/hava.py", title="Hava", icon="🌦️"),
    st.Page("sayfalar/takvim.py", title="Takvim", icon="📅"),
    st.Page("sayfalar/rehber.py", title="Rehber", icon="🌿"),
    st.Page("sayfalar/arazi.py", title="Arazi", icon="⛰️"),
]
st.navigation(sayfalar, position="top").run()  # menü üstte sekme olarak (telefonda kolay)
