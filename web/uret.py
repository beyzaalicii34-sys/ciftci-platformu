"""Klasik (düz HTML) web sitesini üretir: veri/rehber/*.md → web/cikti/ içinde sayfalar.

Çalıştırma: python -m web.uret   → sonra web/cikti/index.html tarayıcıda açılır.
Yalnızca kaynağı belli kayıtlar yayımlanır; doz gibi görünen ifade içeren kayıt atlanır.
"""

import html
import re
import shutil
from pathlib import Path

from ortak import rehber
from ortak.veri_okuma import kaynakli_mi

KOK = Path(__file__).resolve().parent
CIKTI = KOK / "cikti"
SITE_ADI = "Çiftçi Asistanı"  # geçici ad; yeni ad seçilince yalnızca burası değişir
_BAGLANTI = re.compile(r"(https?://[^\s<>\"')]+)")
_KALIN = re.compile(r"\*\*(.+?)\*\*")


def satir_ici(metin: str) -> str:
    """Tek satırı güvenli HTML'e çevirir: kaçış, **kalın**, bağlantılar."""
    guvenli = html.escape(metin, quote=False)
    guvenli = _KALIN.sub(r"<strong>\1</strong>", guvenli)
    return _BAGLANTI.sub(r'<a href="\1" rel="noopener">\1</a>', guvenli)


def md_html(metin: str) -> str:
    """Rehberdeki basit Markdown'u (paragraf ve '- ' listeleri) HTML'e çevirir."""
    parcalar, liste = [], []
    for satir in metin.splitlines() + [""]:
        temiz = satir.strip()
        if temiz.startswith("- "):
            liste.append(f"<li>{satir_ici(temiz[2:])}</li>")
            continue
        if liste:
            parcalar.append("<ul>" + "".join(liste) + "</ul>")
            liste = []
        if temiz:
            parcalar.append(f"<p>{satir_ici(temiz)}</p>")
    return "\n".join(parcalar)


def sayfa(baslik: str, aciklama: str, govde: str, kok_yolu: str = "") -> str:
    """Bütün sayfaların ortak iskeleti (telefona uygun, Google'ın okuyabileceği düz HTML)."""
    tam_baslik = baslik if baslik == SITE_ADI else f"{baslik} | {SITE_ADI}"
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(tam_baslik)}</title>
<meta name="description" content="{html.escape(aciklama)}">
<link rel="stylesheet" href="{kok_yolu}stil.css">
</head>
<body>
<header><a class="logo" href="{kok_yolu}index.html">🌾 {html.escape(SITE_ADI)}</a></header>
<main>
{govde}
</main>
<footer>
<p>Ücretsiz çiftçi sitesi. Bilgiler T.C. Tarım ve Orman Bakanlığı yayınlarından alınmıştır; her kaydın altında kaynağı yazar.</p>
<p>İlaç adı ve dozu verilmez. İlaçlı mücadele için ziraat mühendisine, il/ilçe tarım müdürlüğüne ya da bayiye danışın.</p>
</footer>
</body>
</html>
"""


def yayimlanacak_kayitlar(kayitlar: list[dict]) -> list[dict]:
    """Kaynağı belli ve doz içermeyen kayıtlar."""
    return [k for k in kayitlar if kaynakli_mi(k["kaynak"]) and not rehber.kayit_dozlari(k)]


def kayit_html(kayit: dict) -> str:
    """Bir hastalık/zararlı kaydı: açılır-kapanır kutu."""
    bolumler = "".join(
        f"<h3>{html.escape(ad)}</h3>\n{md_html(icerik)}"
        for ad, icerik in kayit["bolumler"].items() if not rehber.bos_mu(icerik))
    return (f'<details class="kayit"><summary>{rehber.tur_simgesi(kayit["tur"])} {html.escape(kayit["ad"])}'
            f'<span class="tur">{html.escape(kayit["tur"])}</span></summary>\n{bolumler}\n'
            f'<p class="kaynak">Kaynak: {satir_ici(kayit["kaynak"])}</p></details>')


def urun_sayfasi(urun: str, kayitlar: list[dict]) -> str:
    govde = (f'<p><a href="index.html">← Bütün ürünler</a></p>\n<h1>{html.escape(urun)} hastalık ve zararlıları</h1>\n'
             f'<p class="not">Başlığa dokunun, ayrıntı açılır. İlaç adı ve dozu verilmez; ilaçlı mücadele için '
             f'ziraat mühendisine danışın.</p>\n' + "\n".join(kayit_html(k) for k in kayitlar))
    aciklama = f"{urun} hastalık ve zararlıları: belirtiler, kültürel önlemler, ne zaman uzmana gidilmeli. Bakanlık kaynaklı."
    return sayfa(f"{urun} hastalık ve zararlıları", aciklama, govde, "../")


def rehber_uret(hedef: Path) -> list[tuple[str, str, int]]:
    """Ürün sayfalarını yazar; (ürün, dosya adı, kayıt sayısı) listesi döner."""
    (hedef / "rehber").mkdir(parents=True, exist_ok=True)
    liste = []
    for urun, yol in rehber.urun_dosyalari().items():
        kayitlar = yayimlanacak_kayitlar(rehber.rehberi_oku(yol)[1])
        if kayitlar:
            dosya = f"{yol.stem}.html"
            (hedef / "rehber" / dosya).write_text(urun_sayfasi(urun, kayitlar), encoding="utf-8")
            liste.append((urun, dosya, len(kayitlar)))
    return liste


def rehber_dizini(liste: list[tuple[str, str, int]]) -> str:
    kartlar = "\n".join(f'<li><a class="kart" href="{d}">{html.escape(u)}<span>{n} kayıt</span></a></li>'
                        for u, d, n in liste)
    govde = f'<h1>Hastalık ve zararlı rehberi</h1>\n<p>Ürününüzü seçin.</p>\n<ul class="kartlar">{kartlar}</ul>'
    return sayfa("Hastalık ve zararlı rehberi", "Ürün ürün hastalık ve zararlılar, belirtileri ve önlemleri.", govde, "../")


def ana_sayfa() -> str:
    govde = ("<h1>Çiftçiye ücretsiz bilgi</h1>\n<p>Hastalık ve zararlıları tanıyın, önlemleri öğrenin. "
             "Bütün bilgiler Tarım ve Orman Bakanlığı yayınlarından.</p>\n"
             '<ul class="kartlar"><li><a class="kart" href="rehber/index.html">🍄 Hastalık ve zararlı rehberi'
             "<span>Ürün seçin, belirtilere bakın</span></a></li></ul>")
    return sayfa(SITE_ADI, "Çiftçiler için ücretsiz hastalık-zararlı rehberi. Bakanlık kaynaklı bilgiler.", govde)


def uret(hedef: Path = CIKTI) -> list[tuple[str, str, int]]:
    """Bütün siteyi baştan üretir."""
    if hedef.exists():
        shutil.rmtree(hedef)
    hedef.mkdir(parents=True)
    shutil.copy(KOK / "stil.css", hedef / "stil.css")
    liste = rehber_uret(hedef)
    (hedef / "rehber" / "index.html").write_text(rehber_dizini(liste), encoding="utf-8")
    (hedef / "index.html").write_text(ana_sayfa(), encoding="utf-8")
    return liste


if __name__ == "__main__":
    for urun, _, sayi in uret():
        print(f"{urun}: {sayi} kayıt")
    print(f"Hazır: {CIKTI / 'index.html'}")
