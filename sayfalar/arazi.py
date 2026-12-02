"""Arazi kartı (fiyatsız): il/ilçe ya da yapıştırılan tarla konumu → yükseklik, eğim, yokuş aşağı yön.

Veri: Open-Meteo Elevation API (Copernicus DEM 90 m; CC BY 4.0). Konum kaydedilmez.
"""

import requests
import streamlit as st

from ortak import arazi, hava
from ortak.tasarim import ust_bant
from ortak.urun_adlari import anahtar

BASLANGIC_ILI = "İzmir"


@st.cache_data(ttl=24 * 3600, show_spinner="Yükseklik alınıyor…")
def karti_getir(enlem: float, boylam: float) -> dict:
    return arazi.egim_hesapla(arazi.yukseklikleri_getir(arazi.komsu_noktalar(enlem, boylam)))


ust_bant("Arazi kartı", "Tarlanız ne kadar yüksekte, ne kadar eğimli?")

konumlar = hava.konumlari_oku()
with st.container(border=True):
    iller = sorted(konumlar["il"].unique().tolist(), key=anahtar)
    onceki = st.session_state.get("secili_il", BASLANGIC_ILI)
    il = st.selectbox("İl", iller, index=iller.index(onceki) if onceki in iller else 0)
    st.session_state["secili_il"] = il
    ilceler = konumlar.loc[konumlar["il"].eq(il)]
    ilce = st.selectbox("İlçe", sorted(ilceler["ilce"].tolist(), key=anahtar), key=f"arazi_ilce_{il}")
    with st.expander("📍 Tarlanın kendi konumunu gir (daha doğru)"):
        st.caption("Google Haritalar'da tarlanıza basılı tutun, üstte çıkan sayıları kopyalayıp buraya yapıştırın. "
                   "Konum hiçbir yere kaydedilmez.")
        metin = st.text_input("Konum", placeholder="ör. 38.4237, 27.1428", key="arazi_konum")

satir = ilceler.loc[ilceler["ilce"].eq(ilce)].iloc[0]
konum = arazi.konum_coz(metin) if metin.strip() else None
if metin.strip() and konum is None:
    st.warning("Konum okunamadı. Örnekteki gibi iki sayı yazın (Türkiye içinde).")
enlem, boylam = konum or (float(satir["enlem"]), float(satir["boylam"]))
yer = "Girdiğiniz konum" if konum else f"{ilce} merkezi"

try:
    kart = karti_getir(enlem, boylam)
except requests.RequestException:
    st.error("Yükseklik bilgisi şu an alınamadı. Biraz sonra tekrar deneyin.")
    st.stop()

with st.container(border=True):
    st.caption(yer)
    sinif = arazi.egim_sinifi(kart["egim_yuzde"])
    sol, sag = st.columns(2)
    sol.metric("Yükseklik", f"{kart['yukseklik']:,.0f} m".replace(",", "."))
    sag.metric("Eğim", sinif, f"%{kart['egim_yuzde']:.0f}".replace(".", ","), delta_color="off")
    if sinif != "Düz":
        st.markdown(f"Arazi **{kart['yon']}** yönüne doğru alçalıyor.")
    if not konum:
        st.info("Bu, ilçe merkezinin bilgisidir. Tarlanızın bilgisi için yukarıdan konumunu girin.")

st.caption("Eğim, noktanın 100 m çevresindeki yüksekliklerden hesaplanır; küçük tarlalarda yaklaşık bir değerdir. "
           "Eğim sınıfları (düz <%2, hafif <%6, orta <%12, dik <%20) yol göstericidir.")
st.caption("**Kaynak:** [Elevation data by Open-Meteo.com](https://open-meteo.com/) — Copernicus DEM 90 m "
           "(Avrupa Birliği Copernicus programı, ESA) · Lisans: "
           "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.tr); eğim ve yön bu veriden bizim hesabımızdır · "
           "İl/ilçe: [GeoNames](https://www.geonames.org/) (CC BY 4.0)")
