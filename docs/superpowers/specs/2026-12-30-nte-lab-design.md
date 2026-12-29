# NTE Lab — kalkulator rekomendasi build (rancangan)

## Tujuan dan alasan
Febry ingin bisa bilang "hitung Arc yang cocok untuk <karakter>" setiap ada Esper baru, lalu mendapat
jawaban berangka: peringkat Arc dalam persen (Arc signature = 100%), nilai tiap Awakening, urutan naik
skill, dan sub-stat paling berharga. Angka dipakai untuk video dan, bila diminta, halaman build nteid.
Inspirasi konsep: AmicBeam/silver_palace_lab (tanpa lisensi; kode tidak diambil, hanya ide).

## Sasaran
- Alat baris perintah di `tools/nte/lab/`: `python tools/nte/lab/run.py nitsa` mencetak laporan dan
  menyimpan `tools/nte/lab/out/nitsa.json`.
- Esper baru = tambah satu file profil. Efek Arc ditulis sekali di pustaka dan dipakai ulang.
- Semua angka dari data game 1.6.6 (stats.json, arcs.json, enemies.json, DT_<Esper>EffectFigure),
  bukan ketikan tangan, kecuali asumsi rotasi yang ditulis jelas.

## Bukan sasaran
- Timeline interaktif, rotasi otomatis, gudang akun, optimizer, halaman web baru.
- Tampil di nteid.site otomatis (hanya bila Febry meminta; itu tugas terpisah).

## Anti-sasaran (gagal walau jalan)
- Angka persen yang tampak pasti padahal asumsinya disembunyikan. Laporan wajib mencetak asumsi.
- Model yang belum dicocokkan dengan patokan lalu dipakai sebagai rekomendasi final.

## Pendekatan yang dipertimbangkan
1. **Simulasi kejadian berwaktu di Python (dipilih).** Rotasi = daftar aksi bertanda waktu; buff punya
   durasi/stack; damage tiap hit dihitung dengan dmgformula.py. Cocok dengan pipeline Python yang ada,
   bisa diuji, dan mudah diperluas.
2. Rasio "uptime rata-rata" tanpa waktu. Lebih sederhana tapi salah untuk buff pendek seperti Fluff
   (ATK 10 detik setelah Ultimate) yang hanya mengenai sebagian hit. Ditolak.
3. Mesin di browser (JS). Tidak perlu untuk tujuan ini. Ditolak.

## Rancangan
### Berkas
- `lab/engine.py` — inti: `Buff`, `Action`, `Hit`, `simulate(profile, build, enemy) -> Result`.
  Menjalankan aksi berurutan, memicu efek lewat tag kejadian (`on_redirect`, `on_ultimate`,
  `on_mental_hit`, `on_support_team`, …), menghitung damage rata-rata crit per hit:
  ATK × rasio × (1+DMG bonus) × (1+CR×CD) × zona DEF × zona RES × final. Mental DMG mengabaikan DEF
  (sudah di dmgformula). Hasil: total damage, DPS, rincian per aksi.
- `lab/gamedata.py` — pemuat: stat Esper/Arc per level, rasio skill per level, nilai EffectFigure
  per level (curve 13 titik), nilai efek Arc per tingkat Mixing dari `arcs.json` (`values[tier]`).
- `lab/arcs.py` — pustaka efek Arc: satu fungsi per slug, mengembalikan daftar efek dari nilai data.
  Semua Arc Solid ditulis untuk Nitsa; jenis lain ditambah saat karakternya dihitung.
- `lab/espers/nitsa.py` — profil: elemen, basis rasio, rotasi standar, efek kit + Awakening (nilai
  dari DT_NitsaEffectFigure), tim standar.
- `lab/run.py` — menjalankan perbandingan dan mencetak laporan.
- `lab/tests/test_engine.py` — uji mesin dan regresi patokan.

### Build standar (patokan semua perbandingan)
Lv80, skill Lv10, Arc Lv80 Mixing T1, Awakening A0, cassette dan main stat dari builds_curated
(Nitsa: Suit3 4 keping, CRIT Rate/CRIT DMG), sub-stat = jumlah roll rata-rata yang ditulis di profil.
Musuh: boss Abyss musim terbaru di enemies.json. Panel akhir (ATK, CR, CD) dicetak di laporan.

### Perbandingan yang dihitung
- Arc: semua Arc tipe yang sama, T1 (dan T5 untuk signature), DPS relatif terhadap signature T1.
- Awakening: A0→A6 kumulatif, kenaikan tiap langkah dalam persen.
- Skill: +1 level per grup (basic/redirect/ultimate/support) dari Lv9→Lv10, urut kenaikan DPS.
- Sub-stat: +1 roll tiap stat, urut kenaikan DPS.

### Tim dan efek di luar karakter
Tim standar ditulis di profil sebagai jumlah kejadian per siklus dari rekan (mis. 2 Redirect + 1
Support rekan per siklus) supaya efek seperti Marching Beyond Time dan Flaw in the Mind bisa dihitung.
Buff dari rekan tidak dimasukkan (sama untuk semua Arc, jadi persen relatif tidak terpengaruh).

## Pengecekan
- Patokan Nitsa dari video (builds_curated): e8=Q# 100% (T5 130%), Marching 80%, Hethereau 73%,
  Fluff 70%. Hasil lab harus menghasilkan urutan yang sama; selisih lebih dari 10 poin dilaporkan
  dan dijelaskan, bukan disembunyikan.
- Satu hit dicocokkan dengan angka game bila Febry memberi angka layar status + damage.

## Diserahkan ke pembangun
Rumus durasi aksi tiap rotasi (perkiraan dari video, ditulis sebagai asumsi), struktur kode internal,
format laporan.

## Keputusan yang diambil sendiri (cek saat membaca)
- Mental RES musuh: bila tidak ada di data, dipakai sama dengan Psyche RES, dan dicetak sebagai asumsi.
- Arc "The Rain That Shook the World" tidak punya teks efek di data; dihitung dengan stat saja dan ditandai.
- Efek acak/penyembuhan/perisai (mis. Your Happiness Is Priceless) dihitung 0 damage.
- Rotasi Nitsa standar satu siklus: Induce Fear dan Blockade mengisi Scattered Thoughts → Hyper-Empathy
  → Manifest Fear Form ×3 → Check (3 stack) → Ultimate saat energi penuh, dengan Flaw in the Mind dari
  aksi rekan saat Nitsa di luar medan.
