"""Ana sayfa: çiftçinin aklındaki sorular büyük düğmeler olarak (telefonda 2 sütun); her düğme ilgili sayfayı açar."""

import streamlit as st

from ortak.tasarim import ust_bant

# (düğme yazısı, açılacak sayfa, rehberde açılacak bölüm)
SORULAR = [
    ("💰 Bugün halde fiyat ne?", "sayfalar/hal_fiyatlari.py", None),
    ("🌦️ Don / sıcak var mı?", "sayfalar/hava.py", None),
    ("🧮 Kâr eder miyim?", "sayfalar/hesaplayici.py", None),
    ("📅 Bu ay ne ekilir?", "sayfalar/takvim.py", None),
    ("🌿 Ürünümde hastalık mı var?", "sayfalar/rehber.py", "Hastalık-zararlı"),
    ("⛔ İlacım yasaklı mı?", "sayfalar/rehber.py", "Yasaklı ilaç"),
    ("⛰️ Tarlam ne kadar eğimli?", "sayfalar/arazi.py", None),
]

ust_bant("Çiftçi Platformu", "Ücretsiz · üyelik yok")
st.markdown("#### Ne öğrenmek istiyorsunuz?")

sutunlar = st.columns(2)
for sira, (yazi, sayfa, bolum) in enumerate(SORULAR):
    with sutunlar[sira % 2]:
        if st.button(yazi, key=f"soru_{sira}", width="stretch", type="primary" if sira < 2 else "secondary"):
            if bolum:
                st.session_state["rehber_bolum"] = bolum
            st.switch_page(sayfa)
