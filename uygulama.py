"""Çiftçi Asistanı — giriş dosyası: sayfa ayarları, ortak stil ve alttaki sabit menü.

Çalıştırmak için: streamlit run uygulama.py
"""

import streamlit as st

from ortak.tasarim import genel_stil
from ortak.zirai_bildirimler import yonetici_modu_acik
from ortak.vt_indir import modeli_hazirla, veritabanini_hazirla

st.set_page_config(page_title="Çiftçi Asistanı", page_icon="🌾", layout="centered")


@st.cache_data(ttl=3600, show_spinner="Veriler hazırlanıyor…")
def veriyi_hazirla() -> None:
    """Yalnız sunucuda (VT_ADRESI / MODEL_ADRESI tanımlıysa) çalışır; saatte en çok bir kez kontrol eder."""
    try:
        veritabanini_hazirla()
    except Exception as hata:  # indirme olmazsa eldeki veritabanıyla devam edilir
        print("Veritabanı indirilemedi:", hata)
    try:
        modeli_hazirla()
    except Exception as hata:  # model yoksa fotoğraf bölümü "yakında" der
        print("Fotoğraf modeli indirilemedi:", hata)


veriyi_hazirla()

# (dosya, başlık, Material simge, alt menüde mi)
SAYFALAR = [
    ("sayfalar/ana_sayfa.py", "Ana sayfa", ":material/home:", True),
    # ("sayfalar/hal_fiyatlari.py", "Fiyat", ":material/sell:", True),  # 5 Ara 2026: sahip kararıyla gizli (81 il verisi yok); açmak için # silinir
    # ("sayfalar/hava.py", "Hava", ":material/partly_cloudy_day:", True),  # 7 Ara 2026: sahip kararıyla kaldırıldı (bildirimle gidiyor)
    # ("sayfalar/takvim.py", "Takvim", ":material/calendar_month:", True),  # 5 Ara 2026: takvim kaynak bekliyor, gizli; açmak için # silinir
    ("sayfalar/rehber.py", "Rehber", ":material/menu_book:", True),
    ("sayfalar/hesaplayici.py", "Kâr", ":material/calculate:", False),
    ("sayfalar/arazi.py", "Arazi", ":material/landscape:", False),
    ("sayfalar/bayiler.py", "Bayiler", ":material/storefront:", False),
    ("sayfalar/bakim.py", "Bakım", ":material/spa:", False),
    ("sayfalar/teshis.py", "Teşhis", ":material/photo_camera:", False),
    # ("sayfalar/sohbet.py", "Sohbet", ":material/forum:", False),  # 5 Ara 2026: sahip kararıyla gizli; açmak için başındaki # silinir
]
if yonetici_modu_acik():  # yalnız sahibin bilgisayarında (CIFTCI_YONETICI=1); sunucuda hiç yüklenmez
    SAYFALAR.append(("sayfalar/bildirim_yonetimi.py", "Bildirim yönetimi", ":material/admin_panel_settings:", False))

sayfalar = [st.Page(dosya, title=baslik, icon=simge_adi, default=(sira == 0))
            for sira, (dosya, baslik, simge_adi, _) in enumerate(SAYFALAR)]
secili = st.navigation(sayfalar, position="hidden")  # üst menü yok; gezinme alt menüden ve ana sayfa kartlarından
genel_stil()


def alt_menu() -> None:
    """Ekranın altında sabit menü (telefonda başparmakla kolay); açık sayfa yeşil ve kalın."""
    with st.container(horizontal=True, key="alt_menu", gap=None):
        for sayfa, (_, baslik, simge_adi, menude) in zip(sayfalar, SAYFALAR):
            if menude:
                aktif = sayfa.url_path == secili.url_path
                with st.container(key="alt_menu_aktif" if aktif else f"alt_menu_{sayfa.url_path or 'ana'}"):
                    st.page_link(sayfa, label=baslik, icon=simge_adi, width="stretch")


alt_menu()
secili.run()
