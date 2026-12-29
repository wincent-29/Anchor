# Architecture: Daftar Algoritma Dinamis

> [!NOTE]
> **Status:** Dicek langsung ke `code/src/` pada 2026-12-13.
> Terkait: [[Systems_and_UX]] | [[Entities_and_AI]] | [[Map_and_Exploration]] | [[Ship_and_Fortress]] | [[Core_Loop_and_Progression]] | [[Config_Design]]

Catatan semua algoritma yang membuat permainan menyesuaikan diri: AI musuh, pembagian isi pulau, kekuatan wave, penyeimbang kesulitan, skor, dan hadiah.

**Cara membaca:**
- **Sumber desain:** GDD user (`Roblox Pirate Survival (6).docx`, dicocokkan 2026-12-13). Bila GDD berbeda dengan keputusan user yang lebih baru, yang dipakai keputusan terbaru (daftarnya di bagian 7).
- **Aturan desain** tetap dimiliki file `Design/`. File ini menjelaskan cara hitungnya.
- **Angka yang berlaku** ada di `Shared/Config`. Angka di sini adalah salinan per 2026-12-13.
- **`Saran *(AI)*`** = usulan cara hitung yang belum disetujui user dan belum ada di kode.

## 1. Ringkasan Status

| #   | Algoritma                                                    | Status                    | Letak kode / desain                                                                                 |
| :-- | :----------------------------------------------------------- | :------------------------ | :-------------------------------------------------------------------------------------------------- |
| A1  | AI musuh darat                                               | **Sudah jalan** (greybox) | `Server/Enemies/LandBrain`                                                                          |
| A2  | AI kapal musuh                                               | **Sudah jalan** (greybox) | `Server/Enemies/ShipBrain`                                                                          |
| A3  | Waktu datang Aggressive Wave (aman + undian)                 | **Sudah jalan** (greybox) | `Utils/RisingRoll`                                                                                  |
| A4  | Kekuatan Aggressive Wave                                     | **Sudah jalan** (greybox) | `Server/Waves/WaveStrength`                                                                         |
| A5  | Alur Aggressive Wave                                         | **Sudah jalan** (greybox) | `AggressiveWaveService`                                                                             |
| A6  | Pembuatan peta hex                                           | **Sudah jalan**           | `Server/Map/MapGenerator`                                                                           |
| A7  | Jumlah isi pulau menurut mode, layer, & keberuntungan        | **Sudah jalan** (greybox) | `Server/World/IslandPlanner`                                                                        |
| A8  | Kemunculan musuh per layer                                   | **Sudah jalan** (greybox) | `EnemyService`, `EnemyShipService`                                                                  |
| A9  | Kerusakan, kebocoran, & pemulihan kapal                      | **Sudah jalan** (greybox) | `HullService`                                                                                       |
| A10 | Algoritma pendukung (meriam, bidikan, Gold, merchant, ombak) | **Sudah jalan**           | Bagian 2.10                                                                                         |
| A11 | Autopilot, armada, & pembagian sasaran                      | **Sudah jalan** (greybox) | `Server/Fleet/*`, `ShipOrderService`, `FleetService`; bagian 2.11                                    |
| B1  | Isi drop menurut kesulitan, mode, & stok pemain              | **Sebagian**              | Stok pemain belum dihitung                                                                          |
| B2  | Multiplayer Scaling                                          | **Sebagian**              | Semua bagian jalan (greybox) di `Server/CrewScaling`; angka belum disetujui & belum dites 2+ pemain |
| B3  | Statistik & streak pemain                                    | **Sebagian**              | Hasil match belum pernah dicatat                                                                    |
| B4  | Tier tool menurut urutan pulau                               | **Sudah jalan** (greybox) | `Server/World/ToolRoller` + `ToolDropService`                                                       |
| C1  | Dynamic Difficulty (DDA)                                     | **Rencana**               | Baru ada batas 10% di Config                                                                        |
| C2  | Skor rating & MVP pemain                                     | **Rencana**               | [[Systems_and_UX]] 5                                                                                |
| C3  | Hadiah akhir sesi (Pearl & EXP)                              | **Rencana**               | [[Core_Loop_and_Progression]] 4                                                                     |
| C4  | Friendship Buff                                              | **Rencana**               | [[Systems_and_UX]] 6                                                                                |
| C5  | Pro-rata Quickjoin & penalti leaver                          | **Rencana**               | [[Systems_and_UX]] 4                                                                                |
| C6  | Quickjoin & SOS Beacon                                       | **Rencana**               | [[Systems_and_UX]] 4                                                                                |
| C7  | Ship Crew AI                                                 | **Sebagian**              | Tahap 1 (greybox) di `Server/CrewAi`; sisa pekerjaan di 4.7                                         |
| C8  | Guard Fortress & hive mind                                   | **Rencana**               | [[Entities_and_AI]] 1.2                                                                             |
| C8b | HP Fortress per bagian, retakan, & bangunan                  | **Sudah jalan** (greybox) | `World/Compartments`, `Fort/FortMath`; bagian 4.8b                                                  |
| C9  | Final Siege & boss                                           | **Rencana**               | [[Entities_and_AI]] 2                                                                               |
| C10 | Event laut (badai, kabut tebal, Kraken)                      | **Rencana**               | [[Map_and_Exploration]] 6                                                                           |
| C11 | Gacha Reroll Stats & Proficiency                             | **Rencana**               | [[Core_Loop_and_Progression]] 6                                                                     |
| C12 | Stok Crew AI bergilir                                        | **Rencana**               | [[Entities_and_AI]] 1                                                                               |
| C13 | Black Pearl Chest                                            | **Rencana**               | [[Map_and_Exploration]] 5                                                                           |
| C14 | Hall of Fame                                                 | **Rencana**               | [[Systems_and_UX]] 5                                                                                |
| C15 | Tutorial kontekstual                                         | **Rencana**               | [[Systems_and_UX]] 3                                                                                |
| C16 | Misi Beacon menurut tipe pulau                               | **Rencana**               | [[Map_and_Exploration]] 5                                                                           |
| C17 | Tarif Paid Courier                                           | **Ditunda** (pasca-MVP)   | [[Systems_and_UX]] 1                                                                                |
| C18 | Pengatur tempo pertempuran                                   | **Rencana**               | Bagian 4.18                                                                                         |
| C19 | Anti-sial tool                                               | **Rencana**               | Bagian 4.19                                                                                         |
| C20 | Bantuan sesi pertama                                         | **Rencana**               | Bagian 4.20                                                                                         |
| C21 | Pemilih Daily Quest                                          | **Rencana**               | Bagian 4.21                                                                                         |
| C22 | Deteksi AFK                                                  | **Rencana**               | Bagian 4.22                                                                                         |
| C23 | AI combat berkelompok (musuh, Crew AI, guard)                | **Sudah jalan** (2026-12-29) | Bagian 4.23; [[Entities_and_AI]] 3.1                                                                |
| C24 | Pertempuran Havenbrook & kapal sekutu (Chained Island)      | **Rencana**               | Bagian 4.24; [[Distress_Signal]] 3                                                                  |

---

## 2. Sudah Dibuat

### 2.1 AI Musuh Darat (A1)
**Tujuan:** Skeleton terasa waspada, tetapi pemain selalu bisa menghindar atau kabur.
**Config:** `EnemiesConfig.Land` (per musuh) dan `LandSpawn` (perilaku umum).

Musuh mengambil keputusan tiap `0,15` detik dengan urutan:
1. **Tidur** bila tidak ada pemain dalam 220 stud, supaya server ringan.
2. **Pulang** bila sudah 70 stud dari titik asal.
3. **Pilih target:** pemain terdekat dalam 38 stud yang berdiri di pulau yang sama (bukan berenang atau duduk).
   - Target lama dipertahankan sampai jarak `38 × 1,3`, jadi musuh tidak bolak-balik berganti sasaran.
   - Setelah diserang, musuh mengabaikan batas 38 stud selama 8 detik. Batas 70 stud dari titik asal tetap berlaku.
4. **Serang** dalam jarak 5 stud: ancang-ancang 0,45 detik, lalu damage hanya masuk bila target masih terjangkau. Pemain yang mundur tepat waktu selamat.
5. **Kejar** bila target masih jauh, atau **berkeliaran** di radius 8 stud bila tidak ada target.

**Pengaman:** tujuan jalan selalu dijepit di dalam pulau; musuh yang macet 1 detik melompat dan bergeser ke samping; yang jatuh ke laut kembali ke titik asal.

### 2.2 AI Kapal Musuh (A2)
**Tujuan:** kapal musuh berlayar sejajar lalu menembak dari sisi lambung, tanpa menabrak atau menumpuk.
**Config:** `EnemiesConfig.Ships` dan `ShipSpawn`.

**Perilaku** (keputusan tiap 0,2 detik):

| Keadaan           | Pirate Sloop (Roaming) | Raider Sloop (wave)        |
| :---------------- | :--------------------- | :------------------------- |
| Mulai mengejar    | 450 stud               | 3000 stud                  |
| Berhenti mengejar | 700 stud               | 5000 stud                  |
| Kecepatan kejar   | 40                     | 54 (`StarterShip` 60)      |
| Masuk Layer 1     | Tidak pernah           | Boleh                      |
| Sasaran           | Kapal pemain           | Kapal pemain atau Fortress |

**Menjaga jarak tembak.** Arah berlayar = arah memutari target, ditambah tarikan mendekat atau menjauh:
```text
tarikan = clamp((jarak − jarakIdeal) / (jarakIdeal × 0,5), −1, 1,5)
arah    = garisSinggung − arahRadial × tarikan
```
Jarak ideal 110 stud (ke Fortress: dihitung dari tepi terdekatnya, bukan tengahnya). Di luar `1,4 × jarakIdeal` kapal memakai kecepatan penuh; lebih dekat dari itu kecepatannya mengikuti target.

**Menembak** bila jarak ≤ 190 stud dan target berada dalam ±42° dari sisi lambung. Bidikan memperkirakan posisi target saat peluru sampai, lalu diacak sejauh maksimal 16 stud supaya tidak selalu kena.

**Menghindari rintangan.** Kapal memeriksa titik 45, 90, dan 140 stud di depan. Bila terhalang daratan, layer terlarang, atau kapal lain, ia mencoba arah ±25°, ±50°, ±80°, ±120°. Bila semuanya buntu, ia berbalik pelan.

**Anti-menumpuk:**
- Pengejar dibagi ke 2 jalur (110 dan 150 stud), masuk ke jalur yang paling sepi, dan memutar searah.
- Kapal yang berjarak < 90 stud saling menjauh; yang di belakang melambat sampai 35%.

### 2.3 Waktu Datang Aggressive Wave (A3)
**Tujuan:** kru punya waktu tenang yang pasti, lalu wave datang di saat yang tidak bisa ditebak. Menggantikan skor peluang pulang (keputusan user 2026-12-19).
**Config:** `AggressiveWaveConfig.Trigger`. Semua angka di bawah dari user.

```text
waktu aman habis      → peluang = 10%, undian pertama 12 detik kemudian
tiap 12 detik         → diundi; gagal: peluang += 5%
satu Beacon dinyalakan → peluang += 7%     (Beacon selama waktu aman tidak dihitung)
wave selesai          → waktu aman mulai lagi, peluang kembali ke awal
```

| Mode | Waktu aman |
| :--- | :---: |
| Easy & Medium | 7 menit |
| Hard & Extreme | 5 menit |

- **Waktu aman** berlaku sejak awal sesi dan setiap wave selesai. Tidak ada undian sama sekali di dalamnya. Berlabuh di Fortress tidak memotongnya.
- **Undian ditahan** bila saat jatuh tempo ada pemain yang jauh dari kapal (> 80 stud) atau kapal di Layer 1. Peluangnya tidak naik selama ditahan, dan undian langsung dilakukan begitu semua sudah kembali.
- Harta, persediaan, dan arah berlayar tidak lagi memengaruhi datangnya wave.

| Undian ke- | 1 | 2 | 3 | 4 | 5 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Detik setelah waktu aman | 12 | 24 | 36 | 48 | 60 |
| Peluang | 10% | 15% | 20% | 25% | 30% |
| Wave sudah datang | 10% | 24% | 39% | 54% | 68% |

Rata-rata wave datang ±54 detik setelah waktu aman habis; 90% datang dalam ±96 detik (tanpa Beacon dan tanpa tertahan).

### 2.4 Kekuatan Aggressive Wave (A4)
**Tujuan:** wave seimbang dengan persediaan kru di mode mudah, dan hampir tidak peduli persediaan di Hard & Extreme (keputusan user).
**Config:** `AggressiveWaveConfig.Strength`. Satuan 1 = satu Raider Sloop. Dihitung sekali saat terpicu.

```text
serang    = Cannonball kru ÷ 9
bertahan  = (HP kapal + Wood × 30) ÷ 300
kemampuan = min(serang, bertahan) × faktorKru      faktorKru: 1 orang 0,6 | 2: 0,8 | 3: 1 | 4+: 1,2
adil      = kemampuan × 0,7
kekuatan  = dasar + (adil − dasar) × pengaruhPersediaan − kapalRoamingYangMengejar
kekuatan  = clamp(kekuatan, Min, Max)
kapal     = bulatkan(kekuatan)
HP kapal  = 300 × clamp(kekuatan ÷ kapal, 0,6, 1,4)
```
Cannonball dan Wood dihitung dari stok kapal + semua Backpack. Angka 9 dan 30 disesuaikan dengan ukuran kru (3.2).

| Mode | Dasar Layer 2 / 3 / 4 | Pengaruh persediaan | Min–Max |
| :--- | :---: | :---: | :---: |
| Easy | 1 / 2 | 80% | 1–3 |
| Medium | 1,5 / 2,5 | 60% | 1–4 |
| Hard | 2 / 3 / 4 | 20% | 2–5 |
| Extreme | 2,5 / 3,5 / 5 | 10% | 2–6 |

**Contoh** (Layer 2, 4 pemain, HP kapal 1200, 10 Wood, tanpa Roaming yang mengejar):

| Cannonball | Easy | Hard |
| :---: | :--- | :--- |
| 60 | kekuatan 3 → 3 kapal | kekuatan 2,41 → 2 kapal, HP ×1,2 |
| 0 | kekuatan 1 → 1 kapal | kekuatan 2 → 2 kapal |

Persediaan mengubah Easy dari 1 ke 3 kapal, sedangkan Hard tetap 2 kapal.

### 2.5 Alur Aggressive Wave (A5)
**Config:** `AggressiveWaveConfig` (`Spawn`, `FortressShare`, `MaxSeconds`).

`Safe → Rolling (diundi, A3) → Incoming (4 dtk peringatan) → Active → Safe`

- **Syarat undian:** kapal di Layer 2 atau lebih luar, dan semua pemain dalam 80 stud dari kapal.
- **Pertanda samar *(AI)*:** muncul sekali saat syarat undian pertama kali terpenuhi setelah waktu aman.
- **Titik muncul:** mulai dari arah Fortress pada jarak 360 stud, lalu melebar ke samping sampai ke belakang bila tempatnya terhalang. Jarak antar kapal minimal 50 stud.
- **Hukuman kabur:** begitu kapal pemain masuk Layer 1, separuh wave (dibulatkan ke atas) menyerang Fortress.
- **Selesai** bila semua kapal wave kalah, kapal pemain tenggelam, atau sudah 5 menit.
- Setelah selesai, waktu aman (A3) mulai lagi.

### 2.6 Pembuatan Peta Hex (A6)
**Tujuan:** peta berbeda tiap sesi, dan pulau menyebar rata. Kesulitan per layer datang dari jumlah & HP musuh (2.7, 2.8), bukan dari tipe pulau. Seed yang sama selalu menghasilkan peta yang sama.
**Config:** `WorldConfig.Map` dan `ModesConfig`. Penjelasan lengkap: [[Map_and_Exploration]] 2.1.

1. Final Island dipilih acak di layer terluar; 2 sel di sebelahnya dikosongkan.
2. Pulau lain dipilih satu per satu dengan bobot `1 ÷ (1 + tetanggaPulau × 1,6)`. Tetangga di layer dalam dihitung setengah.
3. Satu cerita Chained Island dipilih; tiap pulaunya menempati sel pulau acak **di layer yang ditentukan cerita** (`WorldConfig.Map.Chain.Stories`). Pulau yang layernya tidak ada di mode itu dilewati.
4. Tipe pulau lainnya diundi: Tipe 1 50%, Tipe 2 30%, Tipe 3 20%, sama di semua layer.
5. Prefab yang sama dengan tetangga dihindari, lalu dipilih yang paling jarang dipakai.

Jumlah pulau per layer mengikuti mode: Easy 3/6, Medium 4/8, Hard 4/7/10, Extreme 4/8/11.

### 2.7 Jumlah Isi Pulau (A7)
**Tujuan:** container, tool, tanda X, dan musuh darat terasa adil tetapi tidak bisa ditebak. Ini algoritma resource berdasarkan mode yang sudah ada sekarang.
**Config:** `IslandContentConfig`. Letak titiknya di `IslandLayoutsConfig`.

Setiap jumlah punya bobot dasar per tipe pulau, lalu digeser oleh `bias`:
```text
posisi      = (jumlah − terkecil) ÷ (terbesar − terkecil)      → 0..1
bobot akhir = bobot dasar × e^(bias × posisi)
```
Bias positif condong ke jumlah banyak, negatif ke jumlah sedikit.

| Yang diundi | Bias |
| :--- | :--- |
| Container | `mode + (layer − 2) × 0,4 − keberuntunganSesi × 1` |
| Tool & tanda X | bias container `− keberuntunganContainerPulauIni × 0,8` |
| Musuh darat | `(layer − 2) × 0,4 − mode` |

- **Nilai mode:** Easy `+0,4`, Medium `0`, Hard `−0,4`, Extreme `−0,8`. Jadi mode sulit = loot lebih sedikit dan musuh lebih banyak.
- **Penyeimbang keberuntungan:** pulau yang pelit membuat pulau berikutnya condong murah hati, dan sebaliknya (−1 sampai 1). Urutan pulau diacak dulu supaya pulau yang sama tidak selalu diuntungkan.
- **Isi container** diundi terpisah, lalu dikali tipe pulau: Tipe 1 ×1, Tipe 2 ×1,25, Tipe 3 ×1,5, Final ×2. Isi awalnya tidak pernah kosong.
- **Pembagian ke titik:** acak. Treasure Map selalu mengambil satu titik tool; titik sisanya zonk.

### 2.8 Kemunculan Musuh per Layer (A8)
**Tujuan:** layer terkunci benar-benar kosong, dan server tidak tersendat saat layer terbuka.
**Config:** `EnemiesConfig` (`LayerHealth`, `LayerRelease`, `LandSpawn`, `ShipSpawn`).

- Musuh baru dibuat saat layernya terbuka, satu per satu tiap 0,05 detik.
- **HP musuh menurut layer:** Layer 2 ×1, Layer 3 ×1,3, Layer 4 ×1,6. Kapal wave tidak memakai pengali ini karena HP-nya sudah diatur A4.
- **Kapal Roaming** diundi per sel laut kosong:

| Layer | Peluang per sel | Maksimal kapal |
| :---: | :---: | :---: |
| 2 | 80% | 5 |
| 3 | 80% | 8 |
| 4 | 85% | 10 |

- **Muncul lagi hanya bila pemain jauh:** musuh darat setelah 240 detik dan 90 stud; kapal setelah 300 detik dan 700 stud. Kapal wave tidak muncul lagi.

### 2.9 Kerusakan, Kebocoran, & Pemulihan Kapal (A9)
**Config:** `HullConfig` dan `ShipsConfig.Stats`. Aturan user: [[Ship_and_Fortress]] 2.

- **Merembet:** damage masuk ke bagian hull terdekat dari titik kena. Bila bagian itu sudah penuh, sisanya pindah ke bagian terdekat berikutnya.
- **Bocor:** `damage per detik = total tingkat semua lubang × 0,4`.
- **Tambal:** 1 Wood menurunkan lubang 1 tingkat; boleh sebagian.
- **Pulih:** 6 HP per detik, mulai 4 detik setelah kerusakan terakhir dan hanya bila semua lubang tertutup.

### 2.10 Algoritma Pendukung (A10)

| Algoritma | Cara kerja singkat | Letak |
| :--- | :--- | :--- |
| **Timing bar meriam** | Penanda bolak-balik 1,8 detik. Makin dekat ke tengah, makin besar damage: Normal 0,5–1,0×, Sempurna 1,1–1,3×. Meleset = peluru jatuh 22–36 stud di samping | `CannonTiming`, `CannonService` |
| **Lintasan peluru** | Kecepatan awal dihitung supaya peluru jatuh tepat di sasaran; rumus server dan klien sama | `Ballistics` |
| **Bantuan bidik Flintlock** | Membidik musuh di sekitar tengah layar: 22° di layar sentuh & gamepad, 2° di mouse | `WeaponController`, `CombatConfig.Ranged` |
| **Belokan kapal** | Makin cepat kapal, makin lambat beloknya | `ShipSimulation` |
| **Batas layer terkunci** | Kecepatan ke arah luar dibuang, jadi kapal meluncur menyusuri batas. Bila sudah masuk, kapal didorong pelan ke pusat | `ShipSimulation` |
| **Kabut 4 tipe** | Tipe kabut mengikuti status layer, pulau, dan Beacon | `FogController`, `Client/Fog` |
| **Ombak & daya apung** | Tinggi ombak dihitung dari waktu, sama di server dan klien; kapal mengikuti 4 titik di lambungnya | `WaveMath`, `ShipBrain`, `ShipSimulation` |
| **Merchant pulau** | Pulau Tipe 3 punya peluang 60%, dipaksa minimal 1 dan maksimal 2 per peta | `MerchantService` |
| **Stok merchant** | Terisi penuh lagi tiap 5 menit, stok milik bersama | `MerchantService` |
| **Kapasitas Bag per Class** | Isi maksimal per resource = angka dasar × pengali Class. Sistemnya siap; baru ada Deckhand dengan pengali 1 | `InventoryService`, `ClassesConfig` |
| **Pembagian Gold** | `bagian = bulatkan ke atas (Gold ÷ jumlah pemain)`, untuk jual Treasure dan musuh kalah | `TradeMath` |
| **Isi ulang container** | 180 detik setelah kosong, isinya diundi ulang | `ContainerService` |
| **Pembuka layer** | Layer berikutnya terbuka bila semua Beacon di layer itu menyala; Final Island paling akhir | `BeaconService` |
| **Pembatas spam** | Tiap pemain punya jatah aksi yang terisi ulang per detik | `RateLimiter` |

### 2.11 Autopilot & Armada (Captain's Wheel)
- **Peta dangkal (`ShallowMap`):** sekali setelah peta jadi, petak 10 stud diperiksa dengan aturan kandas yang sama dengan kapal. Kotak `Ground` / `Shoal` tidak cukup: pantai asli bisa melebar 60 stud, karang sampai 160 stud.
- **Rute (`SeaRoute`):** A* petak 60 stud (dekat daratan & kabut lebih mahal), lalu diluruskan. Diuji 750 rute di 50 peta (memakai kotak pulau, sebelum peta dangkal ada): rata-rata 1,6 ms.
- **Urutan:** lepas sandar lurus (`Departure`) → jelajah, melambat saat berbelok & mendekat → merapat pelan (`Navigator`). Kandas 2 detik = didorong mundur & rute baru, menyerah setelah 3 kali.
- **Sasaran (`TargetPicker`):** `skor = jarak − 80 sasaran lama − 120 menyerang kapal utama − 60 darah < 40% + 600 per kapal kru yang sudah melawannya`; kapal utama memilih dulu.
- **Musuh memilih (`ShipTargets`):** kapal musuh juga membagi diri ke kapal kru, paling banyak 60% ke satu kapal.
- **Manuver:** kapal utama & sekutu memakai `ShipBrain` yang sama dengan kapal musuh.

---

## 3. Baru Sebagian

### 3.1 Isi Drop Dinamis (B1)
**Desain:** isi container dan drop musuh dihitung dari tingkat kesulitan, stok resource pemain saat ini, dan mode.

| Bagian | Kondisi sekarang |
| :--- | :--- |
| Mode & layer | Sudah memengaruhi **jumlah** container, tool, dan X (2.7) |
| Tipe pulau | Sudah mengalikan **isi** container |
| Stok pemain saat ini | **Belum** |
| Drop musuh & puing | Tabel tetap, **belum** dipengaruhi apa pun |
| Treasure dari musuh | **Belum**. GDD meminta musuh juga menjatuhkan Treasure |

**Saran *(AI)*:** pakai ulang `CrewSupplies` dari Aggressive Wave.
```text
kurang = 1 − clamp(stok kru ÷ stok yang dianggap cukup, 0, 1)     per jenis resource
peluang akhir = peluang dasar × (1 + kurang × pengaruhMode)
```
Pengaruh mode kecil di Hard & Extreme, sejalan dengan keputusan user untuk wave. Hanya peluang naik saat kekurangan; stok banyak tidak dihukum, supaya pemain tidak merasa rugi menabung.

### 3.2 Multiplayer Scaling (B2)
**Desain (keputusan user 2026-12-14):** dynamic difficulty menurut jumlah pemain. Menggantikan aturan lama "frekuensi tool tidak ikut berubah".
- **Tool:** jumlah naik linear, +50% per pemain tambahan (keputusan user 2026-12-22).
- **Tier tool:** tidak dipengaruhi ukuran kru; menurut urutan pulau yang dikunjungi (3.4).
- **Treasure:** jumlahnya tetap, tier petinya yang naik.
- **Resource:** naik sedikit per pemain, karena dipakai bersama untuk kapal dan melawan musuh.
- **Kekuatan Aggressive Wave:** kebutuhan Cannonball & Wood ikut skala pemain, supaya tambahan loot tidak otomatis membuat wave lebih kuat. Waktu datangnya tidak bergantung pada ukuran kru.
- **Musuh:** frekuensi dan HP hanya berubah minimal.

**Status: belum selesai.** Loot, musuh, dan kekuatan wave sudah jalan (greybox), tetapi semua angka *(AI)* menunggu penilaian user, baru dites dengan 2 klien lokal, dan pemain AFK masih ikut dihitung (menunggu C22).
**Config:** `Balancing/Modes.CrewScaling`. Rumus di `Server/CrewScaling`. `n` = jumlah anggota kru di sesi (bukan yang sedang online), jadi loot tidak turun saat ada yang terputus.

```text
tool tambahan per pulau = rata-rata tool pulau itu × 0,5 × (n − 1)     pecahannya = peluang
peluang peti naik tier  = 0,2 × (n − 1)                                lewat dari 1 = pasti naik, sisanya peluang naik lagi
isi resource            = isi dasar × (1 + 0,08 × (n − 1))             container, jatuhan musuh, & puing
musuh darat & kapal      = rata-rata × (1 + 0,05 × (n − 1))            termasuk batas kapal per layer
HP musuh                = HP × pengali layer × (1 + 0,05 × (n − 1))    dikunci saat musuh dibuat
Cannonball per kapal = angka dasar × pengali resource;  HP per Wood = 30 ÷ pengali resource
```

| | 1 | 2 | 4 | 8 |
| :--- | :---: | :---: | :---: | :---: |
| Tool | ×1 | ×1,5 | ×2,5 | ×4,5 |
| Peti naik tier | 0% | 20% | 60% | pasti 1, 40% jadi 2 |
| Resource | ×1 | ×1,08 | ×1,24 | ×1,56 |
| Jumlah & HP musuh (masing-masing) | ×1 | ×1,05 | ×1,15 | ×1,35 |

- Kebutuhan Cannonball & Wood tidak punya angka sendiri: otomatis mengikuti skala loot. `CrewFactor` tetap membuat wave kru besar lebih kuat.
- Tier tertinggi `Legendary Chest` (1200 Gold) hanya didapat dari kenaikan tier.
- Jumlah tool dan isi awal container dikunci saat peta dibuat; jenis & tier tool diundi saat pulau dikunjungi; tier peti diundi saat digali. Tool dibatasi 2 per titik (`ToolsPerSpot` *(AI)*), cukup untuk 8 pemain.
- Hasil hitungan di Easy (60 peta, sebelum peluang tipe pulau 50/30/20): 13 / 19 / 33 / 59 tool per peta untuk 1 / 2 / 4 / 8 pemain, atau 13 / 10 / 8 / 7 per pemain.
- HP +5% dipilih supaya Skeleton Layer 2 tetap kalah oleh 2 tembakan Flintlock di kru 4 orang (69 HP; batasnya 70).
- Kapal Aggressive Wave tidak memakai skala musuh ini, supaya tidak dihitung dua kali dengan `CrewFactor`.
- HP musuh yang sedang dilawan tidak berubah. Yang muncul lagi memakai ukuran kru saat itu.

### 3.3 Statistik & Streak (B3)
- **Sudah tercatat:** damage ke musuh, damage ke kapal, musuh dikalahkan, perbaikan, dan waktu main (`PlayerDataService:IncrementStat`).
- **Fungsinya ada, belum dipanggil:** `RecordMatchResult` (main, menang, winstreak, losestreak per mode). Menunggu Final Siege dan akhir sesi.
- **Belum dihitung:** jumlah mati, revive, healing ke tim, dan nilai Treasure per pemain. Statistik yang ada bersifat seumur hidup, bukan per sesi. Keduanya dibutuhkan C2.

### 3.4 Tier Tool Menurut Urutan Pulau (B4)
- **Desain (keputusan user 2026-12-15):** tier mengikuti urutan pulau yang **dikunjungi**, bukan layer. Titik tool tetap, boleh zonk, dan jenis tool-nya acak. Tabel dan jumlah pulau per mode: [[Map_and_Exploration]] 4.2.
```text
i = nomor kunjungan pulau, N = jumlah pulau (tanpa Fortress, termasuk Final Island)

i ≤ bulat(N × 0,4)  → Awal    T1 72% / T2 28%
i ≤ bulat(N × 0,8)  → Tengah  T1 20% / T2 80%
selain itu          → Akhir   T2 100%
Final Island        → T2 45% / T3 55%
```
- **Lalu jenis tool-nya:** calon = tool yang tier dasarnya ≤ tier terundi. Bobot = `ToolLoot` tipe pulau, ×3 bila tier dasarnya sama persis *(AI)*. Tier tanpa calon = naik ke tier berikutnya. Cutlass & Shovel baru bisa muncul mulai T2 (`FoundFrom`), jadi undian T1 sekarang selalu Flintlock sampai ada tool T1 lain.
- **Tier 3 hanya di Final Island** (user 2026-12-24); di pulau biasa hanya dari quest Tipe 3 (belum ada kodenya).
- **Tier 4 tidak ada di tabel**, karena hanya dari upgrade (keputusan user 2026-12-22).
- **Kapan diundi:** saat pemain pertama kali berjarak 60 stud dari tepi pulau (`ToolDropService`, Attribute pulau `VisitOrder`). Pulau zonk tetap dihitung sebagai kunjungan. C19 bisa memakai titik yang sama.
- **Config:** `IslandContentConfig.ToolDrops`.

---

## 4. Masih Rencana
Aturan di baris **Desain** berasal dari vault. Cara hitung di baris **Saran *(AI)*** belum disetujui.

### 4.1 Dynamic Difficulty / DDA (C1)
- **Desain:** tiga pemicu: kapal hampir hancur, Fort hampir hancur, atau pemain sangat kuat. Perubahannya tidak boleh terasa dan punya batas (contoh GDD: **10%**), sekuat apa pun pemainnya.
- **Sekarang:** hanya angka batas `Balancing.MaxDDAAdjustment = 0.10`. Belum ada kode yang membacanya.
- **Saran *(AI)*:**
```text
tekanan     = −1 (kru kewalahan) .. +1 (kru terlalu kuat)
              turun bila HP kapal atau Fort kritis
              naik bila musuh kalah jauh lebih cepat dari biasanya
penyesuaian = tekanan × 10%, diratakan perlahan
```
  - Berlaku untuk damage dan jeda tembak musuh, hanya pada musuh yang baru muncul.
  - Jangan mengubah HP musuh yang sedang dilawan atau damage pemain, karena langsung terasa.
  - Aggressive Wave dikecualikan: kekuatannya sudah mengikuti kemampuan kru ([[Entities_and_AI]] 2.1).

### 4.2 Skor Rating & MVP Pemain (C2)
- **Desain:** mencatat kontribusi pemain, menunjukkan MVP tim, dan memotivasi pemain. Papan akhir sesi menampilkan Cannon Damage, Jumlah Mati, Musuh Dibunuh, Perbaikan, Nilai Treasure, Revive, Healing ke Tim, dan Skor Rating. **GDD tidak memberi rumus rating maupun cara memilih MVP.**
- **Saran *(AI)*:** nilai tiap pemain dibandingkan dengan yang terbaik di kru, jadi angka damage yang besar tidak mengalahkan peran pendukung.
```text
nilai kategori = angka pemain ÷ angka tertinggi di kru     (0..1)
rating         = Σ (nilai kategori × bobot) − potongan mati
MVP            = rating tertinggi
```

| Kategori | Bobot contoh |
| :--- | :---: |
| Cannon Damage | 25 |
| Musuh dibunuh | 15 |
| Perbaikan | 20 |
| Nilai Treasure | 20 |
| Revive | 10 |
| Healing ke tim | 10 |
| Mati | −3 per kali, maksimal −15 |

  - Selain MVP, beri satu gelar untuk tiap pemain (misalnya `Best Gunner`, `Master Repairer`) supaya semua merasa berjasa.
  - Solo tidak perlu MVP; cukup tampilkan rekor pribadi.
  - Cegah kecurangan: perbaikan hanya dihitung untuk lubang akibat musuh, dan healing hanya untuk HP yang benar-benar pulih.

### 4.3 Hadiah Akhir Sesi (C3)
- **Desain:** Pearl & EXP = `30%` performa pemain + `40%` progres layer/pulau + `30%` nilai musuh yang dikalahkan. Menang maupun kalah tetap dapat hadiah. Pengali per mode masih TBD.
- **Sekarang:** belum ada di kode, termasuk angka 30/40/30.
- **Saran *(AI)*:** `hadiah = hadiah dasar × pengali mode × (0,3 × performa + 0,4 × progres + 0,3 × musuh) × pengali menang × (1 − penalti leaver)`. Ketiga nilai berada di 0..1. Progres dan musuh hanya dihitung selama pemain itu ikut (4.5). Untuk performa, pakai target tetap per mode, bukan perbandingan antar teman, supaya pemain solo dan kru yang semuanya hebat tidak dirugikan.

### 4.4 Friendship Buff (C4)
- **Desain:** bonus untuk setiap teman Roblox di sesi; makin banyak makin besar, tetapi tambahannya makin kecil.
- **Saran *(AI)*:** `bonus = maksimum × (1 − 0,5^jumlahTeman)`. Dengan maksimum 20%: 1 teman 10%, 2 teman 15%, 3 teman 17,5%. Jenis bonusnya (Pearl, HP, atau lainnya) perlu diputuskan user.

### 4.5 Pro-rata Quickjoin & Penalti Leaver (C5)
- **Desain, masuk di tengah sesi:** tidak mendapat hadiah dari kontribusi yang tidak ia kerjakan. Potongannya tidak diberitahukan.
- **Desain, keluar atau terputus:**
  1. Pemain ditawari masuk lagi ke sesi yang sama.
  2. Bila menolak atau sesinya penuh, ia tetap mendapat hadiah sesuai progres sebelum keluar.
  3. Hadiah baru diberikan saat sesi resmi berakhir, supaya keluar-masuk tidak menggandakan hadiah.
  4. Bila tidak kembali sampai sesi berakhir, hadiahnya dipotong. Potongan ini ditampilkan.
  5. Ia tetap melihat ringkasan akhir sesi, termasuk yang ia lewatkan.
- **Saran *(AI)*:**
  - Catat progres sesi setiap pemain masuk dan keluar. `progres pemain = Σ (progres saat keluar − progres saat masuk) ÷ progres penuh peta`.
  - Pro-rata hanya mengenai bagian progres (40%) dan musuh (30%). Performa (30%) sudah milik pemain itu sendiri, jadi jangan dipotong dua kali.
  - Hadiah dicatat per `SessionId` dan hanya bisa diambil sekali.

### 4.6 Quickjoin & SOS Beacon (C6)
- **Desain:** mencari host Public, atau sesi berjalan yang host-nya menembakkan SOS Beacon setelah ada kru keluar. Masuk juga bisa lewat kode unik sesi.
- **Sekarang:** Lobby sudah bisa Join, Ask to Join, dan Invite dalam server yang sama (`CrewService`). Pencarian otomatis dan masuk ke sesi berjalan belum ada.
- **Saran *(AI)*:** beri skor tiap sesi: ada teman, SOS aktif, mode yang cocok, ping rendah, dan sesi yang belum terlalu jauh. Sesi SOS yang hampir Final Siege diberi skor rendah supaya pemain tidak masuk hanya untuk kalah.

### 4.7 Ship Crew AI (C7)
- **Desain:** NPC permanen yang mengisi slot pemain yang kosong atau slot khusus AI. Bekerja di kapal **dan ikut turun ke pulau** (keputusan user 2026-12-18). Semua memakai paket tool yang sama, tidak bisa mengambil tool. **Role hanya kelebihan, bukan pembatas tugas (revisi user 2026-12-18).** Bisa tumbang dan di-revive, tidak mati permanen. Perintah, prinsip intuitif, dan urutan prioritas: [[Entities_and_AI]] 1.1.
- **Keputusan user 2026-12-18:** Crew AI **tidak dihitung** dalam kesulitan dinamis. `CrewScaling` (3.2) dan kekuatan wave hanya membaca pemain asli. Jangan menambahkan AI ke `GameSessionService:GetCrewSize()`.
- **Saran *(AI)*:**
  - **Otak = skor prioritas** (hitungan murni): tiap ±0,25 detik hitung skor `Survive`, `Protect`, `Revive`, `Fight`, `Order`, lalu jalankan yang tertinggi. Fungsi skor di satu modul murni (`Server/CrewAi/Brain`).
  - **Revive:** skor naik saat sisa waktu tumbang menipis, turun tajam bila ada musuh dalam `ReviveSafeRadius`. Di bawah `EmergencyReviveSeconds`, revive tetap dilakukan. Target dikunci (reservasi) supaya dua AI tidak menolong orang yang sama.
  - **Jalan:** `PathfindingService` ke collider pulau. Hitung ulang jalur paling sering 1× per detik. Nyangkut lebih dari beberapa detik atau lebih jauh dari `TeleportDistance` → teleport ke belakang pemain di luar pandangan kamera. AI tidak masuk layer yang masih terkunci.
  - **`Loot`:** cari target terdekat dalam `LootRadius` dari titik perintah (resource, container, Treasure yang tergeletak). Bag penuh → setor ke `ShipStorage` lewat aksi `Transfer` yang sama dengan pemain, lalu kembali.
  - **Meriam (semua AI):** pilih musuh dengan ancaman tertinggi (dekat, HP rendah, sedang membidik kapal), lalu menembak memakai `Ballistics` dan `Spread` seperti kapal musuh. Zonanya selalu Normal, jadi pemain yang jago tetap lebih kuat.
  - **Tambal (semua AI):** tambal lubang dengan tingkat tertinggi dulu. Sisakan sedikit Wood untuk pemain.
  - Meriam yang dipakai pemain tidak direbut AI.
  - **`Follow` di kapal = mode kerja dek (ide user 2026-12-18):** AI berhenti membuntuti dan memilih sendiri: lubang besar > meriam > lubang kecil > isi ulang tas > berkeliling ke titik jaga dek (Part bertag `CrewPost` di model kapal, *(AI)* kontrak baru) secara acak setiap beberapa detik. AI tidak berdiri di kemudi, tangga, atau jalur sempit, dan menyingkir bila pemain lewat. Saat pemain yang diikuti turun ke darat, AI kembali ke mode ikut.
  - **Performa:** semua AI dijalankan server, jumlahnya dibatasi slot kru, otak tidak dihitung tiap frame.

#### Status & sisa pekerjaan C7 (baca ini dulu sebelum melanjutkan)
**Sudah jalan (greybox, 2026-12-18):** ikut turun, kerja dek, tambal lubang, **menembak meriam**, lawan musuh darat (Cutlass & Flintlock), revive dua arah, mundur, `Loot` isi container → `ShipStorage`, 4 perintah + `All Aboard`, muncul lagi di dek, **tas sendiri + resource sungguhan, `Open Bag`, `Feed`, regen 5 menit, kelebihan per Role**. Cara mencoba: panel DEV bagian `CREW AI`. AI belum muncul sendiri: isi `AICrewConfig.StartingCrew = { "Deckhand" }`.

**Alur:** tiap `ThinkInterval`: `Perception` (lihat) → `Brain` (pilih aksi) → `Actions/*` (kerjakan) → `Body` (bergerak tiap frame).

| File (`game/Server/CrewAi/`) | Isi |
| :--- | :--- |
| `Brain` | Skor murni. Aksi baru = 1 nama di `Order` + skornya + 1 entri `ACTIONS` di `CrewAiService` |
| `Perception` | Membaca musuh, yang tumbang, dan pemain yang diikuti |
| `Body` | Model greybox & 3 cara bergerak: `Ship` (dilas ke Hull), `Land` (Humanoid), `Transit` (lompatan kapal ↔ darat) |
| `Crew` | Alat bersama aksi: `travel`, `board`, `work`, `claim`, `say`, `deposit` |
| `Vitals` | HP, regen di luar pertarungan, diberi makan, tumbang, revive, muncul lagi |
| `Strength` | Rumus murni kelebihan Role, regen, tambal, damage |
| `Bag`, `Supply` | Tas AI (Attribute `Item_<Res>`, `Slots`) & isi ulang dari Barrel. `Haul` = hasil loot, satu-satunya yang disetor |
| `Weapons` | Memilih Cutlass atau Flintlock, dan mengecek garis tembak |
| `Deck`, `Places`, `Types` | Petak dek yang bisa dipijak; letak (dek/darat/laut); bentuk data |
| `Actions/` | `Fight` (+ Protect), `Revive`, `Survive`, `Order` (Follow/Guard/Return), `DeckWork` (urutan kerja dek), `Repair`, `Gunnery`, `Loot` |

Di luar folder itu: `Services/CrewAiService` (kontrak Attribute & Remote), `Enemies/Targets` (sasaran musuh), `Simulations/CrewAiSim`, klien `CrewAiController`, teks `Text.CrewAi`, angka `AICrewConfig` & `GameHudConfig.CrewAi`.

**Jangan dilanggar:** isi tas AI ikut dihitung sebagai stok kru (`Waves/CrewSupplies`), jadi menaruh barang di tas AI tidak mengubah kekuatan wave.

**Tahap 2 (urutan yang disarankan):**
1. `Loot` mengangkut Treasure yang tergeletak & menandai tool yang ditemukan (`Actions/Loot`, lewat `TreasureItemService`).
2. Menjaga jarak saat memakai Flintlock, dan melawan musuh yang mengincar pemain lebih dulu.
3. AI `Loot` yang tertinggal saat kapal berlayar dipanggil pulang otomatis.
4. Tier paket tool = tier kru − 1 (sekarang tetap Tier 1), formulir Role dari user.
5. Kepemilikan & slot AI dari Lobby (menggantikan `StartingCrew`), lalu bar Staging (`State.AiCrew`).
6. UI Style C (kontrak `CrewAiHud` di `CrewAiController`), model & animasi karakter, titik jaga `CrewPost`.

### 4.8 Guard Fortress & Hive Mind (C8, sebagian: bertarung & berjaga jalan 2026-12-29)
- **Desain:** [[Entities_and_AI]] 1.2 (jatah penambal menurut HP Fortress, sisanya bertarung, menduduki meriam, atau me-revive).

### 4.8b HP Fortress per Bagian & Bangunan (C8b, sudah dibuat, greybox)
**Config:** `FortressConfig`, `FortBuildsConfig`. Aturan main: [[Ship_and_Fortress]] 5 & 5.3.
- **Damage** masuk ke bagian yang `Center`-nya terdekat dari titik kena, lalu merembet ke bagian berikutnya bila penuh. Hitungannya dipakai bersama dengan hull kapal (`World/Compartments`).
- **Tingkat retakan** = HP bagian yang hilang ÷ (HP bagian ÷ 5), dibulatkan ke atas. 1 Wood menutup 1 tingkat.
- **Workshop:** HP tiap bagian & gerbang × (1 + `HealthPercent`). HP yang sudah hilang tidak ikut pulih.
- **Barracks:** damage senjata kru × (1 + `DamagePercent`) lewat `FortMath.trainedDamage`; berlaku untuk pemain & Crew AI, tidak untuk meriam.
- **Batas Aggressive Wave:** damage berhenti saat HP total = 20%.
- Kapal musuh membidik tepi kotak kastil terdekat (`FortressConfig.Aim`), bukan pantainya.
- **Serbuan musuh darat** (`Enemies/Route` + `Barriers`, angka `EnemiesConfig.Siege` & `FortGatesConfig`): jalur boleh menembus gerbang tertutup dengan biaya × `ClosedPathCost` (30), jadi gerbang terbuka dipilih bila memutarnya lebih murah. Gerbang tertutup di depan dalam `AttackRange` dipukul dulu. Tanpa sasaran: menuju gerbang tertutup terdekat.

### 4.9 Final Siege & Boss (C9)
- **Desain:** dimulai saat Global Timer habis, atau saat kru memanggilnya lewat voting `Summon Siege` yang terbuka setelah Beacon Final Island menyala (keputusan user 2026-12-18). Satu-satunya serangan yang bisa menghancurkan Fortress *(AI)*. Menang = boss kalah; kalah = HP Fort 0.
  - Bila timer habis sebelum Beacon Final Island menyala, kru tetap harus bertahan melawan boss berkekuatan penuh.
  - HUD menampilkan sisa musuh dan menyorot posisinya.
  - **Beacon Final Island yang menyala melemahkan boss (keputusan user 2026-12-15).** *(AI)* HP boss × 0,8, dihitung sekali saat boss muncul.
- **Saran *(AI)*:**
  - Pakai model "anggaran": tiap gelombang punya poin menurut mode dan jumlah pemain, lalu dibelanjakan untuk jenis musuh. Cara ini memakai satuan yang sama dengan `WaveStrength`.
  - Persediaan kru **tidak** menurunkan kekuatan Final Siege, supaya persiapan selama sesi terasa berarti.
  - Boss berganti pola pada batas HP tertentu dan selalu memberi tanda sebelum serangan besar.

### 4.10 Event Laut (C10)
- **Desain:** Badai, Kabut Tebal, dan monster laut (contoh Kraken) muncul acak saat berlayar antar pulau sebagai pengganggu. Aggressive Wave tidak termasuk; pemicunya A3.
- **Saran *(AI)*:** peluang event naik pelan selama pelayaran sepi dan kembali kecil setelah ada event atau pertempuran. Event tidak boleh bersamaan dengan Aggressive Wave.

### 4.11 Gacha Reroll Stats & Proficiency (C11)
- **Desain:** bayar Black Pearl untuk mengundi ulang stat, dengan pilihan simpan stat lama atau pakai yang baru. Khusus Class, pemain harus mencapai level Proficiency dulu.
- **Saran *(AI)*:** rentang stat dengan peluang makin kecil untuk angka tinggi, ditambah jaminan (*pity*) setelah beberapa kali gagal. Black Pearl bisa dibeli dengan Robux, jadi wajib menampilkan peluang dalam persen dan memeriksa `PolicyService`.

### 4.12 Stok Crew AI Bergilir (C12)
- **Desain:** Crew AI high-tier di Shop berganti berkala dan tampil sebagai NPC di Crew Hall. *(AI)* Stok dihitung dari waktu server: `seed = lantai(waktu ÷ durasi stok)`, jadi semua server menampilkan stok yang sama.
- **Keputusan user 2026-12-18:** 1 slot, berganti setiap 60 menit.

### 4.13 Black Pearl Chest (C13)
- **Desain:** maksimal 1 chest per sesi berisi 5–50 Black Pearl; setiap kru yang ada di sesi saat chest digali mendapat jumlah penuh, yang masuk sesudahnya tidak.
- *(AI)* Peluang 5% per sesi, diundi sekali saat peta dibuat. Isi condong ke angka kecil: 5–15 (70%), 16–30 (25%), 31–50 (5%). Server Boost dibatalkan user (2026-12-18).

### 4.14 Hall of Fame (C14)
- **Desain:** papan winstreak terpanjang per mode (`OrderedDataStore`) dan patung 3 pemain teratas, diperbarui berkala.
- **Sekarang:** papan 3D dan datanya (`BestWinStreak`) siap, tetapi angkanya baru terisi setelah B3 selesai.

### 4.15 Tutorial Kontekstual (C15)
- **Desain:** petunjuk muncul hanya saat relevan (misalnya tutorial meriam saat ada musuh) dan sembunyi sendiri bila momennya lewat. Memakai penunjuk langsung di dunia (panah), tidak mengunci pemain, dan punya daftar tutorial selesai/belum.
- **Saran *(AI)*:** tiap petunjuk punya syarat muncul, syarat selesai, dan batas waktu. Hanya satu yang tampil pada satu waktu.

### 4.16 Misi Beacon Menurut Tipe Pulau (C16)
- **Desain:** Beacon menyala setelah kuncinya terbuka: `Guarded`, `Broken Monolith`, `Missing Gem`, `Flame Carrier`, atau `Blocked Path`; dua di antaranya memunculkan musuh misi dari kabut ([[World_and_Enemies]] 2.0). Tiap pulau punya misi tetap. Panel misi hanya tampil untuk pulau yang sedang dipijak.
- **Sekarang:** cukup menahan tombol 3 detik.

### 4.17 Tarif Paid Courier (C17)
- **Desain:** jasa mengirim tool ke Fortress; tarifnya dihitung dari nilai tool. Ditunda sampai pasca-MVP.
- **Saran *(AI)*:** `tarif = nilai tool × persentase`, jadi tiap tool perlu nilai Gold di `ToolsConfig`.

### 4.18 Pengatur Tempo Pertempuran (C18)
- **Desain (usulan AI, disetujui user 2026-12-13):** setelah pertempuran berat, musuh Roaming mereda sebentar supaya kru sempat menambal kapal dan looting.
- **Saran *(AI)*:**
```text
ketegangan += damage yang diterima kapal & pemain, musuh yang sedang mengejar
ketegangan turun perlahan saat tidak ada pertempuran

Tegang  → ketegangan melewati batas atas
Reda    → pertempuran selesai; berlangsung ±60 detik
Normal  → kembali seperti biasa
```
  - Selama **Reda**, kapal Roaming baru tidak muncul dan jarak deteksinya mengecil. Kapal yang sudah mengejar tetap mengejar, supaya tidak terlihat aneh.
  - Event laut (C10) memakai ketegangan yang sama: tidak muncul saat Tegang atau Reda.
  - Aggressive Wave tidak ikut ditahan, karena sudah punya waktu aman sendiri (A3).
  - Masa Reda lebih singkat di Hard & Extreme.

### 4.19 Anti-sial Tool (C19)
- **Desain (usulan AI, disetujui user 2026-12-13):** makin lama kru tidak menemukan tool bagus, makin besar peluangnya di pulau berikutnya.
- **Bedanya dengan A7:** A7 menyeimbangkan **jumlah** isi pulau. Algoritma ini mengatur **tier** tool-nya.
- *(AI)* Dengan tabel tahap pulau (3.4), bantuan ini hanya menggeser peluang di dalam tahap yang sama; peluang 0% tetap 0%.
- **Saran *(AI)*:** `bobot tier tinggi = bobot dasar × (1 + pulau tanpa tool bagus × 0,5)`, kembali ke awal setelah tool bagus ditemukan. "Tool bagus" = tier lebih tinggi dari yang dimiliki kru.
- **Tempatnya sudah siap:** tier & jenis tool kini diundi saat pulau pertama kali didekati (`ToolDropService`), jadi riwayat kru bisa dihitung di sana.

### 4.20 Bantuan Sesi Pertama (C20)
- **Desain (usulan AI, disetujui user 2026-12-13):** pemain baru mendapat pulau pertama yang lebih ramah dan pasti berisi satu tool. Mendukung pilar "5 Menit Pertama Krusial" ([[00_Start_Here]]).
- **Saran *(AI)*:**
  - Berlaku bila mode Easy dan semua anggota kru belum pernah menyelesaikan satu match pun.
  - Pemain bebas memilih pulau, jadi aturannya berlaku untuk semua pulau Layer 2: minimal 1 tool, jumlah musuh memakai angka terkecil, dan tanpa kapal Roaming di dekat dermaga Fort.
  - Aggressive Wave pertama selalu 1 kapal.
- **Bergantung pada B3:** jumlah match baru terisi setelah hasil match dicatat.

### 4.21 Pemilih Daily Quest (C21)
- **Desain (usulan AI, disetujui user 2026-12-13):** quest harian disesuaikan dengan mode yang sudah terbuka dan kebiasaan main.
- **Saran *(AI)*:** 3 quest per hari dengan peran berbeda:
  1. **Mudah:** pasti bisa selesai dalam satu sesi.
  2. **Sesuai kebiasaan:** dari kegiatan yang paling sering dilakukan pemain, dengan target sedikit di atas rata-ratanya.
  3. **Mencoba hal baru:** dari kegiatan yang jarang dilakukan.
  - Quest yang butuh konten terkunci tidak pernah muncul, dan quest kemarin tidak diulang.
  - Diundi dengan `seed = UserId + tanggal`, jadi masuk ulang tidak mengganti quest.

### 4.22 Deteksi AFK (C22)
- **Desain (usulan AI, disetujui user 2026-12-13):** pemain yang diam lama tidak mendapat hadiah progres dan tidak dihitung saat menentukan kekuatan musuh.
- **Saran *(AI)*:**
  - AFK = tidak ada gerakan, aksi, atau putaran kamera selama ±3 menit. Muncul peringatan dulu 30 detik sebelumnya, dan status hilang begitu pemain bergerak.
  - Pemain yang duduk di kemudi atau meriam dan pemain yang sedang tumbang punya batas lebih lama.
  - Selama AFK, progres tidak dihitung (memakai catatan masuk/keluar di 4.5). Hadiah yang sudah didapat tidak hilang.
  - Jumlah pemain untuk A4 dan B2 memakai pemain aktif saja.
  - **Celah yang ikut tertutup:** Aggressive Wave hanya datang bila semua pemain dekat kapal. Tanpa aturan ini, satu pemain yang diam di pulau menahan undian terus.

### 4.23 AI Combat Berkelompok (C23)
- **Desain:** [[Entities_and_AI]] 3.1. Keputusan user: tekanan tersembunyi, **mengepung dari 3 arah & memukul paralel tanpa giliran** (revisi 2026-12-29, menggantikan giliran dan batas 1 / 2 / 3 / 4), berlaku untuk musuh, Crew AI, dan guard, tanpa komandan.
- **Sudah jalan (2026-12-29).** State dipilih dengan **skor** (permintaan user). Angka di `SquadConfig` *(AI)*; bila berbeda dengan bagian ini, Config yang benar.

**Skor state** (tertinggi menang; tekanan, menunggu, sudut = 0–1):
```text
Attack  = 55 + 25 × lama menunggu (penuh 5 dtk) + 20 × sudut dari penyerang lain − 50 × tekanan
Circle  = 35
Recover = 90 × tekanan²      (maks 5 dtk, paling sering tiap 8 dtk)
Cover   = 80                 (hanya yang ditugasi menutup)
+8 untuk state yang sedang berjalan
```
Batas keras yang tidak bisa dikalahkan skor: jumlah penyerang, paling banyak separuh kelompok mundur, yang sendirian tidak mundur, dan selalu ada satu yang maju. Penyerang hanya melepas tempatnya untuk mundur, karena tidak bisa menjangkau, atau setelah lama sekali. Yang baru ditolong sergapan teman mendapat +25 `Recover`.

**Kelompok** = semua AI satu pihak yang mengincar sasaran yang sama. Otak kelompok berjalan tiap 0,15 dtk (musuh) / 0,25 dtk (tim kita) dan hanya memberi **peran + titik tujuan + izin menyerang**; gerak dan pukulan tetap dikerjakan otak masing-masing.

**1. Tekanan** (0–100 di sini, 0–1 di kode; per AI):
```text
kena pukul        → tekanan += (damage ÷ HP maks × 100) + 10
1,5 dtk tidak kena → tekanan −= 20 per detik
mundur & kembali  → ditentukan skor (mundur sekitar 0,75; kembali sekitar 0,55)
```
Contoh: Skeleton 60 HP yang kena Cutlass T1 (18) naik 40 per pukulan, jadi mundur setelah 2 pukulan dan kalah setelah 4. Yang ber-HP besar bertahan lebih lama di depan.

**2. Pilih sasaran** (skor terkecil menang):
```text
skor = jarak
     + 12 × teman yang sudah mengincar sasaran itu
     − 10 bila sasaran memukul AI ini dalam 3 dtk terakhir
     − 6  bila sasaran sendirian (tidak ada temannya dalam 20 stud)
     − 8  bila sasaran lama (supaya tidak bolak-balik)
```
Setiap sasaran yang terjangkau mendapat minimal 1 lawan sebelum ada yang mendapat lawan kedua. Yang sudah tumbang tidak diincar.

**3. Garis depan** (per sasaran): Easy & Medium **3** penyerang, Hard & Extreme **4**.
- **Tidak ada giliran (user 2026-12-29):** tiap penyerang memukul begitu cooldown-nya sendiri habis, tanpa melihat penyerang lain, jadi 2–3 pukulan bisa bersamaan. Cooldown = `AttackCooldown` × pengali mode (1,35 / 1,15 / 1 / 0,85) × acak 70–130%.
- Tempat di depan lepas bila: mundur, mati, 5 dtk tidak bisa menjangkau, atau sudah 14–26 dtk. Penggantinya = skor `Attack` tertinggi.
- **Blindspot (user 2026-12-29):** sasaran memukul satu AI → penyerang di luar pandangannya langsung masuk (paling sering tiap 2,5 dtk), dan yang dipukuli lebih mudah mundur. Angka: `Ambush`.
- Pemain 100 HP yang diam dikepung 6 Skeleton di Easy tumbang ±6,6 dtk sejak pukulan pertama (terukur).

**4. Posisi:**
- `Attack`: sisi dibagi rata (3 orang = ±120°). Yang belum di sisinya memutar dulu di jarak 8 stud. Sesudah memukul, ia bergeser acak (±25°, 0,65–1,4 × jangkauan) sampai cooldown hampir habis.
- `Circle`: **acak per individu (user 2026-12-29: jangan seperti tarian).** Tiap 1,1–3,4 dtk jarak (8,5–16,5 stud), kecepatan (26–68%), dan arahnya diacak ulang. Koordinasinya hanya: 65% memilih sisi yang lebih kosong, tidak melangkah ke tempat temannya, dan berbalik bila terhalang. Sasaran di atas tebing: tetap berkeliaran di lantainya sendiri.
- `Recover`: 20 stud dari sasaran, di belakang teman terdekat. Bila mentok (tepi pulau, dinding, batas *leash*), bergeser ke samping.
- `Cover`: aktif bila pengejar < 10 stud dari yang mundur. AI terdekat berdiri di antara keduanya; yang sudah menutup didahulukan supaya tidak bertukar tugas tiap saat.
- `Shoot` (penembak): bagian 7.
- Semua titik dicek ke tanah dulu.
- **Kaki tidak meluncur:** pinggul berputar ke arah jalan, dada & kepala diputar balik ke lawan (`Client/Enemies/LegTwist`).

**5. Tim kita:**
- Batas 2 penyerang per musuh. Pemain yang memukul musuh itu dalam 3 detik terakhir memakai 1 tempat.
- Pemain tidak punya tekanan. AI menutup pemain bila HP-nya < 35% dan ada musuh < 12 stud, atau bila ia sedang me-revive.
- Kelompok hanya mengatur aksi `Fight` dan `Protect`. Urutan `Survive` > `Revive` > `Protect` > `Fight` dan batas *leash* (4.7) tidak berubah.
- Guard: hive mind (4.8) menentukan **siapa** yang bertarung, bagian ini menentukan **caranya**.

**6. Pengecualian:**
- Memukul gerbang tidak butuh tempat di depan, tetapi paling banyak 4 musuh per gerbang; sisanya menunggu di lingkaran atau mencari gerbang lain.
- Mundur tidak dipakai bila anggota yang masih bertarung hanya 1, dan paling banyak separuh kelompok (dibulatkan ke bawah) mundur bersamaan.

**7. Penembak (musuh ranged, 2026-12-29, permintaan user: aktif menyerang dari luar jangkauan, menurut jarak senjatanya).** Jarak & senjata: `EnemyShotsConfig`; jatah, skor, & tempat: `SquadConfig` (`Modes`, `Shooter`). Semua angka *(AI)*.
```text
Shoot   = 55 + 25 × lama menunggu
Circle  = 35                                   (berpindah tempat, menunggu jatah)
Recover = 110 × sedekat apa sasarannya + 45 × tekanan   (0 di jarak Near, 1 bila menempel)
```
- **Jatah terpisah dari melee:** 2 / 3 / 3 / 4 penembak aktif per sasaran menurut mode. Tanpa giliran: tiap penembak membidik begitu senjatanya terisi. Yang paling lama menunggu mendapat jatah lebih dulu.
- **Siklus:** `Aim` (diam, badan mengikuti sasaran) → kilat di ujung senjata 0,45 dtk sebelum menembak → `Lock` (arah terkunci, saatnya menghindar) → tembak → `Reload` sambil pindah tempat minimal 6 stud. Tersentak = bidikan batal.
- **Tempat:** 7 sudut × 3 kedalaman di antara `Min`–`Max`, dinilai dari: sasaran terlihat, teman tidak di garis tembak, jauh dari penembak lain, jalannya pendek. Tidak ada tempat yang melihat sasaran = mendekat lewat jalur biasa.
- **Didekati (< `Near`):** mundur 85% kecepatan supaya tetap bisa dikejar, memukul dengan popor bila terjangkau, dan teman melee menutupinya (12 stud).
- **Peluru sungguhan** (terbang di server, bisa dihindari & tertahan dinding). `Lead` = seberapa jauh mendahului gerak sasaran: 0 / 0,3 / 0,55 / 0,75 menurut mode.

| Senjata | Jarak disukai | Paling jauh | Ciri |
| :--- | :--- | :--- | :--- |
| Skeleton d1–d2, busur silang | 22–32 | 45 | cepat, isi ulang ±2,7 dtk |
| Fog Captain, arbalest | 26–36 | 50 | paling jauh & sakit, bidikan 1,2 dtk |
| Drowned, harpun & trisula | 16–25 | 30–32 | dilempar, melengkung |
| Pirate d1, flintlock | 14–22 | 28 | cepat & sering |
| Pirate d2, blunderbuss | 8–14 | 18 | 6 peluru menyebar |
| Pirate d3, sepasang flintlock | 12–20 | 26 | 2 tembakan beruntun |

**Acuan:** desain di atas tetap (ditegaskan user 2026-12-22). Video [[Ref_AI_Knight_Combat]] hanya dilihat untuk rasa gerak & efeknya, bukan untuk mengubah aturan atau angkanya.

**Kode:** `game/Server/Squad/`: `Score`, `Targeting`, `Formation` (hitungan murni), `Footing` (tempat aman: lantai setinggi kaki, tidak terhalang), `Facing` (menghadap sasaran sambil bergeser), `init` (garis depan & state), `Team` (satu otak untuk Crew AI + guard), `Duty` (jatah & state, dipakai melee dan penembak), `Shooters` (skor & tempat penembak). Tembakan: `Enemies/Shooter` (siklus senjata) + `Enemies/Projectiles` (peluru), garis pandang `World/Sight`, gambar `Client/Enemies/EnemyShots`. Dipakai `Enemies/LandBrain` (`sense` → `squad:Step` → `think`) dan `CrewAi/Duel` (Crew AI & guard).

**Beda dari rancangan:** gerbang belum dibatasi 4 pemukul; Crew AI & guard belum memakai jatah penembak (Flintlock-nya tetap aturan lama).

**Lolos bila:** 1 lawan 6 tidak pernah melewati batas penyerang; yang tertekan benar-benar diganti; 2 pemain lawan 6 terbagi ke keduanya; tidak ada AI yang jatuh ke laut saat mundur; server tetap ringan dengan 38 musuh ([[World_and_Enemies]] 2).

### 4.24 Pertempuran Havenbrook & Kapal Sekutu (C24)
- **Rumus & angka (sumber tunggal):** [[Distress_Signal]] 3. Isinya: darah tembok → jumlah warga → jumlah guard (3.1), Raiders penjebol tembok & bala bantuan per kapal (3.2), jumlah & sasaran armada (3.3), otak kapal sekutu (3.4).
- **Menyentuh A1, A2, A3, C8:** `LandBrain` mendapat peran `Breach`, `ShipBrain` mendapat daftar sasaran (bukan satu `PlayerHull`), Aggressive Wave ditahan selama pertempuran, dan guard Fortress bertambah 1–5.

---

## 5. Hubungan Antar Algoritma
```text
Mode ──► Peta (A6) ──► Isi pulau (A7) ──► Persediaan kru
  │                                           │
  │                            ┌──────────────┴─────────────┐
  │                            ▼                            ▼
  │                  Waktu aman & undian (A3) ──► Wave (A5) ◄── Kekuatan (A4)
  │                                                         ▲
  └─────────────────────────────────────────────────────────┘

Statistik (B3) ──► Rating & MVP (C2) ──► Hadiah akhir (C3) ◄── Pro-rata (C5)
```

**Aturan supaya tidak saling tabrak *(AI)*:**
1. Satu hal hanya diatur satu algoritma. Contoh: kekuatan wave milik A4, jadi DDA tidak boleh ikut mengubahnya.
2. Penyesuaian dihitung saat sesuatu **muncul**, bukan di tengah pertarungan.
3. Bantuan untuk kru yang lemah lebih kecil di Hard & Extreme.
4. Pembagian tugas antara tiga penolong kru: C18 mengatur **kapan** musuh datang, C1 mengatur **seberapa sakit** serangannya, dan B1 mengatur **isi drop**.
5. Jumlah penyerang dan jeda antar serangan milik C23. DDA (C1) hanya boleh mengubah damage musuh darat, bukan jedanya.

## 6. Yang Perlu Diputuskan User
1. Bobot rating dan cara memilih MVP (4.2).
2. Apa saja yang boleh diubah DDA (4.1).
3. Seberapa besar stok kru memengaruhi isi drop di tiap mode (3.1).
4. Jenis bonus Friendship Buff (4.4).

**Urutan pengerjaan yang disarankan *(AI)*:** Final Siege (C9) → statistik per sesi (B3) → rating & MVP (C2) → hadiah akhir (C3). Bantuan sesi pertama (C20) dan pengatur tempo (C18) bisa dikerjakan setelah itu, karena paling terasa di awal permainan. DDA (C1) paling akhir, karena perlu data dari permainan yang angkanya sudah seimbang.

## 7. GDD vs Keputusan Terbaru
Bagian GDD yang sudah diganti keputusan user yang lebih baru. Kode dan vault mengikuti kolom kanan.

| Hal | GDD (docx) | Yang berlaku |
| :--- | :--- | :--- |
| Pemicu Aggressive Wave | Random event | Waktu aman, lalu undian acak (A3) |
| Sasaran Aggressive Wave | Hanya kapal pemain | Kapal pemain dan Fortress |
| Bagian hull yang rusak | Acak | Bagian yang terkena tembakan, lalu merembet |
| HP kapal | Tidak harus lebih besar dari jumlah HP bagian (contoh 900 dan 6 × 150) | Wajib lebih besar (1200 dan 900) |
| Kabut | 2 jenis | 4 tipe |
| Resource | 3 jenis, amunisi digabung | 4 jenis; Bullet dan Cannonball terpisah |
| Skala jumlah pemain pada tool | Hanya peluang tier tinggi, jumlah tool tetap | Peluang drop tool naik linear (3.2); tier menurut urutan pulau yang dikunjungi (3.4) |

Stok Crew AI bergilir (C12) dan Black Pearl Chest (C13) tidak ada di GDD; keduanya ide user yang lebih baru.
