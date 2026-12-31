# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-31 — Set Komponen Kapal Pertama (Marlin) Bermodel & Terpasang
- **Tipe:** aset + kode + Config (baru: `source/ship_set.py`, `ship_sets_{kit,tex,sail,cannon,helm,figurehead,compare}.py`, `ShipSet_marlin`, `generators/ShipSet.luau`, `World/ShipParts`, `ShipPartsConfig`; diubah: `ship_sets_flags.py`, `ShipService`, `CannonService`, `DevService`, `DevPanelController`).
- **Permintaan user:** abaikan stats, buat modelnya sampai terpasang di Studio; mulai dari set pertama, dikerjakan paralel.
- **Isi:** Marlin Sail (ukuran sendiri per kapal + side sail), Cannon (ukuran & titik mulut = `StarterCannon`), Wheel, Figurehead (sulur sendiri per lambung), mengikuti sketsa terkunci. 14.810 tris untuk semua varian. Coba: `F2` → `SHIP` → `Marlin Set` / `Starter Set`; set ikut pindah saat ganti kapal. Hanya tampilan, tanpa bonus stat.
- **Beda dari sketsa:** sirip punggung Figurehead ±0,5 stud lebih rendah (kalau tidak, menembus tiang haluan Wavebreaker); tali & ikatan layar ditambah; kemudi diberi penyangga poros. Warna tekstur dikoreksi untuk cahaya game (`GAME` di `ship_sets_tex.py`).
- **Teruji di Play (PC, 1 pemain):** kedua kapal, ganti kapal sambil memakai set, tembak meriam, ganti set saat duduk di meriam, kembali ke Starter.
- **Tambahan user (sama hari):** tiap meriam wajib punya VFX tembakan, jejak, & bentuk peluru. Sketsa 10 set dibuat ([[Ref_Cannon_VFX]]), belum dipasang.
- **Belum:** penilaian user, HP, 2+ pemain, Shop Lobby, 9 set lain, VFX meriam.

## 2026-12-31 — Kapal Musuh d2–d4 Lebih Besar & Jauh Lebih Lebar
- **Tipe:** aset + Config (diubah: `source/skeleton_ship_{shape,kit}`, `{skeleton,drowned,pirate}_ship`, `harbor_kit`, 9 model d2–d4, `EnemiesConfig`, `HullConfig.AiVisual`, `WorldConfig.Showcase.Ships`, `IslandQuests/PinewatchFort`).
- **Permintaan user:** Wavebreaker (tier 2) sudah selebar Brigantine; perbesar Brigantine ke atas dan buat jauh lebih lebar. Kapal pemain tertinggi nanti hanya sedikit lebih besar dari d4.
- **Isi:** d2 54 × 20 → 60 × 26, d3 73 × 26,4 → 80 × 35, d4 95 × 34 → 104 × 46 (tiang, layar, meriam, hiasan ikut). d1 tetap, tanpa tingkat baru. HP, damage peluru, & jumlah meriam tidak diubah.
- **Ikut disesuaikan:** jarak hindar & kedalaman tenggelam; kapal contoh Pinewatch Fort & Brigantine Havenbrook digeser ke laut (lunasnya menancap di pasir); lintasan armada baterai barat Pinewatch mundur 10 stud. Kapal besar Abandoned Harbor dikunci di ukuran lama.
- **Damage tabrakan** (dari rumus massa yang ada, 60 stud/dtk ke sisi musuh): Wavebreaker menabrak d2 218 → 262, d3 292 → 311, d4 tetap 311; kapal awal hampir tidak berubah (sudah di batas atas).
- **Teruji di Play (PC, 1 pemain):** quest Pinewatch (armada di baterai barat & selatan, lalu kapal kandas meluncur ke pantai), pertempuran 8 kapal ±60 dtk (0 tembus), tabrak d4 dengan 50 stud/dtk (tembus 0,6 stud), lubang peluru di lambung, d2 & d4 tenggelam sampai puncak tiang.
- **Belum:** penilaian user; baterai timur Pinewatch hanya diukur (lautnya paling dalam), tidak dimainkan; tenggelamnya d3 tidak dilihat; seberapa sering kapal lebar kena tembak belum dihitung; HP, 2+ pemain.

## 2026-12-31 — Kapal Kedua (Wavebreaker) Terpasang di Main Game
- **Tipe:** aset + kode + Config (baru: `generators/Wavebreaker.luau`, `Shared/Utils/CameraCollision`; diubah: `ShipService`, `HullService`, `CannonService`, `StorageService`, `CarryService`, `CrewAiService`, `ShipOrderService`, `CrewAi/Deck`, `DevService`, `CameraController`, `LobbyCameraController`, `ShipsConfig`, `Balancing/PlayerShip`, `AICrewConfig`).
- **Permintaan user:** model kapal kedua cocok, pasang.
- **Isi:** `F2` → `SHIP` → `Use Wavebreaker` / `Use Starter Ship` mengganti kapal kru (kapal baru di dermaga, HP penuh; pemain, kru AI, muatan, dan stok ikut pindah). Angka *(AI)*: HP 1600, 8 bagian × 150, 36 slot, belok 0,58.
- **Side sail berlaku:** stat layar kini terpisah dari kapal (`PlayerShip.Sails`); Wavebreaker 44 + 12 × 1,5 = 62 kn, kapal awal tetap 60 kn.
- **Ikut diperbaiki:** kamera Main Game menembus dinding kabin (Tag `CameraWall`); berjalan ke alas meriam membuat pemain tercebur lewat celah pagar (kedua kapal, Main Game); kru AI bisa naik ke geladak kemudi.
- **Revisi user (sama hari):** kru AI mengemudi dari dalam kabin. Sebabnya kemiringan tangga dihitung terhadap dunia, jadi atap terputus dari peta jalan bila kapal sedang menunduk kena ombak; kini terhadap kapal. Lolos 13 dari 13 percobaan (3 kru, `Combat`, kedua kapal).
- **Teruji di Play (PC, 1 pemain):** tangga, kabin, geladak kemudi, pagar, tangga tali, tembak meriam baru, kemudi, autopilot, kru AI menambal & mengemudi, ganti kapal bolak-balik. Lobby: kamera, 0 error.
- **Belum:** penilaian user, HP, 2+ pemain, ganti kapal sambil ada Treasure di dek, Lobby (belum ada pembelian / pilihan kapal, modelnya belum dipasang di sana).

## 2026-12-31 — Meriam Level 1 Lebih Besar + Model Kapal Kedua
- **Tipe:** aset + Config (baru: `source/player_ship_kit.py`, `ship_cannon.py`, `wavebreaker_ship.py`, `model_sheet.py`, `generators/ShipCannon.luau`; diubah: `starter_ship.py`, `generators/StarterShip.luau`, `ShipsConfig.Cannons`, `CombatConfig.Cannon.Build`, `ShopConfig`).
- **Permintaan user:** meriam level 1 terlalu kecil, perbesar semuanya dan buat lebih realistis; lanjut render kapal kedua dengan meriam itu.
- **Isi:** laras 4,75 → 6,65 stud (±1,4x), tebal 1,4 → 2 stud, bergelang & bermulut mengembang, kereta kayu bertangga 4 roda. Terpasang di kapal awal (kedua place), Fortress, meriam Pinewatch Fort, dan kapal sekutu (semuanya memakai `StarterCannon`). Damage & jarak tidak berubah. Meriam kapal musuh tidak ikut (model sendiri).
- **Kapal kedua:** `WavebreakerKit` (17.175 tris, 0 permukaan bertumpuk), render `sketches/Wavebreaker_1_Model.png`. Dipasang: lihat entri di atas.
- **Teruji:** Lobby di Play (meriam tepat di bukaan pagar, 0 error). Main Game dites bersama kapal kedua.
- **Belum:** penilaian user atas meriam & kapal kedua, HP, 2+ pemain.

## 2026-12-31 — Tangga Tali Jadi Tombol + Sketsa Kapal Kedua Rev 2
- **Tipe:** kode + Config + sketsa (baru: `World/ShipLadders`; diubah: `ShipService`, `ShipsConfig.Boarding`, `source/wavebreaker_cabin_*`).
- **Permintaan user:** semua tangga tali di kapal cukup ditekan tombolnya lalu langsung naik; kabin selebar lambung, side sail menyatu dengan haluan, kapal lebih lebar dan sedikit lebih panjang.
- **Isi:** `Climb Aboard` (`E`) muncul dari air atau pantai dalam 8 stud dari tangga, tidak muncul di dek; memanjat dimatikan. Lobby tidak ikut: pemain tidak bisa berada di air di sana dan kapalnya dipagari dinding tak terlihat.
- **Teruji di Play (PC, 1 pemain):** dari air saat kapal diam & melaju 12 stud/dtk (berdiri di dek < 0,3 dtk, tidak bergeser), kapal uji bilge, sambil membawa peti.
- **Belum:** penilaian user, HP & gamepad, 2+ pemain, dari pantai. Sketsa rev 2 menunggu persetujuan user.
