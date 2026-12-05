"""Maliyet–kâr hesaplayıcı: ürün, alan, sulu/kuru, masraf, verim, fiyat ve desteklerden kâr, başabaş ve senaryolar.

Düzen: 1 · Ürün ve tarla → 2 · Masraflar → 3 · Verim, fiyat ve destek → Sonuç → Ya şöyle olursa? → not ve kaynaklar.
"""

from contextlib import closing

import pandas as pd
import plotly.express as px
import streamlit as st

from ortak import veritabani
from ortak.fiyat_sorgu import donem_ortalamasi, hal_turleri
from ortak.hesaplama import (
    basabas_fiyati, basabas_piyasa_fiyati, basabas_verimi, gelir, iscilik_dekar, kar, senaryolar, toplam_maliyet,
)
from ortak.tasarim import ANA_YESIL, isaretli_tl, ozet_satirlari, tl, ust_bant
from ortak.veri_okuma import kaynakli_mi, maliyetleri_oku, urunleri_oku, yevmiyeleri_oku

ORNEK_ETIKETI = " · kendiniz yazın"
HAL_KAYNAGI = "izmir_bb"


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


@st.cache_data(ttl=600, show_spinner=False)
def hal_secenekleri(ad_basi: str) -> dict[str, dict]:
    """Hal verisi varsa: {hal ürünü: son 30 gün ortalaması bilgisi}. Veri yoksa boş sözlük."""
    try:
        with closing(veritabani.oku_baglan()) as b:
            sonuc = {}
            for tur in hal_turleri(b, HAL_KAYNAGI, ad_basi):
                bilgi = donem_ortalamasi(b, HAL_KAYNAGI, tur, "kg", gun=30)
                if bilgi:
                    sonuc[tur] = bilgi
            return sonuc
    except FileNotFoundError:
        return {}


def fiyati_ayarla(anahtar: str, deger: float) -> None:
    """'Bu fiyatı kullan' düğmesi: fiyat kutusunu hal fiyatıyla doldurur."""
    st.session_state[anahtar] = round(deger, 2)


# --- Veriler ---
def iscilik_kutusu(anahtar: str) -> float:
    """Yevmiye × kişi-gün ile ek işçilik masrafı (TL/dekar). Yevmiye ilden seçilir ya da elle yazılır."""
    with st.expander("👷 İşçilik hesapla (yevmiye)"):
        tablo = yevmiyeleri_oku()
        secenekler = {"Elle yazacağım": 0.0} | {
            f"{s['il']} · {s['is']} · {s['yil']}": float(s["yevmiye_tl"]) for s in tablo.to_dict("records")}
        secim = st.selectbox("Yevmiye", list(secenekler), key=f"yevmiye_secim_{anahtar}")
        yevmiye = st.number_input("Günlük ücret (TL)", min_value=0.0, step=50.0, value=secenekler[secim],
                                  key=f"yevmiye_{anahtar}_{secim}")
        kisi_gun = st.number_input("Bir dönüm için kaç işçi-günü?", min_value=0.0, step=0.5, value=0.0,
                                   key=f"kisi_gun_{anahtar}",
                                   help="Ör. 3 işçi 2 gün çalışırsa 6 işçi-günü. Toplam alana değil, 1 dönüme göre yazın.")
        tutar = iscilik_dekar(kisi_gun, yevmiye)
        if tutar > 0:
            st.markdown(f"Ek işçilik: **{tl(tutar)} / dönüm** (masraflara eklendi)")
        st.caption("Yevmiyeler valilik ya da ziraat odasının **tavsiye** ettiği ücrettir; sahada farklı olabilir. "
                   "Tablodaki değerler haberden alındı, **doğrulanmadı**. Kaynaklar sayfanın altında.")
    return tutar


urunler = urunleri_oku()

ust_bant("Maliyet–kâr hesaplayıcı", "Dekar başına masraf, verim ve fiyatla kârını hesapla")

# --- 1 · Ürün ve tarla ---
with st.container(border=True):
    st.markdown("**1 · Ürün ve tarla**")
    urun = str(st.selectbox("Ürün", list(dict.fromkeys(urunler["urun"])),
                             help="Kutuya tıklayıp ürün adını yazarak arayabilirsiniz."))
    secenekler = [str(s) for s in urunler.loc[urunler["urun"].eq(urun), "sulama"]]
    if len(secenekler) > 1:
        secim = st.segmented_control("Arazi", ["Kuru", "Sulu"], default="Kuru", key=f"sulama_{urun}")
        sulama = (secim or "Kuru").lower()
    else:
        sulama = secenekler[0]
        st.caption(f"Bu ürün {sulama} tarım olarak hesaplanır.")
    alan = st.number_input("Alan (dönüm)", min_value=0.0, value=10.0, step=1.0)

urun_bilgisi = next(s for s in urunler.to_dict("records") if s["urun"] == urun and s["sulama"] == sulama)
anahtar = f"{urun}_{sulama}"  # kutular ürün ve sulama değişince kendi varsayılanlarıyla yeniden dolsun
maliyet_tablosu = maliyetleri_oku(urun, sulama)
# Kaynağı olmayan hazır değerler gösterilmez (0 gelir); çiftçi kendi rakamını yazar.
maliyet_kaynakli = maliyet_tablosu["kaynak"].map(kaynakli_mi)
maliyet_tablosu.loc[~maliyet_kaynakli, "tutar_tl_dekar"] = 0
maliyet_kaynaklari = maliyet_tablosu.loc[maliyet_kaynakli, "kaynak"].unique().tolist()
maliyet_ornek = not maliyet_kaynakli.all()
verim_ornek = not kaynakli_mi(urun_bilgisi["verim_kaynagi"])
fiyat_ornek = not kaynakli_mi(urun_bilgisi["fiyat_kaynagi"])

# --- 2 · Masraflar ---
with st.container(border=True):
    st.markdown("**2 · Masraflar**")
    toplam_yeri = st.empty()  # toplam, tablo okunduktan sonra buraya yazılır
    with st.expander(etiket("Kalem kalem düzenle", maliyet_ornek)):
        kalemler = pd.DataFrame(st.data_editor(
            maliyet_tablosu[["kalem", "tutar_tl_dekar"]],
            key=f"maliyet_{anahtar}",
            hide_index=True,
            disabled=["kalem"],
            width="stretch",
            column_config={
                "kalem": "Kalem",
                "tutar_tl_dekar": st.column_config.NumberColumn("TL / dönüm", min_value=0, step=100),
            },
        ))
    kalemler["tutar_tl_dekar"] = kalemler["tutar_tl_dekar"].fillna(0)
    ek_iscilik = iscilik_kutusu(anahtar)
    if ek_iscilik > 0:
        kalemler = pd.concat([kalemler, pd.DataFrame([{"kalem": "Ek işçilik", "tutar_tl_dekar": ek_iscilik}])],
                             ignore_index=True)
    maliyet_dekar = float(kalemler["tutar_tl_dekar"].to_numpy().sum())
    toplam_yeri.markdown(f"Toplam: **{tl(maliyet_dekar)} / dönüm**")

# --- 3 · Verim, fiyat ve destek ---
with st.container(border=True):
    st.markdown("**3 · Verim, fiyat ve destek**")
    sol, sag = st.columns(2)
    verim = sol.number_input(
        etiket("Verim (kg/da)", verim_ornek), min_value=0.0, step=10.0,
        value=0.0 if verim_ornek else float(urun_bilgisi["verim_kg_dekar"]), key=f"verim_{anahtar}",
    )
    fiyat_anahtari = f"fiyat_{anahtar}"
    fiyat = sag.number_input(
        etiket("Fiyat (TL/kg)", fiyat_ornek), min_value=0.0, step=0.5,
        value=0.0 if fiyat_ornek else float(urun_bilgisi["satis_fiyati_tl_kg"]), key=fiyat_anahtari,
    )

    # Hal fiyatından al: yalnız halde işlem gören ürünlerde ve hal verisi indirilmişse.
    hal_urunu = str(urun_bilgisi["hal_urunu"]) if dolu_mu(urun_bilgisi["hal_urunu"]) else ""
    hal = hal_secenekleri(hal_urunu) if hal_urunu else {}
    if hal:
        with st.expander("Hal fiyatından al (İzmir)"):
            tur = st.selectbox("Halde hangi tür?", list(hal), key=f"hal_turu_{anahtar}")
            bilgi = hal[tur]
            st.markdown(f"Son 30 gün ortalaması: **{tl(bilgi['ortalama'], 2)} / kg**")
            st.caption(f"{bilgi['ilk']} – {bilgi['son']}, {bilgi['gun_sayisi']} bülten günü")
            st.button("Bu fiyatı kullan", on_click=fiyati_ayarla, args=(fiyat_anahtari, bilgi["ortalama"]),
                      key=f"hal_kullan_{anahtar}", width="stretch")
            st.caption("Hal fiyatı toptan fiyattır; komisyon, nakliye ve fire sonrası eline geçen daha düşük olabilir.")

    # Destekler: kg başına (TMO farkı) ve dekar başına (çiftçinin bildiği tutar), ayrı ayrı.
    tmo_var = dolu_mu(urun_bilgisi["destekli_fiyat_tl_kg"])
    alim = float(urun_bilgisi["satis_fiyati_tl_kg"])
    varsayilan_da = float(urun_bilgisi["destek_tl_dekar"]) if dolu_mu(urun_bilgisi["destek_tl_dekar"]) else 0.0
    sol, sag = st.columns(2)
    destek_kg = sol.number_input(
        "Destek (TL/kg)", min_value=0.0, step=0.1, format="%.3f", value=0.0, key=f"destek_kg_{anahtar}",
        help="Kilo başına ödenen destek (ör. fark ödemesi).",
    )
    destek_da = sag.number_input(
        "Destek (TL/dönüm)", min_value=0.0, step=10.0, value=varsayilan_da, key=f"destek_da_{anahtar}",
        help="Dekar başına ödenen destek (ör. mazot, gübre). Bildiğiniz tutarı yazın.",
    )
    if tmo_var:
        destekli = float(urun_bilgisi["destekli_fiyat_tl_kg"])
        destek_notu = (f"Bakanlık desteği dönüm başına {tl(varsayilan_da)} olarak açıkladı; yukarıya dönüm başına girildi. "
                       if varsayilan_da > 0 else "")
        st.caption(f"TMO {int(urun_bilgisi['yil'])}: alım {tl(alim * 1000)}/ton, desteklerle {tl(destekli * 1000)}/ton. "
                   + destek_notu + "Kimlerin alabileceği (ÇKS kaydı vb.) doğrulanmadı.")

# --- Hesaplar ---
gider = toplam_maliyet(maliyet_dekar, alan)
satis_geliri = gelir(verim, fiyat, alan)
kg_destek_geliri = gelir(verim, destek_kg, alan)
da_destek_geliri = destek_da * alan
toplam_gelir = satis_geliri + kg_destek_geliri + da_destek_geliri
sonuc = kar(toplam_gelir, gider)
eline_gecmeli = basabas_fiyati(maliyet_dekar, verim)
piyasa_en_az = basabas_piyasa_fiyati(maliyet_dekar, verim, destek_kg, destek_da)
bv = basabas_verimi(maliyet_dekar, fiyat, destek_kg, destek_da)
destek_var = destek_kg > 0 or destek_da > 0

# --- Sonuç ---
st.caption("Sonuç")
with st.container(border=True):
    st.caption(f"{alan:g} dönüm {sulama} {urun.lower()} için")
    if sonuc < 0:
        st.markdown(f"## :red[{tl(-sonuc)} zarar]")
    else:
        st.markdown(f"## :green[{tl(sonuc)} kâr]")

    satirlar = [("Toplam gelir", tl(toplam_gelir), False)]
    if destek_var:
        satirlar.append(("Satış geliri", tl(satis_geliri), True))
        if destek_kg > 0:
            satirlar.append(("Destek (kg başına)", tl(kg_destek_geliri), True))
        if destek_da > 0:
            satirlar.append(("Destek (dönüm başına)", tl(da_destek_geliri), True))
    satirlar.append(("Toplam masraf", tl(gider), False))
    ozet_satirlari(satirlar)

    def fiyat_metni(deger: float | None) -> str:
        return f"{tl(deger, 2)}/kg" if deger is not None else "Hesaplanamaz"

    def verim_metni(deger: float | None) -> str:
        return f"{deger:,.0f} kg/dönüm".replace(",", ".") if deger is not None else "Hesaplanamaz"

    sol, sag = st.columns(2)
    if destek_var:
        sol.metric("Eline en az geçmeli", fiyat_metni(eline_gecmeli),
                   help="Zarar etmemek için kilo başına, destekler dahil, elinize en az ne geçmeli.")
        sag.metric("Piyasada en az satış", fiyat_metni(piyasa_en_az),
                   help="Destekler düşüldükten sonra ürünü piyasada kilosu en az kaça satmalısınız.")
        st.metric("Zarar etmemek için en az verim", verim_metni(bv),
                  help="Zarar etmemek için dönümden en az kaç kg almalısınız (destekler dahil).")
    else:
        sol.metric("Zarar etmemek için en az satış", fiyat_metni(eline_gecmeli),
                   help="Zarar etmemek için kilosunu en az kaça satmalısınız.")
        sag.metric("Zarar etmemek için en az verim", verim_metni(bv),
                   help="Zarar etmemek için dekardan en az kaç kg almalısınız.")

# --- Ya şöyle olursa? ---
st.caption("Ya şöyle olursa?")
with st.container(border=True):
    ozet_satirlari([
        (durum, isaretli_tl(deger), False, "kar" if deger >= 0 else "zarar")
        for durum, deger in senaryolar(maliyet_dekar, verim, fiyat, alan, destek_kg, destek_da)
    ])
    st.caption("Fiyat düşüşü yalnız satış fiyatını etkiler; destekler aynı kalır. Verim düşerse kg desteği de azalır.")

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
        f"{sulama.capitalize()} {urun.lower()} için {', '.join(ornek_olanlar)} henüz resmî kaynaktan "
        "doğrulanmadığı için boş geldi. Kendi değerlerinizi yazın."
    )
if dolu_mu(urun_bilgisi["not"]):
    not_satirlari.append(str(urun_bilgisi["not"]))
if not_satirlari:
    st.warning("  \n".join(not_satirlari))

# --- Kaynaklar ---
kaynak_satirlari = [
    f"**Kaynaklar ({int(urun_bilgisi['yil'])}):**",
    f"Satış fiyatı: {'—' if fiyat_ornek else kaynak_baglantisi(str(urun_bilgisi['fiyat_kaynagi']))}",
    f"Verim: {'—' if verim_ornek else kaynak_baglantisi(str(urun_bilgisi['verim_kaynagi']))}",
    f"Masraflar: {', '.join(maliyet_kaynaklari) or '—'}",
]
if dolu_mu(urun_bilgisi["destek_kaynagi"]):
    kaynak_satirlari.append(f"TMO desteği: {kaynak_baglantisi(str(urun_bilgisi['destek_kaynagi']))}")
if hal:
    kaynak_satirlari.append("Hal fiyatı: İzmir BB Açık Veri (CC BY 4.0)")
if ek_iscilik > 0:
    kaynak_satirlari.append("Yevmiye: " + ", ".join(
        f"[{s['il']} – {s['aciklayan']}]({s['kaynak']}) ({s['durum']})"
        for s in yevmiyeleri_oku().drop_duplicates("kaynak").to_dict("records")))
kaynak_satirlari.append("Tutarlar bu yılın parasıyla yazılıdır.")
st.caption("  \n".join(kaynak_satirlari))
