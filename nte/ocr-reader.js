/* Pembaca tangkapan layar "Dice Roll Records" memakai Tesseract.js (dimuat dari /nte/vendor/tesseract, diproses di browser).
 * Hasil per gambar: { page, total, rows: [{ time, kind, name, rank }] }. Interpretasi teks ada di ocr-import-logic.js. */
(function () {
  const L = window.NteOcrImport;
  const VENDOR = "/nte/vendor/tesseract/";
  let worker = null, loading = null;

  function loadScript(src) {
    return new Promise((res, rej) => { const s = document.createElement("script"); s.src = src; s.onload = res; s.onerror = () => rej(new Error("Gagal memuat " + src)); document.head.appendChild(s); });
  }

  async function init(ver) {
    if (worker) return worker;
    return (loading ||= (async () => {
      if (!window.Tesseract) await loadScript(VENDOR + "tesseract.min.js" + (ver || ""));
      const w = await window.Tesseract.createWorker("eng", 1, { workerPath: VENDOR + "worker.min.js", corePath: VENDOR, langPath: VENDOR, gzip: false, workerBlobURL: false, cacheMethod: "none" });
      worker = w;
      return w;
    })().catch((e) => { loading = null; throw e; }));
  }

  async function toCanvas(file) {
    const bmp = await createImageBitmap(file);
    const k = Math.min(1, 2560 / bmp.width);
    const c = document.createElement("canvas");
    c.width = Math.round(bmp.width * k); c.height = Math.round(bmp.height * k);
    c.getContext("2d").drawImage(bmp, 0, 0, c.width, c.height);
    if (bmp.close) bmp.close();
    return c;
  }

  // potong area, perbesar, ubah ke abu-abu berkontras (huruf berwarna dengan garis tepi jadi lebih terbaca)
  function crop(src, x, y, w, h, scale, gray) {
    const c = document.createElement("canvas");
    c.width = Math.max(1, Math.round(w * scale)); c.height = Math.max(1, Math.round(h * scale));
    const g = c.getContext("2d", { willReadFrequently: true });
    if (gray) g.filter = "grayscale(1) contrast(1.6)";
    g.drawImage(src, x, y, w, h, 0, 0, c.width, c.height);
    return c;
  }

  function pixelsOf(src, x, y, w, h) {
    const d = src.getContext("2d", { willReadFrequently: true }).getImageData(Math.max(0, x), Math.max(0, y), Math.max(1, w), Math.max(1, h)).data;
    const out = [];
    for (let i = 0; i < d.length; i += 4) out.push([d[i], d[i + 1], d[i + 2]]);
    return out;
  }

  const PSM_AUTO = "3", PSM_LINE = "7";

  async function readImage(file, ver) {
    const w = await init(ver);
    const cv = await toCanvas(file);
    const W = cv.width, H = cv.height;
    await w.setParameters({ tessedit_pageseg_mode: PSM_AUTO, tessedit_char_whitelist: "" });
    const full = await w.recognize(cv, {}, { blocks: true });
    const lines = [];
    for (const b of full.data.blocks || []) for (const p of b.paragraphs) for (const l of p.lines) lines.push(l);
    const rowLines = lines.map((l) => ({ l, t: L.parseTime(l.text) })).filter((x) => x.t).sort((a, b) => a.l.bbox.y0 - b.l.bbox.y0);
    if (!rowLines.length) return { error: "Tabel catatan tidak ditemukan. Pakai tangkapan layar layar penuh dari tab Dice Roll Records." };
    const x0 = Math.min(...rowLines.map((r) => r.l.bbox.x0)), x1 = Math.max(...rowLines.map((r) => r.l.bbox.x1));
    const cx = (x0 + x1) / 2, last = rowLines[rowLines.length - 1].l.bbox;

    // nomor halaman "n/total" tepat di bawah tabel (cadangan: posisi relatif layar)
    let page = null;
    await w.setParameters({ tessedit_pageseg_mode: PSM_LINE, tessedit_char_whitelist: "0123456789/ " });
    // pita sempit di tengah (angka "n/total" lebarnya sekitar 0,1 lebar layar; yang lebih lebar ikut menangkap tombol Previous/Next)
    const bands = [[last.y1 + 0.015 * H, 0.075 * H, 0.11], [0.795 * H, 0.07 * H, 0.11], [last.y1 + 0.01 * H, 0.1 * H, 0.08], [0.79 * H, 0.08 * H, 0.15]];
    for (const [by, bh, bw] of bands) {
      const c = crop(cv, cx - (bw / 2) * W, by, bw * W, bh, 3, true);
      page = L.parsePage((await w.recognize(c)).data.text);
      if (page) break;
    }

    // tiap baris: sel nama dibaca ulang tersendiri, dan warna hurufnya menentukan rank
    await w.setParameters({ tessedit_pageseg_mode: PSM_LINE, tessedit_char_whitelist: "" });
    const rows = [];
    const nx = Math.round(0.29 * W), nw = Math.round(0.2 * W);
    for (const { l, t } of rowLines) {
      const cy = (l.bbox.y0 + l.bbox.y1) / 2, hh = Math.round(0.044 * H), ny = Math.round(cy - hh / 2);
      const cell = crop(cv, nx, ny, nw, hh, 2, true);
      let item = L.parseItem((await w.recognize(cell)).data.text);
      if (item.kind === "other") { const alt = L.parseItem(l.text.replace(/\d{1,2}\s*[A-Za-z]{3}\.?[\s\S]*$/, "")); if (alt.kind !== "other") item = alt; }
      rows.push({ time: t.key, kind: item.kind, name: item.name, rank: item.kind === "character" ? L.rankFromPixels(pixelsOf(cv, nx, ny, nw, hh)) : null });
    }
    return { page: page && page.page, total: page && page.total, rows };
  }

  async function dispose() { if (worker) { await worker.terminate(); worker = null; loading = null; } }

  window.NteOcrReader = { readImage, dispose };
})();
