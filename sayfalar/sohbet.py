"""Çiftçi sohbeti: bölge ve ürün gruplarına (WhatsApp/Telegram) katılma bağlantıları ve grup kuralları."""

import streamlit as st

from ortak import sohbet
from ortak.tasarim import bolum_basligi, ust_bant

KURALLAR = [
    "Telefon numaranızı, adresinizi, T.C. kimlik numaranızı gruba yazmayın.",
    "İlaç adı ve dozunu gruptan değil, ziraat mühendisinden ya da il/ilçe tarım müdürlüğünden öğrenin.",
    "Saygılı olun; reklam, siyaset ve kişiye hakaret yasak.",
    "Gruptaki bilgiler çiftçi tecrübesidir; uzman görüşü yerine geçmez.",
]
TUR_BASLIKLARI = {"Genel": "Herkes için", "Bölge": "Bölgenizin grubu", "Ürün": "Ürününüzün grubu"}

ust_bant("Çiftçi sohbeti", "Sor, cevapla, tecrübe paylaş")

st.write("Sohbet, WhatsApp ve Telegram gruplarında oluyor. Size uyan gruba dokunun, uygulama açılır.")
with st.expander("Grup kuralları", icon=":material/gavel:"):
    st.markdown("\n".join(f"- {k}" for k in KURALLAR))
st.caption("Bu site sizden ad, telefon ya da konum almaz. Gruba katıldığınızda numaranız grup üyelerine görünür.")

gruplar = sohbet.gruplari_oku()
if not sohbet.acik_grup_var_mi(gruplar):
    st.info("Gruplar yakında açılıyor. Hazır olunca buradan katılabileceksiniz.", icon=":material/schedule:")

for tur in sohbet.TUR_SIRASI:
    turdekiler = [g for g in gruplar if g["tur"] == tur]
    if not turdekiler:
        continue
    bolum_basligi(TUR_BASLIKLARI[tur])
    for grup in turdekiler:
        with st.container(border=True):
            st.markdown(f"**{grup['konu']}**  \n{grup['aciklama']}")
            if not (grup["whatsapp"] or grup["telegram"]):
                st.caption("Yakında")
                continue
            sol, sag = st.columns(2)
            if grup["whatsapp"]:
                sol.link_button("WhatsApp", grup["whatsapp"], icon=":material/chat:", width="stretch")
            if grup["telegram"]:
                sag.link_button("Telegram", grup["telegram"], icon=":material/send:", width="stretch")
