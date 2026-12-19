# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---


## 2026-12-19 — Fortress Menjadi Kastil 3 Teras + Pantai, HP per Bagian (greybox)
- **Tipe:** rombak (baru: `World/{Compartments,HoleDisc}`; ditulis ulang: `FortressLayoutConfig`, `FortressConfig`, `FortBuildsConfig`, `FortressService`, `FortBuildService`, `FortStorageService`, `FortressSim`; diubah: `CannonService`, `HullService`, `CannonAim`, `ShipBrain`, `WoodRepair`; dihapus: `Fort/{BuildModels,Defenses,SiteTypes}`, panel pilihan bangunan, Remote `FortAction`).
- **Keputusan user:** bentuk kastil sungguhan dengan pantai untuk musuh darat; pertahanan hanya Cannon dulu dan harus diduduki; titik gerbang dihapus; Storehouse selalu ada & tanpa batas slot; Workshop menaikkan HP maksimum tiap bagian; HP Fortress terbagi dan ditambal seperti kapal; guard = NPC yang diselamatkan, dibagi tugasnya oleh hive mind ([[Entities_and_AI]] 1.2, belum dibuat).
- **Isi:** [[Ship_and_Fortress]] 5 & 5.3. Lubang kapal dan retakan Fortress kini memakai hitungan yang sama.
- **Teruji (Play, 1 pemain, PC, Easy):** semua tempat tercapai dengan jalan kaki (uji jalur), bangun meriam dengan Gold, duduk & menembak, jalur peluru 6 meriam, tambal retakan, Raider mengitari & merusak 6 bagian, Workshop 3000 → 5400 HP, Storehouse 400 Wood, lubang kapal masih normal, tab `SIM`. **Belum:** 2+ pemain, HP & gamepad, mode lain, balancing.

## 2026-12-19 — Fortress Baru, 8 Titik Bangun, Peta 3× & Kapal 2× (greybox)
- **Tipe:** fitur (baru: `FortBuildService`, `FortStorageService`, `Server/Fort/`, `World/{FortressLayout,CrewStock,WoodRepair,WorldLabel}`, `FortBuildController`, `FortressLayoutConfig`, `FortBuildsConfig`, Remote `FortAction`; diubah: `StorageService`, `FortressService`, `TransferService`, `EnemyShipService`, `ShipBrain`, panel DEV).
- **Keputusan user:** Fortress dikerjakan sebelum Final Siege; jarak hex 320 → 960; kecepatan kapal 30 → 60; kru memilih isi 8 titik dengan Gold; layout polos harus disetujui sebelum model dibuat ([[Content_Workflow]] 2.4); Blueprint setelah MVP.
- **Isi:** Fortress ±160 × 140 dengan tembok yang bisa dijalani, dan 8 jenis bangunan × 3 level ([[Ship_and_Fortress]] 5.3). Kapal musuh ikut dipercepat dan membidik tepi Fortress, bukan tengahnya.
- **Teruji (Play, 1 pemain, PC, Easy):** pilih, tuang, ganti & kembali 50%, rusak, perbaiki dengan Wood, Storehouse, Cannon + Chain Net menenggelamkan Raider, Skeleton mati di gerbang, Workshop, pesan Gold kurang, tab `SIM` `Fortress`, kapal 60 kn di 60 FPS, air laut 74 MB. **Belum:** 2+ pemain (patungan), HP & gamepad, efek Thick Wall saat diserang, peta 4 layer, balancing.

## 2026-12-19 — Perapihan Kode & Catatan (hemat token)
- **Tipe:** refactor, cara main tidak berubah (baru: `Utils/{Prompts,Flat,RisingRoll}`, `Greybox.screen`, `GameShared/WorldProgress`, `Client/{ActionClient,LocalCharacter}`, `Simulations/SimInput`; dihapus: `Waves/WaveChance` dan 7 fungsi yang tidak dipakai).
- **Isi:** 14 tombol interaksi dan semua layar UI greybox memakai pembuat yang sama; undian Aggressive Wave menjadi modul umum untuk event acak lain. Semua `ScreenGui` greybox kini `ZIndexBehavior = Sibling`.
- **Vault:** [[Session_Brief]] diringkas dari 23 KB ke ±4 KB; isinya dipindah utuh ke [[System_Notes]]. [[Code_Map]] baru: daftar modul siap pakai.
- **Teruji (Play, 1 pemain, PC):** properti 17 jenis tombol interaksi sama sebelum & sesudah; Main Game: wave, tab `SIM`, kamera meriam, HUD; Lobby: Play Menu dari Map Table. **Belum:** HP & gamepad, 2+ pemain.
- **Ditunda:** memecah `CrewService`, `CannonController`, `DevService`, `HudMotion` sampai filenya perlu diubah.

## 2026-12-19 — Aggressive Wave Diundi Acak, Menggantikan Skor Pulang (greybox)
- **Tipe:** rombak (baru: `Waves/WaveChance`, `WaveTimingSim`; diubah: `AggressiveWaveService`, `AggressiveWaveConfig.Trigger`, `BeaconService.Lit`, panel DEV & `SIM`; dihapus: `ReturnIntentService`, `ReturnScore`, `ReturnSim`, `CrewScaling.waveScore`).
- **Keputusan user:** waktu aman 7/7/5/5 menit (Easy→Extreme) sejak awal sesi dan setiap wave selesai; setelah itu diundi tiap 12 detik mulai 10%, +5% tiap gagal, +7% tiap Beacon (tidak dihitung selama waktu aman); undian ditahan selama ada pemain yang jauh dari kapal atau kapal di Fortress. Detail: [[Dynamic_Algorithms]] 2.3.
- **Diganti:** berlabuh di Fortress tidak lagi mengakhiri cooldown; kru tanpa harta kini bisa diserang. Kekuatan wave tidak berubah.
- **Alat:** tombol DEV `Skip Wave Safe Time` + sisa waktu & peluang di info panel; tab `SIM` `Wave Timing` (pengganti `Return Score`).
- **Teruji (Play, 1 pemain, PC, Easy):** waktu aman dari awal & setelah wave, undian naik 5%, ditahan di Layer 1 & saat jauh, langsung diundi saat kembali, Beacon +7%, wave datang & selesai, tab `SIM`. **Belum:** 2+ pemain, mode lain, menunggu 7 menit penuh (dilompati lewat tombol DEV).

## 2026-12-18 — Skala Kru untuk Musuh, Global Timer di Config, & Tes 2 Pemain
- **Tipe:** fitur + tes (diubah: `CrewScaling`, `CrewScalingConfig`, `EnemyFactory`, `EnemyService`, `EnemyShipService`, `IslandPlanner`, `EnemiesSim`, `ModesConfig`, `MapSampler`).
- **Isi:** jumlah & HP musuh darat dan kapal Roaming naik 5% per pemain tambahan ([[Dynamic_Algorithms]] 3.2). `Test Crew Size` di panel DEV kini membagi ulang kapal Roaming juga. `ModesConfig.GlobalTimerMinutes` 35/45/60/70 *(AI)*, belum dibaca kode (menunggu Final Siege).
- **Teruji (2 klien lokal, PC, Easy):** HP musuh sesuai rumus untuk kru 1/2/4; kirim Gold & item (jauh, angka tidak sah, saldo kurang, tas penuh ditolak); jual peti yang dipegang teman (ditolak bila jauh, hasil dibagi rata, dijual bersamaan hanya terjual sekali); meriam terisi tidak bisa direbut dan bebas lagi saat pemakainya keluar game. Tidak ada bug.
- **Belum:** 3+ pemain, HP & gamepad, jaringan lambat, tampilan panel (dites lewat Remote), penilaian angka oleh user.

