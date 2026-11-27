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
