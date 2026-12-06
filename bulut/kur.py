"""Bildirim hizmeti kurulum yardımcısı. Sırları ekrana YAZMAZ; .env'e ve GitHub/Cloudflare'e doğrudan aktarır.

    python bulut/kur.py anahtar   → VAPID anahtar çifti + ABONE_ANAHTARI üretir (.env'de yoksa),
                                    GitHub Secrets'a yükler, yalnız AÇIK anahtarı yazar.
    python bulut/kur.py worker    → ABONE_ANAHTARI'nı Cloudflare Worker'a gizli değer olarak yükler.
"""

import base64
import secrets
import subprocess
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

KOK = Path(__file__).resolve().parent.parent
ENV = KOK / ".env"
WORKER_KLASORU = KOK / "bulut" / "abonelik"
GITHUB_SIRLARI = ["VAPID_OZEL_ANAHTAR", "ABONE_ANAHTARI"]


def _b64(veri: bytes) -> str:
    return base64.urlsafe_b64encode(veri).rstrip(b"=").decode()


def vapid_uret() -> tuple[str, str]:
    """(özel, açık) — ikisi de base64url; açık anahtar sitedeki "Bildirimleri aç" düğmesine yazılır."""
    ozel = ec.generate_private_key(ec.SECP256R1())
    ozel_ham = ozel.private_numbers().private_value.to_bytes(32, "big")
    acik_ham = ozel.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
    return _b64(ozel_ham), _b64(acik_ham)


def env_oku() -> dict[str, str]:
    if not ENV.exists():
        return {}
    degerler = {}
    for satir in ENV.read_text(encoding="utf-8").splitlines():
        if "=" in satir and not satir.lstrip().startswith("#"):
            ad, deger = satir.split("=", 1)
            degerler[ad.strip()] = deger.strip()
    return degerler


def env_ekle(yeni: dict[str, str]) -> None:
    onceki = ENV.read_text(encoding="utf-8") if ENV.exists() else ""
    ek = "".join(f"{ad}={deger}\n" for ad, deger in yeni.items())
    ENV.write_text(onceki + ("" if not onceki or onceki.endswith("\n") else "\n") + ek, encoding="utf-8")


def anahtar() -> None:
    degerler = env_oku()
    if "VAPID_OZEL_ANAHTAR" not in degerler:
        ozel, acik = vapid_uret()
        yeni = {"VAPID_OZEL_ANAHTAR": ozel, "VAPID_ACIK_ANAHTAR": acik}
        if "ABONE_ANAHTARI" not in degerler:
            yeni["ABONE_ANAHTARI"] = secrets.token_urlsafe(32)
        env_ekle(yeni)
        degerler.update(yeni)
        print(".env'e yeni anahtarlar yazıldı.")
    else:
        print(".env'de anahtarlar zaten var; yenisi üretilmedi.")
    for ad in GITHUB_SIRLARI:
        subprocess.run(["gh", "secret", "set", ad], input=degerler[ad], text=True, check=True, cwd=KOK)
        print(f"GitHub Secrets: {ad} yüklendi.")
    print(f"Açık anahtar (gizli değil, ortak/anlik_bildirim.py VAPID_ACIK_ANAHTAR): {degerler['VAPID_ACIK_ANAHTAR']}")


def worker() -> None:
    deger = env_oku().get("ABONE_ANAHTARI")
    if not deger:
        sys.exit("Önce: python bulut/kur.py anahtar")
    subprocess.run("npx wrangler secret put ABONE_ANAHTARI", input=deger, text=True, check=True,
                   cwd=WORKER_KLASORU, shell=True)  # shell: Windows'ta npx bir .cmd dosyasıdır
    print("Cloudflare: ABONE_ANAHTARI yüklendi.")


if __name__ == "__main__":
    komutlar = {"anahtar": anahtar, "worker": worker}
    if len(sys.argv) != 2 or sys.argv[1] not in komutlar:
        sys.exit(__doc__)
    komutlar[sys.argv[1]]()
