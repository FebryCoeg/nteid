const test = require("node:test");
const assert = require("node:assert/strict");
const O = require("../../../nte/ocr-import-logic.js");

const NAMES = [
  { id: "mint", name: "Mint" }, { id: "elyms", name: "Elyms" }, { id: "exe", name: "Exe" }, { id: "chaos", name: "Chaos" },
  { id: "skia", name: "Skia" }, { id: "zero-1051", name: "Zero" }, { id: "hotori", name: "Hotori" }, { id: "linko", name: "Linko" },
];

test("parseTime: format game dibaca, dengan dan tanpa titik setelah bulan", () => {
  assert.equal(O.parseTime("Nov. 18, 2026 19:51:32").key, "2026-11-18 19:51:32");
  assert.equal(O.parseTime("1  Nov 18, 2026 19:51:32").key, "2026-11-18 19:51:32");
  assert.equal(O.parseTime("Jan. 5, 2027 03:04:05").key, "2027-01-05 03:04:05");
});

test("parseTime: salah baca huruf pada angka waktu diperbaiki, tanggal mustahil ditolak", () => {
  assert.equal(O.parseTime("Nov. 18, 2026 l9:5l:32").key, "2026-11-18 19:51:32");
  assert.equal(O.parseTime("Nov. 18, 2026 O9:51:32").key, "2026-11-18 09:51:32");
  assert.equal(O.parseTime("Nov. 31, 2026 19:51:32"), null);
  assert.equal(O.parseTime("Nov. 18, 2026 25:51:32"), null);
  assert.equal(O.parseTime("tidak ada waktu"), null);
});

test("parseTime: urutan waktu bisa dibandingkan lewat ms", () => {
  assert.ok(O.parseTime("Nov. 18, 2026 19:51:33").ms > O.parseTime("Nov. 18, 2026 19:51:32").ms);
});

test("parseItem: Arc dan Character dengan teks OCR nyata dari layar", () => {
  assert.deepEqual(O.parseItem("Arc - Be Happy"), { kind: "arc", name: "Be Happy" });
  assert.deepEqual(O.parseItem("(: 2] Arc - Us."), { kind: "arc", name: "Us." });
  assert.deepEqual(O.parseItem("Cheraster = Ming"), { kind: "character", name: "Ming" });
  assert.deepEqual(O.parseItem("Cherasier = Ems"), { kind: "character", name: "Ems" });
  assert.deepEqual(O.parseItem("Points Gift Character - Mint"), { kind: "character", name: "Mint" });
});

test("parseItem: tanpa pemisah tetap dikenali sebagai Character, dan teks asing jadi other", () => {
  assert.equal(O.parseItem("[GharacterLlMing").kind, "character");
  assert.equal(O.parseItem("Material - Gold Coin").kind, "other");
  assert.equal(O.parseItem("").kind, "other");
});

test("parsePage: n/total dibaca, halaman di luar total ditolak", () => {
  assert.deepEqual(O.parsePage("1/136"), { page: 1, total: 136 });
  assert.deepEqual(O.parsePage(" 12 / 136 \n"), { page: 12, total: 136 });
  assert.equal(O.parsePage("137/136"), null);
  assert.equal(O.parsePage("0/5"), null);
  assert.equal(O.parsePage("abc"), null);
});

test("matchName: salah baca nyata dicocokkan ke nama terdekat", () => {
  assert.equal(O.matchName("Ming", NAMES).id, "mint");
  assert.equal(O.matchName("Ems", NAMES).id, "elyms");
  assert.equal(O.matchName("Elyms", NAMES).score, 1);
  assert.equal(O.matchName("zero", NAMES).id, "zero-1051");
});

test("matchName: teks yang tidak mirip siapa pun tidak ditebak", () => {
  assert.equal(O.matchName("Qwertyuiop", NAMES).id, null);
  assert.equal(O.matchName("", NAMES).id, null);
});

test("matchName: dua nama sama dekat ditandai ambigu agar pengguna memilih", () => {
  const r = O.matchName("Lin", [{ id: "a", name: "Linko" }, { id: "b", name: "Linka" }]);
  assert.equal(r.ambiguous, true);
});

test("rankFromPixels: emas = S, magenta = A, abu-abu atau sedikit piksel = null", () => {
  const rep = (c, n) => Array.from({ length: n }, () => c);
  assert.equal(O.rankFromPixels(rep([255, 170, 0], 400)), "S");
  assert.equal(O.rankFromPixels(rep([230, 60, 200], 400)), "A");
  assert.equal(O.rankFromPixels(rep([120, 120, 120], 400)), null);
  assert.equal(O.rankFromPixels(rep([255, 170, 0], 5).concat(rep([120, 120, 120], 400))), null);
});

const P = (page, total, rows) => ({ page, total, rows });
const ch = (time, id, rank) => ({ kind: "character", id, rank, time });
const ar = (time) => ({ kind: "arc", time });

test("assemble: halaman diurutkan, baris kembar di satu halaman tetap dua, hasil dari terlama ke terbaru", () => {
  const r = O.assemble([
    P(2, 2, [ar("2026-11-18 19:00:00"), ar("2026-11-18 18:00:00")]),
    P(1, 2, [ar("2026-11-18 21:00:00"), ar("2026-11-18 21:00:00"), ar("2026-11-18 20:00:00")]),
  ]);
  assert.deepEqual(r.errors, []);
  assert.deepEqual(r.records.map((x) => x.time), ["2026-11-18 18:00:00", "2026-11-18 19:00:00", "2026-11-18 20:00:00", "2026-11-18 21:00:00", "2026-11-18 21:00:00"]);
});

test("assemble: halaman yang sama diunggah dua kali hanya dihitung sekali", () => {
  const p1 = P(1, 2, [ar("2026-11-18 20:00:00")]);
  const r = O.assemble([p1, p1, P(2, 2, [ar("2026-11-18 19:00:00")])]);
  assert.equal(r.records.length, 2);
  assert.equal(r.warnings.some((w) => /dobel|dua kali|sama/i.test(w)), true);
});

test("assemble: halaman yang hilang menghentikan impor dan disebutkan nomornya", () => {
  const r = O.assemble([P(1, 5, [ar("2026-11-18 20:00:00")]), P(4, 5, [ar("2026-11-18 10:00:00")])]);
  assert.equal(r.errors.length > 0, true);
  assert.match(r.errors.join(" "), /2, 3/);
  assert.match(r.errors.join(" "), /5/);
});

test("assemble: halaman hilang yang berurutan diringkas jadi rentang", () => {
  const r = O.assemble([P(1, 136, [ar("2026-11-18 20:00:00")]), P(5, 136, [ar("2026-11-18 10:00:00")])]);
  assert.match(r.errors.join(" "), /2, 3, 4/);
  const r2 = O.assemble([P(1, 136, [ar("2026-11-18 20:00:00")])]);
  assert.match(r2.errors.join(" "), /2–136/);
  assert.doesNotMatch(r2.errors.join(" "), /2, 3, 4/);
});

test("assemble: total halaman yang berbeda antar gambar dianggap error", () => {
  const r = O.assemble([P(1, 5, [ar("2026-11-18 20:00:00")]), P(2, 6, [ar("2026-11-18 19:00:00")])]);
  assert.match(r.errors.join(" "), /total halaman/i);
});

test("assemble: urutan waktu yang melawan urutan halaman diberi peringatan", () => {
  const r = O.assemble([P(1, 2, [ar("2026-11-18 10:00:00")]), P(2, 2, [ar("2026-11-18 20:00:00")])]);
  assert.equal(r.warnings.some((w) => /urutan/i.test(w)), true);
});

test("toEsperData: roll dihitung per waktu berbeda, pity S dari selisih roll", () => {
  // roll 1..6; S di roll 2 dan roll 6; A di roll 4; roll 3 berisi dua baris
  const recs = [
    ar("t1"), ch("t2", "exe", "S"), ar("t3"), ar("t3"), ch("t4", "mint", "A"), ar("t5"), ch("t6", "elyms", "S"),
  ];
  const r = O.toEsperData(recs);
  assert.deepEqual(r.errors, []);
  assert.equal(r.data.total, 6);
  assert.equal(r.data.a, 1);
  assert.deepEqual(r.data.entries, [{ id: "exe", p: 2 }, { id: "elyms", p: 4 }]);
});

test("toEsperData: dua S di roll yang sama: pity kedua 1 dengan peringatan", () => {
  const r = O.toEsperData([ar("t1"), ch("t2", "exe", "S"), ch("t2", "elyms", "S")]);
  assert.deepEqual(r.data.entries, [{ id: "exe", p: 2 }, { id: "elyms", p: 1 }]);
  assert.equal(r.warnings.length > 0, true);
});

test("toEsperData: Character S tanpa nama menghasilkan error, bukan tebakan", () => {
  const r = O.toEsperData([ar("t1"), ch("t2", null, "S")]);
  assert.equal(r.errors.length > 0, true);
});

test("toEsperData: Character tanpa rank dari warna memakai rank basis data lewat rankOf", () => {
  const r = O.toEsperData([ar("t1"), ch("t2", "exe", null)], (id) => (id === "exe" ? "S" : null));
  assert.deepEqual(r.data.entries, [{ id: "exe", p: 2 }]);
});

test("toEsperData: pity di atas batas keras ditolak dengan pesan jelas", () => {
  const recs = Array.from({ length: 95 }, (_, i) => ar("t" + String(i).padStart(3, "0"))).concat(ch("t999", "exe", "S"));
  const r = O.toEsperData(recs);
  assert.equal(r.errors.some((e) => /90/.test(e)), true);
});
