"""Hal fiyatları paneli: hal (il) ve ürün seç → son fiyat, fiyat geçmişi, yıl karşılaştırma, iki ürün kıyası, son bülten.

Veri: veri/islenmis/ciftci.db (python -m cekiciler.izmir_hal, konya_hal ve canakkale_hal ile doldurulur).
"""

from contextlib import closing
from datetime import date, timedelta

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from ortak import veritabani
from ortak.fiyat_sorgu import (
    AYLAR, aylik_ortalama, fiyat_serisi, kaynak_bilgisi, reel_cevir, son_bulten, son_fiyat, son_gunler, topla, tufe_oku,
    urun_secenekleri,
)
from ortak.veri_okuma import devlet_fiyatlarini_oku
from ortak.tasarim import SERI_RENKLERI, grafik_duzeni, tarih_metni, tl, ust_bant

# Her hal: veritabanındaki kaynak adı, başlangıç ürünü, ortalama kaynaktan mı geliyor yoksa hesaplanıyor mu.
HALLER = {
    "İzmir": {"kaynak": "izmir_bb", "baslangic": "Domates Salkım · kg", "hesaplanmis": False},
    "Konya": {"kaynak": "konya_bb", "baslangic": "Domates (Salkım) · kg", "hesaplanmis": True},
    "Çanakkale": {"kaynak": "canakkale_bb", "baslangic": "Domates · kg", "hesaplanmis": True,
                  "not": "Çanakkale belediyesi yalnız günün listesini yayımlıyor; fiyatlar 3 Aralık 2026'dan "
                         "beri her gün kaydediliyor. Geçmiş zamanla birikecek."},
}
ESKI_VERI_GUN = 60  # kaynağın son günü bundan eskiyse "güncellenmiyor" uyarısı
ARALIKLAR = {"1 ay": (30, None), "6 ay": (182, None), "1 yıl": (365, "W"), "5 yıl": (1826, "MS"), "Tümü": (None, "MS")}


# --- Veri (10 dakika önbellekte tutulur; her tıklamada veritabanı yeniden okunmaz) ---

@st.cache_data(ttl=600, show_spinner=False)
def secenekleri_getir(kaynak: str) -> pd.DataFrame:
    with closing(veritabani.oku_baglan()) as b:
        return urun_secenekleri(b, kaynak)


@st.cache_data(ttl=600, show_spinner=False)
def seriyi_getir(kaynak: str, urun: str, birim: str) -> pd.DataFrame:
    with closing(veritabani.oku_baglan()) as b:
        return fiyat_serisi(b, kaynak, urun, birim)


@st.cache_data(ttl=600, show_spinner=False)
def bulteni_getir(kaynak: str) -> tuple[str | None, pd.DataFrame]:
    with closing(veritabani.oku_baglan()) as b:
        return son_bulten(b, kaynak)


@st.cache_data(ttl=600, show_spinner=False)
def kaynagi_getir(kaynak: str) -> dict:
    with closing(veritabani.oku_baglan()) as b:
        return kaynak_bilgisi(b, kaynak)


@st.cache_data(ttl=600, show_spinner=False)
def veri_olan_haller() -> list[str]:
    """Veritabanında en az bir satırı olan haller (HALLER sırasıyla)."""
    if not veritabani.VT_YOLU.exists():
        return []
    with closing(veritabani.oku_baglan()) as b:
        return [il for il, h in HALLER.items()
                if b.execute("SELECT 1 FROM fiyatlar WHERE kaynak = ? LIMIT 1", (h["kaynak"],)).fetchone()]


# --- Grafikler ---

def gecmis_grafigi(seri: pd.DataFrame, y_baslik: str) -> go.Figure:
    """Ortalama fiyat çizgisi; arkasında açık renkli en düşük–en yüksek bandı."""
    sekil = go.Figure()
    sekil.add_trace(go.Scatter(x=seri["tarih"], y=seri["en_yuksek"], mode="lines", line=dict(width=0),
                               hoverinfo="skip", showlegend=False))
    sekil.add_trace(go.Scatter(x=seri["tarih"], y=seri["en_dusuk"], mode="lines", line=dict(width=0),
                               fill="tonexty", fillcolor="rgba(47,107,47,0.14)", hoverinfo="skip", showlegend=False))
    sekil.add_trace(go.Scatter(
        x=seri["tarih"], y=seri["ortalama"], mode="lines", name="Ortalama",
        line=dict(color=SERI_RENKLERI[0], width=2), showlegend=False,
        customdata=seri[["en_dusuk", "en_yuksek"]],
        hovertemplate="Ortalama %{y:,.2f} TL<br>Aralık %{customdata[0]:,.2f}–%{customdata[1]:,.2f} TL<extra></extra>",
    ))
    return grafik_duzeni(sekil, y_baslik)


def cizgiler_grafigi(cizgiler: list[tuple[str, pd.DataFrame, str, str]], y_baslik: str) -> go.Figure:
    """Birden çok çizgi (en fazla 3): (ad, tablo, x sütunu, y sütunu). Renkler sabit sırayla; son noktada ad etiketi."""
    sekil = go.Figure()
    for sira, (ad, tablo, x, y) in enumerate(cizgiler):
        renk = SERI_RENKLERI[sira]
        sekil.add_trace(go.Scatter(x=tablo[x], y=tablo[y], mode="lines", name=ad,
                                   line=dict(color=renk, width=2),
                                   hovertemplate=f"{ad}: %{{y:,.2f}} TL<extra></extra>"))
        if len(tablo):
            sekil.add_annotation(x=tablo[x].iloc[-1], y=tablo[y].iloc[-1], text=ad, showarrow=False,
                                 xanchor="left", xshift=4, font=dict(size=12, color="#202420"))
    return grafik_duzeni(sekil, y_baslik)


# --- Sayfa ---

ust_bant("Hal fiyatları", "Toptancı hali günlük bülten fiyatları")

haller = veri_olan_haller()
if not haller:
    st.info(
        "Hal fiyatı verisi henüz indirilmedi. Proje klasöründe şu komutları çalıştırın:  \n"
        "`python -m cekiciler.izmir_hal --yillar 2006-2025 --gunluk`  \n"
        "`python -m cekiciler.konya_hal`"
    )
    st.stop()

with st.container(border=True):
    onceki = st.session_state.get("secili_il")  # başka sayfada seçilen il hatırlanır
    baslangic_il = onceki if onceki in haller else haller[0]
    il = st.segmented_control("Hal", haller, default=baslangic_il, key="hal_il") or baslangic_il
    st.caption(f"Şu an yalnızca fiyatlarını açık veri olarak yayımlayan haller var: {', '.join(haller)}. "
               "Diğer iller, belediyeleri veri yayımladıkça eklenecek.")
    if il != baslangic_il:
        st.session_state["secili_il"] = il  # kullanıcı hal değiştirdiyse diğer sayfalar da bu ili açar
    hal = HALLER[il]
    kaynak_kodu, hesaplanmis = hal["kaynak"], hal["hesaplanmis"]
    if hal.get("not"):
        st.caption(f"ℹ️ {hal['not']}")

    secenekler = secenekleri_getir(kaynak_kodu)
    etiketler = [f"{u} · {b}" for u, b in zip(secenekler["urun"], secenekler["birim"])]
    # Başlangıç ürünü: halin en bilinen ürünü; yoksa son 30 günde en çok işlem gören.
    varsayilan = (etiketler.index(hal["baslangic"]) if hal["baslangic"] in etiketler
                  else int(secenekler["son30"].fillna(0).to_numpy().argmax()))
    secim = st.selectbox("Ürün", range(len(etiketler)), index=varsayilan, format_func=lambda i: etiketler[i],
                         key=f"urun_{kaynak_kodu}")
urun, birim = str(secenekler["urun"].iloc[secim]), str(secenekler["birim"].iloc[secim])
seri = seriyi_getir(kaynak_kodu, urun, birim)
kaynak = kaynagi_getir(kaynak_kodu)
veri_son_gun = date.fromisoformat(kaynak["kaynak_guncelleme"]) if kaynak.get("kaynak_guncelleme") else None
kaynak_eski = veri_son_gun is not None and veri_son_gun < date.today() - timedelta(days=ESKI_VERI_GUN)
if kaynak_eski and veri_son_gun:
    st.warning(f"{il} verisi {tarih_metni(veri_son_gun)} tarihinde bitiyor; "
               "belediye bu veriyi artık güncellemiyor. Geçmiş fiyatlara bakmak için kullanın.")

# Son fiyat kartı
son = son_fiyat(seri)
if son:
    with st.container(border=True):
        st.caption(f"{tarih_metni(son['tarih'])} bülteni · {urun}")
        st.markdown(f"## {tl(son['ortalama'], 2)} / {birim}")
        st.caption(f"En düşük {tl(son['en_dusuk'], 2)} · En yüksek {tl(son['en_yuksek'], 2)}")
        if hesaplanmis:
            st.caption("Büyük rakam hesaplanmış orta değerdir: (en düşük + en yüksek) ÷ 2. "
                       "Bu hal ortalama fiyat vermiyor.")
        if son["degisim_yuzde"] is not None:
            d = son["degisim_yuzde"]
            yon = ":green[▲ arttı]" if d > 0 else (":red[▼ azaldı]" if d < 0 else "değişmedi")
            st.markdown(f"Bir hafta öncesine göre {yon} **%{abs(d):.1f}**".replace(".", ","))
        if not kaynak_eski and son["tarih"] < date.today() - timedelta(days=ESKI_VERI_GUN):
            st.caption("⚠️ Bu ürün son iki ayda halde işlem görmemiş; gösterilen fiyat eski.")

# Reel fiyat: TÜFE dosyası varsa "bugünün parasıyla" seçeneği
tufe = tufe_oku()
reel = tufe is not None and st.toggle("Bugünün parasıyla göster (enflasyondan arındırılmış)", key="reel")
y_baslik = f"TL / {birim}"


def grafik_serisi(s: pd.DataFrame) -> pd.DataFrame:
    """Grafikler için seri: reel seçiliyse TÜFE ile bugünün fiyat düzeyine çevrilir."""
    return reel_cevir(s, tufe)[0] if reel and tufe is not None else s


if reel and tufe is not None:
    ay_etiketi = reel_cevir(seri.head(1), tufe)[1]
    y_baslik = f"TL / {birim} ({ay_etiketi} fiyatlarıyla)"
    st.caption(f"Grafiklerdeki fiyatlar genel TÜFE ile {ay_etiketi} fiyat düzeyine çevrildi. "
               "Ürünün kendi fiyat değişimi genel enflasyondan farklı olabilir. Son TÜFE ayından sonraki "
               "günler son endeksle gösterilir.")

with st.container(border=True):
    aralik = st.segmented_control("Aralık", list(ARALIKLAR), default="1 ay", key="aralik") or "1 ay"
    gun_sayisi, siklik = ARALIKLAR[aralik]
    secili = topla(son_gunler(grafik_serisi(seri), gun_sayisi), siklik)
    st.plotly_chart(gecmis_grafigi(secili, y_baslik), width="stretch", config={"displayModeBar": False})
    aciklama = {None: "günlük", "W": "haftalık ortalama", "MS": "aylık ortalama"}[siklik]
    cizgi = "hesaplanmış orta değer, (en düşük + en yüksek) ÷ 2" if hesaplanmis else "ortalama fiyat"
    st.caption(f"Çizgi: {cizgi} ({aciklama}). Açık yeşil alan: en düşük–en yüksek fiyat aralığı.")

with st.expander("📊 Daha fazla: yılları ve ürünleri karşılaştır"):
    yillar_sekmesi, kiyas = st.tabs(["Yılları karşılaştır", "İki ürünü karşılaştır"])

    with yillar_sekmesi:
        mevcut_yillar = sorted(seri["tarih"].dt.year.unique().tolist(), reverse=True)
        yillar = st.multiselect("Yıllar (en fazla 3)", mevcut_yillar, default=mevcut_yillar[:3], max_selections=3)
        if not reel:
            st.caption("⚠️ Fiyatlar o yılın parasıyla yazılı. Enflasyon yüzünden eski yılların fiyatları düşük görünür; "
                       "doğrudan karşılaştırmayın" + (" — yukarıdaki 'Bugünün parasıyla göster' seçeneğini açın." if tufe is not None
                                             else "."))
        if yillar:
            aylik = aylik_ortalama(grafik_serisi(seri), yillar)
            cizgiler = [(str(y), pd.DataFrame(aylik.loc[aylik["yil"] == y]), "ay_adi", "ortalama")
                        for y in sorted(yillar, reverse=True)]
            sekil = cizgiler_grafigi(cizgiler, y_baslik)
            sekil.update_xaxes(categoryorder="array", categoryarray=AYLAR)
            st.plotly_chart(sekil, width="stretch", config={"displayModeBar": False})
            st.caption("Her çizgi bir yılın aylık ortalama fiyatı.")

    with kiyas:
        digerleri = [i for i in range(len(etiketler)) if i != secim]
        ikinci = st.selectbox("Karşılaştırılacak ürün", digerleri, format_func=lambda i: etiketler[i],
                              key=f"ikinci_urun_{kaynak_kodu}")
        if ikinci is None:
            st.info("Bu halde karşılaştırılacak başka ürün yok.")
        else:
            urun2, birim2 = str(secenekler["urun"].iloc[ikinci]), str(secenekler["birim"].iloc[ikinci])
            if birim2 != birim:
                st.info(f"Birimler farklı ({birim} ve {birim2}); bu iki ürün aynı grafikte karşılaştırılamaz.")
            else:
                seri2 = seriyi_getir(kaynak_kodu, urun2, birim2)
                cizgiler = [
                    (urun, topla(son_gunler(grafik_serisi(seri), 365), "W"), "tarih", "ortalama"),
                    (urun2, topla(son_gunler(grafik_serisi(seri2), 365), "W"), "tarih", "ortalama"),
                ]
                st.plotly_chart(cizgiler_grafigi(cizgiler, y_baslik), width="stretch",
                                config={"displayModeBar": False})
                st.caption("Son bir yıl, haftalık ortalama fiyat.")

# Devlet alım fiyatları (TMO, ÇAYKUR, TÜRKŞEKER)
with st.expander("🏛️ Devlet alım fiyatları (buğday, arpa, çay, fındık, pancar)"):
    devlet = devlet_fiyatlarini_oku()
    secilen = st.selectbox("Ürün", list(dict.fromkeys(devlet["urun"])), key="devlet_urun")
    tablo = devlet.loc[devlet["urun"].eq(secilen)].sort_values(by="yil", ascending=False)
    st.dataframe(
        tablo[["yil", "alim_fiyati", "destekli_fiyat", "birim", "kurum", "aciklama", "durum", "kaynak"]],
        hide_index=True, width="stretch",
        column_config={
            "yil": st.column_config.NumberColumn("Yıl", format="%d"), "alim_fiyati": "Alım fiyatı",
            "destekli_fiyat": "Destekle", "birim": "Birim", "kurum": "Kurum", "aciklama": "Not",
            "durum": "Durum", "kaynak": st.column_config.LinkColumn("Kaynak", display_text="aç"),
        },
    )
    st.caption("Fiyatlar o yılın parasıyla yazılıdır; eski yıllar enflasyon yüzünden düşük görünür.")

# Son bültenin tamamı
gun, bulten = bulteni_getir(kaynak_kodu)
if gun:
    with st.expander(f"Son bülten: {tarih_metni(pd.Timestamp(gun).date())} — bütün ürünler"):
        arama = st.text_input("Ürün ara", placeholder="ör. domates")
        if arama:
            bulten = bulten[bulten["urun"].str.lower().str.contains(arama.strip().lower(), regex=False)]
        st.dataframe(
            bulten, hide_index=True, width="stretch", height=360,
            column_config={
                "urun": "Ürün", "urun_turu": "Tür", "birim": "Birim",
                "en_dusuk": st.column_config.NumberColumn("En düşük", format="%.2f"),
                "en_yuksek": st.column_config.NumberColumn("En yüksek", format="%.2f"),
                "ortalama": st.column_config.NumberColumn("Orta değer (hesap)" if hesaplanmis else "Ortalama",
                                                          format="%.2f"),
            },
        )

# Kaynak
st.divider()
if kaynak:
    st.caption(
        f"**Kaynak:** [{kaynak['ad']}]({kaynak['adres']})  \n"
        f"**Lisans:** [{kaynak['lisans']}]({kaynak['lisans_adresi']}) — "
        "CC BY 4.0 kapsamında lisanslanan kamu sektörü bilgilerini içerir.  \n"
        "**Değişiklik:** okunamayan ya da hatalı satırlar alınmadı; aynı ürünün farklı yazılışları tek adda "
        "birleştirildi.  \n"
        f"**Kapsam:** {kaynak['kapsam']} · **Verinin son günü:** {kaynak['kaynak_guncelleme']} · "
        f"**Son indirme:** {str(kaynak['son_cekilme']).replace('T', ' ')}  \n"
        + ("**Orta değer:** kaynak ortalama fiyat vermiyor; gösterilen orta değer (en düşük + en yüksek) ÷ 2 "
           "olarak bizim hesabımızdır.  \n" if hesaplanmis else "")
        + ("**Enflasyon:** genel TÜFE — Kaynak: [TÜİK](https://veriportali.tuik.gov.tr/)  \n" if tufe is not None else "")
        + ("Grafikler bugünün fiyat düzeyindedir (genel TÜFE ile arındırıldı); son fiyat kartı ve bülten o günün parasıyladır."
           if reel else "Fiyatlar o günün parasıyla yazılıdır.")
    )
