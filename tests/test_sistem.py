import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = dict(os.environ, N="6000", BLOK="500", SEED="777", DB="data/uji.db", LEASE="1")
sys.path.insert(0, ROOT)


def jalan(script, *args, **env):
    r = subprocess.run([sys.executable, script, *args], cwd=ROOT, capture_output=True,
                       text=True, env=dict(ENV, **env), timeout=300)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout.strip().splitlines()[-1])


class Uji(unittest.TestCase):
    def test_poisson_rata_rata(self):
        import random
        from common import poisson
        import math
        r = random.Random(1)
        L = math.exp(-1.3)
        m = sum(poisson(r, L) for _ in range(200000)) / 200000
        self.assertAlmostEqual(m, 1.3, delta=0.02)

    def test_satu_musim_deterministik(self):
        from common import musim
        self.assertEqual(musim(5), musim(5))

    def test_paralel_sama_dengan_serial(self):
        s, d = jalan("serial.py"), jalan("coordinator.py", "3")
        self.assertEqual(s["juara"], d["juara"])
        self.assertEqual(s["total_gol"], d["total_gol"])
        self.assertEqual(sum(d["juara"]), 6000)

    def test_worker_mati_tugas_diantre_ulang(self):
        s = jalan("serial.py")
        d = jalan("coordinator.py", "2", CRASH_ON_BLOCK="2")
        self.assertEqual(s["juara"], d["juara"])
        self.assertGreater(d["percobaan_total"], d["blok_total"])  # blok 2 diulang

    def test_berhenti_dini_sama_dan_hemat(self):
        e = dict(EARLY="1", CI_LEBAR="0.04", MIN_BLOK="2")
        s, d = jalan("serial.py", **e), jalan("coordinator.py", "3", **e)
        self.assertEqual(s["juara"], d["juara"])
        self.assertEqual(s["blok_dipakai"], d["blok_dipakai"])
        self.assertGreater(d["blok_dihemat"], 0)


if __name__ == "__main__":
    unittest.main()
