const test = require("node:test");
const assert = require("node:assert/strict");
const ID = require("../../../nte/data/stats.json").arcs;
const EN = require("../../../nte/data/en/stats.json").arcs;

const NAMES = ["ATK %", "HP %", "DEF %", "CRIT Rate", "CRIT DMG", "Break Intensity", "Charge Efficiency"];

for (const [lang, arcs] of [["id", ID], ["en", EN]]) {
  test(`arc (${lang}): sub-stat punya jenis yang dikenal dan nilai di tiap level`, () => {
    for (const [slug, a] of Object.entries(arcs)) {
      if (!a.sub) { assert.equal(a.up, undefined, slug); continue; }
      assert.ok(NAMES.includes(a.sub), `${slug}: ${a.sub}`);
      assert.equal(a.pct, a.sub !== "Break Intensity", slug);
      assert.equal(a.up.length, a.atk.length, slug);
      assert.ok(a.up.every((v) => v > 0), `${slug}: ada nilai 0`);
    }
  });

  test(`arc (${lang}): Dotted Horizon = CRIT DMG 19,2% di Lv.1 dan 48% di Lv.80`, () => {
    const a = arcs["dotted-horizon"];
    assert.deepEqual([a.sub, a.up[0], a.up[79]], ["CRIT DMG", 0.192, 0.48]);
  });

  test(`arc (${lang}): Cosmos Daze tetap ATK 25% di Lv.80`, () => {
    const a = arcs["cosmos-daze-wild-reverie"];
    assert.deepEqual([a.sub, a.up[79]], ["ATK %", 0.25]);
  });
}

test("setiap Arc punya stat utama (ATK) dan sub-stat sampai Lv.80", () => {
  const fs = require("node:fs");
  const path = require("node:path");
  const J = (n) => JSON.parse(fs.readFileSync(path.join(__dirname, "../../../nte/data", n), "utf8"));
  const arcs = J("arcs.json"), stats = J("stats.json").arcs, en = J("en/stats.json").arcs;
  for (const a of arcs) for (const [lang, s] of [["id", stats[a.slug]], ["en", en[a.slug]]]) {
    assert.ok(s, `${a.slug} (${lang}) tanpa stat`);
    assert.ok(s.atk.length >= 20 && s.atk.every((v) => v > 0), `${a.slug} ATK`);
    assert.ok(s.sub && s.up.length === s.atk.length && s.up[s.up.length - 1] > 0, `${a.slug} sub-stat`);
    assert.equal(s.atk.length, s.caps[s.caps.length - 1], `${a.slug} panjang level`);
  }
});

test("baris Arc di tab Build menampilkan ATK dan sub-stat Lv.80", () => {
  const app = require("node:fs").readFileSync(require("node:path").join(__dirname, "../../../nte/app.js"), "utf8");
  assert.match(app, /arcSubText\(arcStats\[a\.slug\]\)/);
  assert.match(app, /const arcSubText = /);
});
