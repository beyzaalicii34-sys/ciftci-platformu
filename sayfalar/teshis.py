"""Hastalık teşhisi (belirtiden ön teşhis): ürün seç → belirtileri işaretle → "Teşhis et" → olası hastalık/zararlılar.

Fotoğrafla teşhis: model hazır ve yayına açıksa (ortak/foto_teshis.py) 3. adımda görünür. Hiçbir şey kaydedilmez.
"""

from html import escape

import streamlit as st

from ortak import foto_teshis, rehber, teshis
from ortak.tasarim import bolum_basligi, rozet, ust_bant
from ortak.urun_adlari import anahtar
from ortak.veri_okuma import ORNEK_VERI, kaynakli_mi

GOSTERILEN_BOLUMLER = ["Belirtiler", "Kültürel önlemler", "Biyolojik mücadele", "Ne zaman uzmana gidilmeli"]

ust_bant("Hastalık teşhisi", "Belirtilerden ön teşhis")


@st.cache_resource(show_spinner="Fotoğraf modeli yükleniyor…")
def _foto_modeli():
    return foto_teshis.model_yukle()


def _fotograf_bolumu(urun: str) -> None:
    """Fotoğraf yükle → seçilen ürünün en olası 3 durumu. Fotoğraf saklanmaz."""
    try:
        yapi, agirliklar = _foto_modeli()
        siniflar = foto_teshis.siniflari_oku()
    except Exception:
        st.warning("Fotoğraf modeli şu an açılamadı. Belirtilere göre ön teşhis yapabilirsiniz.")
        return
    if not foto_teshis.urun_siniflari(yapi, siniflar, urun):
        st.caption(f"{urun} için fotoğrafla teşhis henüz yok. Belirtilere göre ön teşhis yapılır.")
        return
    st.caption("Tek yaprağı gün ışığında, yakından çekin. Fotoğraf kaydedilmez.")
    dosya = st.file_uploader("Yaprak fotoğrafı", type=["jpg", "jpeg", "png", "webp"], key=f"foto_{anahtar(urun)}",
                             label_visibility="collapsed")
    if dosya is None:
        return
    try:
        sonuclar = foto_teshis.fotograftan_teshis(dosya.getvalue(), yapi, agirliklar, siniflar, urun)
    except foto_teshis.FotografHatasi as hata:
        st.error(str(hata))
        return
    st.warning("Fotoğraftan **ön teşhistir, kesin değildir.** Emin değilseniz il/ilçe tarım müdürlüğüne ya da "
               "ziraat mühendisine danışın. " + rehber.ILAC_UYARISI)
    if sonuclar and sonuclar[0]["olasilik"] < foto_teshis.GUVEN_ESIGI:
        st.info("Model bu fotoğraftan emin olamadı. Başka açıdan, daha yakından bir fotoğraf deneyin.")
    for sonuc in sonuclar:
        st.progress(sonuc["olasilik"], text=f"**{sonuc['durum']}** · %{sonuc['olasilik'] * 100:.0f}")
    st.caption("Model laboratuvar ve internet fotoğraflarıyla eğitildi; tarlada yanılabilir. Eğitim verisi: "
               "[PlantVillage](https://github.com/spMohanty/PlantVillage-Dataset) (CC0 1.0). "
               f"Model notu: {yapi.get('not', '—')}")


katalog = teshis.belirtileri_oku()
adlar = dict(zip(katalog["kod"], katalog["ad"]))
# Yalnız belirti kodu yazılmış kayıtları olan ürünler
urunler = {}
for urun_adi, yol in rehber.urun_dosyalari().items():
    kayitlar = [k for k in rehber.rehberi_oku(yol)[1] if k["belirtiler"] and kaynakli_mi(k["kaynak"])]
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

# --- 3 · Fotoğraf (model hazır değilse "yakında") ---
with st.container(border=True):
    if foto_teshis.hazir_mi():
        st.markdown(":material/photo_camera: **3 · Fotoğrafla dene** (isteğe bağlı)")
        _fotograf_bolumu(urun)
    else:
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
