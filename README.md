# kpt-25110110008 — Kasus #57: Peluang juara liga antarkampung

## Ringkasan
Simulasi Monte Carlo liga 20 tim (kandang-tandang, 380 laga per musim). Gol tiap tim per laga
berdistribusi Poisson (metode Knuth) dengan rata-rata 1.3 x serang / bertahan lawan
(dikali 1.1 di kandang). Klasemen diurutkan menurut poin, selisih gol, gol, lalu nomor tim.
Musim ke-r memakai `rng(r)`, `SEED = 25110110008` (NIM). Satu tugas = 1000 musim.

## Menjalankan
    python -m unittest discover -s tests -v   # 5 tes
    python serial.py                          # acuan serial
    python coordinator.py 4                   # terdistribusi, 4 worker
    EARLY=1 python coordinator.py 4           # berhenti lebih awal (bonus)
    python skala.py                           # 1, 2, 4 worker -> skala.csv
    python grafik.py                          # peluang_juara.png

## Desain
- Antrean tugas (nomor blok) dan tabel hasil di SQLite (WAL) pada folder `data/` (volume bersama).
- Tugas berlease: worker mati -> lease habis -> tugas diambil worker lain.
- Hasil di-upsert dengan kunci nomor blok; kerja ulang menimpa baris yang sama dengan angka yang sama.
- Koordinator menjumlahkan hasil blok 0..k secara berurutan.
- Berhenti dini: lebar selang 95% peluang tim teratas < 0.5 poin persen. Keputusan hanya dari
  blok berurutan, jadi hasilnya sama berapa pun jumlah worker.

## Cek benar (sumber: hasil_penuh.json, N = 200000 musim, 200 blok, 4 worker)
- Gelar juara per tim (tim 0..19):
  `[1, 137, 108, 700, 0, 0, 19, 0, 15, 0, 611, 0, 122, 34644, 32948, 14, 4, 83998, 46677, 2]`
  (jumlah = 200000)
- Total gol semua musim: 261443981 (rata-rata sekitar 1307 gol per musim)
- Tim teratas: tim 17, peluang juara 0.41999 (sekitar 42%), lebar CI 95% = 0.00433
- Peringkat berikutnya: tim 18 (sekitar 23.3%), tim 13 (sekitar 17.3%), tim 14 (sekitar 16.5%)
- Hasil serial = paralel: terbukti oleh tes `test_paralel_sama_dengan_serial` (lulus)
- Waktu jalan penuh 4 worker: 72.17 detik (percobaan_total = 200, tidak ada tugas yang diulang)

## Pengukuran (sumber: skala.csv)
| worker | detik | speedup | efisiensi | hasil sama dengan 1 worker |
|--------|-------|---------|-----------|----------------------------|
| 1 | 172.48 | 1.00 | 100% | True |
| 2 | 111.63 | 1.55 | 77% | True |
| 4 | 82.26 | 2.10 | 52% | True |

Mesin: Intel Core i7-6500U @ 2.50 GHz, 2 core fisik, 4 logical processor, RAM 7.9 GB, Windows 11.

Analisis: speedup naik seiring jumlah worker tetapi di bawah ideal.speedup naik seiring jumlah worker tetapi di bawah ideal. Laptop ini hanya punya 2 core fisik, sehingga 2 worker sudah memakai hampir semua core (speedup 1.55, efisiensi 77%). Menambah menjadi 4 worker hanya menambah sekitar 0.55x (menjadi 2.10x) karena 4 logical processor berasal dari hyper-threading, yang berbagi core fisik yang sama dan tidak setara dengan 4 core sungguhan. Selain itu ada overhead untuk menjalankan proses worker, mengambil tugas dari antrean SQLite, dan menyimpan hasil, serta laptop juga menjalankan aplikasi lain saat pengukuran. Karena itu efisiensi turun menjadi 52% pada 4 worker.

Catatan: waktu antarjalan bervariasi (jalan 4 worker mencatat 86.74 s, 82.26 s, dan 72.17 s
pada percobaan berbeda), sehingga perbandingan waktu sebaiknya dibaca sebagai perkiraan.
Hasil simulasinya sendiri identik di semua jalan.

## Bonus berhenti dini (sumber: hasil_early.json, EARLY=1)
|  | Penuh | Berhenti dini |
|---|---|---|
| Blok dipakai | 200 | 150 (hemat 50 blok = 25%) |
| Musim | 200000 | 150000 |
| Peluang tim 17 | 0.41999 | 0.41912 |
| Lebar CI 95% | 0.00433 | 0.00499 (< 0.005, syarat berhenti) |
| Waktu 4 worker | 72.17-86.74 s | 59.79 s |
| Total gol | 261443981 | 196067539 |

Tim teratas tetap tim 17 dan peluangnya hanya berbeda sekitar 0.09 poin persen, jauh di dalam
selang kepercayaan. `percobaan_total` = 155 karena 5 blok sedang dikerjakan worker lain saat
keputusan berhenti diambil; blok itu dibatalkan dan tidak dipakai, jadi hasil tetap deterministik.

## Chaos test
`CRASH_ON_BLOCK=2` mematikan worker sekali saat memegang blok 2. Hasil akhir tetap sama dengan
serial (tes `test_worker_mati_tugas_diantre_ulang`, lulus) dan `percobaan_total` lebih besar
dari jumlah blok, tanda blok itu dikerjakan ulang.

## Tes
5 tes lulus (`Ran 5 tests in 27.239s, OK`): rata-rata Poisson mendekati 1.3, satu musim
deterministik, paralel = serial, worker mati diantre ulang, berhenti dini sama dengan serial.

## Keterbatasan
- SQLite cukup untuk satu volume bersama pada satu mesin, tetapi bukan untuk banyak mesin.
- Ukuran blok 1000 musim dipilih agar overhead antrean kecil; ukuran lain belum diukur.
- Waktu jalan dipengaruhi beban laptop saat pengukuran.
