# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-27 — Chained Island Rev 2: Benteng Redtide, Pinus Signal Cove, & Dua Wujud Havenbrook
- **Tipe:** denah + Config + kode kecil, tanpa model & quest (baru: `World/IslandDress`, `Plans/Havenbrook{Ruin,Rebuilt}Plan`; diubah: `IslandLayout`, `PropFactory`, `DevService`, `DevPanelController`, `IslandPlansConfig`, ketiga `tools/island_*.py` & Plan-nya).
- **Keputusan user:** palem hanya di pulau 2; Vulkanik tidak dipakai; pulau 3 = satu benteng besar berdermaga dengan menara yang menembak terus dan hanya bisa dihancurkan meriam; pulau 2 punya wujud rusak & dibangun lagi beserta NPC warga.
- **Isi:** Redtide Hold jadi benteng 4 menara (halaman, aula, 2 sayap, teras). Signal Cove bertema Pine Forest. Havenbrook berganti wujud saat Beacon menyala; panel DEV `Ruined / Rebuilt`. Rincian: [[Distress_Signal]] 2.4, 3.5, 3.6.
- **Redtide Hold rev 3 (user: bertingkat, menara lebih tinggi):** tiga lantai (Y 4 / 18 / 34), menara naik dari ±45 ke ±66, 30 lentera menyala (`IslandPlansConfig.Lantern`, balok `Lantern`).
- **Redtide Hold rev 4 (sketsa tinggi dari user):** kastel enam lantai + teras (Y 122) + menara utama, panji ±Y 190; menara meriam ±Y 102; 33 musuh. AI darat: `CeilingHeight` 80 → 180 (musuh dulu mengabaikan pemain di lantai tinggi) & `IslandPlansConfig.SightHeight` (tidak melihat menembus lantai).
- **Teruji (Play 1 pemain, PC):** 60 fps; semua titik Redtide Hold (100, semua lantai) & Signal Cove (30) terjangkau; musuh datang & memukul di tiap lantai 2–6 & teras; 22 warga = 5 NPC; kalah = tetap rusak walau Beacon menyala. Pemeriksa denah: pintu tertutup = benteng tidak bisa dimasuki.
- **Belum:** penilaian user, Save Place, HP, 2+ pemain, semua script (`SC-20`–`SC-27`); menara belum menembak.

## 2026-12-27 — Chained Island `DistressSignal`: Spesifikasi & Layout Polos Tiga Pulau
- **Tipe:** desain + denah + Config + pembuat peta, tanpa model & script quest (baru: [[Distress_Signal]], `Plans/{SignalCove,Havenbrook,RedtideHold}Plan`, `tools/island_{signal_cove,havenbrook,redtide_hold}.py`; diubah: `MapGenerator`, `WorldConfig`, `IslandPlansConfig`, `IslandContentConfig`, `IslandLayoutsConfig`, `IslandCatalog`, `Server/Design`, `island_big.py`).
- **Keputusan user:** satu cerita dulu, menggantikan `LostConvoy`; layer 2 / 3 / 4 (pulau ketiga hanya Hard ke atas); musuh Raiders; warga hanya angka dari darah 2 lapis tembok; balai desa hancur = kalah, tetapi Beacon tetap harus direbut.
- **Pembuat peta:** tiap pulau cerita punya `Layer` tetap. Tiga cerita lama & titik isinya dihapus dari Config.
- **Teruji:** 1.200 peta (4 mode × 300 seed) benar; semua titik terjangkau mesin jalur Roblox; tembok luar, tembok dalam, dan pagar markas rapat saat gerbang tertutup; layout sudah di-`push` ke `Workspace.Design`.
- **Teruji (Play 1 pemain, PC, mode Easy):** 60 fps di ketiga pulau showcase; Signal Cove & Havenbrook muncul di peta (layer 2 & 3) lengkap dengan isinya; Raiders di ketiga pulau mengejar.
- **Fix:** batang balok (`TreeTrunk`) disembunyikan di layout polos yang pohonnya sudah bermodel (`IslandLayout.trunksDrawn`); sebelumnya batang pohon terlihat dobel.
- **Belum:** penilaian user, Save Place, Redtide Hold di peta mode Hard (baru lewat pembuat peta), HP, 2+ pemain, semua script (`SC-20`–`SC-27`).

## 2026-12-27 — Layout Polos Pinewatch Fort (Tipe 3)
- **Tipe:** denah + Config, tanpa model & misi (baru: `Plans/PinewatchFortPlan`, `tools/island_pinewatch_fort.py`; diubah: `island_big.py`, `IslandPlansConfig`, `WorldConfig`, `IslandContentConfig`, `ShowcaseService`, `Server/Design`).
- **Isi:** benteng bertingkat 740 × 636, 4 menara meriam, 3 baterai, halaman Beacon bergerbang, pantai duel Bone Warden, 35 musuh Skeleton, 4 Man o' War diam untuk menilai jarak. Rincian: [[World_and_Enemies]] 2.
- **Teruji (Play 1 pemain, PC):** 60 fps; semua titik isi terjangkau musuh; musuh halaman selatan mengejar.
- **Belum:** penilaian user, Save Place, HP, 2+ pemain, semua script misi (menara & kapal menembak, meriam rebutan, hitung mundur, kapal kandas).

## 2026-12-27 — Layout Polos Floodgate Valley (Tipe 3) & Konsep Pinewatch Fort
- **Tipe:** denah + Config + script pintu air, tanpa model (baru: `Plans/FloodgateValleyPlan`, `FloodgatesConfig`, `Server/World/Floodgates`, `tools/{island_big,island_floodgate_valley}.py`; diubah: `IslandPlansConfig`, `WorldConfig`, `IslandContentConfig`, `ShowcaseService`, `Server/Design`).
- **Permintaan user:** Floodgate Valley langsung dibuat greybox berukuran 740 × 636; ide baterai meriam diubah jadi benteng Skeleton. Rincian keduanya: [[World_and_Enemies]] 2.
- **Isi:** desa terendam di tengah lembah, 2 pintu air besar, 2 pintu kecil, alun-alun Beacon, 35 musuh Drowned. Hanya di showcase.
- **Teruji (Play 1 pemain, PC):** 60 fps; pintu besar lalu pintu kecil mengeringkan air di sisi barat dan timur; pemain tercebur kembali ke bibir; semua titik isi terjangkau musuh.
- **Belum:** penilaian user, Save Place, HP, 2+ pemain, misi & UI, guard, Beacon terkunci.

## 2026-12-27 — Timberfall Chute Diperkecil & Bermodel di Main Game (Rev 1)
- **Tipe:** denah ulang + model 3D + Config (baru: `Island{,Foot}TimberfallChute.{blend,glb}`, `RedwoodForest.{blend,glb}`, `Plans/TimberfallChute{Bulge,Coast}`, `source/{island_extra_TimberfallChute,redwood_forest,redwood_forest_tex}.py`; diubah: `TimberfallChutePlan`, `IslandPlansConfig`, `WorldConfig`, `Server/Design`, `generators/{Island,ThemePlants,IslandFootHollow}.luau`, `source/{island_model,island_foot_hollow,body_check,see_through,zfight}.py`). ID aset: [[Asset_Pipeline]].
- **Permintaan user:** 1480 × 1272 kebesaran → **740 × 636** (4x luas Tipe 2), langsung dimodelkan tanpa menunggu persetujuan layout.
- **Isi:** 854 balok; 17 redwood raksasa, 28 tinggi, 34 muda; 3 menara derek, sangkar Beacon, 3 gerbang barikade, penggergajian & rumah Bram, menara Mira, lapak di tunggul raksasa, batang berongga, 4 kabel. 184.964 segitiga / 199 mesh. Muat di sel peta, `HexRadius` tetap 960.
- **Teruji (Blender):** 0 permukaan bertumpuk, pemeriksa lubang lolos. **Teruji (Play 1 pemain, PC):** 60 fps dari 4 sudut, 35 musuh, jalur musuh dari pantai utara sampai ke pedagang, papan peta, 8 titik X, pasak terakhir, dan peti legendary.
- **Sisa:** `body_check` 804 kelompok sentuhan & 473 kaki terbenam dari 630 ribu titik pijak (umumnya 1–2 stud, terdalam di celah tebing); Beacon terlihat dari 9 dari 12 arah laut; atap Bram & menara Mira tidak terjangkau musuh (disengaja). **Belum:** penilaian user, Save Place, HP, kapal bersandar, semua script quest (barikade & pasak masih bisa ditembus, jadi hanya di showcase).

