"""Hava durumu: il/ilçe seç → don ve aşırı sıcak uyarıları, günlük tahmin listesi ve sıcaklık grafiği.

Veri: Open-Meteo (CC BY 4.0; ücretsiz sürüm yalnız ticari olmayan kullanım). Konumlar: veri/konumlar.csv (GeoNames).
"""

from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

from ortak import hava
from ortak.tasarim import SERI_RENKLERI, grafik_duzeni, ozet_satirlari, ust_bant
from ortak.urun_adlari import anahtar

BASLANGIC_ILI = "İzmir"


@st.cache_data(ttl=3 * 3600, show_spinner="Tahmin alınıyor…")
def tahmini_getir(enlem: float, boylam: float, gun_sayisi: int) -> tuple[dict, str]:
    """Aynı ilçe için 3 saat boyunca yeniden sormaz (günlük istek sınırının çok altında kalır)."""
    return hava.tahmin_getir(enlem, boylam, gun_sayisi), datetime.now().strftime("%d.%m.%Y %H:%M")


def sicaklik_grafigi(tahmin) -> go.Figure:
    """Günlük en düşük ve en yüksek sıcaklık; 0 °C ve 35 °C seviyeleri ince kesikli çizgiyle."""
    etiketler = [hava.gun_etiketi(t) for t in tahmin["tarih"]]
    sekil = go.Figure()
    for ad, sutun, renk in (("En yüksek", "en_yuksek", SERI_RENKLERI[2]), ("En düşük", "en_dusuk", SERI_RENKLERI[1])):
        sekil.add_trace(go.Scatter(x=etiketler, y=tahmin[sutun], mode="lines+markers", name=ad,
                                   line=dict(color=renk, width=2), marker=dict(size=8),
                                   hovertemplate=f"{ad}: %{{y:.0f}} °C<extra></extra>"))
    for seviye, yazi in ((0, "0 °C don"), (35, "35 °C sıcak")):
        sekil.add_hline(y=seviye, line=dict(color="#9A9E97", width=1, dash="dot"),
                        annotation_text=yazi, annotation_position="top left",
                        annotation_font=dict(size=11, color="#5B615A"))
    return grafik_duzeni(sekil, "°C", yukseklik=300)


ust_bant("Hava durumu", "Don ve aşırı sıcak uyarılı günlük tahmin")

try:
    konumlar = hava.konumlari_oku()
except FileNotFoundError:
    st.info("İl ve ilçe listesi henüz hazırlanmadı (veri/konumlar.csv).")
    st.stop()

# --- Konum ve süre ---
with st.container(border=True):
    iller = sorted(konumlar["il"].unique().tolist(), key=anahtar)  # Türkçe harfler doğru yerde sıralansın
    onceki = st.session_state.get("secili_il", BASLANGIC_ILI)  # başka sayfada seçilen il hatırlanır
    il = st.selectbox("İl", iller, index=iller.index(onceki) if onceki in iller else 0)
    st.session_state["secili_il"] = il
    ilceler = konumlar.loc[konumlar["il"].eq(il)]
    ilce = st.selectbox("İlçe", sorted(ilceler["ilce"].tolist(), key=anahtar), key=f"ilce_{il}")
    secim = st.segmented_control("Süre", ["7 gün", "16 gün"], default="7 gün", key="sure") or "7 gün"
    gun_sayisi = 16 if secim == "16 gün" else 7

konum = ilceler.loc[ilceler["ilce"].eq(ilce)].iloc[0]
try:
    ham, alinma_zamani = tahmini_getir(float(konum["enlem"]), float(konum["boylam"]), gun_sayisi)
except requests.RequestException:
    st.error("Hava tahmini şu an alınamadı. Biraz sonra yeniden deneyin.")
    st.stop()

tahmin = hava.tahmini_oku(ham)
uyarilar = hava.uyarilari_bul(tahmin, hava.esikleri_oku())

# --- Uyarılar ---
st.caption(f"{ilce} / {il} · önümüzdeki {gun_sayisi} gün")
with st.container(border=True):
    if uyarilar:
        st.markdown("**Uyarılar**")
        for uyari in uyarilar:
            st.markdown(hava.uyari_metni(uyari))
    else:
        st.markdown(f"✅ Önümüzdeki {gun_sayisi} günde don ya da aşırı sıcak beklenmiyor.")

# --- Günlük liste ---
st.caption("Günlük tahmin")
simgeler = {}
for uyari in uyarilar:
    simgeler.setdefault(uyari["tarih"], []).append(uyari["simge"])
def sicaklik(deger) -> str:
    return "–" if pd.isna(deger) else hava.derece(deger).replace(" °C", "°")


satirlar = []
for gun in tahmin.to_dict("records"):
    yagis = "" if pd.isna(gun["yagis_mm"]) else f" · 🌧 {gun['yagis_mm']:.1f} mm".replace(".", ",")
    olasilik = "" if pd.isna(gun["yagis_olasiligi"]) else f" %{gun['yagis_olasiligi']:.0f}"
    etiket = f"{hava.gun_etiketi(gun['tarih'])} {''.join(simgeler.get(gun['tarih'], []))}".strip()
    satirlar.append((etiket, f"{sicaklik(gun['en_dusuk'])} / {sicaklik(gun['en_yuksek'])}{yagis}{olasilik}", False))
with st.container(border=True):
    ozet_satirlari(satirlar)
    if gun_sayisi > 7:
        st.caption("7 günden sonraki tahminler daha belirsizdir.")

with st.expander("Sıcaklık grafiği", expanded=True):
    st.plotly_chart(sicaklik_grafigi(tahmin), width="stretch", config={"displayModeBar": False})

# --- Kaynak ---
st.divider()
st.caption(
    "**Hava durumu verisi:** [Weather data by Open-Meteo.com](https://open-meteo.com/) · "
    "Lisans: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.tr); "
    "don ve sıcak uyarıları bu veriden bizim hesabımızdır · "
    "**Konumlar:** [GeoNames](https://www.geonames.org/) (CC BY 4.0)  \n"
    f"Tahmin {alinma_zamani} itibarıyla alındı. İlçe merkezi için hesaplanır; tarlanızdaki değer farklı olabilir. "
    "Tahmindir, kesin değildir."
)
