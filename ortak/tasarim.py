"""Sayfaların ortak görünüş parçaları: yeşil başlık bandı ve "etiket solda, tutar sağda" satırları.

Renkler .streamlit/config.toml'dan gelir; burada yalnızca Streamlit'in kendisi çizemediği parçalar var.
"""

from html import escape

import streamlit as st

ANA_YESIL = "#2F6B2F"

_CSS = f"""
<style>
.cp-bant {{ background:{ANA_YESIL}; color:#fff; border-radius:6px; padding:14px 16px; }}
.cp-bant .cp-baslik {{ font-size:20px; font-weight:500; margin:0; line-height:1.3; }}
.cp-bant .cp-alt {{ font-size:13px; margin:2px 0 0; opacity:.85; }}
.cp-satir {{ display:flex; justify-content:space-between; gap:12px; padding:9px 0;
            border-bottom:1px solid #ECECE7; font-size:15px; }}
.cp-satir:last-child {{ border-bottom:0; }}
.cp-satir .cp-deger {{ font-weight:500; white-space:nowrap; text-align:right; }}
.cp-satir.cp-girintili {{ padding-left:14px; color:#5B615A; font-size:14px; }}
</style>
"""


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


def ust_bant(baslik: str, alt_yazi: str = "") -> None:
    """Sayfanın en üstüne yeşil başlık bandı koyar."""
    alt = f'<p class="cp-alt">{escape(alt_yazi)}</p>' if alt_yazi else ""
    st.html(f'{_CSS}<div class="cp-bant"><p class="cp-baslik">{escape(baslik)}</p>{alt}</div>')


def ozet_satirlari_html(satirlar: list[tuple[str, str, bool]]) -> str:
    """(etiket, değer, girintili_mi) listesini "etiket solda, değer sağda" satırlarına çevirir."""
    parcalar = [
        f'<div class="cp-satir{" cp-girintili" if girintili else ""}">'
        f'<span>{escape(etiket)}</span><span class="cp-deger">{escape(deger)}</span></div>'
        for etiket, deger, girintili in satirlar
    ]
    return _CSS + "".join(parcalar)


def ozet_satirlari(satirlar: list[tuple[str, str, bool]]) -> None:
    """Özet satırlarını sayfaya çizer."""
    st.html(ozet_satirlari_html(satirlar))
