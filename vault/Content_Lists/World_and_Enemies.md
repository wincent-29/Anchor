# Content List: World, Islands, Events, Enemies & Modes

> [!NOTE]
> **Status:** Planned; daftar pulau sudah berisi ide terpilih (2026-12-22), sisanya template.  
> **Mau menambah isi?** Formulir & alurnya di [[Content_Workflow]].  
> Terkait: [[00_Start_Here]] | [[Map_and_Exploration]] | [[Entities_and_AI]] | [[Core_Loop_and_Progression]] | [[Config_Design]]

## 1. Daftar Mode Permainan
| Mode | Fase Tema | Total Layer (Total Hex) | Kuota `[I]` / `[~]` per Layer | Global Timer | Syarat Unlock | Multiplier Reward | Status |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **Easy** | Pirate Murni | **3** (19 hex) | L2 `3/3`, L3 `6/6` | **35 menit** *(AI)* | Default | TBD | `[ ] Draft` |
| **Medium** | Pirate Murni | **3** (19 hex) | L2 `4/2`, L3 `8/4` | **45 menit** *(AI)* | TBD | TBD | `[ ] Draft` |
| **Hard** | Pirate Murni (Gate) | **4** (37 hex) | L2 `4/2`, L3 `7/5`, L4 `10/8` | **60 menit** *(AI)* | TBD | Menang 1x -> `UnlockedLateGame` | `[ ] Draft` |
| **Extreme** | Ekspansi Fantasi | **4** (37 hex) | L2 `4/2`, L3 `8/4`, L4 `11/7` | **70 menit** *(AI)* | `UnlockedLateGame = true` | TBD | `[ ] Draft` |

## 2. Daftar Pulau per Klasifikasi
> **Dipilih user 2026-12-22:** 6 Tipe 1 (diundi), 6 Tipe 2 (3 pilihan user + 3 diundi), 4 Tipe 3. Semua rincian di bawah *(AI)* sampai dinilai user. Belum ada layout, model, atau kodenya; langkah berikutnya [[Content_Workflow]] 2.4.
> **Aturan Kumulatif:** tipe lebih tinggi punya area, resource, treasure, dan musuh lebih besar.

**Cara baca tabel isi**
- **Container** = Barrel / Crate / pohon buah. **Tool** = jumlah yang muncul (titik yang disiapkan); 1 titik selalu dipakai Treasure Map. **X** = titik galian.
- Semua angka untuk **1 pemain**. Tambahan tool & musuh menurut ukuran kru tetap dari `CrewScalingConfig`.
- Jumlah musuh sudah termasuk penjaga Beacon. Jenis musuhnya di bagian 4; **Kapten** = musuh jenis itu dengan HP 2×, satu per pulau.
- Jumlah musuh ini lebih banyak dari `IslandContentConfig` sekarang (1–3 / 2–4 / 4–6), jadi Config ikut diubah saat pulaunya dipasang.

### 2.0 Kunci Beacon (arahan user 2026-12-22)
Syarat menyalakan Beacon **harus masuk akal**: ada alasan fisik kenapa monolith belum bisa dinyalakan. Setelah kuncinya terbuka, Beacon dinyalakan seperti biasa (tahan `E`).

| Kunci | Alasan fisik | Dipakai di |
| :--- | :--- | :--- |
| **Guarded** | Musuh berjaga di monolith. Kalahkan semuanya | Semua Tipe 1 |
| **Missing Gem** *(AI: nama)* | Batu inti monolith hilang. Temukan **Beacon Gem**, bawa, lalu pasang. Dibawa seperti Treasure, jadi tangan penuh | Tipe 2, Tipe 3 |
| **Blocked Path** | Monolith terlihat, tetapi jalannya tertutup. Buka lewat quest | Tipe 2, Tipe 3 |

- **Tipe 1 selalu pertarungan saja.** Tipe 2 = pertarungan + paling banyak satu syarat tambahan. Tipe 3 = dibuka lewat beberapa babak cerita.
- *(AI)* Beacon Gem yang jatuh ke laut atau ditinggal pembawanya kembali ke tempat asalnya, supaya pulau tidak pernah buntu.

### Pulau Tipe 1 (Kecil: Fokus Resource)
Tidak ada guard di Tipe 1.

| ID Prefab | Nama | Suasana · Landmark | Kunci Beacon | Ciri khas | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `T1_Palms` | **Three Palms** | Tropis Cerah · 3 palem raksasa | Guarded: 3 Skeleton berjaga, 2 lagi bangkit dari pasir saat didekati | X selalu di bawah salah satu palem; bayangan palem menunjuk yang benar | `[ ] Draft` |
| `T1_CrabRock` | **Crab Rock** | Karang Kapur · batu mirip kepiting | Guarded: kepiting bersarang di sekeliling monolith | Kepiting bersembunyi di pasir, terlihat dari gelembungnya | `[ ] Draft` |
| `T1_MossyHollow` | **Mossy Hollow** | Hutan Berkabut · batang pohon raksasa berongga | Guarded: Raider berkemah di monolith | Batang berongga = jalan memutar untuk menyergap dari belakang | `[ ] Draft` |
| `T1_GullsPerch` | **Gull's Perch** | Tebing Dingin · pilar penuh sarang camar | Guarded: monolith di puncak, 2 penembak di jalur naik | Camar beterbangan bila ada musuh di dekatnya | `[ ] Draft` |
| `T1_OldCampsite` | **Old Campsite** | Hutan Berkabut · tenda kru yang hilang | Guarded: monolith tampak kosong, penyergap keluar saat disentuh | Buku harian kru memberi petunjuk letak X | `[ ] Draft` |
| `T1_PowderRock` | **Powder Rock** | Ngarai Kering · tumpukan barrel mesiu | Guarded: Raider menjaga mesiu di sekitar monolith | Barrel mesiu merah bisa ditembak untuk melukai musuh; ledakannya tidak merusak monolith | `[ ] Draft` |

| Nama | Container | Tool (titik) | X | Musuh | NPC |
| :--- | :--- | :---: | :---: | :--- | :---: |
| **Three Palms** | 3 / 2 / 3 = 8 | 0–2 (5) | 1–2 | 5 Skeleton | – |
| **Crab Rock** | 3 / 3 / 1 = 7 | 0–2 (5) | 1 | 3 Giant Crab | – |
| **Mossy Hollow** | 3 / 2 / 2 = 7 | 0–2 (5) | 1 | 3 Raider, 1 Raider Gunner | – |
| **Gull's Perch** | 2 / 4 / 0 = 6 | 0–2 (5) | 1 | 2 Raider, 2 Raider Gunner | – |
| **Old Campsite** | 3 / 4 / 1 = 8 | 0–2 (5) | 1–2 | 4 Raider, 1 Raider Brute | – |
| **Powder Rock** | 6 / 3 / 0 = 9 (lebih banyak Cannonball) | 0–2 (5) | 1 | 3 Raider, 2 Raider Gunner | – |

### Pulau Tipe 2 (Quest & Bangunan Man-Made)
Selalu ada **1 guard** untuk Fortress ([[Entities_and_AI]] 1.2).

| ID Prefab | Nama | Suasana · Landmark | Quest & Kunci Beacon | Guard | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `T2_Outpost` | **Raider Outpost** | Ngarai Kering · menara kayu | **Blocked Path:** monolith di halaman markas yang gerbangnya terkunci; kuncinya dibawa Kapten. Lonceng alarm yang sempat berbunyi memanggil 3 Raider tambahan, jadi menyelinap ada untungnya | **Selamatkan:** tahanan di kurungan | `[ ] Draft` |
| `T2_SunkenRuins` | **Sunken Ruins** | Hutan Berkabut · gerbang batu miring | **Missing Gem:** Gem ada di balik pintu batu. Putar 3 patung sesuai petunjuk di lantai, lalu bawa Gem ke monolith | **Interact:** penjelajah yang terkurung di balik pintu itu | `[ ] Draft` |
| `T2_Harbor` | **Abandoned Harbor** | Tropis Cerah · derek pelabuhan | **Missing Gem:** Harbormaster diserang. (1) Kalahkan musuh di sekitarnya. (2) Ia minta derek diperbaiki: 15 Wood. (3) Derek mengangkat peti karam **berisi Gem**, dan suaranya memancing 3 musuh terakhir. (4) Bawa Gem ke monolith | **Quest:** Harbormaster ikut setelah derek jalan | `[ ] Draft` |
| `T2_Lighthouse` | **Lighthouse Point** | Tebing Dingin · mercusuar mati | **Blocked Path:** monolith di pilar laut, hanya terhubung jembatan dari puncak mercusuar. Naik lantai demi lantai, bebaskan penjaga mercusuar, ia menurunkan jembatan. **Opsional:** bawa minyak ke lampu → kapal musuh terlihat di peta 5 menit | **Selamatkan:** penjaga mercusuar | `[ ] Draft` |
| `T2_SmugglersDen` | **Smuggler's Den** | Karang Kapur · rumah di mulut gua | **Blocked Path:** monolith di dasar lubang gua yang terbuka ke langit. Masuk lewat pintu rahasia di rumah **atau** gua laut | **Interact:** mantan penyelundup; memberi petunjuk pintu rahasia, lalu ikut setelah Beacon menyala | `[ ] Draft` |
| `T2_ShipbreakerYard` | **Shipbreaker Yard** | Tebing Dingin · kapal setengah dibongkar | **Blocked Path:** lambung kapal bekas menutupi monolith. Kumpulkan 3 bagian mesin derek yang dijaga musuh, lalu tarik lambungnya | **Selamatkan:** tukang kapal yang ditawan | `[ ] Draft` |

| Nama | Container | Tool (titik) | X | Musuh | NPC lain |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **Raider Outpost** | 5 / 5 / 1 = 11 | 0–3 (8) | 1–2 | 5 Raider, 3 Raider Gunner, 1 Kapten Brute (+3 Raider bila alarm) | – |
| **Sunken Ruins** | 4 / 4 / 3 = 11 | 0–3 (8) | 1–2 | 6 Skeleton, 1 Skeleton Captain | – |
| **Abandoned Harbor** | 4 / 6 / 2 = 12 | 0–3 (8) | 1–2 | 7 Raider, 3 Raider Gunner | – |
| **Lighthouse Point** | 4 / 5 / 0 = 9 | 0–3 (8) | 1 | 4 Raider, 3 Raider Gunner, 1 Raider Brute | – |
| **Smuggler's Den** | 5 / 8 / 0 = 13 | 0–3 (8) | 1–2 | 5 Raider, 2 Raider Gunner, 1 Raider Brute | – |
| **Shipbreaker Yard** | 5 / 7 / 0 = 12 | 0–3 (8) | 1–2 | 5 Raider, 2 Raider Gunner, 2 Raider Brute | – |

### Pulau Tipe 3 (Cerita / Event Besar, Berdiri Sendiri)
**Tipe 3 bukan berarti Chained Island** (keputusan user 2026-12-22). Empat pulau ini ceritanya selesai di satu pulau. Selalu ada **2 guard**.

| ID Prefab | Nama | Suasana · Landmark | Alur & Kunci Beacon | Guard | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `T3_Village` | **Village Under Siege** | Tropis Cerah · balai desa | **Blocked Path:** monolith di halaman balai yang dikunci warga. (1) Usir perusuh di pasar. (2) Pasang 4 barikade, 5 Wood per barikade. (3) Tahan 3 gelombang dari pantai; gelombang terakhir dipimpin Kapten. (4) Kepala desa membuka halaman | **Quest:** 2 warga ikut setelah desa aman | `[ ] Draft` |
| `T3_Temple` | **Forgotten Temple** | Hutan Berkabut · kuil bertingkat | **Blocked Path:** monolith di atap kuil. (1) Cari 3 kunci batu di 3 ruang. (2) Lewati lorong jebakan. (3) Kalahkan penjaga, tangga ke atap terbuka. (4) Setelah Beacon menyala, ruang bawah runtuh: keluar lewat perosotan batu dalam 90 detik. Terlambat = dipindah ke pantai, tanpa hukuman lain | **Selamatkan:** 2 penjelajah di ruang jebakan | `[ ] Draft` |
| `T3_PrisonRock` | **Prison Rock** | Tebing Dingin · penjara di tebing | **Blocked Path:** monolith di halaman dalam; kuncinya dibawa kepala penjara. (1) Ambil kunci sel. (2) Bebaskan 4 tahanan, mereka ikut bertarung. (3) Kalahkan kepala penjara bersama-sama | **Selamatkan:** 2 dari 4 tahanan ikut, sisanya pulang | `[ ] Draft` |
| `T3_KingsTomb` | **Pirate King's Tomb** | Karang Kapur · makam berbentuk kapal | **Missing Gem:** (1) Rebut 3 potongan peta dari Skeleton. (2) Susun peta, buka 3 ruang. (3) Ambil Gem dari singgasana: pengawal raja bangkit. (4) Bawa Gem keluar ke monolith di geladak makam | **Quest + Selamatkan:** peneliti di kemah (minta peta disusun) dan asistennya yang terkurung | `[ ] Draft` |

| Nama | Container | Tool (titik) | X | Musuh | NPC lain |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **Village Under Siege** | 6 / 6 / 5 = 17 | 1–4 (10) | 2–3 | 6 di pasar, lalu 3 / 4 / 5 per gelombang (Raider, 1 dari 4 Gunner) + 1 Kapten Brute = 19 | Kepala desa, 4 warga; boleh ada Merchant |
| **Forgotten Temple** | 5 / 6 / 4 = 15 | 1–4 (10) | 2 | 10 Skeleton, 2 Skeleton Captain, 1 Kapten Skeleton Captain = 13 | – ; boleh ada Merchant |
| **Prison Rock** | 6 / 8 / 0 = 14 | 1–4 (10) | 1–2 | 8 Raider, 4 Raider Gunner, 2 Raider Brute, 1 Kapten Brute = 15 | 2 tahanan lain; tanpa Merchant |
| **Pirate King's Tomb** | 5 / 8 / 2 = 15 | 1–4 (10) | 3 | 11 Skeleton, 3 Skeleton Captain, 1 Kapten Skeleton Captain = 15 | – ; boleh ada Merchant |

### Chained Island (Maksimal 1 Cerita per Sesi)
> **Aturan (keputusan user 2026-12-22):** satu cerita = **satu paket pulau yang tidak bisa dipisah**. Pulaunya tidak pernah muncul sendiri dan tidak masuk undian pulau biasa. Ceritanya ditentukan paling awal saat peta dibuat, sebelum tipe pulau lain diundi. **Kerangkanya sudah ada di kode (greybox)**, misi dan ceritanya belum.
>
> *(AI)* Aturan main:
> - Urutannya selalu dari layer dalam ke luar, dan Beacon tiap pulau hanya butuh barang dari pulau **sebelumnya**. Jadi cerita tidak pernah meminta kru ke layer yang masih terkunci.
> - Pulau berikutnya boleh didatangi lebih dulu untuk diambil isinya, tetapi pintu ceritanya tertutup dan memberi petunjuk harus ke mana.
> - **Barang cerita** milik seluruh kru, tidak bisa dijual atau hilang; tercatat di `Tracked Quest`.
> - **Hadiah akhir** hanya di pulau terakhir. Guard: Tipe 2 = 1, Tipe 3 = 2, Tipe 1 = 0.

#### `BrokenCompass`: The Broken Compass (`1 → 3 → 2`)
*Kompas raksasa milik penjelajah terkenal terpecah. Rakit lagi, lalu ikuti arahnya ke ruang hartanya.*

| | **1. Needle Rock** (`C1_NeedleRock`, Tipe 1) | **2. Star Observatory** (`C1_StarObservatory`, Tipe 3) | **3. The Last Bearing** (`C1_LastBearing`, Tipe 2) |
| :--- | :--- | :--- | :--- |
| **Suasana · Landmark** | Tebing Dingin · pilar setajam jarum | Tebing Dingin · observatorium berkubah | Karang Kapur · pintu bundar raksasa di tebing |
| **Yang terjadi** | Navigator terdampar dikepung Skeleton | Jarum membuka pintu. Putar 3 cakram bintang di 3 menara sambil melawan Raider yang mengincar tempat ini | Kompas membuka ruang harta. Saat keluar, Raider sudah menunggu |
| **Kunci Beacon** | Guarded | Blocked Path: atap kubah terbuka setelah 3 cakram benar | Missing Gem: Gem ada di ruang harta |
| **Butuh → Dapat** | – → **Compass Needle** | Compass Needle → **Star Compass** (menandai pulau 3) | Star Compass → hadiah akhir |
| **Container** | 3 / 3 / 1 = 7 | 6 / 8 / 2 = 16 | 4 / 6 / 1 = 11 |
| **Tool (titik) · X** | 0–2 (5) · 1 | 1–4 (10) · 2 | 1–3 (8) · 2 |
| **Musuh** | 5 Skeleton | 9 Raider, 4 Gunner, 1 Kapten Brute | 5 Raider, 3 Gunner, 1 Brute |
| **NPC** | Navigator (memberi quest) | 2 guard: ahli bintang & muridnya (Selamatkan) | 1 guard: Navigator menyusul dan ikut (Quest) |

**Hadiah akhir:** 1 Royal Chest + 1 tool pasti.

#### `LostConvoy`: The Lost Convoy (`1 → 2 → 3`)
*Rombongan kapal dagang hilang. Telusuri jejaknya sampai ke benteng yang menahan awaknya.*

| | **1. Wreck Shoals** (`C2_WreckShoals`, Tipe 1) | **2. Salvage Camp** (`C2_SalvageCamp`, Tipe 2) | **3. Blackmast Hold** (`C2_BlackmastHold`, Tipe 3) |
| :--- | :--- | :--- | :--- |
| **Suasana · Landmark** | Karang Kapur · 3 bangkai kapal | Ngarai Kering · gunungan muatan curian | Vulkanik · benteng bertiang hitam |
| **Yang terjadi** | Pelaut selamat bersembunyi dari kepiting. Ia menitipkan cap rombongan | Tunjukkan cap: tawanan percaya dan membuka pintu belakang kamp | Kibarkan bendera curian, gerbang laut terbuka. Bebaskan awak, rusak 3 mortir, lawan komandan |
| **Kunci Beacon** | Guarded | Blocked Path: monolith di dalam kamp berpagar | Blocked Path: halaman dalam terbuka setelah komandan kalah |
| **Butuh → Dapat** | – → **Convoy Seal** | Convoy Seal → **Blackmast Flag** | Blackmast Flag → hadiah akhir |
| **Container** | 4 / 4 / 0 = 8 | 4 / 9 / 0 = 13 | 7 / 10 / 0 = 17 |
| **Tool (titik) · X** | 0–2 (5) · 1 | 0–3 (8) · 1 | 2–4 (10) · 2 |
| **Musuh** | 3 Giant Crab | 5 Raider, 2 Gunner, 1 Brute | 9 Raider, 4 Gunner, 2 Brute, 1 Kapten Brute |
| **NPC** | Pelaut selamat (memberi quest) | 1 guard: tawanan (Selamatkan) | 2 guard: awak rombongan (Selamatkan) |

**Hadiah akhir:** 1 Royal Chest + muatan rombongan (banyak Wood & Cannonball).

#### `RivalCaptain`: The Rival Captain (`2 → 1 → 3`)
*Kapten saingan selalu selangkah di depan. Kejar, lolos dari jebakannya, lalu tantang ia duel.*

| | **1. Trader's Rest** (`C3_TradersRest`, Tipe 2) | **2. Decoy Isle** (`C3_DecoyIsle`, Tipe 1) | **3. Crimson Bay** (`C3_CrimsonBay`, Tipe 3) |
| :--- | :--- | :--- | :--- |
| **Suasana · Landmark** | Tropis Cerah · pasar dermaga | Hutan Berkabut · peti emas palsu di altar | Ngarai Kering · kapal saingan di teluk merah |
| **Yang terjadi** | Pasar sedang dirampok. Kalahkan perampok sebelum mereka membawa Gem kabur | Peta menunjuk ke sini, ternyata jebakan. Kalahkan penyergap | Kunci membuka gerbang teluk. Bebaskan pedagang, naik ke kapal saingan, duel dengan kaptennya |
| **Kunci Beacon** | Missing Gem: dijatuhkan perampok pembawanya | Guarded | Blocked Path: monolith di balik gerbang yang dibuka setelah duel |
| **Butuh → Dapat** | – → **Rival's Chart** | Rival's Chart (menandai X asli) → **Bay Key** | Bay Key → hadiah akhir |
| **Container** | 5 / 5 / 2 = 12 | 2 / 3 / 1 = 6 | 6 / 9 / 1 = 16 |
| **Tool (titik) · X** | 0–3 (8) · 1 | 0–2 (5) · 1 | 1–4 (10) · 3 |
| **Musuh** | 6 Raider, 3 Gunner | 3 Raider, 1 Gunner, 1 Brute | 9 Raider, 4 Gunner, 1 Brute, 1 Kapten (Rival Captain) |
| **NPC** | 1 guard: penjaga pasar (Interact setelah aman) | – | 2 guard: 1 pedagang (Selamatkan) dan **Rival Captain yang menyerah lalu ikut** (Quest) |

**Hadiah akhir:** 1 Royal Chest + isi kapal saingan (1 tool pasti).

### Final Island (Layer Terluar — Terkunci Sampai Semua Pulau Selesai)
| ID Prefab | Nama Final Island | Penjaga (Vessel/Darat) | Hadiah | Mode | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TBD` | — | Banyak Vessel | Tools Tier Tinggi (tanpa buff kru; Beacon-nya melemahkan boss & armadanya) | Semua / Per Mode | `[ ] Draft` |

### Cadangan Ide (belum dipilih)
- **Tipe 1:** Hidden Cove, Broken Reef, Driftwood Bay, Echo Cave, Dusty Bluff, Cinder Rock, Tidepool Flats, Lone Lookout, Orchard Isle.
- **Tipe 2:** Sawmill Isle, Stone Quarry, Windmill Farm, Ash Foundry.
- **Tipe 3:** Volcano Refuge, Two Banners Canyon, Hidden Armada.

> Kuota pulau disetujui user (2026-12-18) dan sama dengan `ModesConfig`. Global Timer diserahkan ke AI: mode yang lebih sulit dan berlayer lebih banyak diberi waktu lebih panjang. Angkanya sudah di `ModesConfig.GlobalTimerMinutes`; timernya sendiri dibuat bersama Final Siege.

## 3. Daftar Event Lautan
| ID | Nama Event | Jenis | Kondisi Trigger | Efek / Ancaman | Reward / Drop | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `AggressiveWave` | **Aggressive Wave** | Combat Kapal | Acak setelah waktu aman 7/7/5/5 menit + **semua player dekat kapal** ([[Entities_and_AI]] 2.1) | 1–6 Raider Sloop menyerang kapal pemain & Fortress | Gold + puing per kapal; Treasure belum | `[/] Greybox` |
| `TBD` | *(Contoh GDD: Badai)* | Cuaca | Acak saat berlayar | TBD | — | `[ ] Draft` |
| `TBD` | *(Contoh GDD: Kabut Tebal)* | Cuaca | Acak saat berlayar | TBD | — | `[ ] Draft` |
| `TBD` | *(Contoh GDD: Kraken)* | Monster Laut | Acak saat berlayar | TBD | TBD | `[ ] Draft` |

## 4. Daftar Musuh & Vessel
| ID | Nama | Kategori (`Roaming` / `Wave` / `Final Siege` / `Boss`) | Tipe (`Darat` / `Vessel`) | Fase Tema | Base HP / Damage | Drop | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `Skeleton` | Skeleton | Roaming | Darat | Pirate | 60 HP / 12 damage *(AI)* | 10 Gold untuk kru; 50% menjatuhkan Bullet/Food *(AI)* | `[/] Greybox` |
| `SkeletonCaptain` | Skeleton Captain *(AI)* | Roaming | Darat | Pirate | 220 HP / 20 damage *(AI)* | Gold lebih besar; pasti menjatuhkan resource | `[ ] Draft` |
| `Raider` | Raider *(AI)*: bajak laut berpedang | Roaming | Darat | Pirate | 70 HP / 12 damage *(AI)* | Seperti Skeleton | `[ ] Draft` |
| `RaiderGunner` | Raider Gunner *(AI)*: menembak dari jauh, lemah dari dekat | Roaming | Darat | Pirate | 50 HP / 14 damage *(AI)* | Lebih sering Bullet | `[ ] Draft` |
| `RaiderBrute` | Raider Brute *(AI)*: besar & lambat, ancang-ancang panjang | Roaming | Darat | Pirate | 200 HP / 25 damage *(AI)* | Gold lebih besar | `[ ] Draft` |
| `GiantCrab` | Giant Crab *(AI)*: cangkang keras di depan, lemah dari samping & setelah menyerang | Roaming | Darat | Pirate | 120 HP / 15 damage *(AI)* | Food | `[ ] Draft` |
| `PirateSloop` | Pirate Sloop | Roaming | Vessel | Pirate | 300 HP / 35 damage per peluru *(AI)* | 60 Gold untuk kru + puing berisi Wood, Cannonball, Bullet *(AI)* | `[/] Greybox` |
| `RaiderSloop` | Raider Sloop | Wave | Vessel | Pirate | 300 HP (×0,6–1,4) / 35 damage per peluru *(AI)* | 90 Gold untuk kru + puing seperti Pirate Sloop *(AI)* | `[/] Greybox` |
| `TBD` | *(Contoh GDD: Final Boss)* | Final Siege | Boss | Pirate / Fantasy | TBD | Win Condition | `[ ] Draft` |
