import os
import sys
import time

import antrean
from common import jalankan_blok

DB = os.environ.get("DB", "data/antrean.db")
LEASE = float(os.environ.get("LEASE", "30"))
CRASH_ON_BLOCK = int(os.environ.get("CRASH_ON_BLOCK", "-1"))  # untuk chaos test


def main(nama):
    c = antrean.konek(DB)
    while True:
        blok = antrean.claim(c, nama, LEASE)
        if blok is None:
            if antrean.aktif(c) == 0:
                return
            time.sleep(0.2)   # tugas milik worker lain masih berjalan
            continue
        if blok == CRASH_ON_BLOCK and not os.path.exists(DB + ".crashed"):
            open(DB + ".crashed", "w").close()   # mati hanya sekali
            os._exit(1)       # mati mendadak tanpa menulis hasil
        juara, gol = jalankan_blok(blok)
        antrean.selesai(c, blok, juara, gol)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else f"w{os.getpid()}")
