# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-22 — Peluang Pulau 50/30/20, Chained Island Jadi Paket, Panel SIM Dihapus, 16 Pulau Terpilih
- **Tipe:** fitur + desain (diubah: `MapGenerator`, `WorldConfig`, `IslandLayoutsConfig`, `WorldService`, `IslandPlanner`, `FortMath`; dihapus: `SimService`, `SimPanelController`, `SimConfig`, folder `Simulations`; desain: [[World_and_Enemies]] 2 & 4, [[Map_and_Exploration]] 2, 4, 5, [[Entities_and_AI]] 1.2).
- **Keputusan user:** tipe pulau 50/30/20 di semua layer; maksimal 1 Chained Island yang ditentukan paling awal dan pulaunya tidak bisa berdiri sendiri; Tipe 3 tidak otomatis Chained Island; syarat Beacon harus masuk akal (Tipe 1 pertarungan saja); guard minimal dari Tipe 2; panel SIM dan aturan pembaruannya dihapus.
- **Revisi user (vault saja):** jenis musuh ditunda dan nanti disebar merata tanpa ikut tema; jumlah musuh 2× usulan; galian Tipe 2 lebih dari 1 dan Tipe 3 lebih dari 2; cerita rantai yang dipakai dulu `LostConvoy`. **Config game belum diubah.**
- ***(AI)*:** rantai urut dari layer dalam ke luar; rincian isi pulau; peluang galian; guard 1 di Tipe 2 dan 2 di Tipe 3.
- **Perbaikan catatan:** Medium = 12 pulau (sebelumnya tertulis 11).
- **Teruji:** 8.000 peta (2.000 per mode): 0 pelanggaran, hasil undian ±50/30/20, ketiga cerita muncul merata; Play 1 pemain di Easy tanpa error skrip. **Belum:** 2+ pemain, mode lain di Play. Pulau terpilih, misi, musuh baru, dan guard belum ada kodenya.

## 2026-12-22 — Cutlass Jadi Senjata Bawaan, Shovel Hanya Menggali
- **Tipe:** fitur + desain (diubah: `ToolsConfig`, `AICrewConfig`, `CrewAiSim`; desain: [[Systems_and_UX]] 1, [[Ship_Components_and_Tools]] 6, [[Entities_and_AI]]).
- **Keputusan user:** semua pemain mulai dengan Cutlass T1; Shovel masuk utility dan tidak bisa menyerang; Mastery Siren Trident = durasi skill lebih lama; formulir tool berbentuk tabel ([[Content_Workflow]] 4.5), kolomnya sama dengan daftar 6.2 (Tier, jenis & jumlah peluru, Inspirasi).
- ***(AI)*:** Cutlass di slot 1, Shovel di slot 2; Cutlass di pulau mulai T2; kru AI ikut memakai Cutlass (damage per detik jarak dekat 12,5 → 18); Siren Trident 5 dtk.
- **Teruji (Play 1 pemain):** isi Hotbar awal, Shovel ditolak menyerang & tetap bisa menggali, Cutlass 18 damage, T1 kedua ditolak, T2 menggantikan T1, reset tool; 0 error skrip. **Belum:** kru AI bertarung dengan Cutlass, HP, 2+ pemain.

## 2026-12-22 — 25 Ide Tool Baru Disetujui (Melee, Ranged, Utility)
- **Tipe:** desain, tanpa perubahan kode (diubah: [[Ship_Components_and_Tools]] 6 & 6.2, [[Systems_and_UX]] 1 & 1.1, [[Content_Workflow]] 4.5).
- **Keputusan user:** 11 melee, 11 ranged, 3 utility beserta skill & Mastery-nya; resource baru `Arrow` dan `Iron Jaw Trap` (stack 10, sekali pakai, semua daratan); skill bisa punya 2 stack dan tidak memakan peluru (kecuali Volley Gun); utility langsung memakai skill. 10 ide lain dibuang.
- ***(AI)*:** nama Venom Dagger, Hunter's Bow, Siren Trident, Endless Volley, Tempest Chorus, Healing Tide; angka cooldown; isi stack Arrow.
- **Belum ada:** angka damage per tier, formulir & sketsa, semua kodenya.

## 2026-12-22 — Laut Tanpa Air Bawaan Roblox
- **Tipe:** perbaikan bug BUG-006 (baru: `Fog/UnderwaterFog`; diubah: `WorldService`, `LobbyBorderService`, `SwimSimulation`, `FogController`, `Seabed`, `WaveConfig`, `WorldConfig`, `source/island_foot.py`, aset `IslandFoot` rev 3).
- **Laporan user:** tekstur laut tiba-tiba tertimpa air buatan Roblox, di Lobby dan Main Game ([[Ref_Bug_Air_Roblox]]).
- **Isi:** Terrain Water dihapus di kedua place. Karena air itu dulu juga menopang renang & kabut, keduanya kini dibuat sendiri: menyelam menahan kedalaman, berhenti saat tombol dilepas, kabut bawah air menutup kejauhan. Tepi kaki pulau di dasar laut tidak lagi terlihat sebagai garis dari atas.
- ***(AI)*:** kecepatan menyelam 16, hambatan air 3,5, warna & jarak kabut bawah air.
- **Teruji (Play 1 pemain):** rekaman 11 detik laut Lobby tanpa petak; jatuh ke air Lobby tetap dikembalikan ke spawn; renang, menyelam, naik, dan keluar lewat pantai di Main Game; 0 error skrip. **Belum:** HP, 2+ pemain, dinilai user.

## 2026-12-22 — Dasar Laut, Kaki Pulau, & Air Dangkal yang Terlihat
- **Tipe:** fitur (baru: `World/Seabed`, `ShoreController`, `Shore/ShoreFoam`, `source/island_foot.py`, `generators/IslandFoot.luau`; diubah: `WorldConfig`, `WaveConfig`, `ShipsConfig`, `WorldService`, `ShipService`, `ShipSimulation`, `SwimSimulation`, `CannonballService`, `OceanRenderer`, `FogController`, `IslandFog`).
- **Keputusan user:** pulau tidak boleh terlihat mengapung; siluet dasar laut dekat pesisir harus terlihat dari atas air ([[Ref_Shallow_Water_Coast]]).
- **Isi:** lantai laut di kedalaman 40, lereng pasir + batu + karang di Fortress & semua pulau, paparan dangkal, air jernih hanya di sekitar pemain saat dekat daratan, buih di garis air, kabut saat menyelam. Pemain berjalan keluar-masuk air lewat pantai; kapal berhenti saat haluan menyentuh pasir.
- ***(AI)*:** semua angka kejernihan, lebar buih, dan kedalaman; air tetap solid selama kubah kabut pulau masih terlihat.
- **Teruji (Play 1 pemain):** renang keluar-masuk pantai, kapal keluar dermaga & kandas di pantai, kubah kabut, 60 FPS di PC, 0 error skrip. **Belum:** tembakan meriam ke pantai, kapal musuh di dekat pulau, HP, 2+ pemain, dinilai user.

