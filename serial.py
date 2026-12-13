import json
import time

from common import T, boleh_berhenti, jalankan_blok, laporan, n_blok

if __name__ == "__main__":
    t = time.time()
    juara, gol, dipakai = [0] * T, 0, 0
    for b in range(n_blok()):
        j, g = jalankan_blok(b)
        juara = [x + y for x, y in zip(juara, j)]
        gol += g
        dipakai += 1
        if boleh_berhenti(juara, dipakai):
            break
    out = laporan(juara, gol, dipakai)
    out["detik"] = round(time.time() - t, 2)
    print(json.dumps(out))
