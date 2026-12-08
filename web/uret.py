"""Klasik (düz HTML) web sitesini üretir: veri/rehber/*.md → web/cikti/ içinde sayfalar.

Çalıştırma: python -m web.uret   → sonra web/cikti/index.html tarayıcıda açılır.
Yalnızca kaynağı belli kayıtlar yayımlanır; doz gibi görünen ifade içeren kayıt atlanır.
"""

import html
import json
import re
import shutil
from pathlib import Path

from ortak import anlik_bildirim, bakim, hava, rehber
from ortak.veri_okuma import kaynakli_mi

KOK = Path(__file__).resolve().parent
CIKTI = KOK / "cikti"
SITE_ADI = "Çiftçi Asistanı"  # geçici ad; yeni ad seçilince yalnızca burası değişir
SITE_ADRESI = anlik_bildirim.SITE_ADRESI  # Google site haritası için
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
<link rel="manifest" href="{kok_yolu}manifest.webmanifest">
<meta name="theme-color" content="#1F5130">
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


def dizin(baslik: str, aciklama: str, kartlar: list[tuple[str, str, str]]) -> str:
    """Ürün listesi sayfası; kartlar: (ad, dosya, alt yazı)."""
    ogeler = "\n".join(f'<li><a class="kart" href="{d}">{html.escape(a)}<span>{html.escape(alt)}</span></a></li>'
                       for a, d, alt in kartlar)
    govde = f'<h1>{html.escape(baslik)}</h1>\n<p>Ürününüzü seçin.</p>\n<ul class="kartlar">{ogeler}</ul>'
    return sayfa(baslik, aciklama, govde, "../")


def bakim_sayfasi(bilgi: dict) -> str:
    urun = bilgi["urun"]
    bolumler = "".join(f"<h2>{html.escape(ad)}</h2>\n{md_html(m)}" for ad, m in bilgi["bolumler"].items())
    govde = (f'<p><a href="index.html">← Bütün ürünler</a></p>\n<h1>{html.escape(urun)} yetiştiriciliği</h1>\n'
             f'{bolumler}\n<p class="kaynak">Kaynak: {satir_ici(bilgi["kaynak"])}</p>')
    aciklama = f"{urun} yetiştiriciliği: iklim ve toprak, sulama, gübreleme, budama, hasat. Bakanlık kaynaklı."
    return sayfa(f"{urun} yetiştiriciliği", aciklama, govde, "../")


def bakim_uret(hedef: Path) -> list[tuple[str, str]]:
    """Kaynağı belli, doz içermeyen bakım sayfalarını yazar; (ürün, dosya) listesi döner."""
    (hedef / "bakim").mkdir(parents=True, exist_ok=True)
    liste = []
    for yol in bakim.urun_dosyalari():
        bilgi = bakim.bakim_oku(yol)
        dozlu = any(rehber.doz_bul(m) for m in bilgi["bolumler"].values())
        if kaynakli_mi(bilgi["kaynak"]) and bilgi["bolumler"] and not dozlu:
            (hedef / "bakim" / f"{yol.stem}.html").write_text(bakim_sayfasi(bilgi), encoding="utf-8")
            liste.append((bilgi["urun"], f"{yol.stem}.html"))
    return liste


def site_haritasi(yollar: list[str]) -> str:
    """Google'a sayfaları bildiren sitemap.xml."""
    ogeler = "".join(f"<url><loc>{html.escape(SITE_ADRESI + y)}</loc></url>" for y in yollar)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{ogeler}</urlset>\n')


UYGULAMA_ADRESI = "https://ciftci-platformu-zbf5zsxfg9kjcsgq3dftyl.streamlit.app/"


def ana_sayfa() -> str:
    """7 Ara 2026 sahip kararı: ana adres eski arayüze (Streamlit uygulaması) yönlendirir."""
    adres = html.escape(UYGULAMA_ADRESI)
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(SITE_ADI)}</title>
<meta http-equiv="refresh" content="0; url={adres}">
<link rel="canonical" href="{adres}">
<link rel="manifest" href="manifest.webmanifest">
<script>location.replace("{adres}");</script>
</head>
<body><p><a href="{adres}">{html.escape(SITE_ADI)} açılıyor… Açılmazsa buraya dokunun.</a></p></body>
</html>
"""



def urun_kutulari() -> str:
    """En fazla 3 ürün seçim kutusu. Ürün seçilmezse ilçedeki bütün zirai uyarılar gelir."""
    secenekler = '<option value="">— seçmeyin —</option>' + "".join(
        f'<option value="{html.escape(u)}">{html.escape(u)}</option>' for u in anlik_bildirim.URUNLER)
    kutular = "".join(f'<label for="urun{i}">{i}. ürün</label><select id="urun{i}" class="urun">{secenekler}</select>'
                      for i in range(1, anlik_bildirim.EN_FAZLA_URUN + 1))
    return ('<p>Ürünlerinizi seçerseniz yalnız onların uyarıları gelir. '
            "Seçmezseniz ilçenizdeki bütün zirai uyarılar gelir.</p>" + kutular)


def bildirim_sayfasi() -> str:
    """İl/ilçe seçip telefona bildirim açma sayfası (düğmeler bildirim.js ile çalışır)."""
    govde = f"""<h1>Telefona uyarı alın</h1>
<p>İlinizi, ilçenizi ve ürünlerinizi seçin. Her sabah, söylenecek bir şey varsa telefonunuza kısa bir bildirim gelir:
don ve sıcak uyarısı, tarım müdürlüğünün zirai uyarıları (ilaçlama/gübreleme için uygun zamanla), duyurular.</p>
<div id="bildirim" data-vapid="{html.escape(anlik_bildirim.VAPID_ACIK_ANAHTAR)}" data-adres="{html.escape(anlik_bildirim.ABONE_ADRESI)}">
<div id="secim" hidden>
<label for="il">İl</label><select id="il"></select>
<label for="ilce">İlçe</label><select id="ilce"></select>
{urun_kutulari()}
<button id="ac" type="button">Bildirimleri aç</button>
<button id="kapat" type="button" hidden>Bildirimleri kapat</button>
</div>
<p id="durum" role="status"></p>
</div>
<div id="iphone" hidden>
<h2>iPhone kullanıyorsanız</h2>
<ol><li>Bu sayfayı Safari ile açın.</li><li>Alttaki paylaş düğmesine (kare ve yukarı ok) dokunun.</li>
<li>"Ana Ekrana Ekle"yi seçin.</li><li>Ana ekrandaki simgeden siteyi açıp bu sayfaya gelin.</li></ol>
</div>
<h2>Hangi bilgiler saklanır?</h2>
<p>Adınız, telefon numaranız ya da e-postanız <strong>alınmaz</strong>. Yalnızca seçtiğiniz il/ilçe, ürünler ve
telefonunuzun tarayıcısının bildirim için verdiği kod, bildirimleri açtığınız gün ve bildirimdeki "Evet, yaptım" düğmesine bastığınız günler saklanır (haftalık özet için). "Bildirimleri kapat"a basınca bu kayıt silinir.</p>
<p>Hava tahmini: Open-Meteo (CC BY 4.0). Uyarılar bilgilendirme amaçlıdır; ilaç etiketine ve tarım müdürlüğüne uyun.</p>
<script src="../bildirim.js" defer></script>"""
    return sayfa("Telefona uyarı alın", "Don, zirai uyarı ve duyuruları telefonunuza bildirim olarak alın. Ücretsiz.",
                 govde, "../")


def bildirim_dosyalari(hedef: Path) -> None:
    """Bildirim sayfası + service worker + il/ilçe listesi + uygulama tanımı (iPhone'da Ana Ekrana ekleme için)."""
    (hedef / "bildirim").mkdir()
    (hedef / "bildirim" / "index.html").write_text(bildirim_sayfasi(), encoding="utf-8")
    konumlar = hava.konumlari_oku()
    iller = {il: sorted(grup["ilce"].tolist(), key=str.casefold) for il, grup in konumlar.groupby("il", sort=False)}
    (hedef / "bildirim" / "konumlar.json").write_text(json.dumps(iller, ensure_ascii=False), encoding="utf-8")
    for ad in ("sw.js", "bildirim.js"):
        shutil.copy(KOK / ad, hedef / ad)
    tanim = {"name": SITE_ADI, "short_name": SITE_ADI, "lang": "tr", "start_url": "bildirim/", "scope": "./",
             "display": "standalone", "background_color": "#ffffff", "theme_color": "#1F5130"}
    (hedef / "manifest.webmanifest").write_text(json.dumps(tanim, ensure_ascii=False), encoding="utf-8")


def uret(hedef: Path = CIKTI) -> list[tuple[str, str, int]]:
    """Bütün siteyi baştan üretir."""
    if hedef.exists():
        shutil.rmtree(hedef)
    hedef.mkdir(parents=True)
    shutil.copy(KOK / "stil.css", hedef / "stil.css")
    liste = rehber_uret(hedef)
    (hedef / "rehber" / "index.html").write_text(dizin(
        "Hastalık ve zararlı rehberi", "Ürün ürün hastalık ve zararlılar, belirtileri ve önlemleri.",
        [(u, d, f"{n} kayıt") for u, d, n in liste]), encoding="utf-8")
    bakimlar = bakim_uret(hedef)
    (hedef / "bakim" / "index.html").write_text(dizin(
        "Bakım rehberi", "Ürün ürün yetiştiricilik: iklim, toprak, sulama, gübreleme, budama, hasat.",
        [(u, d, "Toprak, sulama, gübre, budama, hasat") for u, d in bakimlar]), encoding="utf-8")
    (hedef / "index.html").write_text(ana_sayfa(), encoding="utf-8")
    bildirim_dosyalari(hedef)
    yollar = ["", "rehber/", "bakim/", "bildirim/"] + [f"rehber/{d}" for _, d, _ in liste] + [f"bakim/{d}" for _, d in bakimlar]
    (hedef / "sitemap.xml").write_text(site_haritasi(yollar), encoding="utf-8")
    (hedef / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_ADRESI}sitemap.xml\n", encoding="utf-8")
    return liste


if __name__ == "__main__":
    for urun, _, sayi in uret():
        print(f"{urun}: {sayi} kayıt")
    print(f"Hazır: {CIKTI / 'index.html'}")
