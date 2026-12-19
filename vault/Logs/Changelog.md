# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---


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

## 2026-12-18 — Revisi Ship Crew AI (Role = kelebihan, tas, regen) & Kamera Anti-Intip Kabut (greybox)
- **Tipe:** fitur (baru: `CrewAi/{Strength,Bag,Supply,Weapons}`, `Actions/{Repair,Gunnery}`, `Client/Fog/FogCamera`; diubah: `AICrewConfig`, `CrewAiService`, `CannonService`, `TransferService`, `FoodService`, menu kru, tab `SIM` > `Crew AI`).
- **Keputusan user:** Role tidak membatasi tugas, hanya memberi kelebihan; pemain bisa membuka tas AI; AI memakai resource sungguhan; AI tidak makan sendiri, HP pulih pelan (0–100% = 5 menit, semua AI sama) dan bisa diberi makan pemain; kamera tidak boleh menembus kabut.
- **Usulan *(AI)*:** Deckhand +2 slot tas, Boarder 20% serangan 2×, Cannoneer 25% hemat Cannonball, Repairman 2× lebih cepat; AI menyisakan stok di Barrel untuk pemain; barang pemberian pemain tidak disetor; isi tas AI tetap dihitung sebagai stok kru.
- **Teruji (Play, 1 pemain, PC):** semua di atas, meriam pemain tetap normal dan tidak direbut AI, kamera jalan/kemudi berhenti 10 studs sebelum dinding layer, kamera jalan 4 studs di luar kubah pulau. **Belum:** kamera meriam di tepi kabut, 2+ pemain, HP & gamepad, balancing, tampilan 3D (jendela Studio diminimalkan).

## 2026-12-18 — Prototype Ship Crew AI, Tahap 1 (greybox)
- **Tipe:** fitur (baru: `game/Server/CrewAi/`, `CrewAiService`, `CrewAiController`, `AICrewConfig`, `Enemies/Targets`, `CrewAiSim`, Remote `CrewAiAction`; diubah: `LandBrain`, `EnemyService`, `LifeService`, `HullService`, `ContainerService`, `CombatService`, `WeaponService`, panel DEV & `SIM`).
- **Isi:** AI bekerja sendiri di dek (menambal lubang, berkeliling), ikut turun ke pulau, melawan, melindungi lalu me-revive, mundur saat HP rendah, dan bisa ditolong pemain (`H`). Perintah lewat `T` di dekat AI atau kartu di kiri layar: `Follow Me`, `Guard Ship`, `Loot Here`, `Return to Ship`, + `All Aboard`. Ukuran kru untuk kesulitan tidak berubah.
- **Usulan *(AI)*:** sesudah `All Aboard`, AI kembali `Follow` sendiri begitu pemain naik.
- **Cara mencoba:** panel DEV bagian `CREW AI`. AI belum muncul sendiri (`AICrewConfig.StartingCrew` kosong).
- **Teruji (Play, 1 pemain, PC):** semua di atas, AI tetap di dek pada 30 kn, loot disetor ke kapal, Gold dari kill AI, tab `SIM`. **Belum:** 2+ pemain, HP & gamepad, angka balancing. **Belum dibuat:** daftar Tahap 2 di [[Dynamic_Algorithms]] 4.7.

## 2026-12-18 — Desain: Ship Crew AI Ikut ke Pulau & Perintah Kru (belum ada kode)
- **Tipe:** desain (diubah: [[Entities_and_AI]] 1 & 1.1 baru, [[Dynamic_Algorithms]] 4.7, [[Systems_and_UX]] 2, [[Classes_and_Buffs]] 2, [[Config_Design]]).
- **Keputusan user:** semua Crew AI boleh turun ke pulau (sebelumnya hanya di kapal); 1 Crew AI starter gratis; AI **tidak** dihitung dalam kesulitan dinamis (1 pemain + 4 AI = 1 pemain tanpa AI); AI tidak bisa mengambil tool dan memakai paket tool tetap per Role; ada perintah lewat Action Menu (mis. loot lalu bawa ke kapal); target utama intuitif dan gampang dikuasai.
- **Usulan *(AI)*, menunggu persetujuan:** 4 perintah (`Follow` bawaan, `Guard Ship`, `Loot`, `Return`) + tombol HUD `All Aboard`; otak skor prioritas (bertahan → lindungi yang tumbang → revive → lawan → perintah); AI otomatis naik kapal saat berlayar; `Follow` di kapal = AI kerja sendiri di dek sesuai Role dan berkeliling ke titik `CrewPost` (ide user); AI lebih lemah dari pemain (damage ±50%, tier paket = tier kru − 1); starter `Deckhand`.
