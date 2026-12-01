"""İnternet bağlantısı yardımcıları.

Bu bilgisayarda Python'un kendi sertifika listesi bazı siteleri doğrulayamıyor (Windows doğrulayabiliyor).
truststore, Python'un Windows'un güvendiği sertifika listesini kullanmasını sağlar. Doğrulama KAPATILMAZ.
"""

import truststore

_hazir = False


def windows_sertifikalarini_kullan() -> None:
    """İnternete çıkmadan önce bir kez çağrılır; ikinci çağrı bir şey yapmaz."""
    global _hazir
    if not _hazir:
        truststore.inject_into_ssl()
        _hazir = True
