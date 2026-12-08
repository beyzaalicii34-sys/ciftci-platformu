"""WhatsApp'ta paylaş: uyarı metnini hazır yazılmış olarak WhatsApp'ta açan bağlantı (wa.me).

Ücretsizdir, hiçbir bilgi bize gelmez: çiftçi mesajı kendi seçtiği kişiye/gruba kendisi gönderir.
"""

from urllib.parse import quote

from ortak.anlik_bildirim import SITE_ADRESI

WHATSAPP = "https://wa.me/?text="


def whatsapp_linki(metin: str) -> str:
    return WHATSAPP + quote(metin, safe="")


def paylasim_metni(yer: str, baslik: str, govde: str, kaynak: str = "") -> str:
    """'Bornova / İzmir — Elma · İçkurdu — ilaçlama\n...\nResmî duyuru: ...\nAyrıntı: <site>'"""
    satirlar = [f"{yer} — {baslik}".strip(" —"), govde.strip()]
    if kaynak:
        satirlar.append(f"Resmî duyuru: {kaynak}")
    satirlar.append(f"Ayrıntı: {SITE_ADRESI}")
    return "\n".join(s for s in satirlar if s)
