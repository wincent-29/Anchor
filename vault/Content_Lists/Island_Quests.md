# Island Quests — Spesifikasi Script Misi & Quest Pulau Tipe 2

> **Status:** **Misi Beacon & side quest sudah jalan (2026-12-28), menunggu penilaian user**; belum: Claim the Outpost, War Table, Alarm Bell, bonus 5.5, gudang Watch Post. Kode: `Server/Quests`, angka: `Config/IslandQuests`. Bagian 1 ditulis sebelum kodenya ada (diminta user 2026-12-24: dicatat rinci supaya sesi scripting tidak mengulang riset). Sumber tunggal untuk misi Beacon, quest guard, titik, mesh, dan angka tiga pulau: **Shipbreaker Yard, Raider Outpost, Lighthouse Point**.
> Alur & suasana pulau: [[World_and_Enemies]] 2. Cara kerja guard sesudah tiba di Fortress: [[Entities_and_AI]] 1.2. Modul siap pakai: [[Code_Map]]. Daftar kerja: [[Design_Backlog]] `SC-*`.
> **Tanda:** (user) = keputusan user. *(AI)* = usulan agen, dipakai sebagai bawaan sampai user mengubahnya. Semua angka *(AI)* belum pernah diuji.

## 0. Ringkasan
| | **Shipbreaker Yard** | **Raider Outpost** | **Lighthouse Point** |
| :--- | :--- | :--- | :--- |
| `PrefabId` | `T2_ShipbreakerYard` | `T2_Outpost` | `T2_Lighthouse` |
| Plan | `ShipbreakerYardPlan` | `RaiderOutpostPlan` | `LighthousePointPlan` |
| Misi Beacon (user) | **Broken Monolith** | **Missing Gem** | **Flame Carrier** |
| Musuh misi dari kabut | Ya, 8 `FogSpawn` | **Tidak ada** (user) | Ya, 8 `FogSpawn` |
| Faksi | The Fog | Raiders | The Fog |
| Musuh yang sudah ada | 15 *(AI)*, 25 titik | 28 | 14 |
| Guard | **1, tanpa quest** (user) | **2, keduanya lewat quest** (user) | **2, keduanya lewat quest** (user) |
| Quest guard 1 | – (langsung ajak) | Lookout: "Clear the Watchtower" *(AI)* | Lighthouse Keeper: "Relight the Lighthouse" (user) |
| Quest guard 2 | – | Blacksmith's Apprentice: "Tools of the Trade" (user setuju) | Bell Ringer: "The Silent Bell" *(AI)* |

**Aturan yang berlaku di semua pulau**
1. Pulau dengan 1 guard = langsung diajak. **Lebih dari 1 guard = semuanya lewat quest** (user).
2. **Misi Beacon wajib, quest guard opsional.** Beacon tetap bisa dinyalakan tanpa menyelesaikan quest guard mana pun.
3. Quest guard tetap bisa diselesaikan **setelah** Beacon menyala *(AI)*.
4. Semua progres milik **seluruh kru**, bukan satu pemain. Pemain yang baru masuk melihat keadaan yang sama.
5. **Tidak ada jalan buntu:** barang quest tidak bisa dijual, dibuang, dibawa keluar pulau, atau hilang.
6. Tidak ada sistem menyelinap (user). Tidak ada langkah yang mewajibkan dua orang bersamaan.
7. Tidak ada hadiah legendary (tier 3) di Tipe 2 (user).

---

## 1. Keadaan Kode Sekarang (dicek 2026-12-24)
Bagian ini supaya tidak perlu membaca ulang kodenya. Cek lagi hanya bila file itu sudah berubah.

| Sistem | Yang ada | Yang kurang untuk misi |
| :--- | :--- | :--- |
| `BeaconService` | Tahan `E` 3 detik di Beacon mana pun yang layernya terbuka → `setLit`, sinyal `Lit` (**tanpa argumen**) | `canLight` tidak mengenal misi: Beacon Tipe 2 sekarang bisa langsung dinyalakan. Sinyalnya tidak menyebut Beacon yang mana |
| `EnemyService:Spawn(enemyId, cframe, island)` | Musuh mati → Gold, peluang jatuhan, muncul lagi setelah 240 detik bila tidak ada pemain dalam 90 stud | Tidak ada opsi tanpa hadiah / tanpa muncul lagi, tidak mengembalikan apa pun, dan tidak ada sinyal kematian |
| `IslandContentService` | Titik `Enemy` diacak, kecuali pulau itu punya `EnemyOrder` (entri ke-n = titik ke-n, urut nama) | Nama titik (`E03`) hilang saat jadi daftar. `EnemyOrder` tidak bisa melewati titik, padahal Shipbreaker Yard memakai 15 dari 25 titik |
| `TreasureItemService` | Mengangkat, membawa, meletakkan peti; lambat 0,7×; jatuh saat tumbang atau duduk; kembali ke letak aman | Khusus Treasure. Attribute `CarryingTreasure` dibaca di 10 file lain, dan `LifeService` memanggil `Drop` |
| `Interaction.canUse` | Cek anggota kru, hidup, tidak duduk, cukup dekat | **Tidak** mengecek sedang membawa barang |
| `Enemies/Targets.addSource` | Sasaran tambahan untuk musuh darat (dipakai kru AI) | Butuh `Humanoid` di kandidatnya |
| `IslandLayout` | `island.Layout` = balok kolisi, `island.Model` = mesh, `island.Core` = inti | `island.Model` **tidak ada** bila user menggeser balok pulau itu (`plan.Edited`) |
| UI quest Main Game | **Belum ada** (`QuestTracker` hanya di Lobby) | Perlu kartu `Tracked Quest` greybox |
| Guard | **Belum ada** NPC, service, atau kedatangan di Fortress | Lihat 2.6 |

**Jebakan yang pasti kena**
- **Musuh kabut tidak akan menyadari monolith atau pemain yang jauh:** `DetectRange` 34–42, sedangkan jarak `FogSpawn` → Beacon di Shipbreaker Yard 70–105 stud. Batas pulangnya (`LayoutLeash`) 130 stud. Musuh misi butuh mode berburu tanpa kedua batas itu (2.2).
- **`FogSpawn` di Lighthouse Point berjauhan** (58–259 stud dari Beacon), jadi titiknya wajib dipilih dari yang dekat **pembawa lentera**, bukan acak.
- **Skala kru membuang musuh:** tambahan musuh memakai titik `Enemy` berikutnya. Raider Outpost (28 dari 28) dan Lighthouse Point (14 dari 14) tidak punya titik sisa, jadi tambahannya dibuang dengan peringatan. Taruh tambahannya di samping titik yang sama (cara `toolPlaces`).
- **Musuh wajib quest bisa muncul lagi atau belum muncul:** pembawa kunci yang sudah dikalahkan tidak boleh memberi kunci kedua; "kalahkan 5 musuh" dihitung sekali per titik, bukan dihitung dari yang hidup.
- **`IslandContentService:Populate()` bisa dipanggil ulang** dari panel DEV: semua state quest pulau wajib ikut diulang.
- **Pintu:** saat dibuka, balok `Layout` jadi `CanCollide = false` **dan** mesh-nya disembunyikan atau digeser. Part `Barrier` di atasnya (40 stud) mulai dari puncak pintu, jadi tidak menghalangi jalan. Jalur AI ikut berubah sendiri.
- **Skrip uji lewat `execute_luau` punya cache `require` sendiri:** musuh yang dipanggil dari sana tidak pernah bergerak. Pakai Remote `DevAction` `SpawnEnemy`.
- **Attribute teks maksimal 50 huruf.**

---

## 2. Fondasi Bersama (kerjakan dulu, sekali untuk semua pulau)
Urutan pengerjaan yang disarankan ada di bagian 6. Nama modul *(AI)*.

### 2.1 Kunci misi Beacon
- Part Beacon mendapat Attribute **`MissionLocked`** (boolean). `BeaconService.canLight` mengembalikan `false` selama `true`.
- Tambah `BeaconService:SetLocked(beacon, locked)` yang menulis Attribute lalu memanggil `refreshPrompts()`.
- `BeaconService.Lit:Fire(beacon)`: tambahkan argumen Beacon-nya (pendengar lama tetap jalan).
- `SetProgress` (alat DEV) mengabaikan kunci: Beacon yang dipaksa menyala membuat misinya dianggap selesai.
- Selama terkunci, prompt misi menggantikan prompt `Light Beacon`. Setelah terbuka: tahan `E` seperti biasa.

### 2.2 Musuh: opsi `Spawn` & sinyal
```lua
-- EnemyService:Spawn(enemyId, cframe, island, options?) -> Model?
type SpawnOptions = {
	SpotId: string?,    -- "E03"; ditulis ke Attribute model "SpotId"
	Mission: boolean?,  -- musuh kabut: tanpa Gold, tanpa jatuhan, tidak muncul lagi
	Hunt: boolean?,     -- mengejar tanpa DetectRange & leash; sasaran dari Targets
	Mark: string?,      -- "ArmoryKey" | "Captain" | ...; Attribute "Mark" + tanda di atas kepala
}
-- EnemyService.Died: (info: { SpotId, Mark, Mission, Island, Position }) -> ()
```
- `Hunt` meniru cara `Siege` memilih sasaran (`detectRange = math.huge`, tanpa leash), **tetapi** tetap memakai `CoastMargin` & `CoastFall` milik pulau dan tidak mencari `Barriers`.
- Musuh `Mission` dihapus saat misi selesai: memudar jadi kabut 1,5 detik, tanpa Gold.
- *(AI)* Beacon menyala → musuh The Fog di pulau itu tidak muncul lagi ([[World_and_Enemies]] 4.1). Raiders tetap muncul lagi.

### 2.3 Susunan musuh per titik
Ganti `EnemyOrder` di `IslandContentConfig.Islands[<PrefabId>]` dengan peta berkunci nama titik:
```lua
EnemySpots = {
	E03 = { Id = "Pirate", Mark = "ArmoryKey" },
	E08 = { Id = "Marauder", Mark = "Captain" },
}
```
- Titik yang tidak ditulis = kosong. `IslandLayoutsConfig` harus ikut menyimpan nama titiknya (sekarang hanya daftar angka).
- `EnemyOrder` lama milik pulau Tipe 1 tetap didukung.
- *(AI)* Untuk 28 musuh: munculkan per kelompok saat pemain terdekat `≤ 130` stud dari kelompok itu, sekali saja, supaya ringan di HP.

### 2.4 Barang yang dibawa: `CarryService`
Pisahkan dari `TreasureItemService` (pola yang sama muncul kedua kali). Treasure, Beacon Gem, dan lentera memakai mesin yang sama.

| Aturan | Treasure (sudah ada) | Beacon Gem | Lentera |
| :--- | :--- | :--- | :--- |
| Tangan penuh: tidak bisa menyerang, sprint, atau skill | Ya | Ya | Ya (user: pembawa tidak bisa menyerang) |
| Pengali kecepatan | 0,7 | 0,7 *(AI)* | 0,75 *(AI)* |
| Bisa ditaruh di darat | Ya | Ya | Ya (user) |
| Bisa ditaruh di kapal | Ya | **Tidak** | **Tidak** |
| Tumbang, keluar game, atau duduk | Jatuh di tempat | Jatuh di tempat | Jatuh di tempat, tetap menyala |
| Jatuh ke laut, atau pembawanya `> 40` stud dari tepi pulau *(AI)* | Letak aman terakhir | Kembali ke `GemStand` | Kembali ke `LanternStand` |
| Ditinggal di darat | Tetap | Kembali setelah 90 detik tanpa pemain dalam 60 stud *(AI)* | Sama |
| Bisa dirusak musuh | – | Tidak | Tidak |

- Attribute pemain: ganti nama jadi **`Carrying`** (isi: `"Treasure:<Id>"`, `"BeaconGem"`, `"FlameLantern"`), lalu perbarui semua pembacanya: `InventoryHudController`, `TreasureController`, `WeaponController`, `AimSimulation`, `DashSkillSimulation`, `MoveSimulation`, `SprintSimulation`, `CannonService`, `HotbarService`, `LifeService`, `WeaponService`.
- Meletakkan: tombol `Place` yang sudah ada (aksi `PlaceTreasure` di `InventoryAction`), ganti jadi `PlaceCarried`.
- Interaksi quest yang butuh tangan kosong wajib mengecek `Carrying == nil` sendiri.
- Kru AI tidak membawa barang misi *(AI)*.

### 2.5 `IslandQuestService` + Config
- Satu service (`game/Server/Services/IslandQuestService`) yang memasang misi & quest saat `WorldService.MapReady`, dan satu ModuleScript per misi di `game/Server/Quests/` (`BrokenMonolith`, `MissingGem`, `FlameCarrier`, `GuardQuests`).
- **Semua angka & teks** di `Shared/Config/IslandQuestsConfig`, berkunci `PrefabId`. Tanpa angka di logika.
- Titik dibaca dari `Config.IslandPlans.Plans[prefabId].Places`; posisi dunia = `ground.CFrame * CFrame.new(0, ground.Size.Y / 2, 0) * CFrame.new(titik)`.
- **Pasang juga di pulau showcase** (`ShowcaseService:Open`), supaya bisa diuji lewat `F2` tanpa berlayar.
- Tidak boleh error bila `island.Model` tidak ada: cari mesh dengan `FindFirstChild`, logika tetap jalan.

**State untuk klien:** `ReplicatedStorage.IslandQuests` > satu `Configuration` per quest aktif.

| Attribute | Isi |
| :--- | :--- |
| `QuestId` | mis. `ToolsOfTheTrade` |
| `Island` | nama tampil pulau |
| `Title`, `Objective` | teks Inggris (≤ 50 huruf) |
| `Step`, `StepCount` | langkah sekarang & jumlahnya |
| `Progress`, `Goal` | mis. 3 dari 5; kosong bila tidak dihitung |
| `State` | `Active` / `Ready` / `Done` |
| `Marker` | `Vector3` tujuan langkah ini (untuk penanda di layar) |

**UI greybox** (`Ui/Greybox`): kartu `Tracked Quest` di kanan tengah, paling banyak 2 kartu (misi Beacon + quest terdekat), hanya untuk pulau yang sedang didatangi (`≤ 60` stud dari tepi) *(AI)*. Kabar langkah selesai lewat `GameNotify` + `Ui/Feed`. UI final menyusul di Figma (Style C).

### 2.6 Guard yang diajak
- NPC greybox berdiri diam di titik `Guard`, menghadap pintu atau jalan, tanpa HP dan **tidak bisa diserang** selama di pulau *(AI)*.
- Prompt `Talk` atau `Recruit` 6 stud. Dialog = satu balon teks pendek di atas kepala, tanpa layar dialog *(AI)*.
- **Setelah ikut (user): langsung tiba di Fortress**, tidak mengikuti pemain. Di pulau: melambai 1 detik lalu memudar 0,6 detik *(AI)*.
- Service Fortress untuk guard belum ada. Sampai ada, simpan saja: `ReplicatedStorage.FortGuards` > `Configuration` per guard (`GuardId`, `DisplayName`, `Island`), dan panggil `FortGuardService:Add(guardId)` bila service-nya sudah dibuat.
- Tiap guard hanya bisa didapat sekali per sesi.

| `GuardId` | Nama tampil | Pulau · titik | Ucapan pertama *(AI)* |
| :--- | :--- | :--- | :--- |
| `Shipwright` | Shipwright | Shipbreaker Yard · `G01` | "You came by sea? Take me with you!" |
| `Lookout` | Lookout | Raider Outpost · `G01` | "Clear the tower and get me out of here!" |
| `SmithApprentice` | Blacksmith's Apprentice | Raider Outpost · `G02` | "They locked my hammer in the armory." |
| `LighthouseKeeper` | Lighthouse Keeper | Lighthouse Point · `G01` | "My light went out. Only the old flame can wake it." |
| `BellRinger` | Bell Ringer | Lighthouse Point · `G02` | "A bell with no voice... the clapper is gone." |

### 2.7 Musuh misi dari kabut: `FogSpawner`
Dipakai Broken Monolith & Flame Carrier.

1. Pilih titik `FogSpawn` yang memenuhi: `≥ 25` stud dari semua pemain, dan `≤ MaxDistance` dari pusat perhatian (monolith atau pembawa lentera). Bila tidak ada, ambil yang terdekat dengan pusat perhatian asal `≥ 25` stud dari pemain.
2. **Tanda dulu:** kabut mengepul di titik itu **1,5 detik** + suara, baru musuh keluar.
3. `Spawn(..., { Mission = true, Hunt = true })`.
4. Berhenti saat jumlah hidup mencapai batas, dan saat misinya jeda atau selesai.

| Angka (solo) *(AI)* | Broken Monolith | Flame Carrier |
| :--- | :---: | :---: |
| Jeda antar musuh | 6 detik | 6 detik |
| Paling banyak hidup bersamaan | 4 | 3 |
| `MaxDistance` ke pusat perhatian | 110 | 90 |
| Jenis | 60% `Skeleton`, 40% `Drowned` | sama |
| Tambahan per pemain ekstra | +1 hidup, jeda ×0,85 (minimal 2,5 detik) | sama |

---

## 3. Shipbreaker Yard — Broken Monolith
> Ide: **nyalakan ulang monolith seperti generator, lalu bertahan.** 1 guard tanpa quest. Tidak ada quest lampu (Lamplighter dibatalkan bersama guard ke-2, user 2026-12-24).

### 3.1 Titik (`ShipbreakerYardPlan`)
| Titik | Letak | Isi |
| :--- | :--- | :--- |
| `Places.Beacon` | (0; 5; 0) | Monolith rusak, di tengah galangan |
| `Guard.G01` | (86,3; 3,4; 80,3) | Shipwright, di bengkelnya |
| `FogSpawn` `F01`–`F08` | mengelilingi galangan, 70–105 stud dari Beacon (4,7–8,3 detik jalan) | Musuh misi |
| `Enemy` `E01`–`E06` | Breaking Yard | Pakai `E01`, `E02`, `E05` *(AI)* |
| `Enemy` `E07`–`E10` | Timber Yard | Pakai `E07`–`E09` *(AI)* |
| `Enemy` `E11`–`E14` | Slipway | Pakai `E11`–`E13` *(AI)* |
| `Enemy` `E15`–`E19` | Watch Post | Pakai `E15`, `E16`, `E19` *(AI)* |
| `Enemy` `E20`–`E23` | Salvage Heap | Pakai `E20`–`E22` *(AI)* |
| `Enemy` `E24`, `E25` | Cargo Flats | Cadangan skala kru |
| Balok `Armory` | (-57,8; 2,1; 100,9), 14,5 × 14,5 | Gudang berjeruji di Watch Post. **Masih pejal**, belum punya pintu atau ruang |

**Susunan 15 musuh *(AI)*:** 10 `Skeleton`, 5 `Drowned`. User menentukan angka akhirnya setelah musuhnya selesai dibuat.

### 3.2 Misi Beacon: state
| State | Masuk saat | Yang terjadi | Keluar |
| :--- | :--- | :--- | :--- |
| `Broken` | Awal | `MissionLocked`. Prompt di Beacon: `Restart the Monolith` (tahan 2 detik). Objective: `Restart the broken monolith` | Prompt selesai → `Charging` |
| `Charging` | Dinyalakan ulang | Daya naik 0 → 100% dalam **90 detik** (user: bertahan sampai penuh). `FogSpawner` jalan. Monolith punya HP. Celah batunya menyala bertahap menurut daya | Daya 100% → `Ready`; HP 0 → `Stalled` |
| `Stalled` | HP monolith 0 | Daya **berkurang 30 poin** (minimal 0), musuh baru berhenti, yang hidup tetap menyerang. Monolith tidak bisa dirusak. Prompt: `Restart the Monolith` | Prompt selesai → HP penuh, `Charging` dari daya tersisa |
| `Ready` | Daya penuh | Semua musuh misi memudar. `SetLocked(beacon, false)`. Objective: `Light the Beacon` | Beacon menyala → `Done` |
| `Done` | `BeaconService.Lit` | Quest selesai, musuh The Fog di pulau ini tidak muncul lagi | – |

**Angka *(AI)*:** HP monolith 300 (×`CrewScaling.enemyHealth`); tidak pulih sendiri selama `Charging`. Bila tidak ada pemain dalam 150 stud, daya & musuh baru **dijeda**, tidak mundur.

**Monolith sebagai sasaran:**
- Daftarkan lewat `Targets.addSource`. `Candidate` butuh `Root` & `Humanoid`: jadikan `Humanoid` opsional di tipe itu dan lewati pemeriksaannya di `LandBrain.onIsland` bila tidak ada, daripada memberi monolith `Humanoid` palsu.
- Hanya musuh `Hunt` yang boleh memilihnya. Saat muncul, musuh diundi sekali: 50% mengincar monolith, 50% pemain terdekat *(AI)*. Yang dipukul pemain beralih ke pemain itu.
- Jarak pukul diukur ke **tepi kaki** monolith (setengah lebar 5,9 stud), bukan ke pusatnya.

### 3.3 Guard: Shipwright
Prompt `Recruit` di `G01`, tahan 0,5 detik, kapan saja, tanpa syarat → ikut (2.6).

### 3.4 Belum masuk misi (boleh dikerjakan belakangan)
- **Locked Armory** (`SC-05`): perlu denah ruang & pintu dulu. Usulan pembawa kunci: `E16`.

### 3.5 Lolos bila
- [ ] Beacon tidak bisa dinyalakan sebelum daya 100%.
- [ ] Solo tanpa bangunan bisa bertahan 90 detik; HP habis tidak membuat pulau buntu.
- [ ] Musuh dari kedelapan titik sampai ke monolith dan memukulnya.
- [ ] Semua pemain keluar pulau di tengah `Charging`, lalu kembali: daya tidak hilang.

---

## 4. Raider Outpost — Missing Gem
> Ide: **rebut Beacon Gem dari markas, bawa ke monolith.** Alur pulau & gayanya disetujui user. Tidak ada musuh baru selama misi (user).

### 4.1 Titik (`RaiderOutpostPlan`)
| Titik | Letak | Isi |
| :--- | :--- | :--- |
| `Places.Beacon` | (-60; 11,6; 16) | Monolith di Beacon Hill |
| `Places.GemStand` | (48,2; 6; 83,4) | Berdiri di depan peti Gem, di balai Kapten. Gem melayang 4,2 stud di atas lantai, di atas balok `GemShrine` (47,6; 88,6) |
| `Places.CageDoor` | (142,7; 7,8; -8,2) | Di luar pintu kurungan |
| `Places.ArmoryDoor` | (95,6; 6; -73,8) | Di luar pintu armory |
| `Places.ArmoryHammer` / `ArmoryTool` | (109,8; 6; -75,1) / (109,1; 6; -69,1) | Di dalam armory |
| `Places.Bell` / `Flag` / `WarTable` | (73,7; 6; -4,7) / (152,5; 7,8; -17,9) / (33; 6; 80,5) | Isi tambahan (4.6) |
| `Guard.G01` | (153; 7,8; -6) | Lookout, di dalam kurungan |
| `Guard.G02` | (27,3; 6; -16,9) | Blacksmith's Apprentice, di bengkel; terlihat dari celah pagar |
| `Enemy` `E01`–`E07` | Halaman | **`E03` = pembawa kunci** |
| `Enemy` `E08`–`E16` | Pelataran & balai | **`E08` = Kapten**, di dekat Gem |
| `Enemy` `E17`–`E21` | Watchtower Hill | Sasaran quest Lookout |
| `Enemy` `E22`–`E25` / `E26`–`E28` | Timber Camp / Beach Post | – |

**Susunan 28 musuh:** semuanya `Pirate`, kecuali `Marauder` (sedang) di `E01`–`E02` dan `E09`–`E14` *(AI)*. `E08` Kapten = `Marauder` ber-`Mark = "Captain"` dengan HP ×1,8 *(AI)* sampai subspesies sulit ada. Rancangan penembak bila ranged sudah ada: `E05`–`E07`, `E14`–`E16`, `E20`–`E21`, `E25`.

**Benda yang digerakkan** (kolisi di `island.Layout`, mesh di `island.Model`):

| Benda | Kolisi | Mesh | Saat berubah |
| :--- | :--- | :--- | :--- |
| Pintu kurungan | `CageDoor` | `CageDoor_Metal` | Berputar 100° di tepinya 0,6 detik, lalu tidak berkolisi |
| Pintu armory | `ArmoryDoor` | `ArmoryDoor_Metal` | Sama |
| Bendera menara | – | `OutpostFlag_Black` | Diganti bendera kru (4.6) |
| Lonceng alarm | – | `AlarmBell_Metal` | Berayun saat dibunyikan |

### 4.2 Misi Beacon: state
| State | Yang terjadi | Keluar |
| :--- | :--- | :--- |
| `GemMissing` | `MissionLocked`. Prompt di Beacon: `Inspect` → Feed `The Beacon Gem is missing. The Captain has it.` Objective: `Take the Beacon Gem from the hall` | Gem diangkat → `Carried` |
| `Carried` | Objective: `Carry the Gem to the monolith`. Marker ke Beacon | Dipasang → `Ready`; jatuh / ditaruh → `Dropped` |
| `Dropped` | Gem berkilau di tempatnya, marker ke Gem | Diangkat → `Carried`; kembali ke `GemStand` → `GemMissing` |
| `Ready` | Gem terpasang & menyala di monolith. `SetLocked(beacon, false)`. Objective: `Light the Beacon` | Menyala → `Done` |

- **Kapten tidak wajib dikalahkan** untuk mengambil Gem *(AI)*: kru boleh menyambar Gem lalu lari; risikonya dikejar tanpa bisa menyerang.
- Prompt: `Take the Beacon Gem` (tahan 1 detik) di `GemStand`; `Place the Beacon Gem` (tahan 1 detik) di Beacon, hanya aktif untuk pemain yang membawanya.
- Jarak `GemStand` → Beacon ±144 stud = ±13 detik sambil membawa.
- Gem = greybox: kristal segi enam 1,6 stud, Neon, warna `BeaconConfig.Color`.

### 4.3 Quest Lookout: "Clear the Watchtower" *(AI, usulan yang belum dijawab user)*
| Langkah | Objective | Selesai bila |
| :---: | :--- | :--- |
| 1 | `Talk to the prisoner` | Prompt `Talk` di `CageDoor`. **Boleh dilewati** |
| 2 | `Defeat the tower guards` (n/5) | Musuh ber-`SpotId` `E17`–`E21` masing-masing pernah dikalahkan |
| 3 | `Open the cage` | Tahan `E` 1 detik di `CageDoor` (`Free the Lookout`) → pintu terbuka, Lookout ikut |

- Sebelum langkah 2 selesai, promptnya `Locked` dan memberi Feed `The guards still hold the tower.`

### 4.4 Quest Blacksmith's Apprentice: "Tools of the Trade" (disetujui user)
| Langkah | Objective | Selesai bila |
| :---: | :--- | :--- |
| 0 | – | Prompt `Talk` di `G02`. Boleh sebelum menyerbu |
| 1 | `Take the armory key` | Musuh `Mark = "ArmoryKey"` (`E03`) kalah → **Armory Key** milik kru, tanpa memakan slot |
| 2 | `Open the armory` | Tahan `E` 0,5 detik di `ArmoryDoor` (`Unlock`) |
| 3 | `Pick up the hammer` | Prompt `Take` di `ArmoryHammer`. Tangan **tidak** penuh, tidak memakan slot |
| 4 | `Bring back the hammer` | Prompt `Talk` di `G02` → ikut |

- **Tanpa bicara dulu pun jalan:** kunci & palu bisa didapat lebih dulu; saat bicara, langkah yang sudah selesai dilewati.
- **`ArmoryTool`:** satu tool pasti (di luar 0–3 tool biasa), tier dari `World/ToolRoller`, tidak pernah legendary. Muncul saat pintu dibuka.
- Pembawa kunci bertanda ikon kunci di atas kepala, terlihat dari 60 stud. Kunci dan palu wajib terbaca di kartu quest.

### 4.5 Lolos bila
- [ ] Beacon tidak bisa dinyalakan tanpa Gem; Gem yang dijatuhkan ke laut kembali ke balai.
- [ ] Gem tidak bisa ditaruh di kapal atau dibawa ke pulau lain.
- [ ] Kedua quest bisa dikerjakan dalam urutan apa pun, juga setelah Beacon menyala.
- [ ] `E03` muncul lagi setelah 4 menit: tidak menjatuhkan kunci kedua dan tidak bertanda.
- [ ] Musuh yang sedang di dalam kurungan / armory tidak terjebak setelah pintu terbuka.

### 4.6 Isi tambahan (sesudah misi & quest)
| Isi | Aturan |
| :--- | :--- |
| **Claim the Outpost** (`SC-13`) | Setelah semua `E01`–`E21` pernah dikalahkan: tahan `E` 2 detik di `Flag` (`Raise your flag`) → bendera diganti, 1 peti hadiah muncul di kaki menara |
| **War Table** (`SC-14`) | Tahan `E` 1 detik di `WarTable` → menandai satu X terdekat yang belum terbuka; bila tidak ada, satu pulau terdekat. Sekali per sesi |
| **Alarm Bell** (`SC-15`) | Saat kelompok halaman pertama kali menyerang, satu dari mereka lari ke `Bell`. Bila sampai (6 detik), kelompok pelataran (`E12`–`E16`) ikut datang. Tidak memunculkan musuh baru |

---

## 5. Lighthouse Point — Flame Carrier
> Ide: **bawa Eternal Flame dari Fire Shrine (tenggara) ke monolith (barat laut)**, melewati bukit mercusuar di tengah (letak: user). Warna api selalu = `BeaconConfig.Color` (user; `World/BeaconTint`).

### 5.1 Titik (`LighthousePointPlan`)
| Titik | Letak | Isi |
| :--- | :--- | :--- |
| `Places.Beacon` | (-112; 8,6; -97) | Monolith di Beacon Point |
| `Places.LanternStand` | (120,6; 4; 92,3) | Tempat mengambil lentera, di depan tungku Fire Shrine |
| `Places.TowerDoor` | (-2,7; 24; 9,3) | Di luar pintu mercusuar |
| `Places.LighthouseLamp` | (-17,4; 71,2; 16,8) | **Titik prompt**, di tengah tiang lampu pada balkon (bukan lantai). Pemain berdiri ±7 stud darinya: `ActivationDistance` 10 |
| `Places.FogBell` | (25,5; 24,8; -9,5) | Di samping lonceng, di pusat pulau |
| `Places.BellClapper` | (134,2; 2,8; -78,7) | Pemukul lonceng, di dalam reruntuhan Oil House |
| `Places.KeeperDesk` | (-68,1; 7,8; 22,5) | Meja penjaga (hiasan, belum dipakai) |
| `Guard.G01` | (-66,2; 7,8; 16,7) | Lighthouse Keeper, di pondok |
| `Guard.G02` | (34,1; 24; -16,9) | Bell Ringer, di samping lonceng |
| `FogSpawn` `F01`–`F05` | tenggara & sekeliling bukit | Untuk paruh pertama jalan |
| `FogSpawn` `F06`–`F08` | barat laut, 58–82 stud dari Beacon | Untuk paruh kedua |
| `Tool.T01` | (-31; 67,2; 22,1) | Hadiah di balkon |

**Susunan 14 musuh** (8 `Skeleton`, 6 `Drowned`) *(AI)*:

| Titik | Tempat | Jenis |
| :--- | :--- | :--- |
| `E01`–`E03` | Beacon Point | 2 `Skeleton`, 1 `Drowned` |
| `E04`–`E08` | Fire Shrine | 3 `Skeleton`, 2 `Drowned` |
| `E09`–`E11` | Boathouse | 1 `Skeleton`, 2 `Drowned` |
| `E12`–`E14` | Oil House (menjaga `BellClapper`) | 2 `Skeleton`, 1 `Drowned` |

**Mesh yang digerakkan** (`island.Model`):

| Mesh | Saat berubah |
| :--- | :--- |
| `FlameLantern_Metal`, `_Canvas`, `_Ember` | Disembunyikan saat lentera diambil; tampil lagi saat lentera kembali |
| `LighthouseLamp_Stone`, `_Metal`, `_Wood` | Diam. Saat dinyalakan: tambah api & lampu di (-17,4; 72; 16,8) dari pusat pulau, meniru `Fire1` (`Flame` + `PointLight`) |
| `FogBell_Bronze` | Berayun saat dibunyikan |
| `Fire1` › `Flame`, `PointLight` | Api kuil, selalu menyala |

### 5.2 Misi Beacon: state
| State | Yang terjadi | Keluar |
| :--- | :--- | :--- |
| `Unlit` | `MissionLocked`. Prompt di Beacon: `Inspect` → Feed `Its lamp is cold. It needs the Eternal Flame.` Objective: `Take the flame from the Fire Shrine` | Prompt `Take the Flame` (tahan 1 detik) di `LanternStand` → `Carried` |
| `Carried` | **`FogSpawner` jalan** (user), pusat perhatian = pembawa. Lentera menerangi sekitarnya. Objective: `Carry the flame to the monolith` | Ditaruh / jatuh → `Resting`; dipasang di Beacon → `Ready` |
| `Resting` | **Musuh baru berhenti**; yang hidup tetap menyerang (user). Lentera tetap menyala | Diangkat → `Carried`; ditinggal → kembali ke kuil, `Unlit` |
| `Ready` | Prompt `Light the Lamp` (tahan 1 detik) di Beacon memakai lenteranya. Musuh misi memudar, `SetLocked(beacon, false)`. Objective: `Light the Beacon` | Menyala → `Done` |

- **Dua jalan (rev 3, 2026-12-25):** lewat lorong di bawah bukit **±315 stud = ±26 detik** sambil membawa (kecepatan 0,75×), atau lewat puncak & pintu mercusuar ±450 stud = ±37 detik (kuil → pintu ±224 stud, terukur di Play). Belum termasuk bertarung. Naik ke balkon menambah ±13 detik sekali jalan. **Jangan taruh musuh atau titik kabut di dalam lorong** *(AI)*.
- **Celah yang harus ditutup:** menaruh dan mengangkat lentera berulang-ulang tidak boleh mengulang hitungan musuh dari nol; jeda antar musuh tetap berjalan dari kemunculan terakhir.

### 5.3 Quest Lighthouse Keeper: "Relight the Lighthouse" (user)
| Langkah | Objective | Selesai bila |
| :---: | :--- | :--- |
| 1 | `Talk to the Lighthouse Keeper` | Prompt `Talk` di `G01`. **Boleh dilewati** |
| 2 | `Bring the Eternal Flame to the top` | Pemain yang membawa lentera sampai di balkon |
| 3 | `Light the lighthouse` | Prompt `Light the Lighthouse` (tahan 1,5 detik) di `LighthouseLamp`, hanya untuk pembawa lentera |
| 4 | `Return to the Lighthouse Keeper` | Prompt `Talk` di `G01` → ikut |

- **Lentera tidak habis** setelah menyalakan mercusuar *(AI)*: dilanjutkan ke monolith dalam satu perjalanan.
- Mercusuar menyala **permanen** dan terlihat dari laut. Cahayanya wajib menerangi sekitarnya ([[Combat_Feel_Rules]] 3).
- Bila Beacon sudah menyala lebih dulu: lentera tetap bisa diambil dari kuil untuk quest ini, **tanpa** musuh kabut *(AI)*.

### 5.4 Quest Bell Ringer: "The Silent Bell" *(AI)*
| Langkah | Objective | Selesai bila |
| :---: | :--- | :--- |
| 1 | `Talk to the Bell Ringer` | Prompt `Talk` di `G02`. **Boleh dilewati** |
| 2 | `Find the bell clapper` | Prompt `Take` di `BellClapper`. Tangan tidak penuh, milik kru. Musuh di Oil House tidak wajib dikalahkan |
| 3 | `Repair the bell` | Prompt `Repair` (tahan 1,5 detik) di `FogBell`; mesh pemukul greybox muncul di dalam lonceng |
| 4 | `Ring the bell` | Prompt `Ring` di `FogBell` → lonceng berbunyi, Bell Ringer ikut |

- Pemukul lonceng = greybox: batang + bola logam 1,2 stud, melayang & berkilau di `BellClapper`.

### 5.5 Bonus untuk misi *(AI, belum diputuskan user; buat paling akhir)*
| Bonus | Aturan |
| :--- | :--- |
| Mercusuar menyala | Jeda antar musuh kabut ×1,5 selama sisa misi |
| Lonceng dibunyikan | Musuh kabut baru berhenti 10 detik; bisa diulang tiap 45 detik |

### 5.6 Lolos bila
- [ ] Musuh kabut hanya muncul selagi lentera dibawa, selalu `≥ 25` stud dari pemain, dan mengepul dulu.
- [ ] Titik kabut yang dipakai mengikuti pembawa dari tenggara ke barat laut.
- [ ] Pembawa tidak bisa menyerang atau sprint; solo bisa menaruh lentera, bertarung, lalu mengangkatnya lagi.
- [ ] Pembawa tumbang di tangga mercusuar: lentera tergeletak di anak tangga dan bisa diambil.
- [ ] Lentera jatuh ke laut → kembali ke kuil, mesh-nya tampil lagi.
- [ ] Kedua quest bisa diselesaikan sebelum maupun sesudah Beacon menyala.
- [ ] Mengganti `BeaconConfig.Color` mengubah api kuil, lentera, dan lampu mercusuar.

**Catatan AI:** musuh bisa naik sampai balkon, tetapi pelan (±45 detik, terukur 2026-12-24). Bila terasa macet, periksa `Route.follow` di tangga putar; pemain naik ±9 detik.

---

## 6. Urutan Pengerjaan
Tiap langkah bisa di-commit dan diuji sendiri.

| # | Pekerjaan | Backlog | Uji |
| :---: | :--- | :--- | :--- |
| 1 | `MissionLocked` + argumen di `Lit` (2.1) | `SC-20` | Beacon Tipe 2 terkunci, Tipe 1 tidak berubah |
| 2 | Opsi `Spawn`, `Died`, `EnemySpots` (2.2, 2.3); isi musuh 3 pulau | `SC-21`, `SC-04`, `SC-10`, `SC-17` | Showcase: jumlah & jenis tepat di titiknya |
| 3 | `CarryService` (2.4), Treasure dipindah ke sana | `SC-22` | Treasure berperilaku sama seperti sebelumnya |
| 4 | `IslandQuestService`, Config, kartu quest greybox (2.5) | `SC-23` | Quest palsu muncul di semua klien |
| 5 | **Raider Outpost, Missing Gem** (paling sederhana: tanpa musuh kabut) | `SC-09` | 4.5 |
| 6 | Guard greybox + Shipwright (2.6, 3.3) | `SC-03` | Hilang dari pulau, tercatat di `FortGuards` |
| 7 | "Tools of the Trade", lalu "Clear the Watchtower" | `SC-12`, `SC-11` | 4.5 |
| 8 | `FogSpawner` (2.7) | `SC-02` | Panel DEV: nyalakan di titik mana pun |
| 9 | **Shipbreaker Yard, Broken Monolith** | `SC-01` | 3.5 |
| 10 | **Lighthouse Point, Flame Carrier** | `SC-16` | 5.6 |
| 11 | "Relight the Lighthouse", "The Silent Bell" | `SC-18`, `SC-19` | 5.6 |
| 12 | Isi tambahan (4.6), bonus (5.5), Locked Armory (3.4) | `SC-05`, `SC-06`, `SC-13`–`SC-15` | – |

**Alat DEV yang perlu ditambah** (`DevService` `HANDLERS` + tombol): lompat ke langkah quest berikutnya, ulang quest pulau ini, daya monolith 100%, beri Gem / lentera, `FogSpawner` nyala/mati.

**Uji 2 pemain** ([[System_Notes]] 5): pembawa keluar game di tengah jalan, dua pemain menekan prompt yang sama bersamaan, pemain baru masuk di tengah misi.

## 7. Efek & Suara yang Dibutuhkan
Greybox dulu; aturan bakunya [[Combat_Feel_Rules]]. Semua yang menyala wajib menerangi sekitarnya.

| Momen | Efek | Suara |
| :--- | :--- | :--- |
| Kabut mengepul sebelum musuh keluar | Gumpalan kabut dari tanah, 1,5 detik | Desis rendah |
| Monolith mengisi daya | Celah batu menyala bertahap (`BeaconCharging` sudah ada) | Dengung naik menurut daya |
| Monolith dipukul / mati | Percikan batu / nyala padam | Hantaman batu / dengung turun |
| Gem atau lentera diangkat | Kilau singkat | Denting kaca / api menyambar |
| Mercusuar menyala | Api besar + cahaya berputar | Api menyambar besar |
| Lonceng berbunyi | Gelombang di tanah (`Client/Beacons/BeaconWave`) | Lonceng perunggu berat |
| Langkah quest selesai / guard ikut | Kartu quest berdenyut / melambai lalu memudar | Klik kayu pendek |

## 8. Keputusan yang Masih Milik User
Script tidak perlu menunggu: pakai kolom **Bawaan**, dan semuanya hanya mengubah Config atau satu modul kecil.

| # | Pertanyaan | Bawaan *(AI)* |
| :---: | :--- | :--- |
| 1 | Isi quest Lookout | "Clear the Watchtower" (4.3) |
| 2 | Isi quest Bell Ringer | "The Silent Bell" (5.4) |
| 3 | Jumlah & jenis musuh Shipbreaker Yard | 15 musuh (3.1) |
| 4 | Lentera habis setelah menyalakan mercusuar? | Tidak |
| 5 | Mercusuar & lonceng membantu misi? | Ya, dibuat paling akhir (5.5) |
| 6 | Locked Armory di Shipbreaker Yard | Ditunda, butuh denah |
