const test = require("node:test");
const assert = require("node:assert/strict");
const Em = require("../../../nte/embargo-logic.js");
const rules = require("../../../nte/data/embargo.json");

const before = Date.parse("2027-01-12T23:59:00+07:00");
const after = Date.parse("2027-01-13T00:00:00+07:00");

test("aktif sebelum tanggal rilis dan mati tepat saat tanggalnya tiba", () => {
  assert.ok(Em.active(rules, before));
  assert.equal(Em.active(rules, after), null);
});

test("menghapus Esper, Arc, kunci statistik, item, dan butir artikel milik Ellie", () => {
  const E = Em.active(rules, before);
  const data = {
    espers: [{ slug: "nitsa", id: "1043" }, { slug: "ellie", id: "1044" }],
    stats: { espers: { 1043: { a: 1 }, 1044: { a: 2 } }, arcs: { "e8-q": 1, "flower-box-theater": 2 } },
    items: [{ id: "CharacterCard_1044" }, { id: "Affection_50_1044" }, { id: "CharacterCard_1043" }],
    teams: [{ members: [{ slug: "nitsa" }, { slug: "ellie" }] }],
    build: { arcs: ["e8-q", "flower-box-theater"] },
    versi: [{ t: "Ellie", link: "/esper/ellie", img: [{ n: "Ellie" }] }, { t: "Lelang", img: [{ n: "Ellie" }, { n: "Nitsa" }] }],
  };
  assert.deepEqual(Em.scrub(data, E), {
    espers: [{ slug: "nitsa", id: "1043" }],
    stats: { espers: { 1043: { a: 1 } }, arcs: { "e8-q": 1 } },
    items: [{ id: "CharacterCard_1043" }],
    teams: [{ members: [{ slug: "nitsa" }] }],
    build: { arcs: ["e8-q"] },
    versi: [{ t: "Lelang", img: [{ n: "Nitsa" }] }],
  });
});

test("setelah tanggalnya data tidak diubah", () => {
  const d = [{ slug: "ellie" }];
  assert.equal(Em.scrub(d, Em.active(rules, after)), d);
});

test("item Ellie bernama internal Eri ikut tersembunyi, figur Asahi Inori yang sudah rilis tetap tampil", () => {
  const E = Em.active(rules, before);
  const ids = ["Dicelimite_Eri", "WeaponGacha_Eri", "1044_LotteryShow_Eri", "Figure_eri_02_001", "fork_choosebox_eri",
    "BusinessCard_Characterawaken_Eri", "Fashion_glide_1044", "Figure_eri_01_001", "Dicelimite_Nitsa", "fork_choosebox_elyms"];
  assert.deepEqual(Em.scrub(ids.map((id) => ({ id })), E).map((x) => x.id), ["Figure_eri_01_001", "Dicelimite_Nitsa", "fork_choosebox_elyms"]);
});
