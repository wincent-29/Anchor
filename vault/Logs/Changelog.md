# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-28 — Floodgate Valley Rev 2 (Danau Lebih Dalam, Tangga, & Lift Katrol) & Pohon di Dalam Pinewatch Fort
- **Tipe:** denah + model 3D + Config + kode kecil (baru: `World/CargoLifts`, `source/pine_stump.py`, `PineStump.{blend,glb}`; diubah: `World/Floodgates`, `FloodgatesConfig` (`GateLift`, `Lift`), `IslandPlansConfig`, `Plans/FloodgateValley{Plan,Bulge}`, `PinewatchFortPlan`, `source/{cliff_kit,town_kit,island_extra_FloodgateValley}.py`, `generators/Island.luau`). ID aset: [[Asset_Pipeline]].
- **Permintaan user:** danau lebih dalam tetapi pemain tetap bisa turun secara realistis; pinus dan tunggul di dalam Pinewatch Fort, tunggul lebih banyak, total di bawah 30.
- **Floodgate:** deret rumah 22 stud dan alun-alun 34 stud di bawah permukaan danau. Turun lewat 6 tangga batu tua atau 2 lift katrol berpemberat (`Cargo Lift`, tombol `E`, menunggu bila ada orang di bawah papan). Tambahan *(AI)*: terowongan pembuangan berjeruji, menara jam 12 stud lebih tinggi.
- **Pinewatch:** 8 pinus, 16 tunggul, dan 2 batang tumbang di dalam tembok.
- **Teruji (Play 1 pemain, PC, Floodgate):** kedua pintu besar & pintu kecil mengeringkan danau; kedua lift turun & naik tanpa pemain lepas dari papan; keenam tangga dan tanjakan pintu kecil barat naik-turun lancar.
- **Belum:** penilaian user, Save Place, HP, 2+ pemain, Pinewatch di Play, semua script misi.

## 2026-12-27 — Captain's Wheel: Autopilot, Mode Combat Armada, & Kapal Sekutu (Greybox)
- **Tipe:** kode + Config (baru: `ShipOrderService`, `FleetService`, `Server/Fleet/*`, `CrewAi/HelmDuty` & `Actions/Steer`, `Enemies/ShipTargets`, `World/ShipSink`, `ShipWheelController`, `Ui/WheelDial`, `ShipOrdersConfig`; diubah: `ShipSimulation`, `ShipService`, `ShipBrain`, `EnemyShipService`, `MapMarkerService`, peta, panel DEV). Desain: [[Ship_and_Fortress]] 7.
- **Permintaan user:** roda setengah lingkaran di atas kapal (dua pilihan: Combat atau berlayar ke tanda), armada mencari musuh sendiri, Combat butuh kru AI, kru kapal sekutu tidak bisa keluar dari kapalnya.
- **Isi:** tahan `C` / ikon roda, geser, lepas. Tanda dipasang dengan mengetuk map. Kapal lepas sandar lurus, memutari pulau & karang, lalu merapat ke pantai atau dermaga. Sampai 2 kapal sekutu mengawal dan membagi sasaran.
- **Bug lama diperbaiki:** pemain yang berdiri diam selip pelan di dek kapal yang melaju sampai tercebur (`ShipSimulation.holdFooting`).
- **Tambahan 2026-12-28 (keputusan user):** kapal sekutu tidak lagi pulih di laut; hanya diperbaiki di dermaga Fortress dengan Gold (`FleetRepairService`, `Server/GoldPour`). Kapten didapat dari cerita atau Class tertentu.
- **Teruji (Play 1 pemain, PC; sentuhan disimulasikan di iPhone 13):** 16 perjalanan ke pulau, dermaga, & laut lepas tiba; Combat, mundur di HP rendah, sekutu tenggelam, kru habis, dan ambil alih lewat kemudi.
- **Belum:** penilaian user, HP sungguhan & gamepad, 2+ pemain, unlock kapten di Lobby, UI final. Sekutu masih bisa lewat sangat dekat (18 stud, 1 detik) saat kapal utama berputar balik.

## 2026-12-27 — Floodgate Valley & Pinewatch Fort Bermodel di Main Game (Rev 1)
- **Tipe:** model 3D + Config + kode kecil (baru: `Island{,Foot}{FloodgateValley,PinewatchFort}.{blend,glb}`, `Plans/*{Bulge,Coast}`, `source/{town_kit,zfinish,bulge_trim,island_extra_*}.py`; diubah: `World/Floodgates`, `FloodgatesConfig`, `IslandPlansConfig`, kedua Plan & `tools/island_*.py`, `generators/{Island,IslandFootHollow}.luau`). ID aset: [[Asset_Pipeline]].
- **Permintaan user:** langsung dimodelkan tanpa menunggu persetujuan layout.
- **Isi:** Floodgate 251.996 segitiga / 168 mesh; Pinewatch 216.284 / 172. Pintu air & roda ikut bergerak, air terjun berpartikel. 50 nisan batu polos di Pinewatch. Petak ladang yang menggantung di atas tanjakan diperbaiki.
- **Teruji (Blender):** 0 permukaan bertumpuk, pemeriksa lubang lolos. **Teruji (Play 1 pemain, PC):** 60 fps; semua titik isi terjangkau musuh; pintu besar & kecil sisi barat mengeringkan desa lalu alun-alun; musuh mengejar.
- **Belum:** penilaian user, Save Place, HP, 2+ pemain, sisi timur sesudah bermodel, semua script misi; gerbang & meriam Pinewatch belum bisa dipakai. Gambar `References/Images` tidak bisa dibuka (izin), jadi hanya catatannya yang dipakai.

## 2026-12-27 — Chained Island Rev 2: Benteng Redtide, Pinus Signal Cove, & Dua Wujud Havenbrook
- **Tipe:** denah + Config + kode kecil, tanpa model & quest (baru: `World/IslandDress`, `Plans/Havenbrook{Ruin,Rebuilt}Plan`; diubah: `IslandLayout`, `PropFactory`, `DevService`, `DevPanelController`, `IslandPlansConfig`, ketiga `tools/island_*.py` & Plan-nya).
- **Keputusan user:** palem hanya di pulau 2; Vulkanik tidak dipakai; pulau 3 = satu benteng besar berdermaga dengan menara yang menembak terus dan hanya bisa dihancurkan meriam; pulau 2 punya wujud rusak & dibangun lagi beserta NPC warga.
- **Isi:** Redtide Hold jadi benteng 4 menara (halaman, aula, 2 sayap, teras). Signal Cove bertema Pine Forest. Havenbrook berganti wujud saat Beacon menyala; panel DEV `Ruined / Rebuilt`. Rincian: [[Distress_Signal]] 2.4, 3.5, 3.6.
- **Redtide Hold rev 3 (user: bertingkat, menara lebih tinggi):** tiga lantai (Y 4 / 18 / 34), menara naik dari ±45 ke ±66, 30 lentera menyala (`IslandPlansConfig.Lantern`, balok `Lantern`).
- **Redtide Hold rev 4 (sketsa tinggi dari user):** kastel enam lantai + teras (Y 122) + menara utama, panji ±Y 190; menara meriam ±Y 102; 33 musuh. AI darat: `CeilingHeight` 80 → 180 (musuh dulu mengabaikan pemain di lantai tinggi) & `IslandPlansConfig.SightHeight` (tidak melihat menembus lantai).
- **Redtide Hold rev 5 (user: rev 4 terlalu berulang; memilih konsep B dari 3):** dua menara beda tinggi, jurang, tiga jembatan bersilang, aula panjang beratap pelana, delapan menara kecil. Teras & Beacon di atap menara timur, hanya lewat `Sky Bridge`. Diuji di mode Edit: semua titik di dalam benteng terjangkau; gerbang tertutup = rapat. **Belum diuji di Play.**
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

