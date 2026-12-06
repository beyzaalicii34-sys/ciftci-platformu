"""Zirai bildirim yönetimi (yalnız sizin bilgisayarınızda, CIFTCI_YONETICI=1 ile): yeni bildirim ekle, onayla, kaldır.

Kayıtlar veri/zirai_bildirimler.csv'ye yazılır; sitede görünmesi için /guvenli-kayit ile kaydedip yayına göndermek gerekir.
"""

from datetime import date, timedelta

import pandas as pd
import streamlit as st

from ortak import hava
from ortak import zirai_bildirimler as zb
from ortak.tasarim import ust_bant
from ortak.urun_adlari import anahtar

ust_bant("Bildirim yönetimi", "Yalnız sizin bilgisayarınızda görünür")

if not zb.yonetici_modu_acik():
    st.warning("Bu sayfa kapalı. Açmak için siteyi şöyle başlatın:  \n"
               "`$env:CIFTCI_YONETICI=\"1\"; streamlit run uygulama.py`")
    st.stop()

st.caption("Yalnız İl/İlçe Tarım ve Orman Müdürlüğünün resmî duyurusundan girin. Kaynak linki olmayan bildirim "
           "sitede gösterilmez. Yeni kayıt 'onay bekliyor' olarak başlar.")

# --- Yeni bildirim ---
konumlar = hava.konumlari_oku()
tablo, sorunlar = zb.bildirimleri_oku()
with st.container(border=True):
    st.markdown("**Yeni bildirim**")
    iller = sorted(konumlar["il"].unique().tolist(), key=anahtar)
    il = st.selectbox("İl", iller, key="yb_il")
    ilceler = ["(il geneli)"] + sorted(konumlar.loc[konumlar["il"].eq(il), "ilce"].tolist(), key=anahtar)
    ilce = st.selectbox("İlçe", ilceler, key=f"yb_ilce_{il}")
    with st.form("yeni_bildirim", clear_on_submit=True):
        urun = st.text_input("Ürün (ör. Elma)")
        zararli = st.text_input("Zararlı / hastalık / konu (ör. Elma içkurdu 1. döl)")
        islem = st.segmented_control("İşlem türü", zb.ISLEM_TURLERI, default="ilaçlama")
        baslangic = st.date_input("Başlangıç", value=date.today(), format="DD.MM.YYYY")
        bitis = st.date_input("Bitiş", value=date.today() + timedelta(days=7), format="DD.MM.YYYY")
        aciklama = st.text_area("Açıklama (duyurudaki metin, kısaca)")
        link = st.text_input("Kaynak linki (resmî duyuru adresi)", placeholder="https://...")
        ornek = st.checkbox("Bu bir ÖRNEK kayıttır (sitede gösterilmez)")
        if st.form_submit_button("Ekle", type="primary", width="stretch"):
            try:
                no = zb.bildirim_ekle({
                    "il": il, "ilce": "" if ilce == "(il geneli)" else ilce, "urun": urun, "zararli": zararli,
                    "islem_turu": islem or "", "baslangic": str(baslangic), "bitis": str(bitis),
                    "aciklama": ("ÖRNEK VERİ — " if ornek else "") + aciklama, "kaynak_linki": link,
                    "ornek": "evet" if ornek else "",
                })
                st.success(f"{no} numaralı bildirim 'onay bekliyor' olarak eklendi.")
                tablo, sorunlar = zb.bildirimleri_oku()
            except ValueError as hata:
                st.error(f"Eklenmedi: {hata}")

# --- Durum değiştir ---
with st.container(border=True):
    st.markdown("**Onayla / kaldır**")
    if tablo.empty:
        st.info("Henüz bildirim yok.")
    else:
        secenekler = {f"{k['no']} · {k['il']} {k['ilce']} · {k['urun']} · {k['zararli']} ({k['durum']})": k["no"]
                      for k in tablo.to_dict("records")}
        secim = st.selectbox("Bildirim", list(secenekler))
        yeni_durum = st.segmented_control("Yeni durum", zb.DURUMLAR, default=zb.YAYINDA)
        if st.button("Durumu kaydet", width="stretch") and secim and yeni_durum:
            zb.durum_degistir(int(secenekler[secim]), yeni_durum)
            st.success("Kaydedildi.")
            st.rerun()
        st.caption("Kayıt silinmez; 'kaldırıldı' durumundaki bildirim hiçbir yerde gösterilmez.")

for sorun in sorunlar:
    st.warning(f"Okunamayan satır — {sorun}")

gosterim = tablo.copy()
for sutun in ("baslangic", "bitis"):
    gosterim[sutun] = pd.to_datetime(gosterim[sutun]).dt.strftime("%d.%m.%Y")
st.dataframe(gosterim, hide_index=True, width="stretch")
