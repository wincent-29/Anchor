# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-31 — Implementasi 3 Tingkat Tier Bridging + Pondasi VFX Meriam
- **Tipe:** aset + kode + Config (baru: `Config/CannonVfxConfig`, `source/ship_sets_cannonball.py`, `ShipSet_{ironbound,navalbrass,gilded}.{glb,json,blend}`, tekstur `textures_ship_sets/{Set,Flag,Jib}_{ironbound,navalbrass,gilded}_*`; diubah: `Config/init`, `ShipPartsConfig`, `CannonService`, `CannonballService`, `CannonballController`, `DevPanelController`, `generators/ShipSet.luau`, `source/ship_set.py`, `ship_sets_{tex,flags,sail,cannon,helm}.py`).
- **Permintaan user:** implementasikan tampilan & VFX 3 tingkat Tier Bridging (Ironbound, Naval Brass, Gilded) sesuai sketsa yang sudah disetujui, dengan logam meriam/peluru lebih matte (tidak glossy), tanpa Figurehead.
- **Isi:** 3 paket `.glb` (`98099644752073`, `97999593431269`, `138282767487366`, 13.668–16.588 tris, `0` z-fighting, `0` tembus kemudi) terpasang di Main Game (`ServerStorage.Assets.ShipComponents` + `ReplicatedStorage.Assets.Cannonballs`). Pondasi VFX meriam per-set (`Config.CannonVfx`) aktif: kilat + lampu L3 `LightPool` di moncong (termasuk meriam Starter bawaan), asap mesiu, percikan, cincin tekanan tipis (Naval Brass & Gilded), jejak terbang, dan `MeshPart` bola meriam `r = 1.2` berputar; kapal musuh/sekutu tetap memakai tembakan standar. Coba: `F2` → `SHIP` → `Ironbound (B1)` / `Naval Brass (B2)` / `Gilded (B3)`.
- **Teruji di Play (PC, 1 pemain):** ketiga set tampil bersih di dek & layar, tembakan Gilded memunculkan bola mesh + kilat + lampu L3 + cincin tekanan tanpa error skrip.
- **Belum:** penilaian user, stat bonus & harga Shop, HP, 2+ pemain, VFX untuk Marlin & 9 set tematik lainnya.

## 2026-12-31 — Aturan Gaya Semi-Realistis + Sketsa Tier Bridging & Revisi 2 VFX Meriam
- **Tipe:** vault + sketsa 3D (baru: `Ref_Ship_Bridging.md`, `ShipBridging_Overview.jpg`, `CannonVFX_0_Bridging.jpg`, `source/ship_bridging_{sketch,sheet}.py`, `source/cannon_vfx_rev2_{t1,t2,t3}.py`; diubah: `Combat_Feel_Rules.md` 4.9, `World_Art_Rules.md` 1.2, `Animation_VFX_SFX_Workflow.md` 7, `Ship_Components_and_Tools.md` 5.0–5.1, `Ref_Ship_Sets.md`, `Ref_Cannon_VFX.md`, `CannonVFX_{1,2,3}_*.jpg`).
- **Permintaan user:** VFX meriam rev 1 terlalu kartun/kekanak-kanakan (peluru binatang, ledakan & trail lebay); kunci gaya **semi-realistis** (*Sea of Thieves* → sedikit lebih realistis seperti *Arcane Odyssey*), peluru wajib tetap bola, 10 set tematik tidak di-sketch ulang tapi wajib di-tailor saat modelling, tambah **Tier Bridging** murah & aditif sebelum tematik (Sail, Cannon, Helm; tanpa Figurehead karena midgame), lalu buat revisi sketsa paralel.
- **Isi:** 3 tingkat Bridging (Ironbound → Naval Brass → Gilded Gold-Plated) + revisi VFX meriam rev 2 untuk Bridging & 10 set tematik dirender tanpa Freestyle outline dengan material PBR logam/asap. Semua 5 lembar diverifikasi visual langsung.
- **Belum:** penilaian user atas sketsa Bridging & VFX meriam rev 2; belum ada model atau VFX yang dipasang ke Studio.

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
