# Island SOP — Langkah Baku Membuat Pulau

> **Status:** Wajib dibaca sebelum membuat atau merevisi pulau mana pun (permintaan user 2026-12-24). Merangkum aturan pulau yang tersebar di vault dan semua revisi user.
> Bentuk, bahan, tema, dan warna lengkap: [[World_Art_Rules]] (menang bila bertentangan). Isi tiap pulau: [[World_and_Enemies]] 2. Alur persetujuan: [[Content_Workflow]] 2.4. Menggeser di Studio: [[Rojo_and_MCP_Workflow]] 5.
> Angka bertanda *(AI)* belum dinilai user.

## 1. Kata User (jangan diulang salahnya)
| Tanggal | Keputusan | Akibatnya |
|---|---|---|
| 2026-12-24 | **Pulau tidak wajib punya dermaga.** Kapal bebas bersandar di mana saja | Jangan membuat dermaga sebagai tempat kapal. Dermaga hanya hiasan yang masuk akal: ada peradaban (mis. Tipe 3), pelabuhan, atau kemah kapal |
| 2026-12-24 | **Semua pulau mengikuti gaya pulau Lobby** | Bagian 2 |
| 2026-12-24 | **Pulau tidak punya depan & belakang.** Pemain datang dari segala arah; dulu sisi belakang & samping hanya tembok tebing yang menutup pemandangan | Bagian 2.3, berlaku untuk **semua pulau**. Empat pulau lama (Three Palms, Mossy Hollow, Old Campsite, Verdant Gorge) semula dibiarkan, lalu user berubah pikiran dan keempatnya didenah ulang (2026-12-24) |
| 2026-12-24 | **Maksud "tanpa depan & belakang" diperjelas:** yang dilarang adalah pulau yang hanya cantik dari satu arah, sehingga terasa punya **sisi yang benar untuk didatangi**. Bila semua arahnya setara, bentuk apa pun boleh, termasuk rendah di tengah (laguna) | Bagian 2.3 & 2.4 |
| 2026-12-27 | **Pohon besar beragam: 1x sampai maksimal 2,3x**, sebagian tetap kecil. Berlaku untuk semua pulau | Denah baru: jalankan `tools/tree_sizes.py <Nama> tulis` **sekali** sesudah tanaman ditulis (pengalinya dari ukuran di Plan). Tabrakannya dibereskan alat itu |
| 2026-12-24 | **Pantai = hamparan pasir menyatu, diperlakukan sama seperti rumput** (bukan batu/marmer, dan bukan papan/ubin pasir). Revisi 1: teksturnya terbaca marmer. Revisi 2: pasirnya masih terbaca balok-balok yang disusun | Satu lapisan utuh tanpa sambungan, bibir tebal menjorok di atas kaki batu: bagian 2 nomor 1 |
| 2026-12-24 | **Tanaman tiap tema harus berbeda dan punya varian**, bukan daur ulang yang diganti warna | [[World_Art_Rules]] 4: buat set tanaman temanya dulu, kirim gambarnya, baru pasang |
| 2026-12-24 | **Tidak boleh ada tempat yang bisa dipijak pemain tetapi tidak bisa dijangkau AI** | Bagian 2.1 |
| 2026-12-24 | Nama area hanya alat bantu bicara: tampil di showcase, **tidak** di permainan | `Label` di Plan; `IslandLayout.build(..., true)` hanya dari showcase |
| 2026-12-24 | Pulau harus cepat dibuka dari panel DEV, contohnya di bawah laut | Bagian 5 |
| 2026-12-24 | **Hindari dulu pulau tanpa vegetasi (gurun).** Ngarai tetap boleh asal berhutan | Tema Ngarai Hijau ([[World_Art_Rules]] 3) |
| 2026-12-24 | **Tidak ada sistem menyelinap di game ini** | Jangan merancang pulau, quest, atau AI yang bergantung pada sembunyi atau tidak ketahuan. Semua pertemuan = pertarungan terbuka |
| 2026-12-24 | **Ukuran Tipe 2 = 370 × 318** (Shipbreaker Yard, "sudah pas"). Versi 280 × 240 dinilai kurang besar | Bagian 3. Saat memperbesar denah, perbesar kawasan & jaraknya; tinggi undakan & pohon tetap, lalu isi sela yang jadi kosong |
| 2026-12-24 | **Pulau Tipe 2 tanpa kemewahan.** Panji & bendera merah dan karpet di Raider Outpost ditolak, "tidak make sense"; kain boleh putih yang agak kotor | Bangunan Raiders = barang bekas kapal, reyot, kain putih kotor. Riset dulu tempat aslinya sebelum menghias: [[Ref_World_Pirate_Outpost]] |
| 2026-12-24 | **Tanjakan antar-teras bukan tangga batu buatan manusia.** Lereng halus juga ditolak ("ngerusak style building kita"): dibuat undakan kecil yang tidak rata, tetap bisa dijalani seperti tangga. Berlaku untuk semua pulau | Bagian 2.2 |
| 2026-12-24 | **Pantai Fortress sama dengan pantai pulau lain** (dulu lereng persegi, "kurang cocok") | `tools/fortress_beach.py` (pelat `Shore`) + `source/shore_kit.py`; sisi dermaga dibuat pendek & rendah supaya kapal tidak kandas |
| 2026-12-24 | **Pantai Lobby juga pasir** (dulu lempeng batu berurat, "masih marmer"), dan batu besar Fortress & Lobby = batu alam `crag()` | Lobby: `S()`/`beach()` (pasir) & `N()`/`rocks()` (batu) di `source/island.py`; kolisinya Part `Lobby.Island.Colliders.Collider_Sand` di Studio, tingginya wajib sama dengan `LEVELS` |
| 2026-12-22 | Pulau tidak boleh terlihat mengapung; dasar dangkal terlihat dari atas air | Kaki pulau otomatis dari `World/Seabed.addFoot` |
| 2026-12-22 | Syarat Beacon harus masuk akal; Tipe 1 hanya pertarungan; guard mulai Tipe 2 | [[World_and_Enemies]] 2.0 |
| 2026-12-23 | Satu pulau satu faksi. Greybox: putih Skeleton, merah Pirate, hijau Drowned | `IslandContentConfig.Islands` |
| 2026-12-19 | Layout polos disetujui dulu, baru model. Permukaan bertumpuk dilarang sebidang. Tanpa rongga | Bagian 4 |
| 2026-12-19 | Fortress pernah dinilai "mirip desert" karena batu krem + pasir luas | Rumput harus dominan di atas; pasir hanya di pantai & lantai terendah |
| 2026-12-13 | Bukan pulau `Part` 3 lapis, bukan voxel terrain, bukan foto-realistis; suasana beda tiap pulau | [[World_Art_Rules]] 1 & 3 |

## 2. Resep Bentuk (dari pulau Lobby)
Lihat dulu pulau Lobby di Studio dan [[Ref_Lobby_Dock_and_BlockIsland]]. Skrip aslinya: `code/assets/models/source/island.py`.

1. **Pantai = hamparan pasir krem yang menyatu, dibuat seperti rumput** (`Tone = "Sand"`, `I.shore(...)` di `island_kit.py`). Lantai terendah juga pasir. **Hanya pakai sedikit tingkat tinggi** (Three Palms: `-2`, `-1`, `0`, `1`; beda antar-tingkat ≤ 1,05 supaya musuh bisa lewat): semua balok setingkat otomatis digabung `beach()` di `island_model.py` jadi satu permukaan tanpa sambungan, bibir tebal 1,2 stud menjorok di atas kaki batu. Jangan memberi tiap pelat tinggi sendiri (terbaca papan ditumpuk), jangan menaruh pelat pasir kecil di tengah pulau (terbaca ubin). Garis pantainya tetap patah-patah: balok panjang `20–38` diputar `±4–13°`, menurun ke air. Batu (`Rock`) hanya untuk yang tegak dan tinggi: sisi teras, sudut, puncak, batu besar, tangga. Tekstur pasir `Beach_*` (urat terbaca marmer, garis searah terbaca kayu); batunya diberi warna hangat yang sama dengan Lobby. **Sebelum lapor:** lihat pantainya di Play dari depan, belakang, dan dekat. Tidak boleh ada sisi persegi lurus yang terlihat.
2. **Naik dari laut di semua arah.** Sebagian sisi boleh tebing, tetapi selalu ada undakan rendah di dekatnya *(AI: ≥ 40% tepi mudah dinaiki)*.
3. **Teras bertingkat.** Undakan `3–8` stud. Tiap teras = batu + **pelat rumput tebal yang menjorok**, satu balok besar, diputar sedikit. Sela pasir antar-pelat rumput = jalan.
4. **Tinggi di tengah, turun ke segala arah** (user 2026-12-24, menggantikan "naik ke satu sisi"); pengecualian: pulau berlaguna (2.4). Jangan menaruh teras tinggi, tebing, atau deretan batu di tepi pulau sebagai dinding. Acuan luas *(AI)*: ±50% rendah, 25% sedang, 25% tinggi. Puncaknya batu yang mengecil ke atas.
5. **Satu landmark** di dekat tengah atau berdiri sendiri, terbaca sebagai siluet **dari semua arah laut** dan bentuknya menarik dari tiap sisi. Beberapa benda boleh jadi satu landmark bila berkelompok (tiga palem di punggung bukit).
6. **Jalan berkelok dan memutar.** Batu besar menutupi penjaga dari tempat datang. Tiap teras penting punya **minimal 2 jalan masuk**, dan jalurnya membentuk putaran, bukan buntu.
7. **Balok tinggi di beberapa sudut**, batu kecil di atas teras, tanaman berkelompok bersama batu. Jangan ditebar merata.
8. **Tema** menentukan warna & tanaman ([[World_Art_Rules]] 3). Greybox memakai warna dasarnya (batu, rumput, pasir, jalan), bukan abu-abu semua.

### 2.1 Terjangkau AI (wajib)
Denah pertama Three Palms punya 566 dari 3.027 titik yang aman dari musuh. Aturannya sejak itu:
- **Undakan yang harus dijalani ≤ `1,0` stud.** Di mesin jalur Roblox, `1,1` sudah tidak dijalani (Three Palms, terukur 2026-12-24); tanpa tanjakan, teras itu terputus.
- **Batu hiasan: `≤ 1` stud, atau `≥ 8` stud di atas semua pijakan di sekitarnya** (lompatan pemain `7,2`). Tinggi di antaranya = tempat aman yang curang.
- **Puncak batu tinggi ditutup penghalang tak terlihat** (`IslandPlansConfig.NoStand`). User bisa naik ke batu yang "cukup tinggi" dengan melompat; barrel di dekatnya sudah cukup jadi pijakan, jadi tinggi saja tidak menjamin. Periksa semua permukaan, jangan menebak apakah pemain bisa sampai.
- **Celah antar-balok `≥ 6` stud, atau ditutup** (`Fill`). Lorong `3–5` stud bisa dimasuki pemain tetapi tidak oleh musuh.
- Teras di sisi belakang tetap harus tersambung dari laut sampai daratan.
- **Benda besar di pinggir teras** (tenda, puncak batu) rapat ke bibir teras. Sisa strip `1–5` stud di belakangnya lolos `BERSIH` tetapi gagal di mesin jalur asli (Old Campsite dua kali & Verdant Gorge).
- **Jangan simetris *(AI)*:** sungai yang melingkar bulat atau empat teras kembar di sudut terbaca buatan manusia. Lihat juga denahnya dari atas. Akar harus jelas menjalar dari pohonnya, bukan gundukan lepas.
- **Batu tampak buatan manusia** (dua balok bertumpuk; ditolak user 2026-12-24 di Old Campsite). Semua `Boulder`, `Peak`, `Corner`, `BendRock` memakai `crag()`: [[World_Art_Rules]] 4. Sebelum lapor, potret tiap batu dari dekat: `ROCKS=0,1,2 run.sh shot`.
- **Mesh dinding menonjol melewati kolisinya** membuat badan pemain tenggelam di dinding. Setinggi pemain (`0–7` stud dari lantai) mesh harus hampir rata dengan kolisi; tonjolan besar mulai di atas kepala (Verdant Gorge). Periksa dengan karakter yang menempel dinding di Play.
- **Setiap benda setinggi lutut ke atas wajib punya balok kolisi, dan lantai wajib sampai ke dinding (user, 2026-12-26: kaki tenggelam di palka, badan masuk kemudi).** Sebelum dipasang, jalankan `source/body_check.py`; tempat `TEMBUS` / `TENGGELAM` yang lebih dari 8 titik wajib diperbaiki, dan tidak boleh ada baris `TITIK`. Angka sesudah `/` = berapa stud badan bisa masuk. **Batu menonjol:** jalankan dengan `tulis` → `Plans/<Nama>Bulge.luau`, daftarkan di `IslandPlansConfig.Bulges`, lalu jalankan lagi tanpa `tulis` dan tes jalur musuh di Play. Ulangi setiap model atau denah pulau berubah. Kotak kolisi benda bulat di depan pintu dibuat ±0,8 garis tengahnya supaya tidak menyumbat musuh (`AgentRadius` 1,5).
- **Warna gelap yang berganti per petak** di dinding tampak seperti tambalan kotak dari dekat. Retakan wajib meruncing di ujungnya (Verdant Gorge).
- Diperiksa dua kali: `island_kit.py` (cepat), lalu `tools/island_reach.luau` di Play (mesin jalur asli). Sesudah itu uji kejar sungguhan ke titik terjauh.

### 2.3 Tanpa Depan & Belakang (WAJIB, user 2026-12-24)
Kapal bisa datang dari mana saja, jadi **tiap arah harus terasa seperti arah depan**: ada pantai, jalan naik, isi yang menarik, dan pemandangan ke dalam pulau.
- **Tinggi ditaruh di tengah,** teras turun bertahap ke semua sisi. Undakan besar dipecah jadi `2–4` stud dengan sela tanjakan, bukan satu tembok `8–15` stud di tepi.
- **Tebing boleh, tetapi sempit:** potongan lepas dengan sela pandang, bukan dinding sepanjang satu sisi. Batu besar dan pohon juga dikelompokkan dengan celah.
- **Isi dibagi rata:** container, titik musuh, dan tanaman ada di tiap seperempat pulau. Hal terbaik jangan semuanya menghadap `-Z`.
- **`-Z` hanya nama sumbu.** `Places.Arrival` hanya titik panel DEV, bukan "pintu depan".
- **Diukur otomatis** oleh `around()` di `island_kit.py` *(angkanya AI)*, 12 arah: tepi mudah dinaiki `≥ 45%`, garis yang tertutup dinding (`> 4` stud dalam 45 stud pertama) `≤ 45%`, jalan ke Beacon `≤ 13` detik, dan Beacon terlihat dari `≥ 10` arah. Pembanding yang ditolak: Misty Pines pertama, 9 arah tertutup dan Beacon terlihat dari 5 arah.
- **Dinilai dari 8 arah** setinggi mata di geladak kapal (`island_model.py ... around`), bukan hanya dari depan. Bila satu gambar bisa ditebak sebagai "belakang", belum lolos.

### 2.4 Pulau Berlaguna *(AI, dari Corsair's Hollow 2026-12-24)*
- **Setara ke segala arah:** celah kapal dibagi rata (±120°), dan tiap daratan punya pantai, jalan naik, serta jalan ke laguna (ngarai, lorong). `around()` menghitung celah laut sebagai arah terbuka.
- **Ukuran untuk kapal awal:** bawah lengkungan `≥ 35` stud di atas laut (tiang 29,5), alur `≥ 40` stud dengan dasar `< -4,5`, laguna `≥ 110 × 130`. **Hitung ulang bila ada kapal pemain yang lebih besar.** Lebar alur dicetak `island_foot_hollow.py`.
- **Pantainya satu tingkat (0)** lalu melandai ke air lewat dasar lautnya. Lempeng -1 / -2 di pulau sebesar ini terbaca ubin.
- **Dua lantai** (atap batu, lorong, jembatan) bernama `Overhead`; pemeriksanya di `tools/island_corsairs_hollow.py` (`report`), bukan `check()`.
- **Tebing besar & teknik lainnya:** bagian 7.

### 2.2 Tanjakan: Undakan Alami Tak Rata (user 2026-12-24, wajib)
- **Bentuk:** pijakan pendek bergaya balok teras, tinggi ±0,8 stud, sudutnya patah, atasnya sedikit miring. Lebar, arah, dan maju-mundurnya berbeda-beda. Bahannya campur: rumput dan batu; di kaki yang mulai dari pantai juga pasir.
- **Tanjakan membentuk bukit, bukan tangga yang berdiri sendiri (user 2026-12-24, dari Corsair's Hollow; berlaku untuk pulau berikutnya).** Sisi yang terbuka diisi undakan yang melebar dan membungkus ke samping sampai ke tanah, dengan batu tertanam dan semak di lerengnya.
  - **Cara:** di skrip denah, sesudah semua teras & tanjakan dan sebelum batu, titik isi, & tanaman, panggil `I.flank(b)` untuk tiap `Ramp`; di akhir panggil `I.shrub()`. Hasilnya balok `Flank` (baji sudut, ikut jadi kolisi); mesh-nya digambar `mound()` di `source/natural_slope.py`.
  - Sisi yang menempel dinding dilewati, sisi di atas jurang diberi teras tambahan otomatis. Skrip mencetak sisi yang tidak muat.
  - Undakan yang dijalani tetap rapat supaya kaki pas dengan kolisi; undakan samping dua kali lebih tinggi. Tinggi antar-bongkah diatur `settle()` supaya tidak berkedip.
  - Pulau yang sudah jadi belum diubah *(AI: tawarkan saat pulaunya direvisi)*.
- **Ditolak user:** tangga batu lurus berjajar, dan lereng rumput/pasir yang halus.
- **Otomatis:** balok `Ramp` di Plan digambar oleh `incline()` di `source/natural_slope.py`. Kolisi & jalur AI tetap baji polos, jadi denah tidak perlu diubah. Bila `ZFIGHT` menunjuk tanjakan: `python slope_fix.py <nama plan> <log check>`, lalu periksa lagi (angkanya tersimpan di `slope_seed.json`).
- **Potret dari dekat:** `RAMPS=0,3,5 run.sh shot`.
- **Pengecualian:** tanjakan milik benda kayu (panggung Raider Outpost, peluncur Shipbreaker Yard) tetap papan.
- Versi denah lama ("lereng kotak kecil" sebagai balok Plan) tidak dipakai.

## 3. Ukuran *(AI)*
| | Daratan (`Prefabs.Size`) | Teras Beacon | Dari pantai ke Beacon |
|---|---|---|---|
| Tipe 1 | 140–170 | ±60 × 50 | 5–10 detik jalan |
| Tipe 2 | 370 × 318 = ±5x luas Tipe 1 (**disetujui user 2026-12-24**, dari Shipbreaker Yard) | ±114 × 98 | 10–18 detik |
| Tipe 3 | **740 × 636** = 4x luas Tipe 2 (user 2026-12-27, Timberfall Chute; 1480 × 1272 ditolak karena kebesaran) | lapangan puncak 106 × 118 | ±22–36 detik *(terukur di denah)* |

Pembanding: Fortress 200 × 200. Pelat tepi air menjorok paling jauh ±20 stud di luar daratan. Tanjakan ≤ 35° (kit: 26,6°), lebar ≥ 10; lorong ≥ 12.

## 4. Urutan Kerja
1. **Baca** baris pulaunya di [[World_and_Enemies]] 2 dan temanya. **Tipe 2 ke atas:** isi dulu kartu alur (bagian 6.3). Lihat referensi `Ref_*` terkait. Sampaikan ringkasan denah, tunggu persetujuan.
2. **Denah** ditulis dengan `code/tools/island_kit.py` (contoh: `island_three_palms.py`) → `Config/Plans/<Nama>Plan`. Pemeriksanya wajib `BERSIH`: titik isi berdiri di lantai, tidak sebidang, tidak ada tempat terjebak.
3. **Daftarkan:** `IslandPlansConfig` (`Plans` + `Names`, warna tema di `IslandTones`), ukuran di `WorldConfig.Map.Prefabs`, faksi & jumlah musuh di `IslandContentConfig.Islands`, dan `TARGETS` di `src/game/Server/Design`. Penanda wajib: `Places.Beacon`, `Places.Arrival` (hanya tempat datang panel DEV), `Enemy`, `Tool`, `Container`, `Mark`; Tipe 2 ke atas juga `Guard` & `FogSpawn` (musuh misi). Batas detik pantai → Beacon: `I.far`. Enam titik `Enemy` pertama = penjaga Beacon.
4. **Uji di Play:** buka lewat panel DEV. Semua titik terjangkau tanpa lompat, naik dari laut di segala arah, musuh mengejar dan pulang antar teras, kapal bisa bersandar di tiap sisi (di peta asli).
5. **Nilai gambarnya sendiri** dari **8 arah** (bagian 2.3), setinggi laut, dan mata pemain, dibandingkan dengan Lobby. Perbaiki sampai bersih.
6. **User berjalan dan menggeser** di `Workspace.Design` Main Game (langsung terpakai saat Play), lalu "sync". Setelah itu skrip denah **tidak boleh** dijalankan ulang.
7. **Setelah disetujui:** model dibuat otomatis dari Plan oleh `source/island_model.py` (`shot 012` = render, `check` = permukaan bertumpuk), unggah, pasang dengan `generators/Island.luau` (nama aset `Island_<Id>`), ulangi langkah 4–5. Tanaman = `Plan.Decor` (`I.cluster`), cetakannya dari `Fortress.Decor` (tropis) atau `Assets.ThemePlants` (set khusus tema; contoh: `source/mist_forest.py` → `generators/ThemePlants.luau`; pohon baru didaftarkan di `HOSTED` `Design/init.luau`; rentang ukurannya di `SCALES` `island_kit.py`). Catat revisi user di bagian 1.
8. **Kayu raksasa** (`Root`, `LowRoot`, `Stump`, `LogWall` + `LogRoof`, `TreeTrunk` + `TreeLeaves`) otomatis jadi mesh organik; akar = untaian yang melilit, bukan balok berkulit kayu (terbaca gundukan tanah). Tanaman jangan di atasnya.
   **`TexturePack` 429 di Output** = tekstur tidak muncul di game: tunggu ±1 menit, ganti `SurfaceAppearance` dengan salinannya satu per satu. Tanaman putih + pesan `No asset content representation found` = tekstur baru masih diproses Roblox: tunggu ±1 menit, lalu cara yang sama. Daun dan lumut tampak **lebih terang di Studio** daripada render Blender, jadi gelapkan warnanya. Potret Studio kosong = jendelanya diminimalkan.
9. **Gaya model *(AI)*:** batu berlapis tebal **tidak seragam** dengan bevel besar ([[Ref_World_MoodyForest_Survival_HUD]] 03). Lapisan yang rata dan terpotong-potong terbaca sebagai tembok bata buatan. Puncak batu berumput, dan sisi belakang diberi petak rumput supaya tidak gersang. Tema tetap menentukan warna: Tropis Cerah tidak ikut palet gelap `Ref_World`.

### 4.1 Hemat Waktu (user 2026-12-24: membuat dua pulau terlalu lama)
- Penyebabnya dulu: 14–26 putaran render/cek panjang per pulau, dan tiap putaran memahat ulang semua batu. Sekarang satu putaran 8 arah ±10 detik (`crag_cache.json` + GPU). Pakai folder kerja yang **sama** terus supaya simpanan batunya terpakai.
- *(AI)* **Kumpulkan** semua temuan dari satu set gambar, perbaiki sekaligus, baru render lagi: target ≤ 4 putaran per pulau. Jangan render ulang untuk satu pohon atau satu batu.
- *(AI)* Bereskan `check()` denah dulu (±4 detik, tanpa Blender), baru membuka Blender. Lihat gambar gabungan, bukan satu per satu.

### 4.2 Jebakan dari Raider Outpost (2026-12-24)
- **Batu di jalur lompat turun:** penghalang puncak batu (`NoStand`, 40 stud) menutup seluruh tepi tebing. Daftarkan di `NoStand.Flush` (`IslandPlansConfig`) supaya penghalangnya hanya setinggi bibir teras (Sailor's Rest).
- **`tulis` di `body_check.py` menimpa `SmugglersDenBulge`:** tiga baloknya ditinggikan dengan tangan (celah batu di sekitar `(-67; 56)` dan `(-99; 18)`), dan balok yang menggantung (`MELAYANG Bulge`) dibuang.
- **Meninggikan tebing:** tanjakan ikut memanjang (tinggi × 2), jadi teras di bawahnya harus dilebarkan. Lereng samping yang tinggi butuh undakan lebih dalam (`MOUND_DEEP` di `natural_slope.py`), kalau tidak akan berlubang. `CLIFF_BUDGET` ikut dinaikkan supaya dinding tidak rata.
- **`Tone` baru wajib ada di warna tema pulau itu** (`IslandPlansConfig.IslandTones`). Satu saja yang hilang menghentikan pembuatan **seluruh peta**, dan `check()` tidak menangkapnya: buka di Play sebelum push.
- **Pagar rapat ke bibir teras** (menutup sampai `0,1` di luarnya), supaya tidak ada strip sempit di belakangnya.
- **Bangunan yang dimasuki:** dinding & atap jangan masuk `Core.Hidden`, langit-langit mesh di bawah inti atap (`RampDrop` 1,2), dan beri lampu lewat `LIGHTS` di `generators/Island.luau`.
- Kayu, tali, dan tumpukan gelondong: pakai `source/wood_kit.py`. Atap, gubuk, tungku, meja, peti, lentera, perahu: `source/camp_kit.py`.
- **Tangga putar yang terbukti bisa dijalani pemain & musuh** (Lighthouse Point): anak setinggi 0,6 stud tiap 16°, lebar 6 stud, ruang kepala ≥ 7 stud. Dua lantai tidak terbaca `check()`, jadi uji di Play dengan jalur asli.
- **Titik di bawah atap** (BUG-010): titik isi membawa tinggi lantainya dari Plan. Sesudah memasang pulau berbangunan, bandingkan `IslandSpots.list` dengan `Position.Y` Plan di Play: selisih wajib 0.

### 4.3 Pulau Raksasa Tipe 3 *(AI, dari Timberfall Chute 2026-12-27)*
- **Contoh:** `tools/island_timberfall_chute.py`. Kelas `Big` menghitung tinggi lantai sekaligus (numpy). `--draft` menulis tanpa periksa; `--part=bentuk` & `--part=isi` bisa jalan bersamaan.
- **Pantai bebas bentuk:** daftarkan di `Hollow`, semua pijakan jadi balok. Saat modelnya dipasang perlu cetakan dasar laut sendiri (`IslandFoot_<Id>`).
- **Batas skrip Studio 200 ribu huruf:** Plan ±1.400 balok sudah 190 ribu.
- **Model:** `island_extra_TimberfallChute.py` merapikan papan bertumpuk sendiri (`tidy`) dan menyatukan benda diam per wilayah (`gather`, batas 200 mesh per unggahan). `body_check.py` diberi `tanpa=Cage,Barricade` & berkas `-Cage-Barricade`, kalau tidak pemeriksa terkurung di dalam sangkar.
- **Pohon raksasa menutup landmark:** sisakan alur pandang dari laut ke tiap menara & Beacon, lalu nilai dari geladak kapal.
- **Pulau besar berikutnya:** pakai `tools/island_big.py` (kelas `Big` bersama); contoh `tools/island_floodgate_valley.py`.
- **Pantai bebas bentuk untuk pulau kecil:** `I.beach(.42)` (Tipe 1) atau `I.beach(.6)` (Tipe 2), dan `I.meadow(..., .6)`. Contoh: `island_signal_cove.py`, `island_redtide_hold.py`.
- **Menguji tembok di mode Edit:** sesudah `push`, mesin jalur bisa masih memakai peta lama dan melaporkan gerbang tertutup sebagai tembus. Geser daun gerbangnya lalu kembalikan, tunggu 3 detik, uji lagi.
- **Pulau berbangunan:** pakai `source/town_kit.py`. Isi `MINE` (= `Core.Hidden`), `CLEAR`, `SOLO` (awalan mesh yang nanti digerakkan script), lalu daftar `FINISH`. `tidy` menggeser papan bertumpuk, `prune` membuang sulur ganda, `SEALED` mengisi ruang padat bagi pemeriksa lubang. Sisa titik diselesaikan `source/zfinish.py`. Periksa + ekspor ±5 menit per pulau di latar; `KEEP=<berkas>` menyimpan hasil perapian dan `RESUME=<berkas>` melanjutkannya tanpa mengulang. `source/bulge_trim.py` membuang `Bulge` yang menggantung menurut laporan `body_check`.
- **Dua ruas tembok yang bersentuhan wajib beda tebal** (`wall_level`), kalau tidak kulitnya sebidang.
- **Teras yang beda tinggi `< 0,13`** disatukan jadi satu lembar rumput (`lawns`).
- **Gerbang terkunci** diperiksa `locked()`: tanpa celah lompat selama barikade berdiri. Sisi tanjakannya batu tinggi, bukan bukit `flank()` yang bisa dipanjat.

## 5. Showcase Bawah Laut
- Panel DEV (`F2`) → **ISLAND SHOWCASE** → nama pulau. Contohnya dibuat saat pertama dibuka, di `Y -320`; kembali dengan `Fortress` atau `Ship Deck`.
- Musuh & container asli (musuh yang mati muncul lagi setelah 4 menit). Tiang biru = titik tool, tiang merah = X. Beacon di sini hanya bentuk, dan lautnya lantai padat.
- Dikelompokkan per tier. **Tanpa Play:** semua pulau juga ada di `Workspace.Design` Main Game mode Edit ([[Rojo_and_MCP_Workflow]] 5), jadi pulau baru wajib didaftarkan & di-`push` di sana.
- Pulau baru muncul otomatis di sana setelah terdaftar di `IslandPlansConfig`. Kode: `ShowcaseService`, angka: `WorldConfig.Showcase`.

## 6. Rancangan Permainan Pulau, Tipe 2 ke Atas *(AI)*
> Dari riset yang diminta user 2026-12-24, alasan & sumber: [[Ref_Island_Arena_Design]]. Semua angka di sini usulan agen: belum dinilai user dan belum diuji di game. Bagian 1–5 tetap menang bila bertentangan.

### 6.1 Alur
1. **Satu ide utama per pulau,** bisa ditulis dalam satu kalimat ("lonceng memanggil bantuan"). Muncul empat kali: **Kenal** (aman, 2–3 musuh) → **Uji** (lebih sulit) → **Puncak** (ide yang sama dengan kejutan) → **Lega** (menyalakan Beacon, tanpa musuh baru).
2. **Pecah musuh jadi 3–5 kelompok,** masing-masing 3–6; Puncak boleh sampai 9, atau cukup 2 bila pemain sedang membawa barang. Jumlah total tetap keputusan user di [[World_and_Enemies]] 2.
3. **Jarak antar kelompok `≥ 60` stud** (jarak lihat 42 + berkeliaran 8 + cadangan). Lebih dekat = dua kelompok terpancing sekaligus.
4. **Jeda 15–25 detik** di antara kelompok, diisi hal yang menyenangkan: container, tuas, pemandangan, tahanan. Bukan jalan kosong.
5. **Tanda dulu, bahaya kemudian:** suara, gelembung, atau gerak `≥ 1,5` detik sebelum musuh tambahan muncul, dan tidak pernah muncul `< 25` stud dari pemain.
6. **Target lama, 1 pemain:** Tipe 1 ±1,5 menit, Tipe 2 ±3, Tipe 3 ±5.

### 6.2 Bentuk Arena
| Bagian | Aturan | Kenapa |
|---|---|---|
| Lantai bertarung utama | Datar & lapang `≥ 45 × 45`, ideal 55–70 | Musuh mengitari di 11–15 dan mundur ke 18–22 stud ([[Dynamic_Algorithms]] 4.23) |
| Kelompok kecil | `≥ 32 × 32` | Cukup untuk 3–4 musuh |
| Tengah arena | Kosong. Batu, peti, dan hiasan di pinggir | Kamera HP dan combo tidak terpotong |
| Pelindung dari penembak | 2–4 kelompok batu `≥ 8` stud, sela `≥ 12` | Memutus tembakan tanpa jadi pijakan aman |
| Jalan masuk arena utama | `≥ 3`: depan, samping, dan atas atau rahasia | Kru bisa menjepit; solo bisa memilih |
| Pijakan awal | Tempat terlindung 12–20 stud di dalam jalan masuk | Pemain bertarung di dalam, bukan di ambang |
| Tempat melihat arena | Lebih tinggi, `≥ 50` stud dari musuh terdekat | Kru melihat medan dan memilih jalan masuk sebelum bertarung |
| Penembak | 6–12 stud di atas lantai, tanjakannya terlihat & tercapai `≤ 5` detik | Ada alasan menyerbu, bukan ditembaki tanpa jawaban |
| Sesudah Beacon | Jalan pulang pendek `≤ 10` detik, boleh lompatan satu arah | Tidak mengulang jalan yang sudah kosong |

- **Tiga ukuran benda:** besar = landmark dari laut; sedang (8–20 stud) = menutupi yang di baliknya; kecil (`≤ 1`) = irama langkah.
- **Beacon diperlihatkan, lalu hilang, lalu tampak lagi** sebelum tercapai. Pemain selalu tahu tujuannya, tetapi jalannya tetap ditemukan sendiri.
- **Di tiap persimpangan terlihat `≥ 2` hal menarik** (peti, asap, bangunan). Tiap jalan buntu wajib ada isinya.
- **Hadiah terbaik terlihat di awal, didapat di akhir.** Sekitar separuh container dijaga musuh, sisanya hadiah menjelajah.
- **Untuk kru:** pekerjaan dibagi ke 2–3 tempat berjarak 60–90 stud. Solo mengerjakannya berurutan; dilarang mewajibkan dua orang bersamaan.
- **Dilarang:** mengunci pemain di arena, pelindung setinggi pinggang, dan kelompok musuh kedua yang bisa terpancing dari pertarungan pertama.

### 6.3 Kartu Alur (diisi sebelum denah, dikirim ke user)
```
Ide utama (1 kalimat):
Bentuk (lingkar / pusat / mendaki / dua jalan / tepi air / tiga titik):
Kenal | Uji | Puncak | Lega: tempat, musuh, yang dipelajari
Terlihat dari laut:
Tempat melihat arena:
Jalan masuk arena utama (3) & bedanya:
Isi di sela pertarungan:
Kerja yang bisa dibagi kru:
Jalan pulang:
Beda dari pulau sebelumnya:
```

### 6.4 Syarat Tambahan Sebelum Lapor
- [ ] Memancing satu kelompok tidak membangunkan kelompok lain.
- [ ] Bertarung di arena utama tanpa kamera terhalang dinding, di ukuran layar HP.
- [ ] Dari tempat melihat arena, musuhnya terlihat dan belum mengejar.
- [ ] Lama dari mendarat sampai Beacon menyala dicatat (solo), dibandingkan target 6.1.
- [ ] Bentuknya berbeda dari dua pulau yang dibuat terakhir.

### 6.5 Kode yang Belum Ada
| Kebutuhan | Kenapa penting |
|---|---|
| Beda lantai saat musuh memilih sasaran | Hanya untuk bangunan bertingkat (misalnya bila mercusuar Lighthouse Point bisa dinaiki): sekarang jaraknya mendatar saja, jadi semua lantai terpancing bersamaan. Pulau lain cukup dengan jarak antar kelompok |
| Musuh misi yang terus muncul dari kabut ([[World_and_Enemies]] 2.0) | Broken Monolith & Flame Carrier |
| Pengisian monolith, Beacon Gem, lentera, guard yang bisa diajak | Misi Beacon Tipe 2 |
| Musuh jarak jauh | Tanpa ini pelindung dan tempat tinggi belum berguna |
| Jumlah musuh Tipe 2 & 3 | Config masih 2–4 dan 4–6 |

Layout polos tetap bisa dibuat dan dijalani sebelum kode ini ada.

## 7. Teknik Denah Rumit (dari Corsair's Hollow, 2026-12-24)
> Dicatat atas permintaan user untuk merevisi pulau lain jadi lebih kompleks. Hasil pulau contohnya dinilai user "sudah sangat bagus". Contoh jadi: panel DEV → ISLAND SHOWCASE → Corsair's Hollow. Aturan laguna: 2.4. Tanjakan bukit: 2.2. Rasa acuannya: [[Ref_World_Hidden_Lagoon]].

### 7.1 Yang Membuatnya Terasa Kompleks
1. **Ruang yang ditemukan, bukan langsung terlihat.** Dari laut tampak gunung batu; ruang utamanya baru terbuka setelah lewat celah, lorong, atau lengkungan.
2. **Lantai bertumpuk.** Orang bisa berada di bawah dan di atas tempat yang sama: atap batu, jembatan, lorong.
3. **Beberapa massa besar dengan ruang di antaranya,** bukan satu bukit utuh. Tiap massa punya jalan naik sendiri, dan semuanya bertemu di atas.
4. **Tujuan terlihat sejak masuk,** tetapi jalannya memutar.
5. **Beda tinggi berani:** 3,6 / 17 / 29,5 / 42 / 58. Teras rendah dulu di dekat pantai, tebing tinggi baru sesudahnya, jadi dari laut tidak terasa seperti tembok.
6. **Simetri dipecah:** tiap massa digeser sendiri, susunan terasnya bergiliran, ditambah semenanjung.

### 7.2 Teknik & Letak Kodenya
| Teknik | Cara | Kode | Bisa dipakai pulau lain? |
|---|---|---|---|
| Tanjakan jadi bukit | `I.flank(b)`, lalu `I.shrub()` di akhir | `island_kit.py`, `natural_slope.py` | **Ya, sudah bersama** |
| Tinggi bongkah bukit tidak berkedip | otomatis saat bongkah ditaruh | `settle()` di `natural_slope.py` | **Ya, sudah bersama** |
| Denah kutub (arah + jarak dari pusat) | `ring(az, r0, r1, lebar, tinggi)` | `tools/island_corsairs_hollow.py` | Pindahkan dulu |
| Titik isi mencari tempat datar terdekat | `I.snap(x, z)` | `tools/island_floors.py` | **Ya, sudah bersama** |
| Pemeriksa dua lantai (jalur musuh, tempat terjebak) & peta gambar | `class Pulau(Floors)`: `grid()`, `lost()`, `flood()`, `draw()`. Pulau berdaratan persegi: `ground = 0` | `tools/island_floors.py` | **Ya, sudah bersama** |
| Tebing utuh dari bongkah condong | `cliffs()`; isi dulu `CLIFF_FROM`, `RIM`, `CLIFF_BUDGET`, `CLIFF_VOXEL`, `CLIFF_SEED`, `VINES` | `source/cliff_kit.py` | **Ya, sudah bersama** |
| Lengkungan & atap batu yang menebal ke dinding | bagian `over` di `cliffs()`; balok bernama `Overhead` | sama | **Ya, sudah bersama** |
| Rumput setingkat menyatu | `lawns()` | sama | **Ya, sudah bersama** |
| Sulur mengikuti lekuk tebing | `vines()`, bahan `Foliage` (tekstur Fortress, hanya untuk tema tropis) | sama | **Ya, sudah bersama** |
| Pantai melandai tanpa lempeng, buih mengikuti garis pantai | `island_foot_hollow.py` + `IslandPlansConfig.Coasts` | sama | Baru untuk pulau `Hollow` |

**Dipisah 2026-12-24** saat merevisi Shipbreaker Yard & Lighthouse Point; Corsair's Hollow tetap lolos `check` dan kulit batunya identik. "Pindahkan dulu" = jadikan modul bersama saat dipakai pulau kedua, jangan disalin.

### 7.3 Resep Tebing
1. Balok `Terrace` & `Overhead` setinggi `≥ 17` dianggap satu massa; balok kolisinya ikut jadi inti, jadi mesh tidak pernah lebih kecil daripada kolisi.
2. Di sepanjang tepinya ditaruh bongkah pahat selebar 16–29 stud, condong 4–9° di tebing tinggi dan 1–4° di tebing rendah.
3. Tebing `> 15` stud mendapat "alis": bongkah kedua yang menonjol di atas kepala. Setinggi pemain muka batunya tetap hampir rata dengan kolisi.
4. Puncak bongkah dipotong 1,2 stud di bawah rumput supaya batu tidak menyembul di lantai.
5. Semuanya disatukan: **remesh voxel 0,8 → decimate ke anggaran segitiga** (30 ribu untuk pulau 540 × 520). Hasilnya disimpan, jadi render berikutnya cepat.

### 7.4 Jebakan
- **Boolean lalu decimate melipat permukaan** (terukur 26% sampel); gambarnya tampak bagus tetapi berkedip di game. Remesh voxel: 0%.
- **Penghalang `NoStand`** setinggi 40 stud bisa menembus lantai di atasnya; `IslandLayout.headroom` sudah memotongnya.
- **Tekstur `GorgeLeaf` tampil kelabu** di seluruh Studio pada 2026-12-24, termasuk di Verdant Gorge. Cek lagi sebelum memakainya.
- **Tekstur baru dari dalam `.glb`** sempat kelabu. Unggah gambarnya sebagai Image, lalu tunggu statusnya `Approved`.
- **`check()` di `island_kit.py` belum mengenal lereng `Flank`** yang curam, jadi bisa melaporkannya tak terjangkau. `report()` sudah mengecualikannya; buktinya tetap jalur asli di Play.
- **Titik uji di balik dinding** terbaca gagal. Periksa letaknya sebelum mengubah denah.

- **Garis pucat di bawah bibir rumput tebing** = balok inti mengintip, karena kulit batunya membulat. Isi `IslandPlansConfig.CliffFrom` untuk tiap pulau ber-`cliff_kit` (sama dengan `CLIFF_FROM`-nya); inti lalu diperkecil dan diberi leher gelap (`Core.Cliff`).
- **Bongkah tebing menonjol ke jalan** di mulut lorong dan di sudut antar-teras. Contoh pembungkusnya: `put()` di `island_extra_LighthousePoint.py`, `boulder()` di `island_extra_ShipbreakerYard.py`. *(AI)* Pulau ketiga yang kena: pindahkan ke `cliff_kit.py`.
- **Bibir teras rendah menembus muka tebing** bila tepinya sejajar dengan teras tinggi. Buat teras rendahnya lebih sempit dan hanya masuk 1,5–3 stud ke bawah teras tinggi; pemeriksa tidak menangkapnya.
- **Bukit 10–17 stud mudah hilang di balik pohon** bila dilihat dari laut. Renggangkan pohon di depannya, dan bandingkan 8 arah lama | baru berdampingan sebelum lapor.
- **Titik isi di atas tumpukan barang** lolos pemeriksa denah (C16 Shipbreaker Yard). Cocokkan dengan jalur asli di Play.

### 7.5 Biaya & Batas
- Corsair's Hollow: 104 ribu segitiga + 20 ribu dasar laut; bukitnya saja ±21 ribu. **Belum dites di HP**, dan Tipe 2 yang ada sudah 83–97 ribu, jadi tambahan bentuk harus dibayar dengan pengurangan di tempat lain *(AI: target tidak melebihi 100 ribu)*.
- **Tanaman lebih berat daripada pulaunya** (dihitung 2026-12-25): Shipbreaker Yard 144 ribu, Lighthouse Point 326 ribu (159 ribu setelah pohon ringan), Raider Outpost 424 ribu segitiga tanaman, melawan 83–97 ribu pulau. Satu pohon Pine 2,6–4,7 ribu, Birch ringan 1,6–2,2 ribu, Hutan Berkabut 0,9–1,4 ribu. Untuk HP, ringankan pohonnya dulu.
- **Tebing dibayar dengan batu lepas:** revisi kedua pulau Tipe 2 tetap ≤ jumlah segitiga lamanya (kulit batu ±10 ribu, menggantikan `Peak` 11–13 ribu).
- Bangunan, titik isi, misi, dan quest pulau lama punya kontrak letak ([[Island_Quests]]). Mengubah bentuk berarti memeriksa ulang semua titiknya.

### 7.6 Merevisi Pulau Lama & Membandingkan *(AI)*
1. **Baca dulu geseran user** di `Workspace.Design` ([[Rojo_and_MCP_Workflow]] 5). Menjalankan ulang skrip denah menghapusnya.
2. **Simpan versi lamanya** sebagai entri `WorldConfig.Map.References` dengan Id & nama sendiri (mis. `..._Old`): Plan, model, dan warnanya. Dua versi lalu bisa dibuka bergantian di showcase, tanpa ikut diundi.
3. Pertahankan tema, ukuran, bangunan utama, dan ide permainannya; yang diubah bentuk tanahnya. Pilih **1–2 teknik per pulau** supaya "sedikit lebih kompleks", dan tiap pulau mendapat teknik berbeda.
4. Kirim ringkasan denah ke user, tunggu persetujuan, baru dibuat.
5. Bandingkan dengan gambar dari sudut yang sama (8 arah + setinggi mata), jumlah segitiga, detik pantai → Beacon, dan persen tertutup dinding.
6. Setelah user memilih, hapus versi yang tidak dipakai.
