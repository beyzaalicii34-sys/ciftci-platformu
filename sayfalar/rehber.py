"""Hastalık-zararlı rehberi (fotoğrafsız): ürün seç → hastalık ve zararlılar; belirtiler, önlemler, ne zaman uzmana.

İçerik: veri/rehber/*.md (proje sahibi yazar). İlaç adı ve dozu verilmez.
"""

import streamlit as st

from ortak import rehber, yasakli_aktif
from ortak.tasarim import ust_bant

ILAC_UYARISI = ("Bu rehberde **ilaç adı ve dozu verilmez.** İlaçlı mücadele gerekiyorsa ruhsatlı bir ürün için "
                "**ziraat mühendisine veya bayiye danışın.**")


def yasakli_bolumu() -> None:
    """Aktif madde yasaklı mı? — marka adı, öneri ve doz yok; yalnız Bakanlık listesi."""
    st.markdown("İlacın etiketindeki **aktif madde** adını yazın (ör. *asefat*, *endosülfan*).")
    sorgu = st.text_input("Aktif madde", placeholder="ör. asefat", key="yasakli_sorgu")
    if sorgu.strip():
        bulunan, oneriler = yasakli_aktif.ara(yasakli_aktif.oku(), sorgu)
        if not bulunan.empty:
            for _, s in bulunan.iterrows():
                with st.container(border=True):
                    st.error(f"**{s['aktif_madde']}** yasaklı listede.")
                    st.markdown(f"- İthalatın bittiği tarih: {s['ithalat_sonu'] or '—'}\n"
                                f"- İmalatın bittiği tarih: {s['imalat_sonu'] or '—'}\n"
                                f"- **Kullanımın bittiği tarih: {s['kullanim_sonu'] or '—'}**")
        elif oneriler:
            st.info("Tam eşleşme yok. Bunu mu demek istediniz: " + ", ".join(f"**{o}**" for o in oneriler))
        else:
            st.success("Bu ad yasaklı listede bulunamadı. Bu, ürünün ruhsatlı olduğu anlamına gelmez — "
                       "aşağıdaki Bakanlık veri tabanından kontrol edin.")
    with st.container(border=True):
        st.markdown(f"**İlacınız ruhsatlı mı?** Bakanlığın [Bitki Koruma Ürünleri Veri Tabanı]({yasakli_aktif.BKU_ADRESI}) "
                    f"ya da mobil uygulaması ([Android]({yasakli_aktif.ANDROID_ADRESI}), "
                    f"[iPhone]({yasakli_aktif.IOS_ADRESI})) üzerinden ürün adı, bitki veya zararlıya göre arayın.")
    st.caption(f"Kaynak: [{yasakli_aktif.KAYNAK_ADI}]({yasakli_aktif.KAYNAK_ADRESI}) · "
               f"liste tarihi {yasakli_aktif.DOSYA_TARIHI}. Tarihler Bakanlık dosyasında yazıldığı gibidir.")


ust_bant("Hastalık ve zararlı rehberi", "Belirtiler, önlemler ve ne zaman uzmana gidilmeli")
sekme_rehber, sekme_yasakli = st.tabs(["Hastalık-zararlı", "Yasaklı madde"])
with sekme_yasakli:
    yasakli_bolumu()
with sekme_rehber:

    dosyalar = rehber.urun_dosyalari()
    if not dosyalar:
        st.info("Rehber içeriği henüz yazılmadı (veri/rehber/).")
        st.stop()

    with st.container(border=True):
        urun = st.selectbox("Ürün", list(dosyalar))
        arama = st.text_input("Hastalık / zararlı ara", placeholder="ör. mildiyö")

    _, kayitlar, hatalar = rehber.rehberi_oku(dosyalar[urun])
    if arama.strip():
        aranan = arama.strip().lower()
        kayitlar = [k for k in kayitlar if aranan in k["ad"].lower() or aranan in k["tur"].lower()]

    st.warning(ILAC_UYARISI)

    if not kayitlar:
        st.markdown("Aramaya uyan kayıt yok." if arama.strip() else f"{urun} için henüz kayıt yok.")

    for kayit in kayitlar:
        simge = rehber.tur_simgesi(kayit["tur"])
        baslik = f"{simge} {kayit['ad']}" + (f" · {kayit['tur']}" if kayit["tur"] else "")
        with st.expander(baslik):
            dozlar = rehber.kayit_dozlari(kayit)
            if dozlar:
                st.error("Bu kayıtta doz gibi görünen bir ifade var: " + ", ".join(f"“{d}”" for d in dozlar)
                         + ". Rehberde doz yazılmamalı.")
            for bolum in rehber.BOLUMLER:
                icerik = kayit["bolumler"].get(bolum, "")
                if bolum not in rehber.ZORUNLU_BOLUMLER and rehber.bos_mu(icerik):
                    continue  # isteğe bağlı bölüm boşsa hiç gösterme
                st.markdown(f"**{bolum}**")
                if rehber.bos_mu(icerik):
                    st.caption("Henüz yazılmadı.")
                else:
                    st.markdown(icerik)
            st.caption(f"Kaynak: {kayit['kaynak'] if kayit['kaynak'] and not rehber.bos_mu(kayit['kaynak']) else '—'}")

    if hatalar:
        with st.expander(f"Okunamayan bölümler ({len(hatalar)})"):
            for hata in hatalar:
                st.caption(f"⚠️ {hata}")

    st.divider()
    st.caption("Genel bilgidir; teşhis yerine geçmez. Belirtiler başka sorunlarla karışabilir, "
               "emin değilseniz ziraat mühendisine danışın.")
