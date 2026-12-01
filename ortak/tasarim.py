"""Sayfaların ortak görünüş parçaları: yeşil başlık bandı ve "etiket solda, tutar sağda" satırları.

Renkler .streamlit/config.toml'dan gelir; burada yalnızca Streamlit'in kendisi çizemediği parçalar var.
"""

from collections.abc import Sequence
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
