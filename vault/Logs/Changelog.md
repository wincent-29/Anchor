# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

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

## 2026-12-28 — Quest Ketiga Pulau Tipe 3 (Timberfall Chute, Floodgate Valley, Pinewatch Fort)
- **Tipe:** kode + Config + UI greybox (baru: `Server/Quests/*`, `IslandQuestService`, `FortGuardService`, `World/CannonTower`, `QuestController`, `QuestShellController`, `Ui/Quest*`, `Config/IslandQuests/*`; diubah: `EnemyService`, `BeaconService`, `ShipBrain`, `EnemyShipService`, `CannonService`, `HullService`, `AggressiveWaveService`, `Floodgates`, `CargoLifts`).
- **Permintaan user:** script semua quest Tipe 3 sampai siap dimainkan, dengan agen paralel. Havenbrook tidak termasuk (bagian cerita [[Distress_Signal]]).
- **Isi:** 3 misi utama sampai Beacon + 6 quest guard + hadiah legendary. Ketiga pulau kini diundi di peta, menggantikan greybox Village, Temple, & Volcano. Kartu tujuan, penanda arah, hitung mundur, dan banner. Panel DEV: `ISLAND QUESTS` (pergi, lewati langkah, ulang).
- **Diperbaiki saat uji:** merchant pulau tidak muncul di pulau baru; Man o' War berputar-putar 60 detik saat datang; kapal kru bocor lalu tenggelam sendiri selama kru di benteng (kini ditahan, `HullService:HoldLeaks`); pos guard di luar tembok.
- **Teruji (Play 1 pemain, PC, tanpa error kode kita):** ketiga misi & keenam quest guard sampai selesai; Pinewatch & Timberfall juga di peta sungguhan; lift, kabel turun, penyelamat danau, meriam rebutan. HUD dilihat di simulator iPhone 7. **Musuh dikalahkan & pemain dipindah lewat panel DEV**, jadi tingkat kesulitan & rute jalan kaki belum diuji.
- **Belum:** penilaian user, 2+ pemain, HP sungguhan, suara quest. Guard baru berdiri di tembok Fortress, belum bertarung. Hadiah masih senjata T3 yang sudah ada. Tali & kabel, kristal kunci, dan sel tawanan masih greybox.

## 2026-12-28 — Animasi Skeleton (7 Musuh) & Mayat Larut Menjadi Kabut
- **Tipe:** animasi + kode + Config (baru: `Client/Enemies/{EnemyAnimator,CorpseFade}`, `EnemyAnimationsConfig`, `assets/animations/enemies/{clips,film,film_render,all}.py`; diubah: `EnemyController`, `EnemyFactory.prepareAnimation`, `EnemyService`, `EnemiesConfig.{LandDeath,DeathFog}`; `LandSpawn.DeathLinger` dihapus).
- **Permintaan & keputusan user:** pose kunci disetujui; sederhana tetapi mulus; Skeleton & Drowned larut perlahan jadi kabut yang ikut hilang; cara Raider menyusul.
- **Isi:** 72 klip diunggah, 63 terpakai (`Aim`/`Shoot`/`Reload` menunggu kode menembak). Musuh baru bangkit dari tanah (diam 1,35 dtk), pukulan bergantian, dan waktu kena mengikuti `AttackWindup`. Garis kuning ancang-ancang hilang untuk musuh yang punya animasi.
- **Teruji (Play 1 pemain, PC, galeri musuh):** ketujuh musuh memainkan bangkit/jalan/kejar/serang; `Hit` dengan Cutlass sungguhan, `Stagger` lewat Attribute; kabut habis & model terhapus. **Belum:** penilaian user, medan pulau, HP, 2+ pemain, suara.

## 2026-12-28 — UI Main Game & Lobby Tanpa Bingkai Emas, Ikon Tool 3D, & Aura Tier
- **Tipe:** UI + kode klien + Config + gambar (baru: `Ui/TierAura`, `renders/{frame_kit,tool_icons}.py`, `assets/ui/{frames,tool_icons}/`; diubah: `Icons`, `InventoryHudController`, `GameHudConfig.TierAura`, `builders/GameHud.luau`, StarterGui, Figma `Main Game HUD`).
- **Keputusan user:** border kuning terlalu sering dipakai → opsi A: kertas bertepi terbakar + kayu tua, tanpa bingkai. Slot Hotbar tetap kertas berbingkai cokelat, isinya render model 3D, dan auranya mengikuti tier (menggantikan garis tier). Ikon mata uang datar & bersegi seperti *Sea of Thieves*, bukan kartun.
- **Emas** kini hanya untuk Gold, Tier 4, dan zona bidik meriam. **Lobby (menyusul di hari yang sama, atas permintaan user):** 115 gambar di `StarterGui` diganti di tempat, tata letak tetap: panel, PLAY, medali, tombol, bar mata uang + koin baru, kartu mode & slot kru. Terpilih = bingkai merah. Figma `Lobby Panels` ikut diganti.
- **Revisi user:** ikon Lobby yang mirip emoticon (Logbook, Shop, Classes, Inventory, Quest, Invite, gembok, bintang) jadi siluet (`renders/lobby_icons.py`); Pearl & Black Pearl kembali ke gambar mutiara lama. **Kertas dinilai terlalu polos:** dari `wireframes/Paper_Compare.png` user memilih kertas bernoda yang **halus**; terpasang di Lobby, Main Game, & Figma sebagai lapisan `Stain` (menunggu penilaian user).
- **Uji di Studio:** kedua place, PC dan simulator iPhone 13. **Belum:** HP sungguhan. Shovel, Cutlass, & Flintlock baru punya ikon; model di tangan masih greybox.

