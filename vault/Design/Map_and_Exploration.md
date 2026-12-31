# Map & Exploration

> [!NOTE]
> **Status:** In Progress — Map Generator hex, Beacon placeholder, & 4 tipe kabut sudah ada di `code/src/`; isi pulau dari titik spawn, Treasure, dan map penuh sudah greybox (2026-12-13). Sinematik layer terbuka (3.1), misi pulau, prefab final, UI map final, Mission Panel, & Random Events masih Planned.  
> Terkait: [[00_Start_Here]] | [[Core_Loop_and_Progression]] | [[Ship_and_Fortress]] | [[Entities_and_AI]] | [[World_and_Enemies]]

## 1. Struktur Grid Hexagonal (Pointy-Top)
- Dunia lautan berbentuk grid **hexagonal pointy-top** tersusun dalam cincin konsentris dari pusat keluar.
- **Tipe Sel Grid:** `[F]` Fortress | `[I]` Pulau | `[~]` Lautan Kosong.
- **Jumlah Sel per Layer:**
  - **Layer 1 (Pusat):** `1` grid (selalu Fortress `[F]`).
  - **Layer 2:** `6` grid mengelilingi Layer 1 (contoh: 4 pulau, 2 kosong).
  - **Layer 3:** `12` grid mengelilingi Layer 2 (contoh: 6 pulau, 6 kosong).
  - **Layer `N` (`N ≥ 2`):** `6 × (N - 1)` grid per cincin.

```text
Struktur Layer (3 Layer):        Contoh Hasil Generate:
      [3]   [3]   [3]                  [I]   [I]   [~]
   [3]   [2]   [2]   [3]            [~]   [I]   [I]   [I]
[3]   [2]   [1]   [2]   [3]      [I]   [~]   [F]   [I]   [~]
   [3]   [2]   [2]   [3]            [~]   [I]   [~]   [~]
      [3]   [3]   [3]                  [I]   [~]   [I]
```

## 2. Algoritma Map Generation
1. Tentukan total jumlah layer berdasarkan **Game Mode** yang dipilih ([[World_and_Enemies]]): **Easy = 3 Layer**, **Medium = 3 Layer**, **Hard = 4 Layer**, **Extreme = 4 Layer**.
2. Tentukan kuota `[I]` (pulau) dan `[~]` (lautan kosong) per layer sesuai Game Mode, lalu acak posisinya dalam cincin masing-masing.
3. **Smart Prefab Placement:** Isi setiap grid `[I]` dari daftar prefab pulau secara terkontrol — hindari menempatkan prefab pulau yang identik bersebelahan dan tetap acak tetapi merata. Tipe pulau **tidak** lagi tergantung layer (keputusan user 2026-12-22); layer luar tetap lebih sulit lewat jumlah dan HP musuh.

### 2.1 Detail Algoritma Implementasi *(AI)*
- **Koordinat:** axial `(q, r)` pointy-top (`GameShared/HexGrid`). Layer `N` = cincin berjarak `N - 1`. Dunia: `x = R·√3·(q + r/2)`, `z = R·1.5·r`, dengan `R = Config.World.Map.HexRadius = 960` stud (peta 4 layer ≈ 12.000 stud; 3× lebih jauh sejak 2026-12-19, keputusan user).
- **Seed deterministik:** server membuat 1 seed per sesi (`Workspace.MapSeed`; `Map.DebugSeed` untuk mengulang peta). Generator (`GameServer/Map/MapGenerator`) hanya menghasilkan **data** lalu `WorldService` membangun Instance-nya.
- **Final Island dulu:** dipilih acak di layer terluar; 2 tetangga cincinnya dipaksa `[~]` (ruang vessel penjaga). Final ikut dihitung di kuota layer terluar.
- **Penempatan pulau menyebar:** sel dipilih satu per satu dengan bobot `1 / (1 + tetanggaPulau × 1.6)` (tetangga dari layer dalam dihitung setengah) agar pulau tidak bergerombol di satu sisi.
- **Tipe pulau (keputusan user 2026-12-22):** T1 50% / T2 30% / T3 20%, **sama di semua layer**. Tidak berlaku untuk Final Island dan pulau Chained Island.
- **Chained Island (keputusan user 2026-12-22):** maksimal 1 cerita per peta, **ditentukan sebelum** tipe pulau lain diundi. Satu cerita = paket pulau khusus dengan tipe tetap (misal `1→3→2`) yang tidak pernah muncul sendiri. **Layer tiap pulau tetap menurut ceritanya**; pulau yang layernya tidak ada di mode itu dilewati (user 2026-12-27). Data: `WorldConfig.Map.Chain.Stories`; ditandai Attribute `ChainId` & `ChainIndex`.
- **Smart Prefab:** prefab yang sama dengan tetangga dicoret, lalu dipilih yang paling jarang dipakai. Pusat pulau digeser acak di dalam sel (tetap aman dari tepi sel) + rotasi acak agar tidak kaku.

### 2.2 Standar Visual Pulau, Terrain & Vegetasi
- Bentuk 3 lapis (`Shoreline`, `CliffTerrain`, `TopSurface`), komposisi 70/20/10, landmark, vegetasi, dan bangunan: ikuti **[[World_Art_Rules]]**.
- **Suasana berbeda per pulau (keputusan user 2026-12-13):** tiap pulau punya satu tema (contoh: Tropis Cerah, Hutan Berkabut) yang menentukan bahan, vegetasi, kabut, dan cahayanya; tidak semuanya tropis. Daftar tema di [[World_Art_Rules]] bagian 3. *(Belum ada di kode.)*
- **Bangunan pulau (keputusan user 2026-12-13):** semua bisa dimasuki; interior lengkap hanya untuk bangunan berfungsi, sisanya kecil dan sederhana. Atap tidak bisa dinaiki kecuali lewat jalur yang dibuat. Detail: [[World_Art_Rules]] bagian 5.

## 3. Sistem 4 Tipe Kabut & Progresi Layer
**Keputusan user 2026-12-13 (greybox).** Contoh: kru sedang membersihkan Layer 2.

| Tipe | Lokasi | Tampilan & kondisi hilang |
| :--- | :--- | :--- |
| **3 — Border** | Layer yang masih terkunci (Layer 3 ke atas) | Dinding tebal = batas keras (*world border* ala *99 Nights in the Forest*). Dari jauh tertutup penuh; dari dekat pulaunya hanya siluet sangat samar. Terbuka setelah semua Beacon di layer sebelumnya menyala. |
| **2 — Pulau** | Sekeliling pulau yang Beacon-nya belum menyala, di layer terbuka | Dari luar tebal, di dalam lebih tipis supaya musuh dan loot terlihat. Terdorong keluar oleh gelombang cahaya lalu hilang setelah Beacon menyala. |
| **1 — Laut** | Seluruh layer yang sedang dijelajahi | Tipis, supaya laut terasa luas. Bening di sekitar Beacon yang menyala. |
| **0 — Bening** | Layer 1 dan layer yang sudah selesai | Tanpa kabut. |

- **Alur Progresi:**
  1. Mulai di Layer 1 -> siapkan Fort & nyalakan **Fort Beacon** -> membuka Layer 2.
  2. Jelajahi semua pulau di Layer `N` & nyalakan seluruh Beacon -> Layer `N` jadi tipe 0, Layer `N + 1` berubah dari tipe 3 ke tipe 1, dan pulau-pulaunya tipe 2.
- **Musuh per layer (keputusan user 2026-12-13, greybox):** musuh darat & kapal musuh di layer terkunci belum ada sama sekali di dunia. Mereka baru dibuat bertahap saat layernya terbuka ([[Entities_and_AI]] bagian 2).
- **Kamera tidak menembus kabut (keputusan user 2026-12-18, greybox):** semua kamera (jalan, kemudi, meriam) berhenti sebelum dinding tipe 3 dan kubah tipe 2, jadi pemain tidak bisa mengintip. Kamera kemudi & meriam tetap setinggi biasa, hanya bergeser mendekat. Di dalam kubah, kamera bebas. Kode: `game/Client/Fog/FogCamera`, angka `Config.World.Fog.Camera`.
- **Implementasi *(AI)*** (semua angka di `Config.World.Fog`):
  - **Batas keras** ada di simulasi kapal (Server Authority): bila haluan menuju sel layer terkunci, komponen kecepatan keluar dibuang (kapal berhenti / meluncur menyusuri batas); bila lambung sudah di dalamnya, kapal didorong pelan ke pusat + toast peringatan untuk juru mudi.
  - **Visual di klien:** tipe 3 & 2 = dinding dan kubah berlapis (`game/Client/Fog/`) + gumpalan `ParticleEmitter`; tipe 1, 0, dan bagian dalam pulau = `Lighting.Atmosphere` (`FogController`). Kubah larut saat pemain mendekat supaya kapal yang bersandar tidak terpotong tepinya.
  - Final Island: Beacon-nya baru bisa dinyalakan setelah **semua** Beacon lain menyala (`Workspace.FinalUnlocked`).

### 3.1 Sinematik Layer Terbuka (Planned, belum dibuat)
**Keputusan user 2026-12-13:** konsep disetujui, pengerjaannya ditunda. Sekarang kabut berganti sendiri ±5 detik tanpa mengambil alih kamera.
- **Pemicu:** Beacon terakhir di layer `N` menyala.
- **Aturan:** kamera **semua** pemain diambil alih ±6 detik. Selama itu musuh dibekukan, pemain dan kapal kebal, dan UI disembunyikan.
- **Urutan (contoh Layer 2 → 3):**
  1. *(AI)* Kamera naik dari Beacon yang baru menyala sampai seluruh layer terlihat (±1,5 detik).
  2. Kabut Layer 2 menyusut sampai tipe 0, termasuk kubah pulau terakhir (±2 detik).
  3. Kamera menghadap border: kabut Layer 3 menipis dari tipe 3 ke tipe 1; pulaunya tetap tipe 2 (±2 detik).
  4. *(AI)* Tulisan `New Waters Discovered`, lalu kamera kembali mulus ke pemain (±0,5 detik).
- Musuh Layer 3 dibuat bertahap selama sinematik, jadi tidak terasa *lag* saat pemain mulai berlayar.
- *(AI)* **Yang perlu disiapkan:** server mengirim satu event dengan waktu mulai bersama supaya semua pemain melihat hal yang sama; kebal dan bekunya musuh diatur server dan selalu dilepas lewat batas waktu, walaupun klien bermasalah; kapal direm selama sinematik; area yang disorot diminta dulu lewat `RequestStreamAroundAsync`; pemain yang baru masuk atau sedang mati langsung melihat hasil akhirnya. Lama transisi kabut sudah tersedia di `TransitionSeconds`.

## 4. Klasifikasi Pulau & Aturan Kumulatif
- **Isi Dasar Pulau:**
  - **Wajib ada:** Container resource (Wood, Food, Cannonball, Bullet), **1 Treasure Map tersembunyi**, & musuh darat.
  - **Wajib di Tipe 2 ke atas (keputusan user 2026-12-22):** [[Entities_and_AI|Fortress Garrison NPC]] (guard), minimal 1. Tipe 2: 1 guard = tanpa quest, lebih dari 1 = semuanya lewat quest; Tipe 3 selalu quest (user 2026-12-24). *(AI)* Tipe 2 paling banyak 2, Tipe 3 = 2.
  - **Opsional/Acak:** Tools (di *fixed spawn spots* yang bisa zonk atau berisi tool acak; tier-nya menurut urutan pulau, bagian 4.2), Treasure, dan musuh laut (vessel).
- **Aturan Kumulatif (Wajib):** Pulau dengan tipe/angka lebih tinggi **harus** memiliki area, resource, treasure, musuh, dan peluang spawn lebih besar **serta** mewarisi mekanik/gimmick dari tipe pulau di bawahnya.

| Klasifikasi | Karakteristik Utama |
| :--- | :--- |
| **Lautan Kosong `[~]`** | Area perairan terbuka untuk navigasi, musuh roaming, dan Random Events. |
| **Pulau Tipe 1** | Pulau kecil fokus resource; tools jarang, treasure minimal. |
| **Pulau Tipe 2** | Memiliki quest untuk hadiah resource/treasure/tools dan/atau struktur bangunan *man-made*. |
| **Pulau Tipe 3** | Event/cerita lebih panjang & seru (contoh: membantu peradaban yang sedang diserang). **Berdiri sendiri**; tidak otomatis bagian dari Chained Island (keputusan user 2026-12-22). |
| **Chained Island** | Satu cerita melintasi beberapa pulau (**maksimal 1 per sesi**). Pulaunya khusus untuk cerita itu dan **tidak bisa berdiri sendiri**. Urutan bebas (misal `1→3→2`) asalkan memuat minimal satu Tipe 3. Cerita pertama: [[Distress_Signal]]. |
| **Final Island** | Di layer terluar; **terkunci** sampai seluruh pulau lain dijelajahi. Dijaga banyak musuh vessel. Tujuan: mengambil tools tier tertinggi, serta menyalakan Beacon yang **melemahkan boss Final Siege & armadanya** dan membuka opsi memanggil Final Siege (bagian 5). |

### 4.1 Pembagian Isi Pulau (keputusan user 2026-12-13)
1. **Titik spawn ditentukan lebih dulu** saat membuat prefab pulau: titik tool, titik container, titik tanda X, dan titik musuh darat *(AI)*. *(AI)* Prefab Tipe 3 juga punya titik merchant.
2. **Jumlahnya diundi berbobot** per pulau: berapa container, berapa tool, berapa X, berapa musuh. Bobotnya bergeser supaya tingkat kesulitan terasa dinamis.
3. **Isinya dibagi acak** ke titik-titik itu. **Treasure Map diperlakukan seperti tool** dan memakai titik yang sama; titik yang tidak terisi = zonk.
- *(AI)* Penggeser bobot: layer luar dan mode mudah condong ke jumlah banyak; pulau sebelumnya pelit membuat pulau berikutnya lebih murah hati; container sedikit membuat tool & X di pulau itu condong banyak.
- *(AI)* Setiap pulau tetap punya tepat 1 Treasure Map, yang membuka semua X di pulau itu: Tipe 1 = 1–2, Tipe 2 = 2–3, Tipe 3 = 3–5 (keputusan user 2026-12-22: Tipe 2 lebih dari 1, Tipe 3 lebih dari 2; belum di Config).
- *(AI)* Isi saat ini: **Flintlock** (keputusan user), lalu Cutlass dan Shovel mulai T2 (T1-nya bawaan pemain), dengan bobot di `ToolLoot`.
- **Jumlah tool ikut jumlah pemain (keputusan user 2026-12-22):** `rata-rata pulau × (1 + 0,5 × (pemain − 1))`. *(AI)* Bila titik tool habis, satu titik boleh dipakai dua tool berjajar.
- **Mengatur jumlah & peluang:** `IslandContentConfig`. **Mengatur letak:** `IslandLayoutsConfig`, paling mudah lewat panel DEV bagian `SPAWN POINTS`. Prefab 3D final bisa memakai Attachment `ToolSpot`, `ContainerSpot`, `MarkSpot`, `MerchantSpot`, `EnemySpot`.

### 4.2 Tier Tool Menurut Urutan Pulau (keputusan user 2026-12-15, sudah jalan)
Peluang tier tool dibagi menurut **urutan pulau yang dikunjungi kru**, bukan layer. Pulau pertama yang didatangi = nomor 1.

| Tahap | Porsi pulau | Contoh 15 pulau | Tier 1 | Tier 2 | Tier 3 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Awal** | 40% | 1–6 | 72% | 28% | – |
| **Tengah** | 40% | 7–12 | 20% | 80% | – |
| **Akhir** | 20% | 13–15 | – | 100% | – |
| **Final Island** | – | Selalu terakhir | – | 45% | 55% |

- **Legendary (tier 3) dihapus dari undian pulau biasa (keputusan user 2026-12-24).** Sumbernya quest pulau Tipe 3 (belum ada kodenya) dan Final Island. Bobot T1 & T2 tidak diubah, jadi persentasenya naik sebanding. User berencana merombak tier senjata lagi.

- Porsi tahap akhir dicatat 20% (bukan 10%), supaya jumlahnya 100% dan cocok dengan contoh 6 + 6 + 3.
- Fortress tidak dihitung. Final Island selalu menjadi pulau terakhir dan punya bobot sendiri.
- **Pembulatan *(AI)*:** batas tahap = 40% dan 80% dari jumlah pulau, dibulatkan ke terdekat. Dengan kuota pulau sekarang:

  | Mode | Jumlah pulau | Awal / Tengah / Akhir |
  | :--- | :---: | :---: |
  | Easy | 9 | 4 / 3 / 2 |
  | Medium | 12 | 5 / 5 / 2 |
  | Hard | 21 | 8 / 9 / 4 |
  | Extreme | 23 | 9 / 9 / 5 |

- *(AI)* Nomor pulau dikunci saat kru pertama kali mendekatinya, lalu tier tool-nya diundi saat itu juga. Kembali ke pulau lama atau kru yang berpencar tidak mengubah nomor yang sudah dikunci.
- *(AI)* Urutannya: undi tier dulu, baru jenis tool yang tier dasarnya sama atau lebih rendah; yang tier dasarnya sama 3x lebih sering. Ukuran kru tidak mengubah tier, supaya persentase di atas tetap pasti.
- Tier 4 tidak pernah ditemukan ([[Systems_and_UX]] 1.1).
- *(AI)* Pulau dihitung dikunjungi saat pemain berjarak 60 stud dari tepinya; tool-nya baru muncul saat itu. Angka: `IslandContentConfig.ToolDrops`.

### 4.3 Ship Component di Pulau (keputusan user 2026-12-15, Planned)
- Component bisa ditemukan di sepanjang pulau, selain Treasure dan tool. Cara kerja dan pemasangannya: [[Ship_and_Fortress]] bagian 5.2.
- *(AI)* Memakai titik spawn tool yang masih kosong, paling banyak 1 per pulau. Peluang awal: Tipe 1 15%, Tipe 2 35%, Tipe 3 60%, Final Island pasti 1.

## 5. Beacon, Panel Misi Pulau & Hex Map UI
- **Beacon Pulau:** Penanda progres; menyala setelah requirement pulau selesai (bervariasi dari membersihkan musuh hingga mengalahkan armada). *(AI)* Sementara requirement = tahan `ProximityPrompt` 3 detik (divalidasi server: layer terbuka, jarak, status) sampai misi pulau dibuat.
- **Syarat Beacon harus masuk akal (keputusan user 2026-12-22):** harus ada alasan fisik kenapa monolith belum bisa dinyalakan; misi yang tidak berhubungan (misal sekadar memperbaiki pelabuhan) bukan syarat.
  - **Tipe 1:** selalu pertarungan. **Tipe 2:** selalu pertarungan + satu misi (`Broken Monolith`, `Missing Gem`, atau `Flame Carrier`; user 2026-12-24). **Tipe 3:** Beacon lebih sulit dicapai dan baru terbuka lewat quest.
  - Daftar kunci & musuh misi yang muncul dari kabut: [[World_and_Enemies]] 2.0.
- **Bentuk Beacon (keputusan user 2026-12-19):** monolith menara suar dari balok batu polos, tanpa ukiran atau hiasan. Magis hanya saat menyala: celah antar balok bercahaya, api biru kehijauan, pilar cahaya ke langit, dan gelombang yang mendorong kabut keluar. Ini pengecualian dari tema Pirate Murni; musuh, kapal, & bangunan tetap mengikuti tema.
  - *(AI)* Warna batu bisa mengikuti tema pulau; Final Island 1,3× lebih besar dan apinya ungu. Angka: `BeaconConfig`.
- **Beacon Final Island (keputusan user 2026-12-15, Planned):** menyalakannya **melemahkan boss di Final Siege** sekaligus **membuka opsi bagi kru untuk memanggil Final Siege sendiri** (`Summon Siege` *(AI)*) tanpa menunggu Global Timer habis (keputusan user 2026-12-18). Menyalakan Beacon tidak langsung memulai Final Siege.
  - Salah satu syaratnya: **semua Beacon lain sudah menyala**. Syarat ini sudah ada di kode (`Workspace.FinalUnlocked`); efek ke boss belum. Untuk sekarang hanya itu syaratnya (keputusan user 2026-12-18).
  - **Efek (keputusan user 2026-12-18):** boss dan armada kapal boss melemah, HP dan damage-nya turun. Kru **tidak** mendapat buff apa pun (tidak ada "buff akhir" terpisah). *(AI)* Angka awal: HP −20%, damage −20%. Bila Global Timer habis sebelum Beacon ini menyala, boss dan armadanya datang dengan kekuatan penuh.
- **Mission Panel Kontekstual:** UI panel kecil hanya menampilkan misi pulau yang **sedang dipijak** pemain. Otomatis tertutup saat pemain meninggalkan pulau (anti-overwhelm).
- **Hex Map UI:** Menampilkan peta dalam format grid segi-6 lengkap dengan status kabut, pulau yang sudah/belum menyala Beacon-nya, serta posisi kapal/pemain saat ini.

- **Treasure Map & tanda X (ide user 2026-12-13):**
  - **Setiap pulau** menyembunyikan **satu item Treasure Map** (Fortress tidak). Mengambilnya menambah **tanda X** di map dan minimap; titik X digali dengan **Shovel**.
  - *(AI)* X berada di pulau yang sama dan berlaku untuk **seluruh kru**, sehingga peta tidak hilang kalau pengambilnya keluar. X tidak bisa digali sebelum petanya ditemukan.
  - Item peta muncul di salah satu **titik spawn tool** (keputusan user, bagian 4.1), dengan kilau tipis sebagai petunjuk *(AI)*. *(AI)* Di minimap, X di luar jangkauan menempel di tepi sebagai penunjuk arah.
  - *(AI)* Galian Shovel T1 butuh 5 kali, lalu muncul satu **Treasure**.
- **Treasure = benda fisik ala *Sea of Thieves* (keputusan user 2026-12-13):**
  - Bukan sumber resource. Peti diangkat, dibawa, lalu diletakkan (dilas agar tidak bergerak). **Tidak bisa ditumpuk** (keputusan user 2026-12-31). Selama dibawa, bayangan peti menunjukkan titik jatuhnya: **hijau** = bisa ditaruh, **merah** = ada peti lain. *(AI)* Merah juga bila tidak ada pijakan; peti yang jatuh paksa (pembawa tumbang / duduk) bergeser ke tempat kosong terdekat; berlaku juga untuk barang quest.
  - Peti menjadi **milik kru** (otomatis masuk daftar harta) dalam dua kondisi: **sedang dipegang** pemain atau **diletakkan di kapal** (keputusan user 2026-12-13). *(AI)* Diletakkan di darat = keluar lagi dari daftar. Penjualan lewat panel Merchant: [[Ship_and_Fortress]] bagian 5.
  - Nilai **Gold tetap** per jenis. Angka awal *(AI)*: Old Chest 100, Sailor's Chest 200, Captain's Chest 350, Royal Chest 700, Legendary Chest 1200 (`Config.Treasure`). Tier petinya bisa naik menurut ukuran kru ([[Dynamic_Algorithms]] 3.2).
  - *(AI)* Membawa peti memperlambat jalan 30% dan tool tidak bisa dipakai. Duduk di kemudi menaruh peti otomatis. Pembawa mati atau keluar saat di laut: peti kembali ke letak aman terakhirnya. Kapal tenggelam: peti di dek mengapung di lokasi tenggelam (keputusan user 2026-12-15, Planned), lihat [[Ship_and_Fortress]] bagian 3.
- **Black Pearl Chest (ide user 2026-12-13, Planned; nama *(AI)*):**
  - Chest yang **sangat langka**, maksimal **1 per sesi**. Berbeda dari Treasure biasa: isinya **Black Pearl**, bukan Gold.
  - Jumlahnya bervariasi, **5–50 Black Pearl**.
  - **Tidak dibagi rata.** Setiap pemain di sesi mendapat jumlah penuh. Contoh: isi 10 = semua pemain masing-masing mendapat 10.
  - **Pemain yang masuk setelah chest digali tidak mendapat apa-apa** (keputusan user 2026-12-18), supaya tidak ada yang keluar-masuk sesi demi Black Pearl.
  - *(AI)* **Peluang:** 5% per sesi, diundi sekali saat peta dibuat. Isinya condong ke angka kecil (5–15: 70%, 16–30: 25%, 31–50: 5%).
  - *(AI)* **Letak:** menggantikan Treasure di tanda X salah satu pulau Layer 2 ke atas (bukan Final Island). Kru tetap harus menemukan Treasure Map pulau itu lalu menggali; galiannya berkilau ungu supaya terasa istimewa. Black Pearl langsung masuk ke profil semua kru yang ada di sesi saat chest digali (tidak perlu dibawa atau dijual), jadi tidak bisa hilang.
  - Server Boost dibatalkan user (2026-12-18).
- **Sea Chart (keputusan user 2026-12-28):** peta memenuhi layar, legenda & keterangan tanda kecil di pojok. Bisa digeser dan di-zoom sampai detail pulau terlihat; batas zoom mengikuti piksel layar. *(AI)* Nama pulau muncul saat didekati.
- **Minimap *(AI)*:** lingkaran kecil di kanan atas, utara selalu di atas. Di pulau / Fortress dan tidak di kapal, minimap zoom dekat otomatis supaya layout pulaunya terbaca (user 2026-12-31; angka: `GameHudConfig.Minimap.Land`). Map penuh dibuka lewat minimap atau tombol `M`. Pulau di layer terkunci dan Final Island yang belum terbuka tidak ditampilkan.

## 6. Event di Lautan
- Terjadi dinamis selama pelayaran antar pulau agar lautan tidak pernah sepenuhnya aman:
  - **Cuaca & Lingkungan:** Kabut Tebal, Badai.
  - **Ancaman Laut:** Monster Laut (contoh: Kraken).
  - **Aggressive Wave (keputusan user 2026-12-19):** kapal musuh mencegat kru secara acak setelah waktu aman habis. Pemicu dan kekuatan: [[Entities_and_AI]] bagian 2.1.
- Daftar lengkap event direncanakan di [[World_and_Enemies]].
