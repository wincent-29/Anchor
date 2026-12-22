# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---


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

## 2026-12-22 — Tools Bebas dari Kunci Tema
- **Tipe:** desain, tanpa perubahan kode (diubah: `AGENTS.md`, [[00_Start_Here]], [[Core_Loop_and_Progression]] 5, [[Systems_and_UX]] 1.1, [[Ship_Components_and_Tools]] 6, [[Content_Workflow]] 4.5).
- **Keputusan user:** tools boleh bertema fantasi sejak Mode Easy supaya pemain langsung merasakan serunya; kapal, komponen, musuh, class, dan Crew AI tetap terkunci sampai `UnlockedLateGame`.
- **Isi (usul AI, disetujui user):** bentuk tool tetap cocok di dunia bajak laut, kekuatannya ikut tier yang sama, dan tool pirate biasa tetap ada.
- **Belum ada:** tool fantasi apa pun di Main Game.

## 2026-12-22 — Border Lobby & Kapal (pemain tidak bisa masuk ke air)
- **Tipe:** fitur (baru: `LobbyBorderService`, `lobby/Server/Border/{Outline,ShipRing}`; diubah: `LobbyConfig`, `CrewService`, `PlotService`, `LobbyCameraController`).
- **Keputusan user:** border pulau cukup persegi sederhana (pojok daratan boleh tidak terjangkau); dermaga wajib mulus; tiap kapal punya border sendiri saat berkumpul sebelum berlayar.
- **Isi:** dinding tak terlihat; dermaga dibaca dari lantainya sendiri; pintu di papan titian tertutup saat Staging. Yang tetap jatuh ke air, atau respawn saat Staging, dikembalikan otomatis.
- **Tambalan:** celah di bukit timur (pemain jatuh menembus pulau) ditutup collider + 3 batu karang; pindaian per 1 stud di area pulau tidak menemukan lubang lagi. Tampilannya belum dilihat.
- ***(AI)*:** kapal tetap bisa dinaiki dari dermaga di luar Staging; orang luar di kapal yang ditutup dipindah ke dermaga; tepi pantai barat & timur di luar X ±130 tidak terjangkau.
- **Teruji (Play 1 pemain):** penelusuran 79 ribu titik dari dermaga tidak menemukan celah keluar; lompat ke 12 arah di kapal tetap di dek; respawn saat Staging kembali ke dek; 0 error skrip. **Belum:** 2+ pemain, HP, dinilai user.

## 2026-12-22 — Aturan Baku Animasi, VFX, Cahaya, & SFX (acuan Elden Ring + Nightreign)
- **Tipe:** desain, belum ada kode (baru: [[Combat_Feel_Rules]]; diubah: [[Animation_VFX_SFX_Workflow]], `AGENTS.md`, [[00_Start_Here]]).
- **Keputusan user:** animasi, VFX, dan SFX mengikuti Elden Ring & Nightreign secara baku; setiap efek harus terasa dan menerangi sekitarnya. Menggantikan aturan lama "tanpa `PointLight`" dan "VFX hanya pendukung".
- **Isi:** waktu serangan & jeda kena dari data game, tingkat cahaya L0–L4, lapisan & fase efek, palet, sistem suara per bahan, tabel serempak, batas kilat, daftar periksa, dan efek lama yang belum patuh.
- ***(AI)*:** semua angka lampu, anggaran partikel, pengali siang, dan palet; nilai lampu asli Elden Ring tidak dipublikasikan.
- **Diperiksa:** wawancara tim efek FromSoftware dibaca langsung; jeda kena & waktu serangan dihitung ulang dari datanya; batas `Range` 120 diukur di Studio. **Belum:** angka lampu dicoba di game, siang/malam, dan HP.

