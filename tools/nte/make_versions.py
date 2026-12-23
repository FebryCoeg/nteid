"""Isi halaman Versi & Patch -> nte/data/versions.json

Ditulis tangan (diringkas dan diterjemahkan ke bahasa Indonesia) dari catatan patch resmi
. Tiap versi menjadi satu artikel di /versi/<id>. Tambah versi baru dengan menaruh entrinya DI AWAL daftar VERSIONS,
lalu jalankan:  python tools/nte/make_versions.py

Format item: {"t": judul, "d": isi, "tag": label kecil, "date": periode, "link": halaman di situs}
"""
import json
from pathlib import Path

OFFICIAL = "https://nte.perfectworld.com/en/article/news/gamenews/20261109/264948.html"

OFFICIAL16 = "https://nte.perfectworld.com/en/article/news/gamenews/20261221/265734.html"

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "nte" / "data"


def _load(name):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


_ESPERS = {x["slug"]: x for x in _load("espers")}
_ARCS = {x["slug"]: x for x in _load("arcs")}
_VEH = {x["name"]: x for x in _load("vehicles")}
_FASH = {x["name"]["en"]: x for x in _load("fashion")}
_STORY = {x["title"]["en"]: x for x in _load("story")}
_ITEMS = {x["id"]: x for x in _load("items")["items"]}


def _ok(path):
    assert (ROOT / "nte" / path).exists(), path
    return path


def E(slug):   # potret Esper
    return {"s": _ok(_ESPERS[slug]["portrait"]), "k": "art", "n": _ESPERS[slug]["name"]}


def A(slug):   # ikon Arc
    return {"s": _ok(_ARCS[slug]["icon"]), "k": "ico", "n": _ARCS[slug]["name"]}


def V(name):   # ikon kendaraan
    return {"s": _ok(_VEH[name]["icon"]), "k": "ico", "n": name}


def F(name):   # ilustrasi kostum
    return {"s": _ok(_FASH[name]["image"]), "k": "art", "n": name}


def S_(title):  # gambar bab cerita
    return {"s": _ok(_STORY[title]["image"]), "k": "wide", "n": title}


def K(name):   # key visual resmi / ilustrasi event (nte/img/versi, dibuat make_versi_images.py)
    return {"s": _ok(f"img/versi/{name}.webp"), "k": "wide", "n": name}


def I(iid):    # ikon item
    return {"s": _ok(_ITEMS[iid]["icon"]), "k": "ico", "n": _ITEMS[iid]["name"]}


V15 = {
    "id": "1.5",
    "title": "Once Upon a Glitched Call",
    "released": "11 November 2026",
    "end": "23 Desember 2026",
    "phases": [
        {"n": "Fase 1", "range": "11 Nov – 2 Des 2026", "note": "Elyms debut, Shinku rerun"},
        {"n": "Fase 2", "range": "2 Des – 23 Des 2026", "note": "Exe debut"},
    ],
    "art": E("elyms"),
    "cover": K("v15-kv"),
    "published": "13 November 2026",
    "lead": "Update 1.5 membawa episode utama baru \"Meet Me in the Data Stream\", Esper baru Elyms (lalu Exe di fase 2), "
            "mode tank, event City Logistics, kendaraan baru, dan banyak perbaikan kenyamanan.",
    "sources": [
        {"name": "Catatan patch resmi (nte.perfectworld.com)", "url": OFFICIAL},
        {"name": "Trailer NTE Version 1.5 PV (YouTube)", "url": "https://youtu.be/4mdb_aRMVF4"},
    ],
    "sections": [
        {
            "id": "esper", "title": "Esper & Banner", "open": True,
            "items": [
                {"t": "Elyms", "img": [E("elyms")], "tag": "Esper baru · S-Class · Limited", "link": "/esper/elyms",
                 "date": "11 Nov – 2 Des 2026",
                 "d": "Esper Cosmos dengan peran Buff, Instant Cycle, DMG Boost, dan Burst DPS (sesuai data game). "
                      "Hadir lewat Limited Board \"Android Dreams\" bersama karakter A-class Mint, Edgar, dan Adler. "
                      "Board ini membawa glider \"Joy Buoy\", livery Novus A001 \"+Friend & Rescue+\", dan kostum Elyms \"Drifting Petals\". "
                      "Hadiah bonus tersedia di milestone 50, 120, dan 200 total roll lewat halaman Skin Perks."},
                {"t": "Exe", "img": [E("exe")], "tag": "Esper baru · S-Class · Limited (Fase 2)", "link": "/esper/exe",
                 "date": "2 Des – 23 Des 2026",
                 "d": "Esper Chaos dengan peran Damage, Main DPS, dan Summoner (sesuai data game). Debut di fase 2 lewat Limited Board miliknya."},
                {"t": "Shinku (rerun)", "img": [E("shinku")], "tag": "Rerun · S-Class · Limited", "link": "/esper/shinku",
                 "date": "11 Nov – 2 Des 2026",
                 "d": "Kembali lewat Limited Board \"Before the Dawn\" bersama Mint, Edgar, dan Adler. Ada livery glider \"Overcast Canopy\", "
                      "livery Blizzard-V4 \"Hidden Dragon\", dan kostum \"Student of Terrasea\". Di data game, Esper ini sempat tercatat dengan nama Crimson. "
                      "Hanya roll di board yang sama yang dihitung untuk Resolve Perks, dan tiap board dihitung terpisah."},
                {"t": "Syarat membuka banner", "tag": "Info",
                 "d": "Selesaikan quest utama \"Prologue - A New Destination - Head to Eibon Antique Shop\" untuk bisa memakai board karakter baru."},
            ],
        },
        {
            "id": "arc", "title": "Arc Baru", "open": True,
            "items": [
                {"t": "Echoes on Hold", "img": [A("echoes-on-hold")], "tag": "Arc S-Class · Limited · tipe Solid", "link": "/arc/echoes-on-hold",
                 "date": "11 Nov – 2 Des 2026",
                 "d": "Arc khas Elyms. Hanya didapat lewat program Arc Research \"Echo Special\" memakai Tri-Key atau Echo Key (menu Arc Shop > Arc Research Program)."},
                {"t": "Blushing Mirage (rerun)", "img": [A("blushing-mirage")], "tag": "Arc S-Class · Rerun · tipe Synthesis", "link": "/arc/blushing-mirage",
                 "d": "Arc khas Shinku. Hanya lewat program Arc Research \"Resolve Special\" memakai Tri-Key atau Resolve Key."},
                {"t": "Dotted Horizon", "img": [A("dotted-horizon")], "tag": "Arc S-Class · tipe Plasma", "link": "/arc/dotted-horizon",
                 "d": "Arc bertipe Plasma, tipe yang sama dengan Exe, sehingga cocok dipasangkan dengannya."},
            ],
        },
        {
            "id": "cerita", "title": "Cerita & Konten Baru", "open": True,
            "items": [
                {"t": "Episode utama: Meet Me in the Data Stream", "img": [S_("Meet Me in the Data Stream")], "tag": "Cerita utama", "link": "/cerita",
                 "d": "Episode baru yang terbuka setelah menamatkan episode \"The Witch\". Ceritanya berawal dari legenda tentang mimpi bertemu teman lama yang "
                      "meninggalkan \"nomor tidak valid\", lalu sebuah panggilan masuk di dalam mimpi. Muncul pertanyaan: apakah kapten dan letnan ETD-6 menghilang "
                      "dalam misi rahasia, dan apakah Anomali tingkat tinggi atau kejahatan Anomali ada di baliknya?"},
                {"t": "Anomaly Pilgrimage: Amber Broodmother", "tag": "Boss mingguan",
                 "d": "Terbuka setelah menamatkan episode \"Fogden Game\". Boss ini muncul sebagai tantangan Anomaly Pilgrimage."},
                {"t": "City Hangouts dan Home Time Elyms", "img": [E("elyms")], "tag": "Bond",
                 "d": "Cerita City Hangouts dan mode undangan Home Time dengan Elyms, terbuka setelah punya Elyms dan mencapai Bond Level tertentu. "
                      "Ada juga quest Bond, ikut duduk di kursi penumpang kendaraan, dan tutorial tempur Elyms."},
            ],
        },
        {
            "id": "fitur", "title": "Fitur & Mode Baru", "open": False,
            "items": [
                {"t": "City Logistics", "img": [I("Avatar_Logistics")], "tag": "Sistem baru · event", "date": "11 Nov – 23 Des 2026",
                 "d": "Event terbatas dengan quest khusus. Menyelesaikannya memberi token \"Kool\" yang bisa ditukar di Event Shop, ditambah hadiah level Reputasi."},
                {"t": "Full Tank Ahead", "img": [V("Iron Ogre")], "tag": "Event · mode tank", "date": "19 Nov (09.00 WIB) – 23 Des 2026",
                 "d": "Event peluncuran tank TerraX \"Iron Ogre\". Mata uangnya \"TX Token\" untuk ditukar di Event Shop."},
                {"t": "Volley Star", "tag": "Peringkat", "d": "Ditambahkan sistem peringkat PvP."},
                {"t": "Going, Going, Gone!", "tag": "Mini game",
                 "d": "Etalase koleksi, laporan saat pertandingan, riwayat pertandingan, asisten lelang baru Elyms, koleksi baru, dan penyesuaian peluang muncul beberapa koleksi."},
                {"t": "Shadow-n-Seek", "tag": "Mini game",
                 "d": "Bot AI mengisi slot kosong kalau antrean terlalu lama, dan posisi beberapa objek diacak tiap pertandingan."},
                {"t": "Akane Rin", "img": [E("akane-rin")], "tag": "Fitur karakter", "d": "Bisa merekam gitar, membagikan kode musik, dan membagikan Bagel."},
                {"t": "Pop-Up Divination House", "tag": "Item dunia terbuka",
                 "d": "Bangunan yang bisa dipasang dan dibongkar di dunia terbuka. Terbuka di total progres 5.100 pada event Fortune's Bounty."},
            ],
        },
        {
            "id": "kosmetik", "title": "Kendaraan, Kostum & Aksesori", "open": False,
            "items": [
                {"t": "Iron Ogre", "img": [V("Iron Ogre")], "tag": "Kendaraan · tank mini",
                 "d": "Dari Mystery Box \"Open Roads Ahead\". Menembakkan peluru ledak untuk membersihkan Anomali dan preman di jalan, dan dipakai juga di mode Full Tank Ahead."},
                {"t": "Prototype Land Overlord 001", "img": [V("Prototype Land Overlord 001")], "tag": "Kendaraan", "d": "Kendaraan bergaya wahana anak yang memakai Fons untuk dorongan kecepatan. Dari Mystery Box \"Open Roads Ahead\"."},
                {"t": "Ori-LV03 dan C001", "img": [V("Ori-LV03"), V("C001")], "tag": "Kendaraan",
                 "d": "Ori-LV03 adalah hadiah level Reputasi event City Logistics. C001 dibeli di Event Shop dengan token Kool."},
                {"t": "Kostum Elyms: Y2K Mystique", "img": [F("Y2K Mystique")], "tag": "Shop · permanen", "date": "diskon 11 Nov – 23 Des 2026",
                 "d": "Harga diskon 2.680 Riftcrystal dari 3.280 (hemat 18%), selama periode diskon."},
                {"t": "Kostum Elyms: Drifting Petals dan Windflower", "img": [F("Drifting Petals"), F("Windflower")], "tag": "Kostum",
                 "d": "Drifting Petals dari board \"Android Dreams\" atau halaman event Dialing Perks. Windflower terbuka di Bond Level 10 bersama Elyms."},
                {"t": "Aksesori Tiny Friend dan Eagle Eye", "img": [I("Pendant_8"), I("Pendant_9")], "tag": "Aksesori",
                 "d": "Tiny Friend terbuka di total progres 3.000 event Fortune's Bounty. Eagle Eye didapat dari \"Forward Momentum Skin Bundle\" di Mall > Gift Center."},
            ],
        },
        {
            "id": "event", "title": "Event & Hadiah", "open": True,
            "items": [
                {"t": "Open Roads Ahead (Mystery Box)", "img": [V("Iron Ogre"), V("Prototype Land Overlord 001"), I("Frame_MangHe_005")], "tag": "Event", "date": "11 Nov – 23 Des 2026",
                 "d": "15 kotak. Kotak pertama seharga 50.000 Fons atau 50 Annulith dan harganya naik tiap kotak. Membuka semuanya membuka seluruh hadiah: kendaraan Iron Ogre dan "
                      "Prototype Land Overlord 001, livery \"Caution: Graffiti!\", frame avatar \"Wayfinder\", namecard \"The Open Road\", Fabricated Dice, A Handwritten Letter, dan lainnya."},
                {"t": "Circle Gifts", "img": [I("Dicelimite")], "tag": "Login", "date": "11 Nov – 23 Des 2026", "d": "Login total 7 hari mendapat Solid Dice x10."},
                {"t": "City Logistics", "tag": "Event", "date": "11 Nov – 23 Des 2026",
                 "d": "Selesaikan quest terbatas untuk token Kool. Menamatkan semuanya memberi namecard \"Big Dreams\". Event Shop berisi kendaraan C001, gelar \"Hethereau Delivery King\", "
                      "case ponsel \"Five-Star Reviews\", avatar \"Kool\", dan lainnya. Level Reputasi memberi Ori-LV03, Annulith, Floe Cinema Ticket, Elite Hunter Guide, dan Chaotic Dye."},
                {"t": "Hunter's Crucible: Breakthrough", "img": [I("CharacterUpMaterial_lv3"), I("WeaponUpMaterial_lv3")], "tag": "Event", "date": "11 Nov – 23 Des 2026",
                 "d": "Tamatkan stage tantangan untuk gelar \"Hunter's Crucible - Blade Honed\" (efek visualnya berubah sesuai total poin), Annulith, Fabricated Dice, Fons, Elite Hunter Guide, dan Chaotic Dye."},
                {"t": "Fortune's Bounty", "img": [I("Pendant_8")], "tag": "Event", "date": "11 Nov – 23 Des 2026",
                 "d": "Kumpulkan Fortune Coins. Hadiah milestone: Pop-Up Divination House, aksesori Tiny Friend, jejak ban \"Hyperflame\", asap ban \"Neonbula\", Solid Dice, Fabricated Dice, dan kotak material."},
                {"t": "Circle Bounty (panduan versi 1.5)", "img": [I("combat_68")], "tag": "Event", "date": "11 Nov – 22 Des 2026",
                 "d": "Butuh quest utama \"Relax Time\". Selesaikan Circle Quest untuk EXP dan rank. Ada Elite Hunter Supplies (Annulith x680, Solid Dice x4, Fabricated Dice x2, Fons x950.000, dan lainnya) "
                      "dan Honor Hunter Supplies (tambahan avatar \"Long Time No See\", frame \"Who's Calling?\", namecard \"City of Wonders\"). Arc-light Trove II memberi pilihan salah satu Arc Fluff of ... atau Fons x2.000.000."},
                {"t": "Full Tank Ahead", "tag": "Event", "date": "19 Nov (09.00 WIB) – 23 Des 2026", "d": "Event peluncuran Iron Ogre. Hadiah Event Shop: Annulith, Floe Cinema Ticket, Fons, Elite Hunter Guide, Chaotic Dye."},
                {"t": "Fishing Frenzy", "img": [I("EquipmentUpMaterial_lv3")], "tag": "Event", "date": "23 Nov – 23 Des 2026", "d": "Memancing di titik \"Sea Angler\" Nacupeda Park dan naikkan level memancing. Hadiah: Annulith, Floe Cinema Ticket, Elite Hunter Guide, Chaotic Dye, dan boss Manhole."},
                {"t": "Pixel Surge", "tag": "Event", "date": "16 Nov – 23 Nov 2026",
                 "d": "Hadiah dobel saat memakai Character Pixels di Houdinii's Magic Stage, Houdinii's Schemes, Bubble Can Factory, dan Rabbit Hole. Batas dobel 120 per hari (sisa terbawa), total 840."},
                {"t": "Gold Clash", "img": [I("steal_gold")], "tag": "Event", "date": "23 Nov – 7 Des 2026", "d": "Efisiensi Fons 2x di Pink Paws Heist."},
            ],
        },
        {
            "id": "qol", "title": "Perbaikan & Kenyamanan", "open": False,
            "items": [
                {"t": "Penyimpanan melimpah", "tag": "Kenyamanan",
                 "d": "Kelebihan City Stamina berubah jadi City Stamina Reserve (maksimal 1.000), dan kelebihan Character Pixels jadi Photo Paper Supply (maksimal 2.400)."},
                {"t": "Resource Overview", "tag": "Kenyamanan",
                 "d": "Panel untuk melihat progres Annulith, Solid Dice, Fabricated Dice, dan Tri-Key beserta pintasannya. Tampilan total progres di Mac dan iOS menyusul."},
                {"t": "Esper Ability dan Upgrade Target", "tag": "Kenyamanan",
                 "d": "Esper Ability bisa dinaikkan ke level target tertentu, dan ada Upgrade Target untuk melacak material Ascension."},
                {"t": "Auto-drive mode Free Roam", "tag": "Kendaraan", "d": "Mengemudi otomatis kini punya mode bebas jalan-jalan."},
                {"t": "Impor Blueprint", "tag": "Rumah", "d": "Furnitur yang kurang bisa dibeli sekali klik saat mengimpor Blueprint."},
                {"t": "Lain-lain", "tag": "Kenyamanan",
                 "d": "Opsi hapus Map Pin sekali klik, pengaturan putar langsung animasi First Meeting Replay (Settings > Control), item sumber kini langsung menuju stage tantangan, "
                      "tampilan hadiah Awakening ke-6 diperbaiki, dukungan controller dan terjemahan beberapa bahasa membaik, dan sebagian aksesori kini cocok untuk lebih banyak karakter."},
                {"t": "Grafis", "tag": "Performa", "d": "Dukungan Snapdragon ANF di HP, serta NVIDIA RTX Spark dan AMD FSR 4 di PC."},
            ],
        },
        {
            "id": "bug", "title": "Perbaikan Bug", "open": False,
            "items": [
                {"t": "Akane Rin", "img": [E("akane-rin")], "tag": "Bug", "d": "Dodge dan Critical Riposte tidak bisa tersambung ke serangan dasar berikutnya saat Basic Attack ditahan. Sudah diperbaiki."},
                {"t": "Shinku", "img": [E("shinku")], "tag": "Bug",
                 "d": "Animasi meluncur yang kadang janggal diperbaiki. Pasif \"Menacing Gaze\" di Beyond the Rails kini mulai dari stack penuh saat masuk atau mengulang stage."},
                {"t": "Anomaly Hunt: Black Tome", "tag": "Bug",
                 "d": "Kombinasi Redirect Linko dengan Synced Strike Xiaozhen saat karakter terbelenggu boss tidak lagi memberi lonjakan damage yang tidak wajar."},
                {"t": "Serenetti Manor (multiplayer)", "tag": "Bug", "d": "Pemain kini bisa menyerang Anomali \"Huggy Vines\"."},
                {"t": "Lain-lain", "tag": "Bug", "d": "Beberapa crash dan masalah lain yang sudah diketahui diperbaiki."},
            ],
        },
        {
            "id": "update", "title": "Maintenance, Kompensasi & Cara Update", "open": False,
            "items": [
                {"t": "Maintenance", "tag": "Jadwal", "date": "11 Nov 2026",
                 "d": "05.00 – 10.00 WIB, bisa maju atau mundur tergantung progres. Login tidak tersedia selama maintenance, dan \"Pink Paws Heist\" ditutup sementara sejak 04.30 WIB."},
                {"t": "Kompensasi", "img": [I("Annulith_x300")], "tag": "Hadiah",
                 "d": "Annulith x300 untuk maintenance dan Annulith x300 untuk perbaikan bug, dikirim lewat surat dalam game. Berlaku untuk Appraiser yang membuat karakter sebelum 11 Nov 2026, 05.00 WIB. Klaim sebelum surat kedaluwarsa."},
                {"t": "Pengingat", "tag": "Info",
                 "d": "Limited Board Akane Rin \"Dazzling Star\" berakhir 11 Nov 2026, 04.59 WIB. Tukarkan hadiah kosmetiknya di halaman event Void Perks sebelum itu."},
                {"t": "Cara update", "tag": "Panduan",
                 "d": "PC dan Epic: tutup game, buka launcher lagi, klik Update. Steam: tutup game, mulai ulang Steam, Library > NTE > Update. Android: jalankan game dan ikuti petunjuk. "
                      "iOS dan Mac: lewat App Store. PlayStation: menu sistem > pilih NTE > OPTIONS > Check for Update."},
            ],
        },
    ],
}


# Gambar tambahan per (id bagian, judul butir); menimpa "img" bawaan butir itu.
EXTRA = {
    ("esper", "Elyms"): [K("elyms-kv")],
    ("esper", "Exe"): [K("exe-kv")],
    ("esper", "Syarat membuka banner"): [K("v15-kv")],
    ("fitur", "City Logistics"): [I("Avatar_Logistics"), I("BusinessCard_Logistics"), V("C001")],
    ("fitur", "Full Tank Ahead"): [V("Iron Ogre")],
    ("event", "City Logistics"): [I("Avatar_Logistics"), I("BusinessCard_Logistics"), I("LogisticsExp")],
    ("event", "Full Tank Ahead"): [K("event-tank")],
    ("event", "Fishing Frenzy"): [K("event-fishing")],
    ("event", "Pixel Surge"): [I("Stamina"), I("BackupStamina")],
    ("update", "Maintenance"): [K("v15-maintenance")],
    ("update", "Pengingat"): [E("akane-rin")],
    ("fitur", "Going, Going, Gone!"): [E("elyms")],
    ("qol", "Penyimpanan melimpah"): [I("Stamina"), I("BackupStamina")],
    ("qol", "Resource Overview"): [I("Annulith_x10"), I("Dicelimite"), I("DiceNormal"), I("WeaponGacha")],
}
for _sec in V15["sections"]:
    for _it in _sec["items"]:
        _k = (_sec["id"], _it["t"])
        if _k in EXTRA:
            _it["img"] = EXTRA[_k]


# ---- Pembaruan dari siaran resmi "NTE Version 1.5 Preview Special Program" ----
def _sec(sid):
    return next(x for x in V15["sections"] if x["id"] == sid)


def _item(sid, title):
    return next(x for x in _sec(sid)["items"] if x["t"] == title)


def _insert_after(sid, after, item):
    items = _sec(sid)["items"]
    items.insert(next(i for i, x in enumerate(items) if x["t"] == after) + 1, item)


V15["phases"][1]["note"] = "Exe debut, Chaos rerun"
V15["sources"] = [
    {"name": "Catatan patch resmi (nte.perfectworld.com)", "url": OFFICIAL},
    {"name": "Siaran resmi: NTE Version 1.5 Preview Special Program (YouTube NTE Global)", "url": "https://youtu.be/UxT6b7h5Mcc"},
]

_sec("esper")["items"].insert(0, {
    "t": "Jadwal banner dan program Arc Research", "img": [K("vid-calendar")], "big": True, "tag": "Kalender 1.5",
    "d": "Fase 1 (11 Nov setelah update – 2 Des 04.59 WIB): Limited Board Android Dreams (Elyms) dan Before the Dawn (Shinku), "
         "program Arc Research Echo Special (Echoes on Hold) dan Resolve Special (Blushing Mirage). "
         "Fase 2 (2 Des setelah update – 23 Des 04.59 WIB): Limited Board Offline Equations (Exe) dan Forsaken Path (Chaos), "
         "program Arc Research Encryption Special (Dotted Horizon) dan Pursuit Special (What's Desired). Tiap fase berlangsung 21 hari. "
         "Jumlah roll dibagi antar board yang sedang aktif, tetapi progres Skin Perks dihitung per board. Jumlah pull dan pity Arc Research juga dibagi antar program sejenis."})

_item("esper", "Elyms")["img"] = [K("vid-android")]
_item("esper", "Exe").update({
    "img": [K("vid-offline")],
    "d": "Kapten ETD-6. Esper Chaos dengan peran ranged DPS dan Summoner. Debut di fase 2 lewat Limited Board \"Offline Equations\". "
         "Ia memakai dua mekanik inti: Frame, yang dikumpulkan lewat serangan lalu dipakai untuk \"mengekspor\" Digital Echo yang menyerang serempak, "
         "dan Rating, nilai performa tempur yang naik saat ia menyerang dan memakai skill."})
_item("esper", "Shinku (rerun)")["img"] = [K("vid-dawn")]
_insert_after("esper", "Shinku (rerun)", {
    "t": "Chaos (rerun)", "img": [K("vid-forsaken")], "tag": "Rerun · S-Class · Limited", "link": "/esper/chaos",
    "date": "2 Des – 23 Des 2026",
    "d": "Kembali di fase 2 lewat Limited Board \"Forsaken Path\", berdampingan dengan banner Exe."})

_item("arc", "Echoes on Hold")["img"] = [K("vid-arc-echo")]
_item("arc", "Dotted Horizon").update({
    "img": [K("vid-arc-enc")], "date": "2 Des – 23 Des 2026",
    "d": "Hadir di fase 2 lewat program Arc Research \"Encryption Special\". Bertipe Plasma, tipe yang sama dengan Exe."})
_insert_after("arc", "Dotted Horizon", {
    "t": "What's Desired (rerun)", "img": [A("what-s-desired")], "tag": "Arc · Rerun · tipe Synthesis", "link": "/arc/what-s-desired",
    "date": "2 Des – 23 Des 2026",
    "d": "Kembali lewat program Arc Research \"Pursuit Special\" di fase 2, berpasangan dengan banner Chaos."})

_insert_after("cerita", "Episode utama: Meet Me in the Data Stream", {
    "t": "Wilayah baru: The Invalid Number", "img": [K("vid-invalid")], "tag": "Wilayah baru",
    "d": "Legenda urban \"nomor tidak valid\" membawamu ke sebuah kota terendam yang mengambang di lautan digital, bernuansa nostalgia core, dreamcore, dan pool core. "
         "Di sini juga ada Anomali setingkat boss yang unik, dan masih banyak rahasia lain yang bisa ditemukan di dalam kota."})
_item("cerita", "Anomaly Pilgrimage: Amber Broodmother").update({
    "img": [K("vid-amber")],
    "d": "Terbuka setelah menamatkan episode \"Fogden Game\". Tantangan ini menjadi sumber material upgrade baru bernama Hollowflower Seeds."})

_item("fitur", "City Logistics").update({
    "img": [K("vid-logistics")],
    "d": "Buka cabang waralaba Kool Logistics dan bangun logistics hub milikmu sendiri. Setelah hub berdiri, pencari kerja muncul di sekitar kota untuk diwawancarai. "
         "Tiap pengemudi punya aptitude dan keahlian khusus, dengan gaji pokok ditambah bagian dari setiap komisi. Ada kendaraan seperti ambulans, van pengawal, "
         "dan truk kas lapis baja untuk komisi bank. Token Kool bisa ditukar dengan berbagai item, termasuk skin eksklusif ambulans dan van pengawal."})
_item("fitur", "Full Tank Ahead").update({
    "d": "Mode tank memakai TerraX \"Iron Ogre\": kumpulkan skor di arena dan hadiah dibagikan sesuai skor akhir saat waktu habis. "
         "Arena punya zona yang diperebutkan, dan air drop yang jatuh di zona itu membawa perk kuat sekaligus menunjukkan posisi tank lain."})
_insert_after("fitur", "Full Tank Ahead", {
    "t": "Tycoon's Deck", "img": [K("vid-tycoon")], "tag": "Event · board game", "date": "2 Des – 23 Des 2026",
    "d": "DSD Pop kembali dengan board game baru. Taruh kartu bangunan di grid 3x3 untuk menghasilkan foot traffic (skor dasar, biru), lalu kalikan dengan kartu strategi "
         "(pengali, merah) demi mencapai target pendapatan. Kartu strategi tidak bisa ditempatkan di grid tetapi membawa aturan unik, dan bisa saling berantai. Ada juga indeks kartu yang bisa dilengkapi."})

_item("kosmetik", "Prototype Land Overlord 001")["img"] = [K("vid-overlord")]

_item("event", "Fortune's Bounty")["img"] = [K("vid-fortune")]
_item("event", "Full Tank Ahead")["img"] = [K("vid-tank")]
_item("event", "Fishing Frenzy")["img"] = [K("vid-fishing")]
_item("event", "Pixel Surge")["img"] = [K("vid-pixel")]
_item("event", "Gold Clash")["img"] = [K("vid-gold")]
_insert_after("event", "Gold Clash", {
    "t": "Magic Lucky Flip", "img": [K("vid-lucky")], "tag": "Event", "date": "10 Des (04.00 WIB) – 23 Des 2026",
    "d": "Event bertema malam ajaib ketika Hethereau berubah menjadi labu raksasa. Pratinjau hadiahnya menampilkan Annulith, dadu, dan item kartu."})

V16 = {
    "id": "1.6",
    "title": "Crimson Vows and Final Bows",
    "released": "23 Desember 2026",
    "end": "3 Februari 2027",
    "phases": [
        {"n": "Fase 1", "range": "23 Des 2026 – 13 Jan 2027", "note": "Nitsa debut, Iroi rerun"},
        {"n": "Fase 2", "range": "13 Jan – 3 Feb 2027", "note": "Ellie debut, Zankou rerun"},
    ],
    "art": E("nitsa"),
    "cover": K("v16-kv"),
    "published": "23 Desember 2026",
    "lead": "Update 1.6 membawa episode utama baru \"A Carnival Night to Forget\" di taman hiburan Pukaland, Esper baru Nitsa (lalu Ellie di fase 2), "
            "Anomaly Pilgrimage \"Inquisitor\", kendaraan camper OFFLINE, event Anomaly Rumble, slot tim jadi 15, dan konversi material upgrade.",
    "sources": [
        {"name": "Catatan patch resmi (nte.perfectworld.com)", "url": OFFICIAL16},
        {"name": "Rangkuman siaran Version 1.6 Showcase (Fextralife)", "url": "https://fextralife.com/neverness-to-everness-everything-revealed-during-the-version-16-showcase/"},
    ],
    "sections": [
        {
            "id": "esper", "title": "Esper & Banner", "open": True,
            "items": [
                {"t": "Jadwal banner 1.6", "img": [K("v16-kv")], "big": True, "tag": "Kalender 1.6",
                 "d": "Fase 1 (23 Des setelah update – 13 Jan 04.59 WIB): Limited Board \"Theory of Fluidity\" (Nitsa) dan \"The Lifeline\" (Iroi), "
                      "program Arc Research Endgame Special (e8=Q#) dan Dreamgate Special (The Wrong Gate). "
                      "Fase 2 (13 Jan – 3 Feb 2027): Limited Board \"The Paradox of Puppetry\" (Ellie) bersama rerun Zankou. Tiap fase berlangsung 21 hari, "
                      "dan menurut siaran showcase keempat board memakai satu hitungan pity S-Class yang sama."},
                {"t": "Nitsa", "img": [K("nitsa-kv")], "tag": "Esper baru · S-Class · Limited", "link": "/esper/nitsa",
                 "date": "23 Des 2026 – 13 Jan 2027",
                 "d": "Anggota cadangan ETD-6. Esper Psyche dengan tipe Arc Solid. Hadir lewat Limited Board \"Theory of Fluidity\" bersama karakter A-class Mint, Edgar, dan Adler. "
                      "Board ini membawa glider \"Flights of Fancy\", livery Novus SW01 RS \"Phantom Flame\", dan kostum Nitsa \"Indigo Moon\". "
                      "Event Flux Perks memberi hadiah di 50, 120, dan 200 total roll. Di luar tempur, Nitsa bisa berayun keliling kota memakai Esper Locks (menguras stamina)."},
                {"t": "Iroi (rerun)", "img": [E("iroi")], "tag": "Rerun · S-Class · Limited", "link": "/esper/iroi",
                 "date": "23 Des 2026 – 13 Jan 2027",
                 "d": "Kembali lewat Limited Board \"The Lifeline\" bersama Mint, Edgar, dan Adler. Ada livery glider \"Sheepcopter\", livery B100 \"Three's Company\", dan kostum \"Archmage\". "
                      "Hanya roll di board ini yang dihitung untuk Wayfarer Perks; progres terbawa antar board dengan nama yang sama."},
                {"t": "Ellie", "img": [E("ellie")], "tag": "Esper baru · S-Class · Limited (Fase 2)", "link": "/esper/ellie",
                 "date": "13 Jan – 3 Feb 2027",
                 "d": "Idol Pukaland yang bertarung bersama boneka Crimson Knight. Esper Incantation dengan tipe Arc Synthesis. Debut di fase 2 lewat Limited Board \"The Paradox of Puppetry\". "
                      "Detail board fase 2 belum ada di catatan patch 1.6 dan akan diumumkan menjelang fase 2."},
                {"t": "Zankou (rerun)", "img": [E("zankou")], "tag": "Rerun · S-Class · Limited (Fase 2)", "link": "/esper/zankou",
                 "date": "13 Jan – 3 Feb 2027", "d": "Disebut di siaran showcase akan kembali berdampingan dengan banner Ellie."},
                {"t": "Syarat membuka banner", "tag": "Info",
                 "d": "Selesaikan quest utama \"Prologue - A New Destination - Head to Eibon Antique Shop\" untuk bisa memakai board karakter dan program Arc Research baru."},
            ],
        },
        {
            "id": "arc", "title": "Arc", "open": True,
            "items": [
                {"t": "e8=Q#", "img": [A("e8-q")], "tag": "Arc S-Class · Limited · tipe Solid", "link": "/arc/e8-q",
                 "date": "23 Des 2026 – 13 Jan 2027",
                 "d": "Arc khas Nitsa. Hanya didapat lewat program Arc Research \"Endgame Special\" memakai Tri-Key atau Endgame Key (menu Arc Shop > Arc Research Program)."},
                {"t": "The Wrong Gate (rerun)", "img": [A("the-wrong-gate")], "tag": "Arc S-Class · Rerun · tipe Liquid", "link": "/arc/the-wrong-gate",
                 "date": "23 Des 2026 – 13 Jan 2027",
                 "d": "Arc khas Iroi. Hanya lewat program Arc Research \"Dreamgate Special\" memakai Tri-Key atau Dreamgate Key."},
                {"t": "Flower Box Theater", "img": [A("flower-box-theater")], "tag": "Arc S-Class · tipe Synthesis", "link": "/arc/flower-box-theater",
                 "d": "Arc bertipe Synthesis yang di data game terkait dengan Ellie. Jadwal program Arc Research-nya belum diumumkan di catatan patch."},
            ],
        },
        {
            "id": "cerita", "title": "Cerita & Konten Baru", "open": True,
            "items": [
                {"t": "Episode utama: A Carnival Night to Forget", "img": [K("v16-carnival")], "tag": "Cerita utama",
                 "d": "Terbuka setelah menamatkan episode \"Meet Me in the Data Stream\". Festival Pukaland dan pertunjukan boneka \"Thousand Faces\" milik idol Ellie sedang ramai, "
                      "tetapi muncul laporan orang hilang dan perubahan kepribadian. Biro Pengendalian Anomali mengirimmu menyelidiki bersama Nitsa, sementara Elyms memberimu tugas lain."},
                {"t": "Anomaly Pilgrimage: Inquisitor", "tag": "Boss",
                 "d": "Tantangan Anomaly Pilgrimage baru, terbuka setelah menamatkan \"A Carnival Night to Forget\"."},
                {"t": "City Hangouts dan Home Time Nitsa", "img": [E("nitsa")], "tag": "Bond",
                 "d": "Cerita City Hangouts dan mode undangan Home Time dengan Nitsa, terbuka setelah punya Nitsa dan mencapai Bond Level tertentu. "
                      "Ada juga quest dan interaksi Bond baru, ikut duduk di kursi penumpang kendaraan, dan tutorial tempur Nitsa."},
            ],
        },
        {
            "id": "fitur", "title": "Fitur & Mode Baru", "open": False,
            "items": [
                {"t": "Slot tim jadi 15", "tag": "Kenyamanan", "d": "Jumlah slot susunan tim naik dari 6 menjadi 15."},
                {"t": "Konversi item", "img": [I("CharacterUpMaterial_lv3"), I("WeaponUpMaterial_lv3")], "tag": "Sistem baru",
                 "d": "Material upgrade yang dimiliki bisa dikonversi menjadi material yang dibutuhkan dengan rasio tetap."},
                {"t": "Starborn Tree", "tag": "Item dunia terbuka",
                 "d": "Pohon yang bisa dipasang maksimal 3 sekaligus dan menyambar musuh di sekitarnya dengan petir. Didapat dari Mystery Box \"Camp & Roam\"."},
                {"t": "Roadside Assistance", "tag": "City Delivery", "d": "Layanan bantuan jalan baru di City Delivery."},
                {"t": "Ellie di Going, Going, Gone!", "img": [E("ellie")], "tag": "Mini game", "d": "Ellie bergabung sebagai asisten lelang baru."},
                {"t": "Minimap lebih luas", "tag": "Kenyamanan",
                 "d": "Minimap menampilkan area lebih luas, dan peta bisa ikut berputar saat berkendara atau berjalan (Settings > Control > Map Rotation)."},
                {"t": "File Resource Manager dan Resource Tiers", "tag": "Ukuran game",
                 "d": "Hapus berkas yang tidak dibutuhkan lewat Settings > Account > File Resource Manager (PC, Android, iOS). "
                      "Di PC, klik tombol ⇄ di atas Start Game pada launcher untuk memilih tingkat kualitas aset."},
            ],
        },
        {
            "id": "kosmetik", "title": "Kendaraan, Kostum & Aksesori", "open": False,
            "items": [
                {"t": "OFFLINE", "img": [V("OFFLINE")], "tag": "Kendaraan · camper",
                 "d": "Mobil camper dari Mystery Box \"Camp & Roam\". Bisa membawa penumpang dan punya Camping Mode yang memasang perabot kemah. "
                      "Mendapatkannya memulai quest \"Operation Tacotea\" yang membuka rangkaian quest \"Time Off Together\"."},
                {"t": "Miracle Float", "img": [V("Miracle Float")], "tag": "Kendaraan", "d": "Kendaraan berbentuk cangkir teh raksasa dari Mystery Box \"Camp & Roam\"."},
                {"t": "Novus SW01 RS", "img": [V("SW01 RS")], "tag": "Kendaraan · permanen",
                 "d": "Dijual di dealer Novus seharga 1.000.000 Fons. Livery \"Phantom Flame\" untuknya ada di board Nitsa."},
                {"t": "Kostum Nitsa: Stillwater Reverie dan Snowfall's Hush", "tag": "Shop · permanen", "date": "diskon 23 Des 2026 – 3 Feb 2027",
                 "d": "Stillwater Reverie 2.680 Riftcrystal dari 3.280 (hemat 18%). Snowfall's Hush 1.680 Riftcrystal dari 2.480 (hemat 32%). Harga diskon berlaku selama periode diskon."},
                {"t": "Kostum Nitsa: Indigo Moon dan Tender Thoughts", "tag": "Kostum",
                 "d": "Indigo Moon dari board \"Theory of Fluidity\" atau halaman event Flux Perks. Tender Thoughts terbuka di Bond Level 10 bersama Nitsa."},
            ],
        },
        {
            "id": "event", "title": "Event & Hadiah", "open": True,
            "items": [
                {"t": "Camp & Roam (Mystery Box)", "img": [V("OFFLINE"), V("Miracle Float")], "tag": "Event", "date": "23 Des 2026 – 3 Feb 2027",
                 "d": "15 kotak yang dibayar dengan Fons atau Annulith, harganya naik tiap kotak. Membuka semuanya membuka seluruh hadiah: kendaraan OFFLINE dan Miracle Float, "
                      "Starborn Tree x3, frame avatar \"Dream Getaway\", namecard \"Leisurely Journey\", Fabricated Dice, A Handwritten Letter, Anomaly Pilgrimage Material Selection Box III, dan lainnya."},
                {"t": "Circle Gifts", "img": [I("Dicelimite")], "tag": "Login", "date": "23 Des 2026 – 3 Feb 2027", "d": "Login total 7 hari mendapat Solid Dice x10."},
                {"t": "Anomaly Rumble", "tag": "Event", "date": "23 Des 2026 – 3 Feb 2027",
                 "d": "Ikut bertanding untuk mata uang \"Dazzling Card\". Menang satu pertandingan tantangan membuka gelar \"Apex Hunter\". "
                      "Event Shop berisi Annulith, Fabricated Dice, Fons, Floe Cinema Ticket, Elite Hunter Guide, Chaotic Dye, dan lainnya."},
                {"t": "Shadows of the Past", "tag": "Event", "date": "23 Des 2026 – 3 Feb 2027",
                 "d": "Selesaikan tantangan dan quest terbatas untuk Annulith, Floe Cinema Ticket, Fons, Elite Hunter Guide, Chaotic Dye, dan lainnya."},
                {"t": "Zero's Companion", "img": [E("zero-1051")], "tag": "Event", "date": "31 Des 2026 (04.00 WIB) – 3 Feb 2027",
                 "d": "Selesaikan Companion Quest untuk poin event dan naikkan Companion Level. Hadiah: Annulith, Fons, Elite Hunter Guide, Colorless Dye, Beetle Coin, dan lainnya."},
                {"t": "Stamina Recharge", "img": [I("Stamina")], "tag": "Event", "date": "28 Des 2026 – 11 Jan 2027",
                 "d": "City Stamina dipakai dengan efisiensi 2x di aktivitas Hethereau Hobbies."},
                {"t": "Circle Bounty (panduan versi 1.6)", "img": [I("combat_68")], "tag": "Event", "date": "23 Des 2026 – 2 Feb 2027",
                 "d": "Butuh quest utama \"Relax Time\". Elite Hunter Supplies memberi Annulith x680, Solid Dice x4, Fabricated Dice x2, Arc-light Trove II, Fons x950.000, dan lainnya. "
                      "Honor Hunter Supplies menambah avatar \"Play for Keeps\", frame \"Minor Pieces and Major Pieces\", namecard \"Master Stroke\", Fabricated Dice x5, dan Fons x500.000. "
                      "Arc-light Trove II memberi pilihan salah satu Arc Fluff of ... atau Fons x2.000.000."},
                {"t": "Pop Toys Selection", "img": [I("SNv14_Frame_Oversea_002")], "tag": "Top-up web", "date": "23 Des 2026 – 3 Feb 2027",
                 "d": "Beli total 300 Riftcrystal lewat Top-Up Center di situs resmi untuk frame avatar \"Linked Up\". Tiap 300 Riftcrystal memberi satu kesempatan undian hadiah (maksimal 10 kali). "
                      "Top-up di Mall dalam game dan Riftcrystal bonus tidak dihitung."},
                {"t": "Event fase 2", "tag": "Segera", "date": "mulai 13 Jan 2027",
                 "d": "Menurut siaran showcase: balapan motor Dvorak Super Cup (bisa membonceng penumpang) mulai 13 Jan, dan Teatime Treasure Hunt mulai 21 Jan. Detailnya menyusul di pengumuman fase 2."},
            ],
        },
        {
            "id": "bug", "title": "Perbaikan Bug", "open": False,
            "items": [
                {"t": "Exe", "img": [E("exe")], "tag": "Bug",
                 "d": "Digital Echo kadang tidak muncul setelah pukulan terakhir Basic Attack: Brute-Force Hacking. Pasif Burst Overclock tidak mengurangi cooldown Redirect Skill saat Digital Echo mengenai boss Swallowtail. Keduanya sudah diperbaiki."},
                {"t": "Elyms", "img": [E("elyms")], "tag": "Bug", "d": "Kadang memakai Redirect Skill: Counting Electric Sheep berulang kali. Sudah diperbaiki."},
                {"t": "Daffodill", "img": [E("daffodill")], "tag": "Bug", "d": "Basic Attack setelah Support Skill: Crossed Blades kadang salah memicu serangan menukik. Sudah diperbaiki."},
                {"t": "Linko", "img": [E("linko")], "tag": "Bug", "d": "Ikon pasif tertinggal di Beyond the Rail. Sudah diperbaiki."},
                {"t": "Adler", "img": [E("adler")], "tag": "Deskripsi", "d": "Deskripsi pasif Temperance diperjelas. Efeknya tidak berubah."},
                {"t": "Lain-lain", "tag": "Bug",
                 "d": "Tampilan aksesori Tiny Friend, progres Rewards Overview event Circle lama, masalah Volley Star, beberapa crash, terjemahan, dukungan controller, dan masalah Character Guide diperbaiki."},
            ],
        },
        {
            "id": "update", "title": "Maintenance, Kompensasi & Cara Update", "open": False,
            "items": [
                {"t": "Maintenance", "img": [K("v16-maintenance")], "tag": "Jadwal", "date": "23 Des 2026",
                 "d": "05.00 – 10.00 WIB, bisa maju atau mundur tergantung progres. Login tidak tersedia selama maintenance, dan \"Pink Paws Heist\" ditutup sementara sejak 04.30 WIB."},
                {"t": "Kompensasi", "img": [I("Annulith_x300")], "tag": "Hadiah",
                 "d": "Annulith x300 untuk maintenance dan Annulith x300 untuk perbaikan bug, dikirim lewat surat dalam game. Berlaku untuk Appraiser yang membuat karakter sebelum 23 Des 2026, 05.00 WIB. Klaim sebelum surat kedaluwarsa."},
                {"t": "Pengingat", "img": [E("exe")], "tag": "Info",
                 "d": "Limited Board Exe \"Offline Equations\" berakhir 23 Des 2026, 04.59 WIB. Tukarkan hadiah kosmetiknya di halaman event Readout Perks sebelum itu. "
                      "Sebagian suara Jepang di adegan Encounter dan Bond Nitsa dengan Appraiser pria masih disempurnakan dan menyusul di update berikutnya."},
                {"t": "Cara update", "tag": "Panduan",
                 "d": "PC dan Epic: tutup game, buka launcher lagi, klik Update. Steam: tutup game, mulai ulang Steam, Library > NTE > Update. Android: jalankan game dan ikuti petunjuk. "
                      "iOS dan Mac: lewat App Store. PlayStation: menu sistem > pilih NTE > OPTIONS > Check for Update."},
            ],
        },
    ],
}

VERSIONS = [V16, V15]

if __name__ == "__main__":
    out = Path(__file__).resolve().parents[2] / "nte" / "data" / "versions.json"
    out.write_text(json.dumps({"versions": VERSIONS}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(out, out.stat().st_size // 1024, "KB;", sum(len(s["items"]) for v in VERSIONS for s in v["sections"]), "butir")
