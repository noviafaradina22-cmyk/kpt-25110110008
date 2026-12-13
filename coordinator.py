"""Jalankan: python coordinator.py [jumlah_worker]   (EARLY=1 untuk berhenti dini)"""
import json
import os
import subprocess
import sys
import time

import antrean
from common import T, boleh_berhenti, laporan, n_blok

DB = os.environ.get("DB", "data/antrean.db")


def main(p):
    os.makedirs(os.path.dirname(DB) or ".", exist_ok=True)
    if os.path.exists(DB + ".crashed"):
        os.remove(DB + ".crashed")
    antrean.init(DB, n_blok())
    t = time.time()
    spawn = lambda nama: subprocess.Popen([sys.executable, "worker.py", nama])
    procs = [spawn(f"w{k}") for k in range(p)]
    c = antrean.konek(DB)
    berhenti_di = None
    while True:
        rows = antrean.hasil_berurutan(c)
        juara = [0] * T
        for k, (j, _) in enumerate(rows):
            juara = [x + y for x, y in zip(juara, j)]
            if boleh_berhenti(juara, k + 1):
                berhenti_di = k + 1          # keputusan hanya dari blok 0..k (deterministik)
                break
        if berhenti_di or len(rows) == n_blok():
            break
        if all(pr.poll() is not None for pr in procs):   # semua worker mati/keluar
            procs.append(spawn("pengganti"))             # tugas tersisa -> worker pengganti
        time.sleep(0.1)
    if berhenti_di:
        antrean.batalkan_sisa(c)
        for pr in procs:
            if pr.poll() is None:
                pr.terminate()
    for pr in procs:
        pr.wait()
    pakai = rows[: berhenti_di or n_blok()]
    juara = [sum(r[0][i] for r in pakai) for i in range(T)]
    out = laporan(juara, sum(r[1] for r in pakai), len(pakai))
    out["detik"] = round(time.time() - t, 2)
    out["percobaan_total"] = c.execute("SELECT SUM(percobaan) FROM tugas").fetchone()[0]
    with open("hasil.json", "w") as f:
        json.dump(out, f)
    print(json.dumps(out))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 3)
