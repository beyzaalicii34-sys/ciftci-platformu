"""Çiftçi Platformu — giriş dosyası: sayfa ayarları ve sayfalar arası geçiş menüsü.

Çalıştırmak için: streamlit run uygulama.py
"""

import streamlit as st

from ortak.vt_indir import veritabanini_hazirla

st.set_page_config(page_title="Çiftçi Platformu", page_icon="🌾", layout="centered")


@st.cache_data(ttl=3600, show_spinner="Veriler hazırlanıyor…")
def veriyi_hazirla() -> None:
    """Yalnız sunucuda (VT_ADRESI tanımlıysa) çalışır; saatte en çok bir kez kontrol eder."""
    try:
        veritabanini_hazirla()
    except Exception as hata:  # indirme olmazsa eldeki veritabanıyla devam edilir
        print("Veritabanı indirilemedi:", hata)


veriyi_hazirla()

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
