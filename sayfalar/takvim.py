"""Ekim–hasat takvimi: bölge seç → bu ay yapılacak işler ve yıllık takvim ızgarası.

İçerik: veri/takvim.csv (proje sahibi yazar). Kaynağı olmayan satırlar 'ÖRNEK VERİ' olarak işaretlenir.
"""

from datetime import date

import streamlit as st

from ortak import takvim
from ortak.tasarim import ust_bant
from ortak.veri_okuma import ORNEK_VERI

BASLANGIC_BOLGESI = "Ege"

ust_bant("Ekim–hasat takvimi", "Bölgene göre ne zaman ekilir, ne zaman hasat edilir")

try:
    tablo, hatalar = takvim.takvimi_oku()
except FileNotFoundError:
    st.info("Takvim içeriği henüz hazırlanmadı (veri/takvim.csv).")
    st.stop()

simdiki_ay = date.today().month

with st.container(border=True):
    onceki = st.session_state.get("secili_bolge", BASLANGIC_BOLGESI)
    bolge = st.selectbox("Bölge", takvim.BOLGELER, index=takvim.BOLGELER.index(onceki))
    st.session_state["secili_bolge"] = bolge  # ana sayfadaki "bu ay tarlada" listesi de bu bölgeyi gösterir
    arama = st.text_input("Ürün ara", placeholder="ör. domates")

bolge_tablosu = tablo.loc[tablo["bolge"].eq(bolge)]
if arama.strip():
    bolge_tablosu = bolge_tablosu.loc[bolge_tablosu["urun"].str.lower().str.contains(arama.strip().lower(), regex=False)]

# --- Bu ay ne yapılır? ---
st.caption(f"Bu ay ne yapılır? · {takvim.AY_UZUN[simdiki_ay - 1]} · {bolge}")
with st.container(border=True):
    isler = takvim.bu_ay_isleri(bolge_tablosu, bolge, simdiki_ay)
    if isler:
        for islem in dict.fromkeys(i["islem"] for i in isler):
            urunler = ", ".join(takvim.satir_adi(i) for i in isler if i["islem"] == islem)
            simge = takvim.ISLEM_SIMGESI.get(islem, takvim.DIGER_SIMGE)
            st.markdown(f"{simge} **{islem}:** {urunler}")
    else:
        st.markdown("Bu ay için takvimde kayıtlı bir iş yok.")

# --- Yıllık takvim ---
st.caption("Yıllık takvim")
with st.container(border=True):
    if bolge_tablosu.empty:
        st.markdown(f"{bolge} için takvimde henüz ürün yok." if not arama.strip() else "Aramaya uyan ürün yok.")
    else:
        st.html(takvim.izgara_html(bolge_tablosu, simdiki_ay))

# --- Not, okunamayan satırlar, kaynak ---
if (bolge_tablosu["kaynak"] == ORNEK_VERI).any():
    st.warning(f"**{ORNEK_VERI}:** Bu bölgedeki takvim satırlarının bazıları örnektir, gerçek değil; "
               "proje sahibi tarafından kontrol edilecek.")
if hatalar:
    with st.expander(f"Okunamayan satırlar ({len(hatalar)})"):
        for hata in hatalar:
            st.caption(f"⚠️ {hata}")

kaynaklar = sorted(set(bolge_tablosu["kaynak"]) - {""})
st.divider()
st.caption(
    f"**Kaynak:** {', '.join(kaynaklar) if kaynaklar else '—'}  \n"
    "Bölge genelidir; rakım, yıl ve çeşide göre birkaç hafta değişebilir."
)
