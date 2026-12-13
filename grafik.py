"""Diagram batang peluang juara 20 tim (dari hasil.json) -> peluang_juara.png"""
import json
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

h = json.load(open("hasil.json"))
n = h["musim_dipakai"]
p = [x / n * 100 for x in h["juara"]]
err = [1.96 * math.sqrt((x / 100) * (1 - x / 100) / n) * 100 for x in p]
urut = sorted(range(len(p)), key=lambda i: -p[i])
plt.figure(figsize=(9, 4.5))
plt.bar([f"T{i}" for i in urut], [p[i] for i in urut], yerr=[err[i] for i in urut], capsize=3)
plt.ylabel("Peluang juara (%)")
plt.title(f"Peluang juara dari {n:,} musim simulasi")
plt.tight_layout()
plt.savefig("peluang_juara.png", dpi=130)
print("tersimpan: peluang_juara.png")
