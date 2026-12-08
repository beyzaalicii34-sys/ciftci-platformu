"""Düz HTML site üreticisinin testleri."""

from web import uret


def test_md_html_liste_ve_kacis():
    sonuc = uret.md_html("Giriş <b>\n- bir\n- iki")
    assert "&lt;b&gt;" in sonuc and "<ul><li>bir</li><li>iki</li></ul>" in sonuc


def test_baglanti_ve_kalin():
    sonuc = uret.satir_ici("**dikkat** https://ornek.gov.tr/a.pdf")
    assert "<strong>dikkat</strong>" in sonuc and 'href="https://ornek.gov.tr/a.pdf"' in sonuc


def test_kaynaksiz_ve_dozlu_kayit_yayimlanmaz():
    kaynakli = {"kaynak": "T.C. Tarım ve Orman Bakanlığı https://x", "bolumler": {"Belirtiler": "leke"}}
    dozlu = {"kaynak": "T.C. Tarım ve Orman Bakanlığı https://x", "bolumler": {"Belirtiler": "50 ml/da uygula"}}
    ornek = {"kaynak": "ÖRNEK VERİ", "bolumler": {"Belirtiler": "leke"}}
    assert uret.yayimlanacak_kayitlar([kaynakli, dozlu, ornek]) == [kaynakli]


def test_site_uretilir(tmp_path):
    liste = uret.uret(tmp_path)
    assert (tmp_path / "index.html").exists() and (tmp_path / "rehber" / "index.html").exists()
    assert liste and all((tmp_path / "rehber" / dosya).exists() for _, dosya, _ in liste)
    ana = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert '<html lang="tr">' in ana and 'name="viewport"' in ana


def test_bakim_ve_site_haritasi(tmp_path):
    uret.uret(tmp_path)
    assert (tmp_path / "bakim" / "index.html").exists()
    harita = (tmp_path / "sitemap.xml").read_text(encoding="utf-8")
    assert uret.SITE_ADRESI + "rehber/" in harita and "bakim/" in harita
    assert "Sitemap:" in (tmp_path / "robots.txt").read_text(encoding="utf-8")


def test_bildirim_sayfasinda_uc_urun_kutusu():
    sayfa = uret.bildirim_sayfasi()
    assert sayfa.count('class="urun"') == 3
    assert '<option value="Elma">Elma</option>' in sayfa
    assert "ürünler ve" in sayfa  # saklanan bilgiler bölümü güncel
