"""Yakın bayiler: il/ilçe seç → harita araması bağlantıları + OpenStreetMap'te kayıtlı ziraat bayisi/fidanlık listesi."""

import streamlit as st

from ortak import bayiler, hava
from ortak.ag import kibar_get, windows_sertifikalarini_kullan
from ortak.tasarim import bolum_basligi, ust_bant
from ortak.urun_adlari import anahtar

BASLANGIC_ILI = "İzmir"
ARAMALAR = [("Ziraat bayisi", ":material/storefront:"), ("Fidanlık", ":material/park:"),
            ("Tarım ilaçları", ":material/science:"), ("Tarım Kredi Kooperatifi", ":material/agriculture:")]


@st.cache_data(ttl=86400, show_spinner="Haritada aranıyor…")
def kayitli_bayiler(enlem: float, boylam: float) -> list[dict]:
    """Günde bir kez sorulur (OpenStreetMap sunucusunu yormamak için)."""
    windows_sertifikalarini_kullan()
    son_hata: Exception = RuntimeError("sunucu yok")
    for adres in bayiler.sorgu_adresleri(enlem, boylam):
        try:
            cevap = kibar_get(adres)
            cevap.raise_for_status()
            return bayiler.bayileri_coz(cevap.json(), enlem, boylam)
        except Exception as hata:  # sunucu dolu ya da kapalı: sıradakini dene
            son_hata = hata
    raise son_hata


ust_bant("Yakın bayiler", "Ziraat bayisi, fidanlık ve seralar")

try:
    konumlar = hava.konumlari_oku()
except FileNotFoundError:
    st.info("İl ve ilçe listesi henüz hazırlanmadı (veri/konumlar.csv).")
    st.stop()

with st.container(border=True):
    iller = sorted(konumlar["il"].unique().tolist(), key=anahtar)
    onceki = st.session_state.get("secili_il", BASLANGIC_ILI)
    il = str(st.selectbox("İl", iller, index=iller.index(onceki) if onceki in iller else 0))
    st.session_state["secili_il"] = il
    ilceler = konumlar.loc[konumlar["il"].eq(il)]
    ilce = str(st.selectbox("İlçe", sorted(ilceler["ilce"].tolist(), key=anahtar), key=f"bayi_ilce_{il}"))
konum = ilceler.loc[ilceler["ilce"].eq(ilce)].iloc[0]

# --- Haritada ara (her yerde çalışır) ---
bolum_basligi("Haritada ara", f"{ilce} / {il}")
for arama, simge_adi in ARAMALAR:
    st.link_button(f"{arama} ara", bayiler.harita_arama_adresi(arama, ilce, il), icon=simge_adi, width="stretch")
st.caption("Düğmeler Google Haritalar'ı açar; telefon, yol tarifi ve yorumlar oradadır.")

# --- OpenStreetMap'te kayıtlı olanlar ---
bolum_basligi("Haritada kayıtlı olanlar", f"{bayiler.YARICAP_KM} km çevre")
try:
    liste = kayitli_bayiler(float(konum["enlem"]), float(konum["boylam"]))
except Exception:  # sunucu meşgul ya da bağlantı yok: sayfa yine çalışsın
    liste = None
    st.warning("Harita sunucusu şu an cevap vermiyor. Biraz sonra yeniden deneyin; yukarıdaki düğmeler çalışır.")

if liste == []:
    st.info(f"{ilce} çevresinde OpenStreetMap'te kayıtlı bayi yok. Yukarıdaki düğmelerle arayın.")
for bayi in liste or []:
    with st.container(border=True):
        st.markdown(f"**{bayi['ad']}**  \n{bayi['tur']} · {str(bayi['uzaklik_km']).replace('.', ',')} km")
        if bayi["adres"]:
            st.caption(bayi["adres"])
        if bayi["telefon"]:
            st.markdown(f"📞 [{bayi['telefon']}](tel:{bayi['telefon'].replace(' ', '')})")
        st.markdown(f"[Haritada gör]({bayi['harita']})")

st.caption(f"Uzaklık ilçe merkezinden kuş uçuşudur. Kayıtlı bayi listesi: © [OpenStreetMap katkıcıları]"
           f"({bayiler.OSM_LISANS}) (ODbL). Türkiye'de haritaya işlenmiş bayi sayısı azdır; liste eksiktir. "
           "Konumunuz kaydedilmez.")
