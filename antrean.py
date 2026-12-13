"""Antrean tugas (nomor blok) + tabel hasil di SQLite (volume bersama).

- claim(): ambil tugas pending ATAU running yang lease-nya habis
  (worker pemilik mati -> tugas diantre ulang).
- selesai(): upsert hasil dengan kunci nomor blok -> kerja ulang menimpa
  baris yang sama dengan angka yang sama (rng(r) tetap), tidak menggandakan.
"""
import json
import sqlite3
import time


def konek(path):
    c = sqlite3.connect(path, timeout=60, isolation_level=None)
    c.execute("PRAGMA journal_mode=WAL")
    return c


def init(path, n_blok):
    c = konek(path)
    c.executescript("""
        DROP TABLE IF EXISTS tugas; DROP TABLE IF EXISTS hasil;
        CREATE TABLE tugas(blok INTEGER PRIMARY KEY, status TEXT,
            lease REAL, worker TEXT, percobaan INTEGER DEFAULT 0);
        CREATE TABLE hasil(blok INTEGER PRIMARY KEY, juara TEXT, gol INTEGER);
    """)
    c.executemany("INSERT INTO tugas(blok,status) VALUES(?, 'pending')",
                  [(b,) for b in range(n_blok)])
    c.close()


def claim(c, worker, lease_detik):
    now = time.time()
    c.execute("BEGIN IMMEDIATE")
    row = c.execute("""SELECT blok FROM tugas
        WHERE status='pending' OR (status='running' AND lease<?)
        ORDER BY blok LIMIT 1""", (now,)).fetchone()
    if row:
        c.execute("""UPDATE tugas SET status='running', lease=?, worker=?,
                     percobaan=percobaan+1 WHERE blok=?""",
                  (now + lease_detik, worker, row[0]))
    c.execute("COMMIT")
    return row[0] if row else None


def selesai(c, blok, juara, gol):
    c.execute("BEGIN IMMEDIATE")
    c.execute("""INSERT INTO hasil(blok,juara,gol) VALUES(?,?,?)
        ON CONFLICT(blok) DO UPDATE SET juara=excluded.juara, gol=excluded.gol""",
              (blok, json.dumps(juara), gol))
    c.execute("UPDATE tugas SET status='done' WHERE blok=? AND status!='batal'", (blok,))
    c.execute("COMMIT")


def batalkan_sisa(c):
    c.execute("UPDATE tugas SET status='batal' WHERE status IN ('pending','running')")


def aktif(c):
    """Tugas yang masih perlu dikerjakan (pending/running)."""
    return c.execute("SELECT COUNT(*) FROM tugas WHERE status IN ('pending','running')").fetchone()[0]


def hasil_berurutan(c):
    """Hasil blok 0,1,2,... tanpa celah (urutan tetap -> keputusan berhenti deterministik)."""
    out = []
    for b, j, g in c.execute("SELECT blok,juara,gol FROM hasil ORDER BY blok"):
        if b != len(out):
            break
        out.append((json.loads(j), g))
    return out
