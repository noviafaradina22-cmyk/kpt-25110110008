"""Kasus #57 - Peluang juara liga antarkampung (simulasi Monte Carlo).

SEED = NIM kamu (env SEED). Musim ke-r memakai rng(r), jadi hasil sebuah
musim tidak bergantung pada siapa yang menghitungnya.
"""
import math
import os
import random

SEED = int(os.environ.get("SEED", "25110110008"))          # isi dengan NIM
N = int(os.environ.get("N", "200000"))               # banyak musim
BLOK = int(os.environ.get("BLOK", "1000"))           # musim per tugas
EARLY = os.environ.get("EARLY", "0") == "1"          # berhenti lebih awal
CI_LEBAR = float(os.environ.get("CI_LEBAR", "0.005"))  # 0.5 poin persen
MIN_BLOK = int(os.environ.get("MIN_BLOK", "5"))      # jangan berhenti terlalu dini
T = 20                                               # jumlah tim


def rng(r):
    return random.Random(f"{SEED}:{r}")


def _kekuatan():
    g = random.Random(f"{SEED}:tim")
    serang = [g.randint(50, 150) for _ in range(T)]
    bertahan = [g.randint(50, 150) for _ in range(T)]
    return serang, bertahan


SERANG, BERTAHAN = _kekuatan()
# L = exp(-rata-rata) untuk metode Knuth, dihitung sekali per pasangan.
L_KANDANG = [[math.exp(-1.3 * SERANG[h] / BERTAHAN[a] * 1.1) for a in range(T)] for h in range(T)]
L_TANDANG = [[math.exp(-1.3 * SERANG[a] / BERTAHAN[h]) for a in range(T)] for h in range(T)]


def poisson(r, L):
    """Metode Knuth: kalikan bilangan acak sampai hasilnya <= exp(-lambda)."""
    k = 0
    p = r.random()
    while p > L:
        k += 1
        p *= r.random()
    return k


def musim(idx):
    """Satu musim penuh (kandang-tandang). Return (juara, total_gol)."""
    r = rng(idx)
    poin = [0] * T
    gf = [0] * T
    ga = [0] * T
    for h in range(T):
        lk, lt = L_KANDANG[h], L_TANDANG[h]
        for a in range(T):
            if h == a:
                continue
            gh = poisson(r, lk[a])
            gt = poisson(r, lt[a])
            gf[h] += gh; ga[h] += gt
            gf[a] += gt; ga[a] += gh
            if gh > gt:
                poin[h] += 3
            elif gh < gt:
                poin[a] += 3
            else:
                poin[h] += 1; poin[a] += 1
    juara = min(range(T), key=lambda t: (-poin[t], -(gf[t] - ga[t]), -gf[t], t))
    return juara, sum(gf)


def jalankan_blok(b):
    """Hitungan juara per tim (20 bilangan) dan total gol untuk blok b."""
    juara = [0] * T
    gol = 0
    for i in range(b * BLOK, min((b + 1) * BLOK, N)):
        j, g = musim(i)
        juara[j] += 1
        gol += g
    return juara, gol


def n_blok():
    return (N + BLOK - 1) // BLOK


def lebar_ci(juara):
    """Lebar selang 95% (normal) peluang juara tim teratas, dan peluangnya."""
    n = sum(juara)
    p = max(juara) / n
    return 2 * 1.96 * math.sqrt(p * (1 - p) / n), p


def boleh_berhenti(juara, blok_terpakai):
    return EARLY and blok_terpakai >= MIN_BLOK and lebar_ci(juara)[0] < CI_LEBAR


def laporan(juara, gol, blok_dipakai):
    lebar, p = lebar_ci(juara)
    return {
        "juara": juara, "total_gol": gol, "musim_dipakai": sum(juara),
        "blok_dipakai": blok_dipakai, "blok_total": n_blok(),
        "blok_dihemat": n_blok() - blok_dipakai,
        "tim_teratas": juara.index(max(juara)),
        "peluang_teratas": round(p, 5), "lebar_ci": round(lebar, 5),
    }
