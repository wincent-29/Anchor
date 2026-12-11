# Architecture: Centralized Config Design

> [!NOTE]
> **Status:** In Progress (2026-12-11) — sudah ada `Config/init.luau` (agregator + freeze rekursif), `BalancingConfig`, `EconomyAndBuffsConfig`, `ModesConfig`, dan `LobbyConfig` *(AI)*. `ClassesConfig` (class pemain) sudah ada sejak 2026-12-11. Domain lain (Ship, AICrew, Garrison, Enemies, ToolsAndItems) dibuat saat sistemnya dikerjakan.  
> Terkait: [[00_Start_Here]] | [[01_LLM_Rules]] | [[Rojo_and_MCP_Workflow]]

## 1. Tujuan Utama
Memisahkan **seluruh angka balancing & data konten** dari skrip logika agar buff/nerf, tuning drop rate, harga, dan scaling bisa dilakukan di satu tempat tanpa menyentuh kode sistem ([[01_LLM_Rules]]).

## 2. Lokasi & Modularisasi (`code/src/shared/Config/`)
Setiap domain memiliki ModuleScript sendiri yang bisa dibaca Server (sumber otoritas) maupun Client (hanya untuk tampilan UI — **bukan** sumber validasi):

| File Config (Rencana) | Isi Utama |
| :--- | :--- |
| `ModesConfig.luau` | Jumlah layer, kuota `[I]`/`[~]`, Global Timer, multiplier reward, syarat `UnlockedLateGame` |
| `ShipComponentsConfig.luau` | Data Hull, Helm, Sail, Cannon, Figurehead (base stat, rentang reroll, harga, tag tema) |
| `ClassesConfig.luau` | Player Classes (kepemilikan, class gratis, kapasitas Bag dinamis, passive, active skill, proficiency gate, rentang reroll). **Role** hanya untuk Ship Crew AI (masuk `AICrewConfig`). |
| `AICrewConfig.luau` | Ship Crew AI permanen (gimmick, base stat, harga) — **terpisah dari Garrison** |
| `GarrisonConfig.luau` | Fortress Garrison NPC per-sesi (stat versi Gold vs Rescue, harga Merchant) |
| `EnemiesConfig.luau` | Musuh Roaming, Aggressive Wave, Boss Final Siege (HP, damage, tabel drop, fase tema) |
| `ToolsAndItemsConfig.luau` | Tools Hotbar (damage, tier, tarif Paid Courier) & Resource stack cap default |
| `EconomyAndBuffsConfig.luau` | Formula Pearl/EXP (`30/40/30`), Merchant reset (`300s`), Buffs, Monetisasi & Instant Revive (`10 Robux`) |
| `DataConfig.luau` *(AI)* | DataStore: `StoreName`, `KeyPrefix` (`User_`), `SchemaVersion`, autosave, session lock & retry |
| `LobbyConfig.luau` *(AI)* | Pengaturan Place Lobby (`MaxPlayers = 15`) |
| `BalancingConfig.luau` | DDA cap (maks `10%`), Multiplayer scaling, Friendship Buff diminishing return, Cannon timing zones (`0.5–1.0x`, `1.1–1.3x`), Leak DOT & 5 tingkat lubang, `AggressiveWaveProximityRadius` |

## 3. Standar Penulisan Config Luau
- **Immutable (`table.freeze`):** Bekukan tabel config secara rekursif saat load agar tidak bisa termutasi tidak sengaja saat runtime.
- **Typed Schema (`export type`):** Definisikan tipe Luau ketat di `shared/Types/` untuk menangkap typo field lebih awal.
- **Tanpa Magic Numbers di Logika:** Jika sebuah angka mungkin di-buff/nerf (cooldown, jarak, HP, harga, durasi incapacitate `30s`, respawn `40s`, reset merchant `300s`), wajib masuk Config.
- **Server-Only Secrets/Drop Weights:** Jika suatu saat ada tabel peluang sensitif yang tidak perlu dilihat klien, letakkan di `Server/Config/` (bukan `ReplicatedStorage`).

## 4. Contoh Pola Modul (Ilustrasi Blueprint)
```luau
--!strict
local BalancingConfig = {
	IncapacitateDuration = 30,
	RespawnDuration = 40,
	MerchantResetInterval = 300,
	MaxDDAAdjustment = 0.10, -- Maksimal nerf/buff 10%
	AggressiveWaveProximityRadius = 80, -- Studs dari kapal (mudah diubah) *(AI)*
	CannonZones = {
		NormalMin = 0.5,
		NormalMax = 1.0,
		PerfectMin = 1.1,
		PerfectMax = 1.3,
	},
}

return table.freeze(BalancingConfig)
```
