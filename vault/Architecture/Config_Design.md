# Architecture: Centralized Config Design

> [!NOTE]
> **Status:** Dipakai penuh. Sejak 2026-12-29 semua angka kesulitan ada di folder `Config/Balancing/` (bagian 2.1).  
> Terkait: [[00_Start_Here]] | [[Rojo_and_MCP_Workflow]]

## 1. Tujuan Utama
Memisahkan **seluruh angka balancing & data konten** dari skrip logika agar buff/nerf, tuning drop rate, harga, dan scaling bisa dilakukan di satu tempat tanpa menyentuh kode sistem (`AGENTS.md`).

## 2. Lokasi & Modularisasi (`code/src/shared/Config/`)
Setiap domain memiliki ModuleScript sendiri yang bisa dibaca Server (sumber otoritas) maupun Client (hanya untuk tampilan UI — **bukan** sumber validasi):

### 2.1 Folder `Balancing/`: semua yang membuat game lebih susah / gampang (keputusan user 2026-12-29)
**Buff & nerf hanya di sini.** Warna, suara, animasi, kamera, letak, dan teks tetap di `<Domain>Config`, yang mengambil angkanya dari folder ini. Kode game tetap membaca `Config.<Domain>` seperti biasa.

| File `Balancing/` | Isi |
| :--- | :--- |
| `Enemies` | Musuh darat & tembakannya, **satu baris per musuh** (HP, damage, kecepatan, cooldown, jarak, Gold), pengali HP per layer, muncul lagi |
| `EnemyShips` | Kapal musuh, satu baris per kapal; jumlah & kelas kapal per layer |
| `EnemyTactics` | Penyerang & penembak per mode, bobot agresif / mundur, sergapan |
| `Waves` | Aggressive Wave: waktu aman, peluang, kekuatan per mode |
| `Weapons` | Senjata pemain: damage per tier, damage & cooldown skill, peluru, jalan selama menyerang, bantuan bidik |
| `Player` | Tumbang, revive, respawn, makan, lari, tas |
| `Team` | Crew AI, guard, jatah tim kita, kapal sekutu |
| `PlayerShip` | HP & gerak kapal, meriam & timing bar, bocor, tambal, tabrakan, kandas |
| `Fortress` | HP & kerusakan awal tembok dan gerbang, harga & efek bangunan |
| `LootAndEconomy` | Isi per tipe pulau (termasuk jumlah musuh), tier tool, drop, harga, stok, Gold |
| `Modes` | Layer, kuota pulau, & timer per mode; Multiplayer Scaling (`CrewScaling`) |
| `Quests` | HP, damage, & waktu misi pulau. Susunan musuh tetap di `IslandQuests/<Pulau>.Groups` |

- **Angka baru:** tulis di `Balancing/<File>`, lalu rujuk dari `<Domain>Config`. Jangan menulis angka kesulitan langsung di `<Domain>Config`.
- **Musuh / kapal musuh baru:** 1 baris di `Balancing` + 1 entri tampilan di `EnemiesConfig`. Disatukan `Utils/WithStats`; bila salah satunya lupa, game berhenti saat dimuat dengan pesan jelas.
- **Tetap di `Moves/<Tool>`:** tempo, jangkauan, dan pengali damage tiap pukulan, karena terikat waktu animasi.

### 2.2 Berkas `<Domain>Config`
| File Config (Rencana) | Isi Utama |
| :--- | :--- |
| `ModesConfig.luau` | Jumlah layer, kuota `[I]`/`[~]`, Global Timer, multiplier reward, syarat `UnlockedLateGame` |
| `ShipComponentsConfig.luau` | Data Hull, Helm, Sail, Cannon, Figurehead (base stat, rentang reroll, harga, tag tema) |
| `ClassesConfig.luau` | Player Classes (kepemilikan, class gratis, kapasitas Bag dinamis, passive, active skill, proficiency gate, rentang reroll). **Role** hanya untuk Ship Crew AI (masuk `AICrewConfig`). |
| `AICrewConfig.luau` | Ship Crew AI permanen (kelebihan per Role `Ability`, base stat & paket tool bersama, tas, isi ulang, meriam, regen, harga, AI starter, angka otak: radius revive/loot, ambang HP, *leash*, jeda muncul lagi) — **terpisah dari Garrison** |
| `GarrisonConfig.luau` | Guard Fortress per-sesi (stat, level Barracks, jatah tugas hive mind) |
| `EnemiesConfig.luau` *(ada)* | Musuh Roaming darat & kapal (HP, damage, AI, Gold, waktu muncul lagi). Musuh baru = 1 entri. Kapal wave: `RaiderSloop`. Boss menyusul |
| `FortGuardsConfig.luau` *(ada)* | Guard Fortress: HP, senjata, waktu tumbang & kembali |
| `EnemyShotsConfig.luau` *(ada)* | Senjata jarak jauh musuh per `EnemyId`: damage, jarak, lama membidik & mengisi, kecepatan peluru, sebaran, dan efeknya |
| `SquadConfig.luau` *(ada)* | AI combat berkelompok: bobot skor state, jatah & tempat penembak, batas penyerang & jeda pukulan per mode, tekanan, jarak tiap peran ([[Dynamic_Algorithms]] 4.23) |
| `AggressiveWaveConfig.luau` *(ada)* | Waktu aman & peluang undian, kekuatan per mode, dan kemunculan Aggressive Wave |
| `FortressConfig.luau` *(ada)* | HP Fortress, batas kerusakan dari wave, dan biaya perbaikan |
| `CombatConfig.luau` *(ada)* | Meriam (damage, jarak, timing bar, kamera), aturan senjata genggam & pukulan, tampilan damage |
| `HullConfig.luau` *(ada)* | Lubang, kebocoran, tambal, dan pemulihan HP kapal. HP & jumlah bagian per kapal ada di `ShipsConfig.Stats` |
| `ToolsConfig.luau` *(ada)* | Tools Hotbar (tier, cooldown, daya gali, jumlah slot); damage melee & senjata genggam; tarif Paid Courier menyusul |
| `ToolSkillsConfig.luau` *(ada)* | Active Skill tool (damage, cooldown, jarak, waktu, ID animasi & suara, VFX, kamera); dirujuk `ToolsConfig.Tools[id].Skill` |
| `ToolUpgradesConfig.luau` *(AI, rencana)* | Biaya naik tier (Upgrade Material + Gold), letak Blacksmith. Stat tiap tier tetap di `ToolsConfig`, Active Skill di `ToolSkillsConfig` |
| `ShipUpgradesConfig.luau` *(AI, rencana)* | Ship Component sesi: efek, harga pasang, jumlah slot, peluang muncul |
| `ResourcesConfig.luau` *(ada)* | Resource: ukuran tumpukan, isi tiap jenis container, waktu isi ulang |
| `IslandContentConfig.luau` *(ada)* | **Berapa banyak** isi tiap tipe pulau: bobot jumlah container, tool, X, musuh, penggeser kesulitan, dan peluang tier tool menurut urutan pulau (`ToolDrops`) |
| `IslandLayoutsConfig.luau` *(ada)* | **Di mana** titik spawn tiap prefab pulau (atur lewat panel DEV) |
| `CameraConfig.luau` *(ada)* | Batas zoom kamera pemain (kedua place) & jarak aman kamera dari dinding (Lobby) |
| `TreasureConfig.luau` *(ada)* | Nilai Gold peti, galian, dan cara membawa peti |
| `MerchantConfig.luau`, `GoldConfig.luau` *(ada)* | Barang, harga, stok, letak merchant; aturan kirim Gold |
| `EconomyAndBuffsConfig.luau` | Formula Pearl/EXP (`30/40/30`), Merchant reset (`300s`), Buffs, Monetisasi & Instant Revive (`10 Robux`) |
| `DataConfig.luau` *(AI)* | DataStore: `StoreName`, `KeyPrefix` (`User_`), `SchemaVersion`, autosave, session lock & retry |
| `LobbyConfig.luau` *(AI)* | Pengaturan Place Lobby (`MaxPlayers = 16`) |
| `InteractionConfig.luau` *(ada)* | Toleransi jarak server untuk semua tombol dunia & batas spam Remote |
| `LifeConfig.luau` *(ada)* | Tumbang, revive, dan respawn pemain (durasi, jarak, HP setelah bangkit) |

## 3. Standar Penulisan Config Luau
- **Immutable (`table.freeze`):** Bekukan tabel config secara rekursif saat load agar tidak bisa termutasi tidak sengaja saat runtime.
- **Typed Schema (`export type`):** Definisikan tipe Luau ketat di `shared/Types/` untuk menangkap typo field lebih awal.
- **Tanpa Magic Numbers di Logika:** Jika sebuah angka mungkin di-buff/nerf (cooldown, jarak, HP, harga, durasi incapacitate `30s`, respawn `40s`, reset merchant `300s`), wajib masuk Config.
- **Server-Only Secrets/Drop Weights:** Jika suatu saat ada tabel peluang sensitif yang tidak perlu dilihat klien, letakkan di `Server/Config/` (bukan `ReplicatedStorage`).

## 4. Contoh Pola Modul
```luau
-- Balancing/Player.luau: hanya angka
return {
	DownedDuration = 30, -- detik sebelum pemain tumbang mati
}

-- LifeConfig.luau: merujuk angkanya, menyimpan sisanya
local Player = require(script.Parent.Balancing.Player)

return {
	DownedDuration = Player.DownedDuration,
	MarkerDistance = 400,
}
```
