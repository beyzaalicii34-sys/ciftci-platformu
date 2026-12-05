"""Bakım rehberi: ürün (ve isteğe bağlı il) seç → iklim-toprak, sulama, gübreleme, budama, hasat; ilin bölgesine göre takvim."""

import streamlit as st

from ortak import bakim, takvim
from ortak.rehber import doz_bul
from ortak.tasarim import bolum_basligi, ust_bant
from ortak.urun_adlari import anahtar
from ortak.veri_okuma import kaynakli_mi

SECILMEDI = "Seçilmedi"

ust_bant("Bakım rehberi", "Ürüne göre yetiştirme bilgisi")

rehberler = {r["urun"]: r for r in map(bakim.bakim_oku, bakim.urun_dosyalari())}
if not rehberler:
    st.info("Bakım rehberi içeriği henüz hazırlanmadı (veri/bakim/).")
    st.stop()
il_bolge = bakim.il_bolgeleri()

with st.container(border=True):
    urun = str(st.selectbox("Ürün", sorted(rehberler, key=anahtar),
                            help="Kutuya tıklayıp ürün adını yazarak arayabilirsiniz."))
    onceki = st.session_state.get("secili_il")
    iller = [SECILMEDI] + sorted(il_bolge, key=anahtar)
    il = str(st.selectbox("İl / bölge (isteğe bağlı)", iller, index=iller.index(onceki) if onceki in iller else 0))
    if il != SECILMEDI:
        st.session_state["secili_il"] = il

rehber = rehberler[urun]
bolge = il_bolge.get(il)
bolum_basligi(urun, il if bolge else "")

kaynakli = kaynakli_mi(rehber["kaynak"])
if not kaynakli:
    st.info("Bu ürünün bakım bilgisi resmî kaynaktan doğrulanıyor; doğrulanınca burada yayımlanacak. "
            "Bu arada il/ilçe tarım müdürlüğünüze danışabilirsiniz.")

# --- İlin bölgesine göre ekim/hasat ayları (takvimden) ---
if bolge:
    try:
        tablo, _ = takvim.takvimi_oku()
        tablo = tablo.loc[tablo["kaynak"].map(kaynakli_mi)]
        satirlar = tablo.loc[tablo["bolge"].eq(bolge) & tablo["urun"].map(anahtar).eq(anahtar(urun))]
    except FileNotFoundError:
        satirlar = None
    with st.container(border=True, key="bakim_takvim"):
        st.markdown(f":material/calendar_month: **{bolge} bölgesinde takvim**")
        if satirlar is not None and not satirlar.empty:
            for s in satirlar.to_dict("records"):
                st.markdown(f"- {takvim.satir_adi(s)} · {s['islem']}: "
                            f"**{takvim.donem_metni(s['baslangic_ay'], s['bitis_ay'])}**")
        else:
            st.caption("Bu ürün için bu bölgede takvim kaydı yok.")

for sira, baslik in enumerate(bakim.BOLUMLER):
    metin = rehber["bolumler"].get(baslik)
    if not metin or not kaynakli:
        continue
    with st.container(border=True, key=f"bakim_{sira}"):
        st.markdown(f"{bakim.SIMGELER[baslik]} **{baslik}**")
        st.markdown(metin)
        if doz_bul(metin):
            st.error("Bu bölümde doz gibi görünen bir ifade var; rehberde ilaç dozu yazılmaz.")

st.caption(f"Kaynak: {rehber['kaynak'] or 'belirtilmedi'}. Hastalık ve zararlılar için Rehber sayfasına bakın. "
           "İlaç adı ve dozu yazılmaz.")
