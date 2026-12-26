/* Menyembunyikan konten yang belum rilis resmi (leak) sampai tanggal tertentu, lalu otomatis tampil.
 * Aturan ada di nte/data/embargo.json. Dipakai app.js saat memuat data, dan oleh `node --test`.
 * Padanan Python untuk halaman statis: tools/nte/embargo.py. */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.Embargo = factory();
})(typeof self !== "undefined" ? self : this, function () {
  // gabungkan aturan yang belum lewat tanggalnya; null bila tidak ada yang aktif
  function active(rules, now) {
    const t = now === undefined ? Date.now() : +now;
    const on = (Array.isArray(rules) ? rules : []).filter((r) => r && Date.parse(r.until) > t);
    if (!on.length) return null;
    const pats = on.filter((r) => r.idPattern).map((r) => new RegExp(r.idPattern));
    return {
      keys: new Set(on.flatMap((r) => (r.keys || []).map(String))),
      names: new Set(on.flatMap((r) => r.names || [])),
      routes: new Set(on.flatMap((r) => (r.routes || []).map((x) => "/" + String(x).replace(/^\/+|\/+$/g, "")))),
      pats,
    };
  }

  function hidden(v, E) {
    if (typeof v === "string") return E.keys.has(v);
    if (!v || typeof v !== "object" || Array.isArray(v)) return false;
    if (v.slug !== undefined && E.keys.has(String(v.slug))) return true;
    if (v.id !== undefined) {
      const id = String(v.id);
      if (E.keys.has(id) || E.pats.some((p) => p.test(id))) return true;
    }
    if (typeof v.n === "string" && E.names.has(v.n)) return true; // gambar di artikel versi
    if (typeof v.char === "string" && E.names.has(v.char)) return true; // kostum
    if (typeof v.link === "string" && E.routes.has("/" + v.link.replace(/^\/+|\/+$/g, ""))) return true;
    return false;
  }

  // salinan data tanpa elemen dan kunci yang disembunyikan
  function scrub(data, E) {
    if (!E) return data;
    if (Array.isArray(data)) return data.filter((v) => !hidden(v, E)).map((v) => scrub(v, E));
    if (data && typeof data === "object") {
      const out = {};
      for (const [k, v] of Object.entries(data)) if (!E.keys.has(k)) out[k] = scrub(v, E);
      return out;
    }
    return data;
  }

  return { active, hidden, scrub };
});
