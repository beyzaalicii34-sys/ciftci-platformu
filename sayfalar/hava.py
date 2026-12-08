"""Hava ve akıllı tarım takvimi: il/ilçe ve ürün seç → yapılacaklar kartları (resmî bildirim + hava),
7 günlük ilaçlama/gübreleme şeridi, don ve aşırı sıcak uyarıları, günlük tahmin listesi ve sıcaklık grafiği.

Veri: Open-Meteo (CC BY 4.0; ücretsiz sürüm yalnız ticari olmayan kullanım). Konumlar: veri/konumlar.csv (GeoNames).
Kurallar: ortak/tarim_kurallari.py (eşikler veri/tarim_esikleri.csv). Bildirimler: veri/zirai_bildirimler.csv.
"""

from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

from ortak import hava
from ortak import paylas
from ortak.anlik_bildirim import BILDIRIM_SAYFASI
from ortak import tarim_kurallari as tk
from ortak import zirai_bildirimler as zb
from ortak.tasarim import SERI_RENKLERI, grafik_duzeni, ozet_satirlari, ust_bant
from ortak.urun_adlari import anahtar

BASLANGIC_ILI = "İzmir"
URUN_DOSYASI = hava.KONUM_DOSYASI.parent / "urunler.csv"
DURUM_SIMGESI = {tk.UYGUN: "✅", tk.RISKLI: "⚠️", tk.UYGUN_DEGIL: "⛔"}
ONCELIK_KUTUSU = {tk.ACIL: st.error, tk.BU_HAFTA: st.warning, tk.BILGI: st.info}
ONCELIK_ETIKETI = {tk.ACIL: "🔴 Acil", tk.BU_HAFTA: "🟡 Bu hafta", tk.BILGI: "🔵 Bilgi"}


@st.cache_data(ttl=3600, show_spinner="Tahmin alınıyor…")
def tahmini_getir(enlem: float, boylam: float, gun_sayisi: int) -> tuple[dict, str]:
    """Aynı ilçe için 1 saat boyunca yeniden sormaz (günlük istek sınırının çok altında kalır)."""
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


def urun_listesi(bildirimler) -> list[str]:
    """Hesaplayıcı ürünleri + bildirimlerde geçen ürünler, Türkçe sıralı."""
    try:
        urunler = set(pd.read_csv(URUN_DOSYASI, encoding="utf-8")["urun"])
    except (FileNotFoundError, KeyError):
        urunler = set()
    return sorted(urunler | set(bildirimler["urun"]), key=anahtar)


def oneri_karti(oneri: dict, etiket: str = "", yer: str = "") -> None:
    """Önceliğe göre renkli kutu: başlık, öneri metni, kaçınılacak günler, gerekçe, kaynak, bilgilendirme notu.
    Yayındaki kartta (etiketsiz) "WhatsApp'ta paylaş" düğmesi de olur; ÖRNEK / onay bekleyen paylaşılmaz."""
    with st.container(border=True):
        ONCELIK_KUTUSU[oneri["oncelik"]](f"**{ONCELIK_ETIKETI[oneri['oncelik']]} · {etiket}{oneri['baslik']}**  \n"
                                         f"{oneri['metin']}")
        if oneri["kacinilacak"]:
            st.markdown("**Kaçının:** " + ", ".join(oneri["kacinilacak"]))
        if oneri["gerekce"]:
            st.caption("Neden: " + oneri["gerekce"])
        if oneri["kaynak_linki"]:
            st.markdown(f"[Resmî duyuruyu aç]({oneri['kaynak_linki']})")
        st.caption(tk.UYARI_NOTU)
        if not etiket:
            paylas_dugmesi(paylas.paylasim_metni(yer, oneri["baslik"], oneri["metin"], oneri["kaynak_linki"]))


def paylas_dugmesi(metin: str) -> None:
    st.link_button("📲 WhatsApp'ta paylaş", paylas.whatsapp_linki(metin), width="stretch")


def durum_metni(durum: str) -> str:
    return f"{DURUM_SIMGESI[durum]} {durum}"


ust_bant("Hava ve tarım takvimi", "İlaçlama, gübreleme zamanı ve don uyarısı")
st.link_button("🔔 Uyarılar her sabah telefonuma gelsin", BILDIRIM_SAYFASI, type="primary", width="stretch")
yonetici = zb.yonetici_modu_acik()
bildirim_tablosu, bildirim_sorunlari = zb.bildirimleri_oku()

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
    urunler = st.multiselect("Ürünleriniz (isteğe bağlı)", urun_listesi(bildirim_tablosu), key="urunler",
                             placeholder="Ürün seçin ya da yazın")

konum = ilceler.loc[ilceler["ilce"].eq(ilce)].iloc[0]
try:
    ham, alinma_zamani = tahmini_getir(float(konum["enlem"]), float(konum["boylam"]), gun_sayisi)
except requests.RequestException:
    st.error("Hava tahmini şu an alınamadı. Biraz sonra yeniden deneyin.")
    st.stop()

tahmin = hava.tahmini_oku(ham)
uyarilar = hava.uyarilari_bul(tahmin, hava.esikleri_oku())
simdi = hava.yerel_simdi(ham)
esik = tk.esikleri_oku()
saatlik_d = tk.saatlik_ilac_durumu(hava.saatlik_oku(ham), esik)
ozet = tk.gunluk_ozet(tahmin, saatlik_d, esik)
bildirimler = zb.ilgili_bildirimler(bildirim_tablosu, il, ilce, urunler, simdi.date(), gun_sayisi, tumu=yonetici)

# --- Yapılacaklar ---
st.caption(f"{ilce} / {il} · önümüzdeki {gun_sayisi} gün")
st.markdown("**Bugün ve bu hafta yapmanız gerekenler**")
oneriler = [(tk.bildirim_onerisi(b, ozet, saatlik_d, simdi, esik),
             "[ÖRNEK] " if zb.ornek_mi(b) else "" if zb.yayinlanabilir_mi(b) else "[ONAY BEKLİYOR] ")
            for b in bildirimler]
don = tk.don_onerisi(tahmin, simdi, esik)
if don:
    oneriler.append((don, ""))
for oneri, etiket in sorted(oneriler, key=lambda o: tk.ONCELIK_SIRASI[o[0]["oncelik"]]):
    oneri_karti(oneri, etiket, f"{ilce} / {il}")
if not bildirimler:
    kapsam = f" ({', '.join(urunler)})" if urunler else ""
    st.info(f"{ilce} / {il}{kapsam} için şu an girilmiş resmî zirai bildirim yok. "
            "İl/İlçe Tarım ve Orman Müdürlüğünün tahmin ve erken uyarı duyurularını da takip edin.")

# --- 7 günlük şerit ---
st.caption("7 günlük ilaçlama ve gübreleme uygunluğu")
ilk_hafta = ozet.head(7).to_dict("records")
with st.container(border=True):
    ozet_satirlari([(hava.gun_etiketi(g["tarih"]),
                     f"İlaç {durum_metni(g['ilac_durum'])} · Gübre {durum_metni(g['gubre_durum'])}", False)
                    for g in ilk_hafta])
    with st.expander("Nedenleri göster"):
        for g in ilk_hafta:
            nedenler = [f"ilaç: {g['ilac_neden']}" if g["ilac_neden"] else "",
                        f"gübre: {g['gubre_neden']}" if g["gubre_neden"] else ""]
            st.markdown(f"**{hava.gun_etiketi(g['tarih'], uzun=True)}** — " + " · ".join(n for n in nedenler if n))
    st.caption("✅ uygun · ⚠️ riskli · ⛔ uygun değil. Eşikler henüz resmî kaynakla doğrulanmadı; "
               "ilaç etiketindeki koşullar önceliklidir.")

# --- Aktif resmî bildirimler ---
if bildirimler:
    st.caption("Aktif zirai bildirimler")
    with st.container(border=True):
        for b in bildirimler:
            tarih = f"{hava.gun_etiketi(b['baslangic'])} – {hava.gun_etiketi(b['bitis'])}"
            link = f" · [Kaynak]({b['kaynak_linki']})" if b["kaynak_linki"] else ""
            yer = b["ilce"] or "il geneli"
            st.markdown(f"**{b['urun']} · {b['zararli']}** ({b['islem_turu']}, {yer})  \n"
                        f"{tarih}{link}  \n{b['aciklama']}")
if yonetici:
    st.page_link("sayfalar/bildirim_yonetimi.py", label="Bildirim yönetimi (yalnız sizde görünür)",
                 icon=":material/admin_panel_settings:")
    for sorun in bildirim_sorunlari:
        st.warning(f"veri/zirai_bildirimler.csv — {sorun}")

# --- Uyarılar (önceki hava görünümü) ---
st.caption("Don ve sıcak uyarıları")
with st.container(border=True):
    if uyarilar:
        st.markdown("**Uyarılar**")
        for uyari in uyarilar:
            st.markdown(hava.uyari_metni(uyari))
        paylas_dugmesi(paylas.paylasim_metni(f"{ilce} / {il}", "Hava uyarısı",
                                             "\n".join(hava.uyari_metni(u) for u in uyarilar)))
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
    "**Konumlar:** [GeoNames](https://www.geonames.org/) (CC BY 4.0) · "
    "**Zirai bildirimler:** İl/İlçe Tarım ve Orman Müdürlüklerinin duyuruları (her bildirimde kaynak linki); "
    "ilaçlama/gübreleme uygunluğu bu verilerden kural tabanlı bizim hesabımızdır  \n"
    f"Tahmin {alinma_zamani} itibarıyla alındı. İlçe merkezi için hesaplanır; tarlanızdaki değer farklı olabilir. "
    "Tahmindir, kesin değildir."
)
