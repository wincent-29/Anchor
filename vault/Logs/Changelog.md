# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-29 — Animasi Drowned & Pirate (14 Musuh, 145 Klip) & Bom Asap Raiders
- **Tipe:** animasi + kode + Config (diubah: `EnemyAnimationsConfig`, `EnemiesConfig` (`LandDeath`, `EscapeSmoke`), `EnemyAnimator`, `EnemyShots`, `CorpseFade`, `enemies/clips.py`; baru: `enemies/gen.sh`).
- **Permintaan user:** animasi dua faksi lainnya mengikuti catatan gaya Skeleton. Pose kunci disetujui user, termasuk cara Pirate menghilang (bom asap).
- **Isi:** jalan Drowned terhuyung & berat, Pirate tegap & ringan; combo 2–3 pukulan beda arah; harpun dilempar lalu diambil lagi dari balik bahu; pistol kembar menembak bergantian (`Shoot`, `Shoot2`). Drowned rebah lalu larut jadi kabut; Pirate berlutut, membanting bom asap cokelat, lalu hilang.
- **Teruji (galeri, 1 pemain, PC, Easy, 0 error kode kita):** 145 klip termuat; AI ke-14 musuh menyerang / menembak, bangkit, dan mati dengan klip yang benar. 72 klip Skeleton tidak berubah (beda 0).
- **Belum:** penilaian user, pulau sungguhan, HP, 2+ pemain, suara tembakan, warna akhir asap (digelapkan sesudah tes terakhir). Pada senjata dua tangan pangkal lengan lepas sekejap saat senjata berpindah sisi.

## 2026-12-29 — Floodgate Valley: Miniboss & Gate Cog, Pintu Turun, Terowongan, & Danau Pekat
- **Tipe:** kode + Config (baru: `World/WaterFlow`, `GameShared/WaterPools`, `Client/WaterScroll`; diubah: `World/Floodgates`, `Quests/{FloodgateValley,QuestCarry,QuestContext}`, `SwimSimulation`, `CameraController`, `OceanController`, `EnemyService` (`HealthScale`, `DisplayName`), `FloodgatesConfig`, `WaveConfig.Pool`, `IslandQuests/FloodgateValley`). Denah & model pulau tidak berubah.
- **Permintaan user:** miniboss d3 menjatuhkan benda untuk menurunkan pintu; jalur air harus jelas (alun-alun lebih dalam daripada pintu keluarnya); air pekat, tidak bisa diselami. **Pilihan user:** lantai tetap, sisa air keluar lewat terowongan (bukan membalik tinggi lantai).
- **Isi:** satu `Cogbearer` (Abyssal Drowned, 450 HP) per pintu → `Gate Cog` dibawa dua tangan ke roda mana saja → pintu turun ke lantai dan danau mengikuti bibirnya. Pintu kecil → deret rumah → pintu besar → sungai; sisa 12 stud lewat terowongan yang mulutnya di kaki kedua air terjun. Sesudah surut semuanya kering. Pemain mengapung dan ikut turun; teleport ke tepi dihapus.
- **Teruji (Play 1 pemain, PC, 0 error kode kita):** alur sampai Beacon; ambil & pasang cog dengan `E`, cog barat di pintu timur; cog tidak bisa ditaruh di danau; keenam tangga bisa dipakai keluar dari air; quest diulang saat pemain di dasar danau; renang & menyelam di laut tetap normal.
- **Belum:** penilaian user, bertarung sungguhan melawan `Cogbearer` (kalah lewat panel DEV), membuka kedua pintu dalam satu kunjungan, HP, 2+ pemain, suara air. Mulut terowongan, rantai, & cog masih greybox (`GM-31`).

## 2026-12-29 — Musuh Ranged Menembak & Skeleton Memegang Busur Silang
- **Tipe:** kode + Config + model + animasi (baru: `EnemyShotsConfig`, `Enemies/{Shooter,Projectiles}`, `Squad/{Duty,Shooters}`, `World/Sight`, `Client/Enemies/EnemyShots`, `source/skeleton_crossbow.py`; diubah: `Squad`, `LandBrain`, `EnemyService`, `EnemyAnimator`, `SquadConfig`, model `Skeleton_d1`–`d3`).
- **Permintaan user:** musuh ranged aktif menyerang dari luar jangkauan menurut jarak senjatanya; Skeleton d1–d2 busur silang, bukan musket; animasi untuk Skeleton dulu, faksi lain minimum.
- **Isi:** jatah penembak terpisah dari melee (2 / 3 / 3 / 4), tanpa giliran; bidik → kilat peringatan → tembak → pindah tempat sambil mengisi; mundur & memukul dengan popor bila didekati. Peluru sungguhan, bisa dihindari. Rincian: [[Dynamic_Algorithms]] 4.23 bagian 7. Nama baru: `Skeleton Crossbowman`, `Armored Crossbowman`.
- **Teruji (galeri, 1 pemain, PC, Easy, 0 error kode kita):** pemain diam kena 11 dari 11, menyamping kena 2 dari 9; penembak menjaga jarak 22–34 stud; didekati = mundur & popor; 3 Crew AI menang melawan 3 melee + 2 penembak. Pemain yang diam melawan 3 melee + 3 penembak tumbang 4,6 dtk. Pulau sungguhan: penembak Pinewatch Fort & Floodgate Valley menembak (12 dari 12 kena pemain diam, tidak ada yang tersangkut dinding) dan menjaga jarak 15–31 stud. Belum diuji: dinding / tebing di antara penembak dan pemain, Signal Cove, Havenbrook, Citadel.
- **Belum:** penilaian user, suara tembakan, animasi Drowned & Pirate, HP, 2+ pemain, mode Medium ke atas. Pulau berpenembak (Pinewatch Fort, Floodgate Valley, Citadel, Signal Cove, Havenbrook) kini lebih sulit.

## 2026-12-29 — AI Combat Berkelompok Berbasis Skor (Musuh, Crew AI, Guard Fortress)
- **Tipe:** kode + Config (baru: `Server/Squad/*`, `CrewAi/Duel`, `SquadController`, `SquadConfig`, `FortGuardsConfig`; ditulis ulang: `FortGuardService`, `Actions/Fight`; diubah: `LandBrain`, `EnemyService`, `CombatService`, `Vitals`, `Body`, `Perception`, `CrewAiService`, `EnemyAnimator`, panel DEV).
- **Permintaan user:** algoritma bertarung untuk NPC kita, musuh, dan guard; state dipilih dengan skor/bobot. Pendekatan disetujui ("kerjakan semua").
- **Isi:** tiap AI menghitung skor `Attack` / `Circle` / `Recover` / `Cover` dan menjalankan yang tertinggi. Tim kita: 2 per musuh, pemain ikut dihitung. Guard kini punya HP & Cutlass, berjaga di pos, melawan musuh darat di Fortress, bisa di-revive (pemain / Crew AI), atau kembali setelah 60 dtk. Rincian: [[Dynamic_Algorithms]] 4.23.
- **Panel DEV:** `COMBAT` → `Show AI States` (state + skor di atas kepala); `FORTRESS` → `Add / Clear Test Guards`, `Down All Guards`.
- **Revisi user (hari yang sama):** (1) mengepung 3 arah, tanpa giliran: tiap penyerang memakai cooldown sendiri yang diacak; (2) musuh lain menyergap dari blindspot saat pemain fokus ke satu musuh, yang dipukuli mundur; (3) yang menunggu terus berjalan, acak per individu; (4) `Enemy Gallery` + `+ Crew AI Beside You` (panel `ENEMIES`). Ikut diperbaiki: kaki meluncur (baru: `LegTwist`), pukulan yang mengenai senjata musuh di belakang pemain dihitung kena, label state tertinggal di mayat.
- **Teruji sesudah revisi (galeri, Easy):** 8 Skeleton = tepat 3 penyerang, 2–3 mengayun bersamaan, yang mengitari diam 3% & searah semua 5%; pinggul meleset 13° dari arah jalan (dulu 78°); 6 pulau acak; 3 Crew AI vs 6 Skeleton menang 9 dtk; 4 guard menang 20 dtk. Pemain yang diam tumbang ±6,6 dtk.
- **Teruji sebelum revisi (Play 1 pemain, PC, mode Easy, 0 error kode kita):** 6 musuh vs 1 pemain, yang tertekan mundur ±19 stud & ditutup temannya; pulau bertingkat (tidak ada yang jatuh); 3 Crew AI vs 4 Skeleton; 4 guard vs 8 Skeleton lalu kembali ke pos; tumbang & revive; misi jaga monolith (musuh misi tetap memukul monolith). Beban otak: 0,09 ms untuk 38 AI satu kelompok (simulasi).
- **Belum:** penilaian user (tempo, kesulitan quest), HP, 2+ pemain, mode Medium ke atas di Play. Musuh ranged belum menembak; guard belum menambal, memakai meriam, atau menolong teman; pendaratan musuh saat wave belum ada.

## 2026-12-28 — Quest Semua Pulau Tipe 1 & 2, dan Panel DEV `ISLAND QUESTS` Diperbaiki
- **Tipe:** kode + Config (baru: `CarryService`, `Quests/{Guarded,BeaconMission,MissingGem,BrokenMonolith,FlameCarrier,QuestCarry,FogSpawner,SideRecruit,Outpost*,SmugglerDoubleCross,HarborShip,Lighthouse*,SailorCaptains}`, `Config/IslandQuests/{Tier1,Missions,<6 pulau Tipe 2>}`; diubah: `DevService`, `IslandQuestService`, `IslandContentService.Refill`, `WorldService.SwapIsland`, `EnemyService`, `LandBrain`, `Targets`, `QuestContext`, `TreasureItemService`).
- **Permintaan user:** tombol panel tidak bekerja; tambah Tipe 1 & 2; alurnya dari berlayar sampai Beacon dan side quest selesai.
- **Panel:** pilih pulau mana pun → pulau itu menggantikan satu pulau di peta bila belum ada, layernya dibuka, pemain berdiri di kapal di laut menghadap pulaunya. `Finish Step` & `Restart Quest` jalan dari kapal, dan `Finish Step` lanjut ke Beacon lalu side quest. Isi & quest pulau lain tidak ikut diulang.
- **Tipe 1:** kalahkan semua penjaga Beacon → Beacon terbuka. Tanpa side quest. **Tipe 2:** Missing Gem, Broken Monolith (bertahan 90 detik), Flame Carrier + 7 side quest + 4 guard yang langsung ikut. Musuh pulau ber-quest tidak muncul lagi setelah kalah.
- **Teruji (Play 1 pemain, PC, 0 error kode kita):** 15 pulau dari kapal sampai semua side quest habis lewat `Finish Step`. Dengan tombol `E` asli (pemain dipindah & kebal): ketiga misi Beacon, kedua quest Lighthouse Point, dan membawa/menaruh Treasure.
- **Belum:** penilaian user, bertarung sungguhan (kesulitan & tempo), HP, 2+ pemain, suara. Semua angka misi *(AI)*; **hadiah kapal Abandoned Harbor sementara** (5 peti bahan ×3 + `CaptainChest`), belum diputuskan user.

