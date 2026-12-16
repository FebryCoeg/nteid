/* Logika impor riwayat "Dice Roll Records" dari tangkapan layar (tanpa DOM dan tanpa OCR).
 * Teks hasil OCR dianggap tak tepercaya: setiap fungsi menolak atau menandai yang meragukan, tidak menebak.
 * Satu roll = satu waktu perolehan yang berbeda; pity S dihitung dari selisih nomor roll. */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.NteOcrImport = factory();
})(typeof self !== "undefined" ? self : this, function () {
  const PAGE_SIZE = 5, ESPER_HARD = 90, MIN_COLOR_PX = 60;
  const MONTHS = { jan: 1, feb: 2, mar: 3, apr: 4, may: 5, jun: 6, jul: 7, aug: 8, sep: 9, oct: 10, nov: 11, dec: 12 };

  function lev(a, b) {
    const m = a.length, n = b.length;
    if (!m) return n;
    if (!n) return m;
    let prev = Array.from({ length: n + 1 }, (_, j) => j);
    for (let i = 1; i <= m; i++) {
      const cur = [i];
      for (let j = 1; j <= n; j++) cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      prev = cur;
    }
    return prev[n];
  }
  const sim = (a, b) => (a || b ? 1 - lev(a, b) / Math.max(a.length, b.length) : 0);
  const fixDigits = (s) => s.replace(/[Oo]/g, "0").replace(/[lI|]/g, "1");

  // "Nov. 18, 2026 19:51:32" -> { key: "2026-11-18 19:51:32", ms }
  function parseTime(text) {
    const m = /([A-Za-z]{3})\.?\s*(\d{1,2})\s*,\s*(\d{4})\s+([0-9OolI|]{1,2})\s*:\s*([0-9OolI|]{2})\s*:\s*([0-9OolI|]{2})/.exec(String(text || ""));
    if (!m) return null;
    const mon = MONTHS[m[1].toLowerCase()];
    const [d, y, h, mi, s] = [+m[2], +m[3], +fixDigits(m[4]), +fixDigits(m[5]), +fixDigits(m[6])];
    if (!mon || h > 23 || mi > 59 || s > 59) return null;
    const ms = Date.UTC(y, mon - 1, d, h, mi, s);
    const t = new Date(ms);
    if (t.getUTCMonth() !== mon - 1 || t.getUTCDate() !== d) return null;
    const p = (n) => String(n).padStart(2, "0");
    return { key: `${y}-${p(mon)}-${p(d)} ${p(h)}:${p(mi)}:${p(s)}`, ms };
  }

  // Sel "Item Name": "Character - Mint", "Arc - Be Happy". Awalan berwarna sering salah baca ("Cheraster"), jadi dicocokkan samar.
  function parseItem(text) {
    const t = String(text || "").trim();
    if (!t) return { kind: "other", name: "" };
    const tidy = (s) => s.trim().replace(/[\[\]{}()|]+$/g, "").replace(/^[\[\]{}()|]+/g, "").trim();
    const m = /([A-Za-z]{3,})\s*[-–—=~:]\s*(.+)$/.exec(t);
    if (m) {
      const w = m[1].toLowerCase();
      const kind = sim(w, "character") >= 0.6 ? "character" : w.length <= 4 && sim(w, "arc") >= 0.66 ? "arc" : "other";
      return { kind, name: tidy(m[2]) };
    }
    const letters = t.replace(/[^A-Za-z]/g, "");
    if (letters.length >= 9 && sim(letters.slice(0, 9).toLowerCase(), "character") >= 0.75) return { kind: "character", name: letters.slice(9) };
    return { kind: "other", name: tidy(t) };
  }

  function parsePage(text) {
    const m = /(\d{1,4})\s*\/\s*(\d{1,4})/.exec(String(text || ""));
    if (!m) return null;
    const page = +m[1], total = +m[2];
    return page >= 1 && total >= 1 && page <= total ? { page, total } : null;
  }

  // Cocokkan nama hasil OCR ke daftar { id, name }. Tidak yakin -> id null. Dua kandidat sama dekat -> ambiguous.
  function matchName(raw, names) {
    const norm = (s) => String(s || "").toLowerCase().replace(/[^a-z0-9]/g, "");
    const a = norm(raw);
    if (!a) return { id: null, score: 0, ambiguous: false };
    const scored = names.map((n) => ({ id: n.id, score: sim(a, norm(n.name)) })).sort((x, y) => y.score - x.score);
    const best = scored[0], second = scored[1];
    if (!best || best.score < 0.5) return { id: null, score: best ? best.score : 0, ambiguous: false };
    return { id: best.id, score: best.score, ambiguous: !!second && best.score < 1 && second.score >= best.score - 0.1 };
  }

  // Warna huruf nama: emas = S, magenta = A, selain itu (abu-abu) tidak berwarna. `pixels` = [[r,g,b], ...] dari sel nama.
  function rankFromPixels(pixels) {
    let gold = 0, magenta = 0;
    for (const [r, g, b] of pixels) {
      const mx = Math.max(r, g, b), mn = Math.min(r, g, b);
      if (!mx || (mx - mn) / mx <= 0.55 || mx / 255 <= 0.6) continue;
      let h;
      const d = mx - mn;
      if (mx === r) h = ((g - b) / d + 6) % 6;
      else if (mx === g) h = (b - r) / d + 2;
      else h = (r - g) / d + 4;
      h *= 60;
      if (h >= 15 && h <= 65) gold++;
      else if (h >= 275 && h <= 345) magenta++;
    }
    if (Math.max(gold, magenta) < MIN_COLOR_PX) return null;
    return gold >= magenta ? "S" : "A";
  }

  // Gabungkan halaman dari banyak gambar. Halaman 1 = terbaru; hasil `records` diurutkan dari terlama ke terbaru.
  function assemble(pages) {
    const errors = [], warnings = [], byPage = new Map();
    const totals = new Set(pages.map((p) => p.total));
    if (totals.size > 1) errors.push(`Total halaman tidak sama antar gambar (${[...totals].join(" dan ")}). Pastikan semua gambar dari daftar yang sama.`);
    for (const p of pages) {
      if (byPage.has(p.page)) warnings.push(`Halaman ${p.page} ada di lebih dari satu gambar (dobel); hanya satu yang dipakai.`);
      else byPage.set(p.page, p);
    }
    const total = Math.max(0, ...totals);
    const missing = [];
    for (let i = 1; i <= total; i++) if (!byPage.has(i)) missing.push(i);
    // deret panjang diringkas: "2–136", deret pendek ditulis satu per satu
    const spans = [];
    for (let i = 0; i < missing.length;) {
      let j = i;
      while (j + 1 < missing.length && missing[j + 1] === missing[j] + 1) j++;
      if (j - i + 1 >= 5) spans.push(`${missing[i]}–${missing[j]}`);
      else for (let k = i; k <= j; k++) spans.push(String(missing[k]));
      i = j + 1;
    }
    if (missing.length) errors.push(`Halaman yang belum ada: ${spans.join(", ")} (dari ${total}). Semua halaman dibutuhkan agar hitungan pity benar.`);
    const order = [...byPage.keys()].sort((a, b) => a - b);
    const newestFirst = [];
    for (const n of order) {
      const p = byPage.get(n);
      if (n < total && p.rows.length !== PAGE_SIZE) warnings.push(`Halaman ${n} hanya terbaca ${p.rows.length} dari ${PAGE_SIZE} baris.`);
      newestFirst.push(...p.rows);
    }
    const records = newestFirst.reverse();
    for (let i = 1; i < records.length; i++) {
      if (records[i].time < records[i - 1].time) { warnings.push("Urutan waktu tidak sesuai urutan halaman; periksa ulang gambar atau waktu yang terbaca."); break; }
    }
    return { records, errors, warnings, total };
  }

  // records (terlama -> terbaru) -> data tab Esper tracker { total, a, entries: [{ id, p }] }.
  function toEsperData(records, rankOf) {
    const errors = [], warnings = [];
    let roll = 0, prev = null, lastS = 0, a = 0;
    const entries = [];
    for (const r of records) {
      if (r.time !== prev) { roll++; prev = r.time; }
      if (r.kind !== "character") continue;
      const rank = r.rank || (r.id && rankOf ? rankOf(r.id) : null);
      if (rank === "A") a++;
      if (rank !== "S") continue;
      if (!r.id) { errors.push(`Character S pada roll ke-${roll} belum punya nama. Pilih namanya dulu.`); continue; }
      let p = roll - lastS;
      if (p === 0) { p = 1; warnings.push(`Dua S-Class di roll ke-${roll}; pity yang kedua dicatat 1.`); }
      if (p > ESPER_HARD) errors.push(`Pity ${p} pada roll ke-${roll} melebihi hard pity ${ESPER_HARD}: ada S-Class yang tidak terbaca atau halaman yang kurang.`);
      entries.push({ id: r.id, p });
      lastS = roll;
    }
    return { data: { total: roll, a, entries }, errors, warnings };
  }

  return { parseTime, parseItem, parsePage, matchName, rankFromPixels, assemble, toEsperData, PAGE_SIZE };
});
