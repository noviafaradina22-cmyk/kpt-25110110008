Jurnal AI — Kasus #57: Peluang juara liga antarkampung

Alat: Claude (Anthropic). NIM / SEED: 25110110008. 

J01 - Simulasi penuh

Tanggal: 11 Desember 2026
Tujuan: Menjalankan simulasi penuh, pengukuran 1/2/4 worker, dan mode berhenti dini.
Prompt: "$env:EARLY="1" cara jalanin?"
Ringkasan jawaban AI: Urutan perintah: python coordinator.py 4, python skala.py, python grafik.py, lalu EARLY=1 dan salin hasil.json ke hasil_early.json / hasil_penuh.json supaya tidak tertimpa.
Dipakai/ditolak: Dipakai. Semua perintah saya jalankan sendiri.
Bukti: hasil_penuh.json (200 blok, 72,17 s); skala.csv (172,48 s, 111,63 s, 82,26 s, semua hasil True); hasil_early.json (150 blok, 59,79 s); peluang_juara.png.
Yang dipelajari: Tim 17 paling mungkin juara (sekitar 42%). Berhenti dini menghemat 50 blok dengan hasil yang hampir sama karena selang kepercayaan sudah cukup sempit.menguji, dan mengukurnya sendiri di laptop saya.


J02 - Menyusun laporan dan jurnal

Tanggal: 12-13 Desember 2026
Tujuan: Menyusun README.md dan jurnal ini.
Prompt: "Cara menyusun README.md"
Ringkasan jawaban AI: AI membuat kerangka README, mengisinya dengan angka dari hasil jalan saya, dan membuat draf jurnal ini.
Dipakai/ditolak: Dipakai setelah saya cocokkan angkanya dengan file hasil; bagian mesin dan analisis saya isi dari data laptop saya.
Bukti: README.md sudah terisi lengkap; angka sesuai hasil_penuh.json, hasil_early.json, skala.csv.
Yang dipelajari: Angka laporan harus berasal dari file hasil skrip ukur, bukan diketik atau dikarang.