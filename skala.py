"""Jalankan koordinator dengan 1, 2, 4 worker: bukti hasil identik + waktu -> skala.csv"""
import csv
import json
import subprocess
import sys

with open("skala.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["worker", "detik", "speedup", "juara_sama_dengan_1_worker"])
    base = ref = None
    for p in (1, 2, 4):
        o = json.loads(subprocess.run([sys.executable, "coordinator.py", str(p)],
                                      capture_output=True, text=True, check=True).stdout.splitlines()[-1])
        base = base or o["detik"]
        ref = ref or o["juara"]
        w.writerow([p, o["detik"], round(base / o["detik"], 2), o["juara"] == ref])
        print(p, o["detik"], "detik", o["juara"] == ref)
