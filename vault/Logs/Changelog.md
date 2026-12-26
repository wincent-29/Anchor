# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-26 — Abandoned Harbor Bermodel di Blender (Rev 1, Belum Dipasang)
- **Tipe:** denah + model 3D, menunggu penilaian user (baru: `IslandAbandonedHarbor.{blend,glb}`, `Plans/AbandonedHarborPlan`, `tools/island_abandoned_harbor.py`, `source/{harbor_ship_rooms,harbor_kit,harbor_flagship,harbor_docks,island_extra_AbandonedHarbor,znudge}.py`; diubah: `source/{zfight,see_through,island_model,drowned_ship_kit}.py`).
- **Keputusan user:** langsung dimodelkan tanpa greybox; monolith tetap tujuan utama; 1 guard; side quest kapal d4 Drowned yang opsional. Rincian: [[World_and_Enemies]] 2.
- **Isi:** 223 ribu segitiga, 221 mesh (kapal andalan ±73 ribu). **Lebih dari 2x target 100 ribu**: perlu dipangkas atau dites di HP sebelum dipakai.
- **Teruji (Blender):** 0 permukaan bertumpuk, pemeriksa lubang lolos, semua titik terjangkau dari Beacon, 0 tempat terjebak. **Belum:** Studio, Play, HP, script side quest. `drowned_ship_kit.py` berubah kecil (lumut garis air); kapal Drowned yang terpasang belum diekspor ulang.

## 2026-12-26 — Kapal Pirate d1–d4 Bermodel & Terpasang di Main Game (Rev 3)
- **Tipe:** model 3D + Config + kode kecil (baru: `PirateShip_d1..d4.{blend,glb}`, `source/pirate_ship{,_kit,_tex}.py`, `source/enemy_ship_tex_kit.py`, `textures_pirate_ship/`; diubah: `EnemiesConfig`, `EnemyFactory`, `generators/EnemyShips.luau`, `source/{skeleton_ship_kit,drowned_ship_kit,drowned_ship_tex,enemy_ship_finish,enemy_ship_preview}.py`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** sketsa disetujui; gagah & seram tanpa kemewahan; **tanpa meriam di kepala haluan**. Rincian: [[World_and_Enemies]] 4.3.
- **Rev 2 (user: "hullnya biasa aja", tanpa besi atau bahan lain):** pelat besi & pancang d4 serta kulit berpaku & mata kapak d2 dilepas; d2 berhaluan kayu seperti d1. Cek ulang: 0 permukaan bertumpuk, d2 & d4 mengapung dan tampil benar di Play.
- **Rev 3 (user: "polos aja", jangan seperti habis perang, "cukup kayu merah", banteng di d3 juga):** lambung kayu merah; semua tambalan, jangkar, kait, papan penyeberangan, sobekan & jelaga layar, sayap, dan bendera rampasan dibuang; d3 berkepala banteng. Cek ulang: 0 permukaan bertumpuk, keempatnya tampil benar di Play. **Disetujui user.**
- **Isi *(AI)*:** 16,3 / 21,3 / 29,2 / 35,1 ribu segitiga; HP & meriam sama dengan faksi lain, tetapi paling cepat dan menembak dari jarak terjauh. Brigantine muncul mulai Layer 3, Galleon Layer 4, Man o' War hanya lewat panel DEV. `PirateSloop` & `RaiderSloop` greybox diganti model; `RaiderSloop` meminjam cetakan lewat bidang Config baru `Model`, damage 1 × 35 → 2 × 18.
- **Teruji (Blender):** 0 permukaan bertumpuk; pemeriksa lubang lolos; 8 kapal Skeleton & Drowned keluar identik byte demi byte. **Teruji (Play 1 pemain, Easy):** keempatnya mengapung, mengejar sesuai kecepatan Config, dan tenggelam bersih; salvo Brigantine + Galleon menurunkan HP kapal pemain 1.192 → 302 dalam ±40 detik; Raider Sloop muncul bermodel. **Belum:** wave penuh, Layer 4 di laut, pertempuran dengan meriam pemain, HP, 2+ pemain.

## 2026-12-26 — Kapal Drowned d1–d4 Bermodel & Terpasang di Main Game (Rev 1)
- **Tipe:** model 3D + Config (baru: `DrownedShip_d1..d4.{blend,glb}`, `source/drowned_ship{,_kit,_tex}.py`, `source/enemy_ship_finish.py`, `textures_drowned_ship/`; diubah: `EnemiesConfig`, `generators/EnemyShips.luau`, `source/{enemy_ship_luau,skeleton_ship,skeleton_ship_kit}.py`; ganti nama: `skeleton_ship_preview.py` → `enemy_ship_preview.py`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** sketsa & model rev 1 disetujui, dipasang. Rincian: [[World_and_Enemies]] 4.3.
- **Isi *(AI)*:** 19,6 / 29,0 / 35,1 / 45,7 ribu segitiga, ukuran, HP, & jumlah meriam sama dengan Skeleton; sedikit lebih cepat, menembak dari jarak menengah. Muncul di Layer 2–4 bersama Skeleton (d3 mulai Layer 4, d4 hanya lewat panel DEV).
- **Teruji (Blender):** 0 permukaan bertumpuk; pemeriksa lubang lolos; keempat kapal Skeleton keluar identik byte demi byte setelah kit dibagi. **Sisa:** celah sempit di pagar buritan d4, juga ada di Skeleton d4 ([[System_Notes]] 7.1). **Teruji (Play 1 pemain, Easy):** keempatnya mengapung, mengejar, dan tenggelam; 54 dari 56 peluru salvo mengenai kapal pemain; Layer 2–3 terisi d1 & d2. **Belum:** kemunculan di Layer 4 (Easy hanya 3 layer), pertempuran dengan meriam pemain, HP, 2+ pemain.

## 2026-12-26 — Kapal Skeleton d1–d4 Terpasang di Main Game
- **Tipe:** model 3D + kode (baru: `SkeletonShip_d1..d4.{blend,glb}`, `source/skeleton_ship{,_kit,_shape,_tex}.py`, `source/enemy_ship_luau.py`, `generators/EnemyShips.luau`; diubah: `EnemiesConfig`, `CombatConfig`, `EnemyFactory`, `ShipBrain`, `EnemyShipService`, `DevService`, `DevPanelController`, `CombatFeedbackController`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** tingkat = jumlah tiang; kepala haluan hanya d3–d4, separuh terbenam di haluan; satu jendela besar di buritan; inti kabut d3 redup, d4 besar; dipasang ke game untuk dicoba.
- **Rev 2 (user: "kurus banget, ga realistis"):** lambung ±45% lebih lebar (14 / 20 / 26 / 34 stud), haluan tumpul membulat, perut penuh, layar 28–42% lebih lebar, kepala haluan diperbesar dan tidak lagi menembus geladak; bar HP kapal tidak tertutup layarnya. Cek ulang: 0 permukaan bertumpuk, peluru keluar tepat dari moncong.
- **Rev 3 (user: "lebih panjang lagi"):** panjang 38 / 54 / 73 / 95 stud (±2,7 : 1), lebar tetap; d1 dapat layar samping belakang, d2 layar antar tiang; `ExtraClearance` dinaikkan. **Diterima user; ukuran ini jadi standar ketiga faksi** ([[World_and_Enemies]] 4.3).
- **Isi *(AI)*:** 300 / 600 / 1.000 / 1.600 HP, salvo 2 / 3 / 5 / 7 peluru per sisi dari moncong meriam di model. Muncul: Layer 2 Sloop (Skeleton & Pirate), Layer 3 + Brigantine, Layer 4 Brigantine & Galleon; Man o' War hanya lewat panel DEV. Kapal bertingkat tidak memakai `LayerHealth`. Panel DEV (`F2`) bagian `ENEMY SHIPS`: tombol per kelas.
- **Teruji (Play 1 pemain):** keempatnya muncul, mengapung, dan tenggelam; d1, d3, d4 mengejar & menembak salvo yang mengenai kapal pemain; badan bisa kena raycast peluru; Layer 2–3 terisi kelas yang benar; 60 fps di PC dengan 4 kapal. **Belum:** pertempuran sungguhan dengan meriam pemain, Layer 4 di laut, HP, 2+ pemain.

## 2026-12-25 — Drowned Rev 2 (Gaya Arcane Odyssey) + Fix Tekstur/TexturePack (Skeleton tetap Rev 1)
- **Tipe:** perombakan model 3D + perbaikan tekstur, **disetujui user 2026-12-26** (dirombak: `source/drowned_{tex,kit,d1,d2,d3,d4}.py`, `textures_drowned/`, `generators/EnemyRigs.luau`, `previews/Drowned_models.jpg`). ID aset: [[Asset_Pipeline]].
- **Keputusan user (2026-12-26):** **Drowned rev 2 & Pirate rev 5 disetujui** (gaya blocky *Arcane Odyssey*), sedangkan **Skeleton dikembalikan ke rev 1** (model awal lebih cocok).
- **Isi:** 7 musuh Drowned rev 2 jauh lebih ringan & serasi (**2.396 / 3.252 / 2.606 / 4.344** tris, sebelumnya 9,4–14,9 ribu; 0 z-fight), semua senjata & lampu `_Glow` tetap. 7 musuh Skeleton rev 1 dikembalikan utuh di repo dan `ServerStorage.Assets.Enemies`.
- **Fix tekstur ([[Bugs]] BUG-012):** `EnemyRigs.luau` memakai `ColorMap = nil` (klon `SurfaceAppearance` bawaan `.glb` tanpa mutasi) untuk **Pirate & Drowned** (termasuk menyegarkan 115 `SurfaceAppearance` Pirate) agar bebas baking `TexturePack` asinkron; Skeleton rev 1 tetap memakai atlas teruji `120434242548829` + N/R/M `Kit_d2`. Peringatan `203785492` dipastikan berasal dari plugin Roblox Studio pihak ketiga.
- **Teruji:** `zfight.py` 0 tumpukan; seluruh 21 prefab musuh terpasang di `ServerStorage.Assets.Enemies` Main Game dengan kaki rata (`minY` `0,000–0,016`) dan tekstur utuh. **Belum:** HP, 2+ pemain, animasi & serangan ranged (fase 2 & 3).

