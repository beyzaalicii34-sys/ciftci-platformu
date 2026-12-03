"""Hal fiyatlarının günlük güncellemesi (İzmir + Çanakkale) — Windows Görev Zamanlayıcı her gün pencere açmadan (pythonw) çalıştırır.

Yalnız yeni günleri indirir. Çıktı ve hatalar veri/islenmis/guncelleme.log dosyasına eklenir.
Elle çalıştırmak için: .venv\\Scripts\\python.exe cekiciler\\gunluk_guncelle.py
"""

import contextlib
import importlib
import os
import sys
import traceback
from datetime import datetime
from pathlib import Path

PROJE_KOKU = Path(__file__).resolve().parent.parent
KAYIT = PROJE_KOKU / "veri" / "islenmis" / "guncelleme.log"


def calistir() -> None:
    os.chdir(PROJE_KOKU)
    sys.path.insert(0, str(PROJE_KOKU))
    KAYIT.parent.mkdir(parents=True, exist_ok=True)
    with open(KAYIT, "a", encoding="utf-8") as kayit, contextlib.redirect_stdout(kayit), \
            contextlib.redirect_stderr(kayit):
        print(f"===== {datetime.now():%Y-%m-%d %H:%M:%S}")
        for ad in ("izmir_hal", "canakkale_hal"):  # biri hata verirse diğeri yine çalışır
            try:
                modul = importlib.import_module(f"cekiciler.{ad}")
                modul.ana(["--gunluk"] if ad == "izmir_hal" else [])
                print(f"{ad}: tamam")
            except Exception:  # pencere olmadığı için hata ancak kayıtta görünür
                traceback.print_exc()


if __name__ == "__main__":
    calistir()
