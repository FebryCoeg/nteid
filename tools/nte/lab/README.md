# NTE Lab

Kalkulator rekomendasi build per Esper: peringkat Arc (Arc signature T1 = 100%), nilai tiap Awakening,
urutan naik skill, dan nilai sub-stat. Menghitung satu rotasi standar dari awal pertarungan terhadap
boss Abyss terbaru, memakai rumus di `tools/nte/dmgformula.py` dan data 1.6.6 di `nte/data`.

## Menjalankan
```
PYTHONIOENCODING=utf-8 python tools/nte/lab/run.py nitsa          # laporan teks
PYTHONIOENCODING=utf-8 python tools/nte/lab/run.py nitsa --json   # JSON lengkap
```
Hasil juga disimpan di `tools/nte/lab/out/<esper>.json`. Uji: dari `tools/nte`,
`PYTHONIOENCODING=utf-8 python -m unittest discover -s lab/tests -t .`

## Menambah Esper baru
1. Cari nilai buff kit di `DT_<Nama>EffectFigure` (`gamedata.figure("<Nama>", "<NameId>", level)`); nama
   NameId tiap angka skill ada di `DT_GameplayAbilityTipsData` (`EffectFigureDataList`).
2. Buat `lab/espers/<slug>.py` mengikuti `nitsa.py`: `SLUG`, `SIGNATURE`, `TEAM`, `PANEL`, `ASSUMPTIONS`,
   `NOTES`, dan `build(skill_lv, awk) -> (hits, events, effects, durasi, catatan)`. Rasio skill dari
   `gamedata.ratio`. Awakening 1–6 bisa dipasang bebas; bonus aktif saat 3 dan 6 terpasang.
3. Bila tipe Arc-nya belum pernah dihitung, tambahkan efek Arc tipe itu di `lab/arcs.py` (`MODELS`); Arc yang
   belum dimodelkan tetap dihitung dengan stat dasar dan diberi catatan.
4. Tulis `tests/test_<slug>.py` dan cocokkan dengan patokan (video/angka game) sebelum hasilnya dipakai.

## Kosakata kejadian
`start`, `redirect`, `support`, `ultimate`, `hyper`, `swap_in`, `swap_out`, `ally_redirect`, `gain_stack`, dan
otomatis `hit:<jenis/tag>` (`hit:mental`, `hit:basic`, ...). Tag hit: `basic`, `redirect`, `ultimate`, `support`,
`offfield`, `arc`.

## Hasil cek Nitsa (30 Des 2026)
Panel patokan mengikuti syarat minimal build video (ATK ~1900–2000, CRIT Rate 60%); CRIT DMG 170% asumsi.

| Arc | Lab | Video (builds_curated) |
|---|---|---|
| e8=Q# T1 | 100% | 100% |
| e8=Q# T5 | 136% | 130% |
| Marching Beyond Time | 81% | 80% |
| Hethereau's Keeper | 78% | 73% |
| Fluff of Fearlessness | 69% | 70% |

Urutan sama dengan video. Hethereau's Keeper +5 poin: interval serangan Officer Whisker tidak ada di data
(dipakai 1 hit/detik, aktif 50% waktu); tanpa Whisker pun 78% di panel lama, jadi sisa selisih kemungkinan dari
panel atau rotasi video. Peringkat Arc bergantung panel: dengan ATK 1518 dan CRIT 54%/110%, Hethereau's Keeper
naik ke atas Marching.

Urutan Awakening lab: A3 → A1 → A2 → A6 → A4 → A5; build video: A1 → A3 → A2 → A4 → A6 → A5.

## Profil support (Ellie, 30 Des 2026)
Profil yang punya `team_dps(...)` diukur sebagai support: nilai = kontribusi ke damage tim (damage sendiri +
Marionette DMG + kenaikan damage Nitsa dari buff), dengan Nitsa build standar sebagai DPS. Laporan juga mencetak
"tim +X%" (kenaikan damage tim dibanding Nitsa tanpa Ellie) dan heal per rotasi.

Hasil Ellie (Lv80, A0): Flower Box Theater T1 tim +8,9% (T5 +14,2%), Eternal Waltz +5,0%, Arc lain +4,3–4,9%.
Isi kontribusi: buff ke Nitsa 43%, Marionette 30%, damage Ellie 27%. Awakening untuk damage tim: A1 (tim jadi
+20,1%) jauh di atas yang lain; A3 +10,9%, A4 +10,0%, A5 +9,4%; A2/A6 hanya heal/banyak target. Tidak ada patokan
video; draf build (heal) memakai urutan Arc yang sama di dua teratas.

## Batasan yang diketahui
- Durasi aksi dan rotasi adalah perkiraan (data animasi tidak ada di NTE_Assets).
- Stat cassette belum dibaca dari data (sistem atribut inti di `DataTable/Equipment`); panel = asumsi.
- Mental RES musuh dianggap sama dengan Psyche RES.
- Efek tim (Esper Cycle, Nova, buff rekan) tidak dihitung.
