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
> **Dipilih user 2026-12-22:** 6 Tipe 1 (diundi), 6 Tipe 2 (3 pilihan user + 3 diundi), 4 Tipe 3. Semua rincian di bawah *(AI)* sampai dinilai user. Three Palms selesai; pulau lain belum punya layout atau model, langkahnya [[Island_SOP]] 4.
> **Aturan Kumulatif:** tipe lebih tinggi punya area, resource, treasure, dan musuh lebih besar.

**Cara baca tabel isi**
- **Barrel / Crate / Pohon buah** = jumlah per jenis, **Total** = jumlahnya. Tiga jenis ini wadah resource; barrel ditebalkan supaya mudah di-buff atau di-nerf. **Tool** = jumlah yang muncul (titik yang disiapkan); 1 titik selalu dipakai Treasure Map. **X** = titik galian.
- Semua angka untuk **1 pemain**. Tambahan tool & musuh menurut ukuran kru tetap dari `CrewScalingConfig`.
- **Musuh:** jumlah totalnya keputusan user 2026-12-22 (sudah 2× usulan awal, termasuk penjaga Beacon); jenisnya mengikuti **faksi pulau** (keputusan user 2026-12-23, bagian 4.1). Pembagian spesies & role *(AI, 2026-12-24)*: **M** = melee, **R** = ranged (sekitar 17–40%). Ranged ditaruh di tempat tinggi atau di belakang, supaya pemain punya alasan mendekat.
- **Subspesies tidak ditulis per pulau:** mengikuti layer tempat pulaunya muncul (bagian 4.4), jadi pulau yang sama lebih berat di layer luar. **Kapten** dan pemimpin lain = selalu subspesies sulit di semua layer, ditandai, dan sudah dihitung di M.
- *(AI)* Musuh sebanyak ini muncul per kelompok saat kru mendekat, tidak sekaligus, supaya tetap adil untuk solo dan ringan di HP.
- **Galian (keputusan user 2026-12-22):** Tipe 2 selalu lebih dari 1, Tipe 3 selalu lebih dari 2. Peluang *(AI)*:

| Tipe | 1 X | 2 X | 3 X | 4 X | 5 X |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 1 | 80% | 20% | – | – | – |
| 2 | – | 65% | 35% | – | – |
| 3 | – | – | 60% | 30% | 10% |
| Final *(AI, supaya tidak kalah dari Tipe 3)* | – | – | – | 60% | 40% |

- Jumlah musuh & galian di game masih angka lama (`IslandContentConfig`).

### Jumlah Barrel: Rancangan vs Game (permintaan user 2026-12-24)
Tabel pulau di bawah = **rancangan** per pulau, bahan untuk buff / nerf. **Di game belum per pulau:** jumlah container diundi menurut tipe, lalu tiap container diundi jenisnya (Barrel 4 : Crate 4 : Pohon buah 2).

| Tipe | Container di game (rata-rata) | Barrel di game (rata-rata) | Barrel di rancangan |
| :--- | :---: | :---: | :---: |
| 1 | 5–9 (7) | ±2,8 | 2–3 |
| 2 | 9–13 (11) | ±4,4 | 4–5 |
| 3 | 13–19 (16) | ±6,4 | 5–6 |
| Final | 18–22 (20) | ±8 | belum dirancang |

- Untuk 1 pemain, sebelum pengaruh `Bias` & ukuran kru. Angkanya di `IslandContentConfig`: `Types.<Tipe>.Containers`, `ContainerKinds`, dan `LootMultiplier` (isi tiap container).
- Tabel ini hanya pulau biasa; `LostConvoy` 4 / 4 / 7 barrel. Barrel per pulau yang pasti butuh kode kecil di `IslandPlanner` (belum ada).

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
| `T1_Palms` | **Three Palms** | Tropis Cerah · 3 palem raksasa | Guarded: 2 Marauder + 3 Pirate di Beacon, 2 Pirate bersembunyi di Hidden Cove (jumlah: user 2026-12-24) | X selalu di bawah salah satu palem; bayangan palem menunjuk yang benar | `[/]` Denah & model baru, terbuka dari semua arah (2026-12-24), menunggu penilaian user |
| `T1_AmberMeadow` | **Amber Meadow** *(AI: nama; dulu Crab Rock, ganti nama sesuai tema: user 2026-12-24)* | **Birch Meadow** (user 2026-12-24) · batu mirip kepiting | Guarded: Drowned mengepung monolith | Drowned bersembunyi di pasir basah, terlihat dari gelembungnya | `[/]` Model terpasang (2026-12-24, terbuka dari semua arah), menunggu penilaian user |
| `T1_MossyHollow` | **Mossy Hollow** | **Bog** (user 2026-12-24; model terpasang masih Hutan Berkabut) · batang pohon raksasa berongga | Guarded: Skeleton bangkit dari sela akar di sekitar monolith | Batang berongga = jalan memutar untuk menyergap dari belakang | `[/]` Denah & model baru, terbuka dari semua arah (2026-12-24), menunggu penilaian user |
| `T1_MistyPines` | **Misty Pines** *(AI: nama; dulu Gull's Perch, ganti nama sesuai tema: user 2026-12-24)* | **Pine Forest** (user 2026-12-24) · pilar penuh sarang camar | Guarded: monolith di puncak, jalur naiknya dijaga | Camar beterbangan bila ada Pirate di dekatnya; penembaknya di langkan | `[/]` Model terpasang (2026-12-24, terbuka dari semua arah), menunggu penilaian user |
| `T1_OldCampsite` | **Old Campsite** | Hutan Berkabut · kemah kru yang hilang, tenda besar di bukit | Guarded: monolith tampak kosong, Pirate menyergap dari balik tenda & batu *(AI, faksi: user 2026-12-24)* | Buku harian kru memberi petunjuk letak X | `[/]` Denah & model baru, terbuka dari semua arah (2026-12-24), menunggu penilaian user |
| `T1_VerdantGorge` | **Verdant Gorge** *(AI: nama; pengganti Powder Rock, user 2026-12-24)* | Ngarai Hijau · dinding tebing pucat bercelah, berhutan | Guarded: Drowned mengepung monolith di tengah lembah sungai (faksi: user) | Sungai bercabang mengitari Beacon. Mesiu dihapus (user 2026-12-24) | `[/]` Denah & model baru, terbuka dari semua arah (2026-12-24), menunggu penilaian user |

| Nama | Barrel | Crate | Pohon buah | Total | Tool (titik) | X | Musuh | NPC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :---: |
| **Three Palms** | **3** | 2 | 3 | 8 | 0–2 (5) | 1–2 | **7** Raiders: 5 Pirate + 2 Marauder (user), semua M | – |
| **Amber Meadow** | **3** | 3 | 1 | 7 | 0–2 (5) | 1–2 | **6** Drowned: 5 M, 1 R | – |
| **Mossy Hollow** | **3** | 2 | 2 | 7 | 0–2 (5) | 1–2 | **8** Skeleton: 6 M, 2 R | – |
| **Misty Pines** | **2** | 4 | 0 | 6 | 0–2 (5) | 1–2 | **8** Pirate: 5 M, 3 R | – |
| **Old Campsite** | **3** | 4 | 1 | 8 | 0–2 (5) | 1–2 | **7** Raiders: 6 Pirate + 1 Marauder (user 2026-12-24) | – |
| **Verdant Gorge** | **3** | 3 | 1 | 7 *(AI)* | 0–2 (5) | 1–2 | **6** The Fog: 4 Drowned + 2 Barnacled Drowned (user 2026-12-24) | – |

### Pulau Tipe 2 (Quest & Bangunan Man-Made)
Selalu ada **1 guard** untuk Fortress ([[Entities_and_AI]] 1.2).

| ID Prefab | Nama | Suasana · Landmark | Quest & Kunci Beacon | Guard | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `T2_Outpost` | **Raider Outpost** | **Tema belum dipilih** (bekas Ngarai Kering; usulan Redwood Forest *(AI)*) · menara kayu | **Blocked Path:** monolith di halaman markas yang gerbangnya terkunci; kuncinya dibawa Kapten. Saat bertarung, satu Pirate lari ke lonceng *(AI)*: kalahkan sebelum sampai, atau 6 Pirate tambahan datang | **Selamatkan:** tahanan di kurungan | `[ ] Draft` |
| `T2_SunkenRuins` | **Sunken Ruins** | Hutan Berkabut · gerbang batu miring | **Missing Gem:** Gem ada di balik pintu batu. Putar 3 patung sesuai petunjuk di lantai, lalu bawa Gem ke monolith | **Interact:** penjelajah yang terkurung di balik pintu itu | `[ ] Draft` |
| `T2_Harbor` | **Abandoned Harbor** | Tropis Cerah · derek pelabuhan | **Missing Gem:** Harbormaster dikepung Drowned dari dermaga. (1) Kalahkan musuh di sekitarnya. (2) Ia minta derek diperbaiki: 15 Wood. (3) Derek mengangkat peti karam **berisi Gem**, dan suaranya memancing 6 Drowned terakhir dari air. (4) Bawa Gem ke monolith | **Quest:** Harbormaster ikut setelah derek jalan | `[ ] Draft` |
| `T2_Lighthouse` | **Lighthouse Point** | **Tema belum dipilih** (bekas Tebing Dingin) · mercusuar mati | **Blocked Path:** monolith di pilar laut, hanya terhubung jembatan dari puncak mercusuar. Naik lantai demi lantai melawan Skeleton, bebaskan penjaga mercusuar yang terkurung di puncak, ia menurunkan jembatan. **Opsional:** bawa minyak ke lampu → kapal musuh terlihat di peta 5 menit | **Selamatkan:** penjaga mercusuar | `[ ] Draft` |
| `T2_SmugglersDen` | **Smuggler's Den** | **Tema belum dipilih** (bekas Karang Kapur) · rumah di mulut gua | **Blocked Path:** monolith di dasar lubang gua yang terbuka ke langit. Masuk lewat pintu rahasia di rumah **atau** gua laut | **Interact:** mantan penyelundup; memberi petunjuk pintu rahasia, lalu ikut setelah Beacon menyala | `[ ] Draft` |
| `T2_ShipbreakerYard` | **Shipbreaker Yard** | **Tema belum dipilih** (bekas Tebing Dingin) · kapal setengah dibongkar | **Blocked Path:** lambung kapal bekas menutupi monolith. Kumpulkan 3 bagian mesin derek yang dijaga musuh, lalu tarik lambungnya | **Selamatkan:** tukang kapal yang ditawan | `[ ] Draft` |

| Nama | Barrel | Crate | Pohon buah | Total | Tool (titik) | X | Musuh | NPC lain |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **Raider Outpost** | **5** | 5 | 1 | 11 | 0–3 (8) | 2–3 | **18** Pirate: 12 M (termasuk Kapten), 6 R. Alarm: +6 (4 M, 2 R) | – |
| **Sunken Ruins** | **4** | 4 | 3 | 11 | 0–3 (8) | 2–3 | **14**: 8 Skeleton (6 M, 2 R) di reruntuhan, 6 Drowned (5 M, 1 R) di bagian yang terendam | – |
| **Abandoned Harbor** | **4** | 6 | 2 | 12 | 0–3 (8) | 2–3 | **20**: 14 Drowned (10 M, 4 R) di dermaga & air, 6 Skeleton (4 M, 2 R) di gudang | – |
| **Lighthouse Point** | **4** | 5 | 0 | 9 | 0–3 (8) | 2–3 | **16**: 10 Skeleton (7 M, 3 R) di dalam mercusuar, 6 Drowned (5 M, 1 R) di pantai | – |
| **Smuggler's Den** | **5** | 8 | 0 | 13 | 0–3 (8) | 2–3 | **16** Pirate: 11 M, 5 R | – |
| **Shipbreaker Yard** | **5** | 7 | 0 | 12 | 0–3 (8) | 2–3 | **18** Pirate: 12 M, 6 R | – |

#### Alur Tipe 2 *(AI, 2026-12-24, menunggu penilaian user)*
Aturannya di [[Island_SOP]] 6. Jumlah musuh sama dengan tabel di atas, hanya dibagi per kelompok. Tiap pulau bentuknya berbeda.

| Pulau | Ide utama · Bentuk | Kenal | Uji | Puncak | Lega |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Raider Outpost** | Lonceng memanggil bantuan · **pusat** | Pos luar: 3 M, satu lari ke lonceng kecil (bantuan hanya datang di Puncak) | Kurungan tahanan: 4 M, 2 R | Lapangan di depan gerbang: Kapten + 4 M, 4 R. Pelari tidak dihentikan = 6 lagi dari arah berlawanan | Gerbang terbuka, halaman Beacon sunyi |
| **Sunken Ruins** | Petunjuk di lantai memberi arah patung · **lingkar** | Patung 1 di sebelah petunjuknya: 3 Skeleton M | Patung 2 di genangan: 3 M, 1 R Drowned. Patung 3 di atas: 3 M, 2 R Skeleton | Gem diangkat: 2 Drowned M bangkit di jalan pulang saat tangan penuh | Gem dipasang |
| **Abandoned Harbor** | Musuh datang dari air, gelembung = tanda · **tepi air** | Ujung dermaga: 3 Drowned M | Harbormaster terkepung: 3 M, 2 R Drowned. Gudang berisi Wood untuk derek: 4 M, 2 R Skeleton | Derek berbunyi: 4 M, 2 R Drowned naik dari dua sisi | Bawa Gem lewat dermaga yang sudah aman |
| **Lighthouse Point** | Selalu naik, laut makin luas · **mendaki** | Pantai: 3 Drowned M | Kaki tebing: 2 M, 1 R Drowned. Dua tingkat berikutnya: 3 M, lalu 2 M, 1 R Skeleton | Puncak mercusuar: 2 M, 2 R Skeleton | Jembatan turun, Beacon, lalu lompat ke laut |
| **Smuggler's Den** | Dua jalan masuk, satu lubang · **dua jalan** | Teras rumah: 3 M | Lorong rahasia: 3 M, 1 R **atau** gua laut: 2 M, 2 R | Dasar gua: 3 M, 2 R. Terlihat dari bibir lubang; boleh langsung terjun | Tali naik ke bibir lubang |
| **Shipbreaker Yard** | Derek mengubah bentuk pulau · **tiga titik** | Bagian mesin 1: 3 M, 1 R | Bagian 2: 3 M, 1 R. Bagian 3: 3 M, 2 R | Lambung kapal terangkat dan membuka ruang baru: 3 M, 2 R | Lambung yang tergantung jadi jalan pintas ke pantai |

- **Lighthouse Point:** sebagian "lantai" sebaiknya berupa teras tebing di luar, hanya puncaknya di dalam mercusuar. Ruang bundar sempit bertumpuk buruk untuk kamera HP, dan musuh sekarang melihat menembus lantai.
- **Raider Outpost** bertema Ngarai Kering, padahal pulau tanpa vegetasi dihindari dulu (user 2026-12-24). Usulan: Redwood Forest. `Salvage Camp` (`LostConvoy`) punya masalah yang sama.
- **Tipe 3:** tiap babak = satu kartu alur kecil, dan pemain melewati tempat pusat yang sama berulang kali dalam keadaan yang sudah berubah.

### Pulau Tipe 3 (Cerita / Event Besar, Berdiri Sendiri)
**Tipe 3 bukan berarti Chained Island** (keputusan user 2026-12-22). Empat pulau ini ceritanya selesai di satu pulau. Selalu ada **2 guard**.

| ID Prefab | Nama | Suasana · Landmark | Alur & Kunci Beacon | Guard | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `T3_Village` | **Village Under Siege** | Tropis Cerah · balai desa | **Blocked Path:** monolith di halaman balai yang dikunci warga. (1) Usir Pirate dari pasar. (2) Pasang 4 barikade, 5 Wood per barikade. (3) Tahan 3 gelombang dari pantai; gelombang terakhir dipimpin Kapten. (4) Kepala desa membuka halaman | **Quest:** 2 warga ikut setelah desa aman | `[ ] Draft` |
| `T3_Temple` | **Forgotten Temple** | Hutan Berkabut · kuil bertingkat | **Blocked Path:** monolith di atap kuil. (1) Cari 3 kunci batu di 3 ruang. (2) Lewati lorong jebakan. (3) Kalahkan Skeleton penjaga kuil, tangga ke atap terbuka. (4) Setelah Beacon menyala, ruang bawah runtuh: keluar lewat perosotan batu dalam 90 detik. Terlambat = dipindah ke pantai, tanpa hukuman lain | **Selamatkan:** 2 penjelajah di ruang jebakan | `[ ] Draft` |
| `T3_PrisonRock` | **Prison Rock** | **Tema belum dipilih** (bekas Tebing Dingin) · penjara di tebing | **Blocked Path:** monolith di halaman dalam; kuncinya dibawa kepala penjara. (1) Ambil kunci sel. (2) Bebaskan 4 tahanan, mereka ikut bertarung. (3) Kalahkan kepala penjara bersama-sama | **Selamatkan:** 2 dari 4 tahanan ikut, sisanya pulang | `[ ] Draft` |
| `T3_KingsTomb` | **Pirate King's Tomb** | **Tema belum dipilih** (bekas Karang Kapur) · makam berbentuk kapal | **Missing Gem:** (1) Rebut 3 potongan peta dari musuh. (2) Susun peta, buka 3 ruang. (3) Ambil Gem dari singgasana: pengawal raja (Skeleton) bangkit. (4) Bawa Gem keluar ke monolith di geladak makam | **Quest + Selamatkan:** peneliti di kemah (minta peta disusun) dan asistennya yang terkurung | `[ ] Draft` |

| Nama | Barrel | Crate | Pohon buah | Total | Tool (titik) | X | Musuh | NPC lain |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **Village Under Siege** | **6** | 6 | 5 | 17 | 1–4 (10) | 3–5 | **38** Pirate: pasar 12 (9 M, 3 R), gelombang 6 (5 M, 1 R) / 8 (6 M, 2 R) / 12 (9 M termasuk Kapten, 3 R) | Kepala desa, 4 warga; boleh ada Merchant |
| **Forgotten Temple** | **5** | 6 | 4 | 15 | 1–4 (10) | 3–5 | **26**: 18 Skeleton (13 M termasuk Kapten, 5 R), 8 Drowned (6 M, 2 R) di ruang bawah yang tergenang | – ; boleh ada Merchant |
| **Prison Rock** | **6** | 8 | 0 | 14 | 1–4 (10) | 3–5 | **30** Pirate: 20 M (termasuk kepala penjara), 10 R | 2 tahanan lain; tanpa Merchant |
| **Pirate King's Tomb** | **5** | 8 | 2 | 15 | 1–4 (10) | 3–5 | **30**: 22 Skeleton (16 M termasuk kepala pengawal, 6 R), 8 Drowned (6 M, 2 R) di ruang yang terendam | – ; boleh ada Merchant |

### Chained Island (Maksimal 1 Cerita per Sesi)
> **Aturan (keputusan user 2026-12-22):** satu cerita = **satu paket pulau yang tidak bisa dipisah**. Pulaunya tidak pernah muncul sendiri dan tidak masuk undian pulau biasa. Ceritanya ditentukan paling awal saat peta dibuat, sebelum tipe pulau lain diundi. **Kerangkanya sudah ada di kode (greybox)**, misi dan ceritanya belum.
>
> **Dipakai dulu: `LostConvoy` (pilihan user 2026-12-22).** Dua cerita lain ada di Cadangan Ide.
>
> *(AI)* Aturan main:
> - Urutannya selalu dari layer dalam ke luar, dan Beacon tiap pulau hanya butuh barang dari pulau **sebelumnya**. Jadi cerita tidak pernah meminta kru ke layer yang masih terkunci.
> - Pulau berikutnya boleh didatangi lebih dulu untuk diambil isinya, tetapi pintu ceritanya tertutup dan memberi petunjuk harus ke mana.
> - **Barang cerita** milik seluruh kru, tidak bisa dijual atau hilang; tercatat di `Tracked Quest`.
> - **Hadiah akhir** hanya di pulau terakhir. Guard: Tipe 2 = 1, Tipe 3 = 2, Tipe 1 = 0.

#### `LostConvoy`: The Lost Convoy (`1 → 2 → 3`)
*Rombongan kapal dagang hilang. Telusuri jejaknya sampai ke benteng yang menahan awaknya.*

| | **1. Wreck Shoals** (`C2_WreckShoals`, Tipe 1) | **2. Salvage Camp** (`C2_SalvageCamp`, Tipe 2) | **3. Blackmast Hold** (`C2_BlackmastHold`, Tipe 3) |
| :--- | :--- | :--- | :--- |
| **Suasana · Landmark** | **Tema belum dipilih** (bekas Karang Kapur) · 3 bangkai kapal | **Tema belum dipilih** (bekas Ngarai Kering) · gunungan muatan curian | Vulkanik · benteng bertiang hitam |
| **Yang terjadi** | Pelaut selamat bersembunyi dari Pirate. Ia menitipkan cap rombongan | Tunjukkan cap: tawanan percaya dan membuka pintu belakang kamp | Kibarkan bendera curian, gerbang laut terbuka. Bebaskan awak, rusak 3 mortir, lawan komandan |
| **Kunci Beacon** | Guarded | Blocked Path: monolith di dalam kamp berpagar | Blocked Path: halaman dalam terbuka setelah komandan kalah |
| **Butuh → Dapat** | – → **Convoy Seal** | Convoy Seal → **Blackmast Flag** | Blackmast Flag → hadiah akhir |
| **Barrel** | **4** | **4** | **7** |
| **Crate** | 4 | 9 | 10 |
| **Pohon buah** | 0 | 0 | 0 |
| **Total container** | 8 | 13 | 17 |
| **Tool (titik) · X** | 0–2 (5) · 1–2 | 0–3 (8) · 2–3 | 2–4 (10) · 3–5 |
| **Musuh** | **6** Pirate: 4 M, 2 R | **16** Pirate: 11 M, 5 R | **32** Pirate: 21 M (termasuk komandan), 11 R |
| **NPC** | Pelaut selamat (memberi quest) | 1 guard: tawanan (Selamatkan) | 2 guard: awak rombongan (Selamatkan) |

**Hadiah akhir:** 1 Royal Chest + muatan rombongan (banyak Wood & Cannonball).

### Final Island (Layer Terluar — Terkunci Sampai Semua Pulau Selesai)
| ID Prefab | Nama Final Island | Penjaga (Vessel/Darat) | Hadiah | Mode | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TBD` | — | The Fog *(AI)*: armada Fog Brigantine & Galleon; Skeleton + Drowned subspesies sedang & sulit di darat | Tools Tier Tinggi (tanpa buff kru; Beacon-nya melemahkan boss & armadanya) | Semua / Per Mode | `[ ] Draft` |

### Cadangan Ide (belum dipilih)
- **Tipe 1:** Hidden Cove, Broken Reef, Driftwood Bay, Echo Cave, Dusty Bluff, Cinder Rock, Tidepool Flats, Lone Lookout, Orchard Isle.
- **Tipe 2:** Sawmill Isle, Stone Quarry, Windmill Farm, Ash Foundry.
- **Tipe 3:** Volcano Refuge, Two Banners Canyon, Hidden Armada.
- **Chained Island** (kerangkanya masih ikut diundi di `WorldConfig.Map.Chain`):
  - `BrokenCompass` `1→3→2`: Needle Rock (dapat jarum kompas) → Star Observatory (jarum membuka pintu, kompas utuh) → The Last Bearing (kompas membuka ruang harta).
  - `RivalCaptain` `2→1→3`: Trader's Rest (dapat peta saingan) → Decoy Isle (jebakan, dapat kunci) → Crimson Bay (duel, kaptennya menyerah dan jadi guard).

> Kuota pulau disetujui user (2026-12-18) dan sama dengan `ModesConfig`. Global Timer diserahkan ke AI: mode yang lebih sulit dan berlayer lebih banyak diberi waktu lebih panjang. Angkanya sudah di `ModesConfig.GlobalTimerMinutes`; timernya sendiri dibuat bersama Final Siege.

## 3. Daftar Event Lautan
| ID | Nama Event | Jenis | Kondisi Trigger | Efek / Ancaman | Reward / Drop | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `AggressiveWave` | **Aggressive Wave** | Combat Kapal | Acak setelah waktu aman 7/7/5/5 menit + **semua player dekat kapal** ([[Entities_and_AI]] 2.1) | 1–6 Raider Sloop menyerang kapal pemain & Fortress | Gold + puing per kapal; Treasure belum | `[/] Greybox` |
| `TBD` | *(Contoh GDD: Badai)* | Cuaca | Acak saat berlayar | TBD | — | `[ ] Draft` |
| `TBD` | *(Contoh GDD: Kabut Tebal)* | Cuaca | Acak saat berlayar | TBD | — | `[ ] Draft` |
| `TBD` | *(Contoh GDD: Kraken)* | Monster Laut | Acak saat berlayar | TBD | TBD | Ditunda sampai setelah rilis |

## 4. Daftar Musuh & Vessel
> **Keputusan user 2026-12-23:** cerita game = memulihkan dunia dari kabut. Musuh utamanya makhluk yang bangkit bersama kabut; bajak laut hanya perampok yang memanfaatkan kekacauan. Susunannya ala Sea of Thieves: **spesies** (gaya bertarung) × **subspesies** (tingkat kesulitan) × **role** (jenis serangan). Musuh darat fokus ke humanoid, musuh laut fokus ke kapal. Hiu, Kraken, dan monster lain **ditunda sampai update setelah rilis**.
>
> Semua angka, senjata, dan nama subspesies *(AI)* sampai formulirnya diisi user.

### 4.1 Faksi
| Faksi | Spesies | Tujuan | Muncul di *(AI)* |
| :--- | :--- | :--- | :--- |
| **The Fog** (musuh utama) | Skeleton, Drowned | Menjaga dunia tetap tertutup kabut | Pulau, laut, **Final Siege** |
| **Raiders** | Pirate | Merampok selagi tatanan belum ditegakkan | Pulau, laut, **Aggressive Wave** |

- **Satu pulau = satu faksi** (keputusan user). Pulau The Fog boleh mencampur Skeleton dan Drowned.
- *(AI)* **Beacon menyala → musuh The Fog di pulau itu tidak muncul lagi**, jadi pemain melihat dunianya pulih.
- *(AI)* Pembagian pulau (jumlah & role tiap pulau: bagian 2):
  - **The Fog:** Amber Meadow, Mossy Hollow, Verdant Gorge, Sunken Ruins, Abandoned Harbor, Lighthouse Point, Forgotten Temple, Pirate King's Tomb, Final Island.
  - **Raiders:** Three Palms, Misty Pines, Old Campsite, Raider Outpost, Smuggler's Den, Shipbreaker Yard, Village Under Siege, Prison Rock, seluruh `LostConvoy`.

### 4.2 Musuh Darat (3 spesies × 3 subspesies × 2 role = 18)
| Spesies | Ciri khas | Mudah (60 HP) | Sedang (110 HP) | Sulit (180 HP) | Melee | Ranged | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Skeleton** | Seimbang, musuh dasar | `Skeleton` | Armored Skeleton | Ancient Skeleton | Pedang berkarat | Musket tua, jarak jauh | `[/] Greybox` (hanya `Skeleton` melee) |
| **Drowned** | Lambat, sulit dipentalkan | Drowned | Barnacled Drowned | Abyssal Drowned | Jangkar, hantaman berat | Lemparan harpun | `[/] Greybox` (melee, mudah & sedang; `BarnacledDrowned` = hijau tua + pelat pucat, 22 damage, 18 Gold *(AI)*) |
| **Pirate** | Cepat, menerjang lalu mundur | Deckhand | Marauder | Corsair | Cutlass | Flintlock sambil bergerak | `[/] Greybox` (melee, mudah & sedang; `Marauder` = merah tua + pelat besi, 14 damage, 18 Gold *(AI)*) |

- **Subspesies harus terbaca dari jauh:** mudah = polos; sedang = zirah sebagian, combo lebih panjang atau isi ulang lebih cepat; sulit = zirah penuh berwarna mencolok + satu serangan khusus.
- **Drowned ramah anak:** kulit kebiruan, rumput laut, teritip, mata menyala; tanpa luka atau darah.
- **Kapten, kepala penjara, komandan, kepala pengawal** = subspesies sulit dengan topi khusus dan HP lebih besar, bukan jenis baru.
- `Skeleton` di game sekarang: 12 damage; drop 10 Gold untuk kru, 50% menjatuhkan Bullet/Food.

### 4.3 Musuh Laut (2 faksi × 3 kelas = 6)
Tiga kelas kapal ini berlaku untuk semua faksi (keputusan user).

| Faksi | Ciri khas | Sloop (300 HP) | Brigantine (600 HP) | Galleon (1.000 HP) | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **The Fog** | Lambat, tebal, berani mendekat | Fog Sloop | Fog Brigantine | Fog Galleon | `[ ] Draft` |
| **Raiders** | Cepat, tipis, menjaga jarak | `PirateSloop` | Pirate Brigantine | Pirate Galleon | `[/] Greybox` (hanya Sloop) |

- HP di atas adalah dasar kelas; faksi menggesernya sedikit.
- **Hanya 3 bentuk hull.** The Fog = layar robek, lumut, lentera biru pucat; Raiders = layar merah tua. Skeleton dan Drowned berbagi kapal.
- `RaiderSloop` (greybox) = Pirate Sloop versi Aggressive Wave, bukan kelas baru: 300 HP (×0,6–1,4), 90 Gold.
- `PirateSloop` di game sekarang: 35 damage per peluru; 60 Gold untuk kru + puing berisi Wood, Cannonball, Bullet.

### 4.4 Kemunculan per Layer *(AI)*
| Layer | Darat | Laut |
| :--- | :--- | :--- |
| 2 | Mudah, sedikit sedang | Sloop |
| 3 | Sedang, sedikit sulit | Sloop, Brigantine |
| 4 | Sedang & sulit | Brigantine, Galleon |

Pengali HP per layer (`EnemiesConfig.LayerHealth`) **dihapus** saat subspesies & kelas kapal terpasang (keputusan user), supaya musuh yang lebih kuat selalu terlihat lebih kuat.

### 4.5 Urutan Pembuatan *(AI)*
> **Ditunda ke sesi lain (user 2026-12-23).** Yang masih kosong: tampilan tiap subspesies, serangan khusus subspesies sulit, dan drop. Tanpa formulir rinci: agen mengusulkan, user menyetujui.

1. Skeleton lengkap (3 subspesies, 2 role) → 2. Pirate + Brigantine → 3. Drowned + kapal The Fog → 4. Galleon.

**Final Boss:** `TBD`, dari The Fog *(AI)*; mengalahkannya = menang.

### 4.6 Ditunda sampai Setelah Rilis
Hiu, Megalodon, Kraken, hewan (kepiting, babi hutan), Siren, Ghost Ship, Leviathan, dan monster fantasi untuk Mode Extreme.
