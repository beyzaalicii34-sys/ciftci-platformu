"""İnternet bağlantısı yardımcıları: Windows sertifikaları ve sunucuları yormayan (kibar) indirme.

Bu bilgisayarda Python'un kendi sertifika listesi bazı siteleri doğrulayamıyor (Windows doğrulayabiliyor).
truststore, Python'un Windows'un güvendiği sertifika listesini kullanmasını sağlar. Doğrulama KAPATILMAZ.
"""

import time
from pathlib import Path
from urllib.parse import urlparse

import requests
import truststore

USER_AGENT = "ciftci-platformu/0.1"
BEKLEME_SN = {  # sunucuların robots.txt'indeki Crawl-Delay
    "acikveri.bizizmir.com": 10.0,
    "acikveri.konya.bel.tr": 10.0,
}
VARSAYILAN_BEKLEME_SN = 2.0
_son_istek: dict[str, float] = {}
_hazir = False


def windows_sertifikalarini_kullan() -> None:
    """İnternete çıkmadan önce bir kez çağrılır; ikinci çağrı bir şey yapmaz."""
    global _hazir
    if not _hazir:
        truststore.inject_into_ssl()
        _hazir = True


def kibar_get(adres: str) -> requests.Response:
    """Aynı sunucuya art arda istek atmadan önce bekler; anlamlı User-Agent ve zaman aşımı kullanır."""
    sunucu = urlparse(adres).netloc
    bekle = BEKLEME_SN.get(sunucu, VARSAYILAN_BEKLEME_SN) - (time.monotonic() - _son_istek.get(sunucu, -1e9))
    if bekle > 0:
        time.sleep(bekle)
    try:
        return requests.get(adres, headers={"User-Agent": USER_AGENT}, timeout=120)
    finally:
        _son_istek[sunucu] = time.monotonic()


def dosya_indir(adres: str, hedef: Path, yenile: bool = False) -> bool:
    """Dosyayı indirir; zaten varsa (yenile istenmedikçe) indirmez. İndirdiyse True döner."""
    if hedef.exists() and not yenile:
        return False
    cevap = kibar_get(adres)
    cevap.raise_for_status()
    hedef.parent.mkdir(parents=True, exist_ok=True)
    gecici = hedef.with_suffix(hedef.suffix + ".tmp")
    gecici.write_bytes(cevap.content)
    gecici.replace(hedef)
    return True
