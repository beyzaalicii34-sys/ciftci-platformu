"""Sayfaların ortak görünüşü ("Çiftçi Asistanı" tasarımı): yeşil başlık bandı, kartlar, bölüm başlıkları, alt menü.

Renkler .streamlit/config.toml'dan gelir; burada yalnızca Streamlit'in kendisi çizemediği parçalar var.
Genel stil (genel_stil) uygulama.py'de her sayfadan önce bir kez eklenir.
"""

from collections.abc import Sequence
from html import escape

import streamlit as st

ANA_YESIL = "#2F6B2F"   # grafik çizgileri (renk körlüğü denetiminden geçti)
BANT_YESIL = "#1F5130"  # başlık bandı, büyük kart, düğmeler
VURGU_KIRMIZI = "#C62828"
SOLUK_YAZI = "#5B615A"

_CSS = f"""
<style>
[data-testid="stMainBlockContainer"] {{ padding-top:1rem; padding-bottom:6.5rem; }}
.cp-bant {{ background:{BANT_YESIL}; color:#fff; border-radius:6px 6px 0 0; padding:16px 16px 14px;
           border-bottom:3px solid {VURGU_KIRMIZI}; display:flex; align-items:center; gap:12px; }}
.cp-bant a.cp-geri {{ color:#fff; text-decoration:none; font-size:24px; line-height:1; padding:4px 6px 4px 0; }}
.cp-bant .cp-baslik {{ font-size:21px; font-weight:600; margin:0; line-height:1.25; }}
.cp-bant .cp-alt {{ font-size:13px; margin:2px 0 0; opacity:.85; }}
.cp-bolum {{ border-left:4px solid {BANT_YESIL}; padding-left:9px; font-size:17px; font-weight:600; margin:6px 0 2px; }}
.cp-rozet {{ display:inline-block; background:#FBF1DE; color:#8A5A10; font-size:12px; border-radius:4px;
            padding:1px 7px; font-weight:500; }}
.cp-simge {{ width:44px; height:44px; border-radius:6px; background:#E7EFE8; color:{BANT_YESIL};
            display:flex; align-items:center; justify-content:center; flex-shrink:0; }}
.cp-ms {{ font-family:'Material Symbols Rounded'; line-height:1; font-weight:400; font-style:normal;
          font-feature-settings:'liga'; }}
.cp-hizmet {{ background:#fff; border:1px solid #DEDED8; border-radius:6px; padding:12px; height:100%;
             box-sizing:border-box; position:relative; min-height:128px; }}
.cp-hizmet .cp-rozet {{ position:absolute; top:10px; right:10px; }}
.cp-hizmet b {{ display:block; font-size:16px; margin-top:10px; color:#202420; }}
.cp-hizmet small {{ display:block; font-size:13px; color:{SOLUK_YAZI}; line-height:1.3; margin-top:2px; }}
.cp-one {{ background:{BANT_YESIL}; color:#fff; border-radius:6px; padding:16px; display:flex; gap:14px; }}
.cp-one .cp-simge {{ background:rgba(255,255,255,.14); color:#fff; width:56px; height:56px; }}
.cp-one b {{ font-size:18px; }}
.cp-one p {{ margin:6px 0 0; font-size:14px; opacity:.9; line-height:1.45; }}
.cp-liste {{ background:#fff; border:1px solid #DEDED8; border-radius:6px; padding:4px 14px; }}
.cp-liste div {{ display:flex; gap:10px; padding:10px 0; border-bottom:1px solid #ECECE7; font-size:15px; }}
.cp-liste div:last-child {{ border-bottom:0; }}
.cp-liste span.cp-no {{ width:22px; height:22px; border-radius:50%; background:#E7EFE8; color:{BANT_YESIL};
                      font-size:12px; font-weight:600; display:flex; align-items:center; justify-content:center;
                      flex-shrink:0; }}
/* Hizmet kartları: telefonda da yan yana 2 tane */
.st-key-hizmetler {{ display:grid !important; grid-template-columns:1fr 1fr; gap:10px; }}
.st-key-hizmetler > div {{ width:auto !important; }}
/* Kartın tamamı tıklanır: görünmez bağlantı kartın üstünü kaplar */
[class*="st-key-kart_"] {{ position:relative; }}
/* Streamlit bağlantıyı kendi kutusuna koyuyor; kartı kaplaması gereken o kutu, iç katmanlar da tam boy olmalı */
[class*="st-key-kart_"] .stElementContainer:has([data-testid="stPageLink"]) {{
    position:absolute !important; inset:0; opacity:0; z-index:2; width:auto !important; }}
[class*="st-key-kart_"] [data-testid="stPageLink"], [class*="st-key-kart_"] [data-testid="stPageLink"] * {{ width:100% !important; height:100% !important; }}
/* Büyük yeşil düğme gibi görünen bağlantı */
.st-key-ana_dugme a {{ background:{BANT_YESIL}; justify-content:center; padding:12px; border-radius:6px; }}
.st-key-ana_dugme a, .st-key-ana_dugme a p, .st-key-ana_dugme a span {{ color:#fff !important; font-weight:600; }}
/* Bakım rehberi bilgi kartları: solda yeşil kenar (tasarımdaki gibi) */
[class*="st-key-bakim_"], [class*="st-key-bilgi_"] {{ border-left:4px solid {BANT_YESIL} !important;
    background:#fff; }}
/* Alt menü: ekranın altında sabit */
.st-key-alt_menu {{ position:fixed; bottom:0; left:0; right:0; z-index:1000; background:#fff;
                   border-top:1px solid #DEDED8; padding:4px 4px calc(4px + env(safe-area-inset-bottom));
                   justify-content:space-around; }}
.st-key-alt_menu > div {{ flex:1 1 0; min-width:0; width:auto !important; }}
.st-key-alt_menu a {{ flex-direction:column; gap:0; padding:6px 0 4px; border-top:3px solid transparent;
                     border-radius:0; justify-content:center; }}
.st-key-alt_menu a p {{ font-size:12px; color:{SOLUK_YAZI}; }}
.st-key-alt_menu a span {{ color:{SOLUK_YAZI}; }}
.st-key-alt_menu_aktif a {{ border-top-color:{BANT_YESIL}; }}
.st-key-alt_menu_aktif a p, .st-key-alt_menu_aktif a span {{ color:{BANT_YESIL} !important; font-weight:600; }}
.cp-satir {{ display:flex; justify-content:space-between; gap:12px; padding:9px 0;
            border-bottom:1px solid #ECECE7; font-size:15px; }}
.cp-satir:last-child {{ border-bottom:0; }}
.cp-satir .cp-deger {{ font-weight:500; white-space:nowrap; text-align:right; }}
.cp-satir.cp-girintili {{ padding-left:14px; color:#5B615A; font-size:14px; }}
</style>
"""

# Simgeler: Streamlit'in zaten yüklediği Material Symbols yazı tipi (st.html SVG çizimini siliyor).
_SIMGELER = {
    "kamera": "photo_camera", "kitap": "menu_book", "etiket": "sell", "bulut": "partly_cloudy_day",
    "hesap": "calculate", "takvim": "calendar_month", "yaprak": "eco", "yasak": "block", "dag": "landscape",
    "sohbet": "forum", "konum": "location_on", "zil": "notifications_active",
}


# Streamlit sayfayı tarayıcıya "İngilizce" diye tanıtıyor; Chrome da Türkçe yazıları "çevirip" simge adlarını
# bozuyor, sayfa geçişlerini kilitleyebiliyor. Sayfayı Türkçe ve "çevrilmesin" diye işaretler.
_TURKCE_SAYFA = """<script>
document.documentElement.lang = "tr";
document.documentElement.setAttribute("translate", "no");
if (!document.querySelector('meta[name="google"]')) {
  const m = document.createElement("meta"); m.name = "google"; m.content = "notranslate"; document.head.appendChild(m);
}
</script>"""


def genel_stil() -> None:
    """Ortak stil kurallarını sayfaya ekler (yer kaplamaz) ve sayfayı Türkçe olarak işaretler."""
    st.html(_CSS)
    st.html(_TURKCE_SAYFA, unsafe_allow_javascript=True)


def simge(ad: str, boyut: int = 24) -> str:
    """Material simgenin HTML kodu (ad: _SIMGELER anahtarı)."""
    return (f'<span class="cp-ms notranslate" translate="no" style="font-size:{boyut}px" aria-hidden="true">'
            f'{_SIMGELER[ad]}</span>')


def bolum_basligi(metin: str, ek: str = "") -> None:
    """Solunda yeşil çizgi olan bölüm başlığı; ek varsa soluk yazıyla yanına."""
    ek_html = f' <span style="font-weight:400;color:{SOLUK_YAZI};font-size:15px">· {escape(ek)}</span>' if ek else ""
    st.html(f'<div class="cp-bolum">{escape(metin)}{ek_html}</div>')


def rozet(metin: str = "Yakında") -> str:
    return f'<span class="cp-rozet">{escape(metin)}</span>'


AY_ADLARI = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
             "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]

# Grafik çizgileri için sabit sıra (dataviz doğrulayıcısından geçti: renk körlüğü ve kontrast).
SERI_RENKLERI = [ANA_YESIL, "#2F6FA8", "#B5651D"]


def tl(sayi: float, ondalik: int = 0) -> str:
    """Sayıyı Türkçe biçimde yazar: 1234567.5 → '1.234.568 TL'."""
    metin = f"{sayi:,.{ondalik}f}".replace(",", "#").replace(".", ",").replace("#", ".")
    return f"{metin} TL"


def tarih_metni(gun) -> str:
    """date → '30 Kasım 2026'."""
    return f"{gun.day} {AY_ADLARI[gun.month - 1]} {gun.year}"


def grafik_duzeni(sekil, y_baslik: str, yukseklik: int = 320):
    """Plotly grafiklerine ortak sade görünüş: şeffaf zemin, ince ızgara, Türkçe sayı biçimi, dokunmatik ipucu."""
    sekil.update_layout(
        height=yukseklik,
        margin=dict(l=0, r=8, t=8, b=0),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        separators=",.",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None),
        yaxis=dict(title=y_baslik, gridcolor="#ECECE7", zeroline=False),
        xaxis=dict(title=None, showgrid=False),
    )
    return sekil


def ust_bant_html(baslik: str, alt_yazi: str = "", geri: bool = True) -> str:
    """Yeşil başlık bandı; geri=True ise solda ana sayfaya dönen ← oku."""
    alt = f'<p class="cp-alt">{escape(alt_yazi)}</p>' if alt_yazi else ""
    ok = '<a class="cp-geri" href="./" target="_self" aria-label="Ana sayfaya dön">←</a>' if geri else ""
    return f'<div class="cp-bant">{ok}<div><p class="cp-baslik">{escape(baslik)}</p>{alt}</div></div>'


def ust_bant(baslik: str, alt_yazi: str = "", geri: bool = True) -> None:
    """Sayfanın en üstüne yeşil başlık bandı koyar."""
    st.html(_CSS + ust_bant_html(baslik, alt_yazi, geri))


Satir = tuple[str, str, bool] | tuple[str, str, bool, str]
_DURUM_RENGI = {"kar": "#245524", "zarar": "#B3261E"}


def ozet_satirlari_html(satirlar: Sequence[Satir]) -> str:
    """(etiket, değer, girintili_mi[, durum]) listesini "etiket solda, değer sağda" satırlarına çevirir.

    durum 'kar' ise değer yeşil, 'zarar' ise kırmızı yazılır (değerde +/− işareti de olmalı; renk tek başına anlam taşımaz).
    """
    parcalar = []
    for satir in satirlar:
        etiket, deger, girintili = satir[0], satir[1], satir[2]
        renk = _DURUM_RENGI.get(satir[3] if len(satir) > 3 else "", "")
        stil = f' style="color:{renk}"' if renk else ""
        parcalar.append(
            f'<div class="cp-satir{" cp-girintili" if girintili else ""}">'
            f'<span>{escape(etiket)}</span><span class="cp-deger"{stil}>{escape(deger)}</span></div>'
        )
    return _CSS + "".join(parcalar)


def isaretli_tl(sayi: float) -> str:
    """Kâr/zarar için işaretli TL: +12.345 TL ya da −3.200 TL."""
    return ("+" if sayi >= 0 else "−") + tl(abs(sayi))


def ozet_satirlari(satirlar: Sequence[Satir]) -> None:
    """Özet satırlarını sayfaya çizer."""
    st.html(ozet_satirlari_html(satirlar))
