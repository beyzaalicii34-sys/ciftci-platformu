"""Maliyet–kâr hesaplayıcı: ürün, alan, masraf, verim ve fiyattan kâr ve başabaş noktasını hesaplar.

Düzen: 1 · Ürün ve tarla → 2 · Masraflar → 3 · Verim ve fiyat → Sonuç kartı → not ve kaynaklar.
"""

import pandas as pd
import plotly.express as px
import streamlit as st

from ortak.hesaplama import basabas_fiyati, basabas_verimi, gelir, kar, toplam_maliyet
from ortak.tasarim import ANA_YESIL, ozet_satirlari, tl, ust_bant
from ortak.veri_okuma import ORNEK_VERI, maliyetleri_oku, urunleri_oku

ORNEK_ETIKETI = " · ÖRNEK"


def dolu_mu(deger) -> bool:
    """CSV'deki hücre boş değilse True."""
    return not pd.isna(deger) and str(deger).strip() != ""


def kaynak_baglantisi(kaynak: str) -> str:
    """'Açıklama - https://adres' biçimindeki kaynağı kısa bir bağlantıya çevirir; adres yoksa olduğu gibi bırakır."""
    if " - http" not in kaynak:
        return kaynak
    aciklama, adres = kaynak.rsplit(" - ", 1)
    return f"[{aciklama}]({adres})"


def etiket(metin: str, ornek: bool) -> str:
    """Örnek değerlerin etiketine sakin bir '· ÖRNEK' ekler."""
    return metin + (ORNEK_ETIKETI if ornek else "")


def maliyet_grafigi(kalemler: pd.DataFrame):
    """Masraf kalemlerini tek renk yatay çubuklarla çizer; değerler çubuğun yanında yazar."""
    dolu = kalemler.loc[kalemler["tutar_tl_dekar"].gt(0)].sort_values(by="tutar_tl_dekar")
    sekil = px.bar(dolu, x="tutar_tl_dekar", y="kalem", orientation="h", text="tutar_tl_dekar")
    sekil.update_traces(marker_color=ANA_YESIL, texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)
    sekil.update_layout(
        height=60 + 30 * len(dolu),
        margin=dict(l=0, r=40, t=0, b=0),
        xaxis=dict(visible=False),
        yaxis_title=None,
        separators=",.",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
    )
    return sekil


# --- Veriler ---
urunler = urunleri_oku()

ust_bant("Maliyet–kâr hesaplayıcı", "Dekar başına masraf, verim ve fiyatla kârını hesapla")

# --- 1 · Ürün ve tarla ---
with st.container(border=True):
    st.markdown("**1 · Ürün ve tarla**")
    urun = st.selectbox("Ürün", urunler["urun"])
    alan = st.number_input("Alan (dekar)", min_value=0.0, value=10.0, step=1.0)

urun_bilgisi = next(satir for satir in urunler.to_dict("records") if satir["urun"] == urun)
maliyet_tablosu = maliyetleri_oku(urun)
maliyet_kaynaklari = maliyet_tablosu["kaynak"].unique().tolist()
maliyet_ornek = ORNEK_VERI in maliyet_kaynaklari
verim_ornek = urun_bilgisi["verim_kaynagi"] == ORNEK_VERI
fiyat_ornek = urun_bilgisi["fiyat_kaynagi"] == ORNEK_VERI

# --- 2 · Masraflar ---
with st.container(border=True):
    st.markdown("**2 · Masraflar**")
    toplam_yeri = st.empty()  # toplam, tablo okunduktan sonra buraya yazılır
    with st.expander(etiket("Kalem kalem düzenle", maliyet_ornek)):
        kalemler = pd.DataFrame(st.data_editor(
            maliyet_tablosu[["kalem", "tutar_tl_dekar"]],
            key=f"maliyet_{urun}",  # ürün değişince tablo o ürünün değerleriyle yeniden dolsun
            hide_index=True,
            disabled=["kalem"],
            width="stretch",
            column_config={
                "kalem": "Kalem",
                "tutar_tl_dekar": st.column_config.NumberColumn("TL / dekar", min_value=0, step=100),
            },
        ))
    kalemler["tutar_tl_dekar"] = kalemler["tutar_tl_dekar"].fillna(0)
    maliyet_dekar = float(kalemler["tutar_tl_dekar"].to_numpy().sum())
    toplam_yeri.markdown(f"Toplam: **{tl(maliyet_dekar)} / dekar**")

# --- 3 · Verim ve fiyat ---
with st.container(border=True):
    st.markdown("**3 · Verim ve fiyat**")
    sol, sag = st.columns(2)
    verim = sol.number_input(
        etiket("Verim (kg/da)", verim_ornek), min_value=0.0, step=10.0,
        value=float(urun_bilgisi["verim_kg_dekar"]), key=f"verim_{urun}",
    )
    fiyat = sag.number_input(
        etiket("Fiyat (TL/kg)", fiyat_ornek), min_value=0.0, step=0.5,
        value=float(urun_bilgisi["satis_fiyati_tl_kg"]), key=f"fiyat_{urun}",
    )
    # TMO desteği: yalnızca destekli fiyatı açıklanmış ürünlerde.
    destek = 0.0
    if dolu_mu(urun_bilgisi["destekli_fiyat_tl_kg"]):
        alim = float(urun_bilgisi["satis_fiyati_tl_kg"])
        destekli = float(urun_bilgisi["destekli_fiyat_tl_kg"])
        destek = st.number_input(
            "TMO desteği (TL/kg)", min_value=0.0, step=0.1, format="%.3f",
            value=round(destekli - alim, 3), key=f"destek_{urun}",
            help="Desteklerle eline geçen fiyat ile TMO alım fiyatı arasındaki fark.",
        )
        st.caption(f"TMO 2026: alım {tl(alim * 1000)}/ton, desteklerle {tl(destekli * 1000)}/ton.")

# --- Hesaplar ---
gider = toplam_maliyet(maliyet_dekar, alan)
satis_geliri = gelir(verim, fiyat, alan)
destek_geliri = gelir(verim, destek, alan)
toplam_gelir = satis_geliri + destek_geliri
sonuc = kar(toplam_gelir, gider)
bf = basabas_fiyati(maliyet_dekar, verim)
bv = basabas_verimi(maliyet_dekar, fiyat + destek)

# --- Sonuç ---
st.caption("Sonuç")
with st.container(border=True):
    st.caption(f"{alan:g} dekar {urun.lower()} için")
    if sonuc < 0:
        st.markdown(f"## :red[{tl(-sonuc)} zarar]")
    else:
        st.markdown(f"## :green[{tl(sonuc)} kâr]")

    satirlar = [("Toplam gelir", tl(toplam_gelir), False)]
    if destek > 0:
        satirlar += [("Satış geliri", tl(satis_geliri), True), ("TMO destek geliri", tl(destek_geliri), True)]
    satirlar.append(("Toplam masraf", tl(gider), False))
    ozet_satirlari(satirlar)

    sol, sag = st.columns(2)
    sol.metric("Başabaş fiyatı", f"{tl(bf, 2)}/kg" if bf is not None else "Hesaplanamaz",
               help="Zarar etmemek için kilo başına elinize (destek dahil) en az ne geçmeli.")
    sag.metric("Başabaş verimi", f"{bv:,.0f} kg/da".replace(",", ".") if bv is not None else "Hesaplanamaz",
               help="Zarar etmemek için dekardan en az kaç kg almalısınız.")

with st.expander("Masraf dağılımı"):
    if maliyet_dekar > 0:
        st.plotly_chart(maliyet_grafigi(kalemler), width="stretch", config={"displayModeBar": False})
    else:
        st.info("Grafik için en az bir masraf kalemi girin.")

# --- Tek not kutusu: örnek değerler + ürüne özel not ---
ornek_olanlar = [ad for ad, ornek in [
    ("masraflar", maliyet_ornek), ("verim", verim_ornek), ("satış fiyatı", fiyat_ornek),
] if ornek]
not_satirlari = []
if ornek_olanlar:
    not_satirlari.append(
        f"**{ORNEK_VERI}:** {urun} için hazır gelen {', '.join(ornek_olanlar)} örnektir, gerçek değil. "
        "Kendi değerlerinizi yazın."
    )
if dolu_mu(urun_bilgisi["not"]):
    not_satirlari.append(str(urun_bilgisi["not"]))
if not_satirlari:
    st.warning("  \n".join(not_satirlari))

# --- Kaynaklar ---
kaynak_satirlari = [
    f"**Kaynaklar ({int(urun_bilgisi['yil'])}):**",
    f"Satış fiyatı: {kaynak_baglantisi(str(urun_bilgisi['fiyat_kaynagi']))}",
    f"Verim: {kaynak_baglantisi(str(urun_bilgisi['verim_kaynagi']))}",
    f"Masraflar: {', '.join(maliyet_kaynaklari)}",
]
if dolu_mu(urun_bilgisi["destek_kaynagi"]):
    kaynak_satirlari.append(f"TMO desteği: {kaynak_baglantisi(str(urun_bilgisi['destek_kaynagi']))}")
kaynak_satirlari.append("TL değerler nominaldir (enflasyon hesaba katılmamıştır).")
st.caption("  \n".join(kaynak_satirlari))
