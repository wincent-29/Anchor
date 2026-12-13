# Map & Exploration

> [!NOTE]
> **Status:** In Progress — Map Generator hex, Beacon placeholder, & 2 kabut sudah ada di `code/src/` (Tahap 2, 2026-12-11); isi pulau dari titik spawn, Treasure, dan map penuh sudah greybox (2026-12-13). Misi pulau, prefab final, UI map final, Mission Panel, & Random Events masih Planned.  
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
3. **Smart Prefab Placement:** Isi setiap grid `[I]` dari daftar prefab pulau secara terkontrol — hindari menempatkan prefab pulau yang identik bersebelahan dan sesuaikan tingkat kesulitan/kualitas dengan nomor layer (makin luar makin bagus & berbahaya).

### 2.1 Detail Algoritma Implementasi *(AI)*
- **Koordinat:** axial `(q, r)` pointy-top (`GameShared/HexGrid`). Layer `N` = cincin berjarak `N - 1`. Dunia: `x = R·√3·(q + r/2)`, `z = R·1.5·r`, dengan `R = Config.World.Map.HexRadius = 320` stud (peta 4 layer ≈ 4000 stud).
- **Seed deterministik:** server membuat 1 seed per sesi (`Workspace.MapSeed`; `Map.DebugSeed` untuk mengulang peta). Generator (`GameServer/Map/MapGenerator`) hanya menghasilkan **data** lalu `WorldService` membangun Instance-nya.
- **Final Island dulu:** dipilih acak di layer terluar; 2 tetangga cincinnya dipaksa `[~]` (ruang vessel penjaga). Final ikut dihitung di kuota layer terluar.
- **Penempatan pulau menyebar:** sel dipilih satu per satu dengan bobot `1 / (1 + tetanggaPulau × 1.6)` (tetangga dari layer dalam dihitung setengah) agar pulau tidak bergerombol di satu sisi.
- **Tipe per layer (bobot):** Layer 2 → T1 75% / T2 25%; Layer 3 → T1 35% / T2 40% / T3 25%; Layer 4 → T1 10% / T2 45% / T3 45%.
- **Chained Island:** 1 rantai berisi 2–3 pulau (urutan acak), dijamin memuat Tipe 3 (bila tidak ada, satu pulau di layer terluar dinaikkan ke Tipe 3). Ditandai Attribute `ChainIndex`.
- **Smart Prefab:** prefab yang sama dengan tetangga dicoret, lalu dipilih yang paling jarang dipakai. Pusat pulau digeser acak di dalam sel (tetap aman dari tepi sel) + rotasi acak agar tidak kaku.

### 2.2 Standar Visual Pulau, Terrain & Vegetasi
- Bentuk 3 lapis (`Shoreline`, `CliffTerrain`, `TopSurface`), komposisi 70/20/10, landmark, vegetasi, dan bangunan: ikuti **[[World_Art_Rules]]**.
- **Suasana berbeda per pulau (keputusan user 2026-12-13):** tiap pulau punya satu tema (contoh: Tropis Cerah, Hutan Berkabut) yang menentukan bahan, vegetasi, kabut, dan cahayanya; tidak semuanya tropis. Daftar tema di [[World_Art_Rules]] bagian 3. *(Belum ada di kode.)*
- **Bangunan pulau (keputusan user 2026-12-13):** semua bisa dimasuki; interior lengkap hanya untuk bangunan berfungsi, sisanya kecil dan sederhana. Atap tidak bisa dinaiki kecuali lewat jalur yang dibuat. Detail: [[World_Art_Rules]] bagian 5.

## 3. Sistem 2 Jenis Kabut & Progresi Layer
| Jenis Kabut | Lokasi | Fungsi & Kondisi Hilang |
| :--- | :--- | :--- |
| **Exploration Fog** (Kabut Jarak Pandang) | Di dalam layer yang sudah terbuka (misal Layer 2 setelah Fort Beacon nyala) | Membatasi jarak pandang agar lautan terasa luas. **Hilang di sekitar pulau** setelah Beacon pulau tersebut dinyalakan. |
| **Boundary Fog** (Kabut Tebal / Border) | Menutupi layer luar yang masih terkunci (misal Layer 3 saat membersihkan Layer 2) | Berfungsi sebagai batas keras (*world border* ala *99 Nights in the Forest*). **Terbuka** setelah seluruh Beacon di layer sebelumnya selesai dinyalakan. |

- **Alur Progresi:**
  1. Mulai di Layer 1 -> siapkan Fort & nyalakan **Fort Beacon** -> membuka Layer 2.
  2. Jelajahi semua pulau di Layer `N` & nyalakan seluruh Beacon -> membuka Boundary Fog ke Layer `N + 1`.
- **Implementasi *(AI)*:**
  - **Boundary Fog** adalah batas keras di simulasi kapal (Server Authority): bila haluan menuju sel layer terkunci, komponen kecepatan keluar dibuang (kapal berhenti / meluncur menyusuri batas); bila lambung sudah di dalamnya, kapal didorong pelan ke pusat. Visual: dinding kabut di setiap sisi sel terbuka yang berbatasan dengan sel terkunci (dibangun ulang saat layer terbuka) + toast peringatan untuk juru mudi.
  - **Exploration Fog** di klien: `Lighting.Atmosphere` menebal di laut yang belum terang; bening di Fort (Layer 1) dan dalam radius `1.1 × R` dari Beacon yang menyala.
  - Final Island: Beacon-nya baru bisa dinyalakan setelah **semua** Beacon lain menyala (`Workspace.FinalUnlocked`).

## 4. Klasifikasi Pulau & Aturan Kumulatif
- **Isi Dasar Pulau:**
  - **Wajib ada:** Container resource (Wood, Food, Cannonball, Bullet), **1 Treasure Map tersembunyi**, & musuh darat.
  - **Opsional/Acak:** Tools (di *fixed spawn spots* yang bisa zonk atau berisi tool acak sesuai tier area), Treasure, musuh laut (vessel), dan [[Entities_and_AI|Fortress Garrison NPC]] untuk diselamatkan.
- **Aturan Kumulatif (Wajib):** Pulau dengan tipe/angka lebih tinggi **harus** memiliki area, resource, treasure, musuh, dan peluang spawn lebih besar **serta** mewarisi mekanik/gimmick dari tipe pulau di bawahnya.

| Klasifikasi | Karakteristik Utama |
| :--- | :--- |
| **Lautan Kosong `[~]`** | Area perairan terbuka untuk navigasi, musuh roaming, dan Random Events. |
| **Pulau Tipe 1** | Pulau kecil fokus resource; tools jarang, treasure minimal. |
| **Pulau Tipe 2** | Memiliki quest untuk hadiah resource/treasure/tools dan/atau struktur bangunan *man-made*. |
| **Pulau Tipe 3** | Event/cerita lebih panjang & seru (contoh: membantu peradaban yang sedang diserang). |
| **Chained Island** | Quest/cerita berlanjut melintasi beberapa pulau (**maksimal 1 rantai per sesi**). Urutan bebas (misal `1→3→2`, `3→3→1`, `1→1→3`) asalkan melibatkan minimal satu Tipe 3. |
| **Final Island** | Di layer terluar; **terkunci** sampai seluruh pulau lain dijelajahi. Dijaga banyak musuh vessel. Tujuan tunggal: mengambil tools tier tertinggi & buff akhir sebelum **Final Siege**. |

### 4.1 Pembagian Isi Pulau (keputusan user 2026-12-13)
1. **Titik spawn ditentukan lebih dulu** saat membuat prefab pulau: titik tool, titik container, titik tanda X, dan titik musuh darat *(AI)*. *(AI)* Prefab Tipe 3 juga punya titik merchant.
2. **Jumlahnya diundi berbobot** per pulau: berapa container, berapa tool, berapa X, berapa musuh. Bobotnya bergeser supaya tingkat kesulitan terasa dinamis.
3. **Isinya dibagi acak** ke titik-titik itu. **Treasure Map diperlakukan seperti tool** dan memakai titik yang sama; titik yang tidak terisi = zonk.
- *(AI)* Penggeser bobot: layer luar dan mode mudah condong ke jumlah banyak; pulau sebelumnya pelit membuat pulau berikutnya lebih murah hati; container sedikit membuat tool & X di pulau itu condong banyak.
- *(AI)* Setiap pulau tetap punya tepat 1 Treasure Map, yang membuka semua X di pulau itu (1–3).
- *(AI)* Tool yang ditemukan menggantikan tool sejenis yang tier-nya lebih rendah di Hotbar. Isi saat ini: **Flintlock** (keputusan user) dan Iron Shovel (T2), dengan bobot di `ToolLoot`.
- **Mengatur jumlah & peluang:** `IslandContentConfig`. **Mengatur letak:** `IslandLayoutsConfig`, paling mudah lewat panel DEV bagian `SPAWN POINTS`. Prefab 3D final bisa memakai Attachment `ToolSpot`, `ContainerSpot`, `MarkSpot`, `MerchantSpot`, `EnemySpot`.

## 5. Beacon, Panel Misi Pulau & Hex Map UI
- **Beacon Pulau:** Penanda progres; menyala setelah requirement pulau selesai (bervariasi dari membersihkan musuh hingga mengalahkan armada). *(AI)* Sementara requirement = tahan `ProximityPrompt` 3 detik (divalidasi server: layer terbuka, jarak, status) sampai misi pulau dibuat.
- **Mission Panel Kontekstual:** UI panel kecil hanya menampilkan misi pulau yang **sedang dipijak** pemain. Otomatis tertutup saat pemain meninggalkan pulau (anti-overwhelm).
- **Hex Map UI:** Menampilkan peta dalam format grid segi-6 lengkap dengan status kabut, pulau yang sudah/belum menyala Beacon-nya, serta posisi kapal/pemain saat ini.

- **Treasure Map & tanda X (ide user 2026-12-13):**
  - **Setiap pulau** menyembunyikan **satu item Treasure Map** (Fortress tidak). Mengambilnya menambah **tanda X** di map dan minimap; titik X digali dengan **Shovel**.
  - *(AI)* X berada di pulau yang sama dan berlaku untuk **seluruh kru**, sehingga peta tidak hilang kalau pengambilnya keluar. X tidak bisa digali sebelum petanya ditemukan.
  - Item peta muncul di salah satu **titik spawn tool** (keputusan user, bagian 4.1), dengan kilau tipis sebagai petunjuk *(AI)*. *(AI)* Di minimap, X di luar jangkauan menempel di tepi sebagai penunjuk arah.
  - *(AI)* Galian Shovel T1 butuh 5 kali, lalu muncul satu **Treasure**.
- **Treasure = benda fisik ala *Sea of Thieves* (keputusan user 2026-12-13):**
  - Bukan sumber resource. Peti diangkat, dibawa, lalu diletakkan (dilas agar tidak bergerak). **Tanpa kolisi**, jadi banyak peti boleh ditumpuk di satu titik.
  - Peti menjadi **milik kru** (otomatis masuk daftar harta) dalam dua kondisi: **sedang dipegang** pemain atau **diletakkan di kapal** (keputusan user 2026-12-13). *(AI)* Diletakkan di darat = keluar lagi dari daftar. Penjualan lewat panel Merchant: [[Ship_and_Fortress]] bagian 5.
  - Nilai **Gold tetap** per jenis. Angka awal *(AI)*: Old Chest 100, Sailor's Chest 200, Captain's Chest 350, Royal Chest 700 (`Config.Treasure`).
  - *(AI)* Membawa peti memperlambat jalan 30% dan tool tidak bisa dipakai. Duduk di kemudi menaruh peti otomatis. Pembawa mati atau keluar saat di laut: peti kembali ke letak aman terakhirnya. Kapal tenggelam: peti di dek hilang.
- **Black Pearl Chest (ide user 2026-12-13, Planned; nama *(AI)*):**
  - Chest yang **sangat langka**, maksimal **1 per sesi**. Berbeda dari Treasure biasa: isinya **Black Pearl**, bukan Gold.
  - Jumlahnya bervariasi, **5–50 Black Pearl**.
  - **Tidak dibagi rata.** Setiap pemain di sesi mendapat jumlah penuh. Contoh: isi 10 = semua pemain masing-masing mendapat 10.
  - Peluang munculnya bisa dijamin lewat **Server Boost** ([[Core_Loop_and_Progression]] bagian 7).
- **Minimap *(AI)*:** lingkaran kecil di kiri atas, utara selalu di atas. Map penuh dibuka lewat minimap atau tombol `M`. Pulau di layer terkunci dan Final Island yang belum terbuka tidak ditampilkan.

## 6. Random Events di Lautan
- Terjadi dinamis selama pelayaran antar pulau agar lautan tidak pernah sepenuhnya aman:
  - **Cuaca & Lingkungan:** Kabut Tebal, Badai.
  - **Ancaman Laut:** Monster Laut (contoh: Kraken).
  - **Aggressive Wave:** Gelombang kapal musuh yang langsung menyerang kapal pemain (wajib terpicu **hanya saat semua pemain berada di dekat kapal** — detail di [[Entities_and_AI]]).
- Daftar lengkap event direncanakan di [[World_and_Enemies]].
