# Reference: Gaya World Build, Terrain Pulau & Arsitektur *Arcane Odyssey*

> **Sumber:** Screenshot asli in-game *Arcane Odyssey* (Vetex / VetexGames — `roblox-arcane-odyssey.fandom.com`, 10 gambar lokal di `References/Images/Ref_World_AO_*_2026-12-12.webp`)  
> **Tanggal:** `2026-12-12`  
> **Terkait Design:** [[Map_and_Exploration]] / [[Ship_and_Fortress]] / [[Core_Loop_and_Progression]] / [[Asset_Pipeline]] / [[01_LLM_Rules]]

> **Untuk AI:** file gambar di catatan ini diblokir; pakai blok **Deskripsi gambar** di bawah tiap gambar *(AI, dari pengamatan 2026-12-12; ukuran adalah perkiraan visual)*. Gambar hanya untuk user di Obsidian.

## 1. Ringkasan Visual & Konteks
- **Arah yang Dipilih User (diperbarui 2026-12-12):** yang diambil dari *Arcane Odyssey* adalah **siluet, proporsi, dan gaya bangunannya** (megah, menyatu dengan lautan ombak). **Teksturnya dibuat lebih realistis dan detail** daripada game aslinya, dan modelnya tidak boleh terlalu low-poly. Semua dimodelkan di Blender lalu diekspor `.glb` ([[Asset_Pipeline]] bagian D). Keputusan awal "tekstur bersih, hindari PBR, rakit dari Part/WedgePart" **sudah dibatalkan**.
- **Kunci Visual Utama:** *Arcane Odyssey* **tidak memakai Voxel Smooth Terrain** untuk pulau maupun air. Seluruh daratan, tebing, dan pantai dirakit dari **`BasePart` + `WedgePart` + `CornerWedgePart`** dengan material bawaan Roblox yang lembut (kontras rendah), dipadukan dengan pohon/prop mesh low-poly sederhana di atas lautan Skinned Mesh ombak Gerstner. *(Ini cara game aslinya; proyek kita meniru bentuknya dengan mesh Blender bertekstur.)*

### A. Lampiran Referensi Terrain Pulau, Tebing & Pantai
- **Ravenna — Shining Plains** *(teras blok tebing persegi + pelat penutup rumput tegas + teluk pasir putih)*:
  ![[Ref_World_AO_Terrain_ShiningPlains_2026-12-12.webp]]
  - **Deskripsi gambar:**
    - **Komposisi:** Pandangan udara ke semenanjung rendah yang meruncing ke laut; tebing tinggi di kejauhan, pulau lain samar oleh kabut jarak jauh.
    - **Bentuk:** Daratan tersusun dari teras persegi bertumpuk yang diputar ke sudut berbeda-beda, sehingga garis pantainya bergerigi, bukan melengkung. Tiap teras punya sisi tebing pendek dan pelat rumput di atasnya. Ada kolam kecil di tengah.
    - **Warna:** Tebing merah bata/terakota, rumput hijau zaitun dengan petak kuning kering, pasir krem pucat, laut biru tua berbuih.
    - **Vegetasi:** Pohon bertajuk datar seperti payung tersebar jarang di dataran; palem hanya di pasir.
    - **Yang dipakai:** Teras bertingkat dengan arah acak, pasir sebagai sabuk tipis di kaki tebing, dan kepadatan pohon yang jarang agar siluet terbaca.
- **Limestone Key** *(pulau karang rendah bertingkat / stepped slabs, `Slate` krem-kapur + strip `Grass` tipis + palem)*:
  ![[Ref_World_AO_Terrain_LimestoneKey_2026-12-12.webp]]
  - **Deskripsi gambar:**
    - **Komposisi:** Dilihat dari permukaan air ke tepi pulau karang rendah; pulau serupa berlapis di latar.
    - **Bentuk:** Pelat batu lebar dan rendah yang ditumpuk seperti anak tangga. Beberapa pelat turun sampai ke air sehingga berfungsi sebagai tangga alami. Tepi pelat lurus dengan sedikit kemiringan.
    - **Warna:** Batu krem-kapur dengan urat halus, strip rumput hijau tua tipis di bibir atas, laut biru keabuan dengan kilau matahari.
    - **Vegetasi:** Pohon besar berdaun lebat dan gelap berbatang tebal, diselingi palem di area batu terbuka. Ada siluet patung batu di bawah pohon kiri.
    - **Yang dipakai:** Tangga batu alami dari air ke darat, urat batu halus, dan rumput yang hanya menjadi bibir tipis.
- **Elm Island** *(pulau kecil: blok tebing rendah, gubuk, dermaga kayu sederhana, dan 1 pohon hero raksasa sebagai penanda siluet)*:
  ![[Ref_World_AO_Terrain_ElmIsland_2026-12-12.webp]]
  - **Deskripsi gambar:**
    - **Komposisi:** Dilihat dari ujung dermaga ke arah pulau kecil. Pohon raksasa di kiri mengisi hampir separuh tinggi gambar; tiang kapal terlihat di kanan.
    - **Bentuk:** Dinding batu rendah di kiri-kanan mengapit celah masuk dermaga. Gubuk bundar berdinding papan tegak dengan atap jerami kerucut berlapis. Batang pohon hero melebar di pangkal dan akarnya merambat ke batu.
    - **Warna:** Batu cokelat-krem, rumput hijau terang, papan dermaga cokelat keabuan, langit toska cerah.
    - **Detail:** Papan dermaga memanjang searah jalan, tiang tambat kotak besar di ujungnya, jemuran ikan/kain pada rangka kayu, api masak yang memberi pantulan oranye ke dinding batu, sulur menggantung dari tajuk.
    - **Yang dipakai:** Satu pohon hero sebagai penanda pulau, dermaga yang langsung menyambung ke celah tebing, dan sumber cahaya hangat kecil.
- **Ravenna Wilderness** *(dinding tebing faset lebar `Slate`/`Sandstone` + jalan setapak batu + pohon kanopi datar)*:
  ![[Ref_World_AO_Terrain_RavennaCliffs_2026-12-12.webp]]
  - **Deskripsi gambar:**
    - **Komposisi:** Padang rumput di depan, dinding tebing raksasa naik diagonal dari tengah ke kanan atas.
    - **Bentuk:** Tebing berupa bidang faset sangat lebar dan miring, dengan tonjolan vertikal tajam dan lipatan dalam. Di kakinya ada balok batu kecil sebagai transisi ke tanah.
    - **Warna:** Oranye-terakota hangat dengan bayangan cokelat-ungu, rumput hijau dan petak gandum kuning, langit biru berawan krem.
    - **Vegetasi:** Pohon batang melengkung, tajuk oval datar, daun hijau kekuningan; bayangannya jatuh jelas di tebing.
    - **Detail:** Jalan setapak bata merah selebar 1–2 orang memotong rumput.
    - **Yang dipakai:** Kontras skala antara tebing besar berbidang lebar dan pohon kecil, serta batu transisi di kaki tebing.
- **Wind-Row Ravine** *(tebing vertikal monumental dari susunan balok batu bertingkat / buttress)*:
  ![[Ref_World_AO_Terrain_WindRowRavine_2026-12-12.webp]]
  - **Deskripsi gambar:**
    - **Komposisi:** Dilihat dari dasar ngarai sempit; dua dinding tebing mengapit celah langit di tengah, hutan cemara membingkai kiri dan kanan.
    - **Bentuk:** Dinding hampir tegak dari balok vertikal raksasa dengan kedalaman berselang-seling seperti pilar penopang. Beberapa balok menjorok di bagian atas sebagai langkan.
    - **Warna:** Batu abu-biru pucat bertekstur kasar, cemara hijau-toska sangat gelap, suasana dingin dan teduh.
    - **Vegetasi:** Cemara tinggi bertingkat dengan ranting terkulai; pohon kecil juga tumbuh di bibir tebing.
    - **Yang dipakai:** Irama vertikal maju-mundur pada tebing tinggi dan langkan di puncak. Cocok untuk pulau tipe dingin/berbahaya, bukan Lobby tropis.

### B. Lampiran Referensi Fortress, Dermaga & Bangunan Kota
- **Fort Castrum** *(benteng pertahanan pantai: fondasi miring / wedge batter, dinding tebal, crenellations rapi, menara sudut)*:
  ![[Ref_World_AO_Build_FortCastrum_2026-12-12.webp]]
  - **Deskripsi gambar:**
    - **Komposisi:** Dilihat dari halaman tanah ke bangunan benteng utama; menara kubus besar di kiri depan, pos pertahanan rendah di kanan jauh.
    - **Bentuk:** Massa bertingkat: tembok luar rendah, badan utama, lalu kelompok menara persegi di puncak. Menara depan sedikit menyempit ke atas. Ramp lebar miring lurus menuju atas tembok.
    - **Warna:** Balok batu krem-abu dengan nat jelas, tanah cokelat kemerahan, cahaya senja oranye melawan langit biru-ungu.
    - **Detail:** Gigi benteng (*crenellation*) persegi di semua tepi atas, gerbang beratap segitiga dengan lambang merah di atas pintu gelap, menara kecil beratap pelana yang menjorok, bendera, pintu kayu, tumpukan peti, api unggun, dan asap.
    - **Yang dipakai:** Siluet bertingkat yang meninggi ke tengah, ramp lebar ke atas tembok, dan gerbang berlambang sebagai titik fokus.
- **Fort Talos** *(benteng militer bertingkat menyatu langsung dengan tebing pantai + tangga batu lebar, obor, dermaga bawah)*:
  ![[Ref_World_AO_Build_FortTalos_2026-12-12.webp]]
  - **Deskripsi gambar:**
    - **Komposisi:** Dilihat dari depan-bawah; jalur naik berkelok dari dermaga di kanan bawah ke benteng di atas.
    - **Bentuk:** Tembok batu menyambung langsung ke tebing alami tanpa celah. Jalur berupa ramp bata dengan bordes, dibatasi tembok pendek yang tepinya turun bertahap mengikuti kemiringan.
    - **Warna:** Balok batu krem-abu, tebing cokelat-oranye polos bertekstur kasar, lantai ramp bata cokelat, bendera merah tua berlambang pucat.
    - **Detail:** Pilaster tipis vertikal pada tembok panjang, obor kecil berjarak teratur di sepanjang jalur, spanduk berpasangan mengapit gerbang, pohon rindang di teras rumput, barrel di dermaga.
    - **Yang dipakai:** Benteng yang tumbuh dari tebing, jalur naik berkelok dengan obor, dan spanduk sebagai aksen warna 10%.
- **Silverhold** *(markas laut batu abu terang, dermaga batu lurus, teras rumput, menara beratap limas gelap)*:
  ![[Ref_World_AO_Build_Silverhold_2026-12-12.webp]]
  - **Deskripsi gambar:**
    - **Komposisi:** Dilihat dari laut; satu kastel memenuhi pulau batu kecil, dermaga batu menjulur ke kiri depan.
    - **Bentuk:** Badan tengah beratap pelana, dikelilingi 4–5 menara persegi ramping dengan tinggi berbeda dan atap limas runcing. Kaki bangunan berupa batu yang melebar ke laut.
    - **Warna:** Batu abu sangat terang, atap dan spanduk biru-abu gelap, rumput hijau sebagai satu-satunya warna hidup, kabut laut ungu-merah muda.
    - **Detail:** Jendela persegi kecil berjajar di puncak menara, spanduk gelap berlambang putih pada badan dan menara, teras rumput bertingkat dengan pohon di depan pintu, dermaga dari balok batu rendah tanpa pagar.
    - **Yang dipakai:** Siluet menara beda tinggi yang terbaca dari laut, palet terbatas, dan dermaga batu lurus.
- **Palo Town** *(pelabuhan & kota pantai: dermaga `WoodPlanks` bertiang pancang, crane kayu, barrel, seawall `Cobblestone`, rumah plester beratap `WedgePart`)*:
  ![[Ref_World_AO_Build_PaloTown_2026-12-12.webp]]
  - **Deskripsi gambar:**
    - **Komposisi:** **Acuan utama dermaga.** Dilihat dari atas jalur dermaga yang menjorok diagonal menuju kota; kapal bertiang di kiri, tembok laut dan rumah di latar.
    - **Bentuk:** Papan dipasang **melintang** terhadap arah jalan dengan celah tipis antarpapan. Balok tepi tebal membingkai sisi lantai. Tiang persegi tebal menembus lantai setinggi kira-kira lutut–pinggang, dihubungkan palang horizontal di luar tepi dan di bawah lantai.
    - **Warna:** Kayu cokelat sedang dengan serat jelas dan sambungan lebih gelap, laut biru tua, tembok batu bulat abu, rumah plester krem/kuning/putih beratap biru, merah, atau hijau.
    - **Detail:** Barrel kayu pucat bergelang besi bertumpuk 4, peti berbingkai silang, tonggak tambat kotak, crane kayu miring dengan tali, kios berkanopi biru-putih, tangga miring di tembok laut, pagar pembatas di atasnya, asap cerobong.
    - **Yang dipakai:** Papan melintang + balok tepi + tiang tebal berirama teratur, kelompok barang di tepi (bukan di tengah jalan), dan urutan dermaga → tembok laut → kota.
- **Sailor's Lodge** *(dermaga kayu lepas pantai dengan tiang pancang silang / cross-bracing, crane kargo, bangunan kayu-plester)*:
  ![[Ref_World_AO_Build_SailorsLodge_2026-12-12.webp]]
  - **Deskripsi gambar:**
    - **Komposisi:** Dilihat dari bawah dekat permukaan air saat senja, hampir berupa siluet; kapal layar merapat di kanan dan kiri.
    - **Bentuk:** Anjungan kayu tinggi di atas laut, lantainya jauh di atas air. Di atasnya bangunan utama bertingkat yang mengecil ke puncak, diapit dua gubuk beratap limas di ujung.
    - **Warna:** Kayu cokelat tua hampir hitam, dinding plester krem, langit oranye–merah muda–ungu, laut ungu.
    - **Detail:** Tiang pancang tinggi dengan penguat silang X di antara tiang, tangga dan bordes di bawah anjungan, crane kargo menjorok di ujung, lampu tiang bercabang, pagar tipis di tepi.
    - **Yang dipakai:** Penguat silang di bawah lantai, siluet bertingkat, dan crane di ujung. Ketinggian anjungannya terlalu tinggi untuk dock Lobby (lantai `MainPier` tetap `Y = +3.5..4`).

---

## 2. Bedah Teknis di Roblox

### A. Formula 3-Lapis Terrain Pulau (Tanpa Voxel Smooth Terrain)
> Nama material di bagian A & B adalah bahan di game aslinya. Di proyek kita nama itu menunjukkan **tekstur realistis** yang dibuat di Blender, bukan `Enum.Material`.

Kenapa pulau terlihat bersih (tidak buram/berisik seperti Smooth Terrain atau PBR realistis):
1. **Nol Blending Voxel:** Pada Smooth Terrain, perbatasan `Grass` dan `Rock` melebur buram. Di *Arcane Odyssey*, pelat rumput (`TopSurface`) diletakkan sebagai **`Part` tipis terpisah (`1–1.5` stud, sering menonjol `0.25–0.5` stud)** tepat di atas balok tebing (`CliffTerrain`). Garis batas tegas ini membuat bentuk pulau langsung terbaca tajam dari **Drone View** maupun jarak jauh di laut.
2. **3 Slot Material Semantik per Bioma:**
   | Slot | Peran Geometri | Material Roblox Utama | Arah Palet Warna |
   | :--- | :--- | :--- | :--- |
   | **`Shoreline`** | Pantai landai & rok bawah air (`WedgePart` turun sampai `Y = -10` di bawah palung ombak) | `Sand` (tropis), `Slate`/`Ice` (batu/es) | Pasir krem hangat (`#DFCA9F` – `#E6D5AC`), tidak kuning neon |
   | **`CliffTerrain`** | Badan tebing vertikal, teras bertingkat (*stepped blocks*), tebing kembar/lengkungan | `Slate` (utama), `Limestone` / `Sandstone` | Abu batu hangat (`#8C887E`), krem kapur (`#B8A98E`), atau terakota (`#A86E52`) |
   | **`TopSurface`** | Pelat penutup datar tempat pemain berjalan & bertarung | `Grass` / `LeafyGrass` | Hijau zamrud segar (`#55904E`), hijau zaitun (`#7D9A48`), atau jingga musim gugur (`#C27D38`) |
3. **Komposisi Siluet Pulau (*Wedding-Cake Terraces*):**
   - **70% dataran/teras rata** (`Part` lebar tanpa gundukan kecil) → pergerakan & pertarungan nyaman di mobile, tidak nyangkut di lereng.
   - **20% vertikalitas dramatis** dipusatkan di satu sisi (1 tebing tinggi / menara batu / celah jurang) ketimbang bukit acak di seluruh pulau.
   - **10% jalur naik jelas** berupa tanjakan `WedgePart` atau tangga batu dari pantai/dermaga ke teras atas.

### B. Formula Arsitektur Bangunan, Fortress & Dermaga (Kit Modular Blender)
- **Rahasia Siluet ("Trim Framing"):** Dinding tidak pernah dibiarkan rata polos. Setiap bidang dinding dibingkai elemen timbul (`0.25–0.5` stud):
  - **Fondasi bawah (*Plinth / Wedge Batter*):** `1–2` stud lebih lebar/miring di kaki dinding agar bangunan terasa tertanam kokoh ke batu/tanah (lihat *Fort Castrum*).
  - **Pilar Sudut (*Pilasters / Timber Posts*):** Tiang batu di tiap sudut benteng atau balok kayu gelap (`Wood`) di sudut bangunan kota, diulang tiap `12–20` stud pada tembok panjang.
  - **Lis Sabuk (*Stringcourse*) & Gerigi Benteng (*Crenellations*):** Lis horizontal pemisah lantai; puncak benteng memakai *merlon* kotak berjarak rapi dengan topi tipis (`0.2` stud) dan bukaan meriam.
- **Hierarki 3 Warna & Material (70 / 20 / 10):**
  - **70% Massa Dinding:** `Brick` / `Cobblestone` / `Slate` warna batu pasir pucat untuk Fortress; `Concrete` / `SmoothPlastic` warna krem/kuning hangat untuk bangunan Lobby/kota.
  - **20% Bingkai Struktur:** Batu potong sedikit lebih terang/gelap pada benteng, atau kayu cokelat tua (`Wood`) pada rumah & dermaga.
  - **10% Aksen:** Atap miring `WedgePart` (`Slate`/`Brick` merah terakota atau biru-abu gelap) dengan *overhang* `1.5–2` stud + spanduk kain & cahaya hangat lentera/obor (`PointLight` oranye hangat `RGB(255, 175, 95)`).
- **Dermaga Kayu (*Rustic Timber Piers* — Palo Town & Sailor's Lodge):**
  - Lantai `WoodPlanks` dibingkai balok tepi `Wood` lebih gelap, ditopang tiang pancang vertikal tebal sampai ke bawah air + palang silang (*diagonal cross-bracing*) *bollard* tambatan kapal, crane kargo, dan barrel.
- **Integrasi dengan Tebing (*Fort Talos*, *Silverhold*):** bangunan besar menyatu langsung dengan tebing bertingkat lewat tangga batu lebar dan seawall `Cobblestone`.

### C. Ide Implementasi Scripting & Prosedural
- **Procedural / Prefab Hybrid Pulau (`GM-05`):** Pulau disusun dari **modul mesh Blender** (tebing, pantai, pelat rumput) per bioma dengan tekstur bersama, dirakit sebagai prefab atau oleh generator. `Anchored = true`, `CastShadow` mati pada detail kecil, kolisi memakai Part sederhana *(AI)*.
- **Upgrade Visual Fortress (`GM-02`):** Satu *footprint* modular yang sama dapat naik kelas secara visual per level upgrade menggunakan bahasa bentuk *Arcane Odyssey* *(AI)*: Palisade Kayu → Benteng Batu Potong (*Fort Castrum*) → Citadel Bertingkat (*Fort Talos* / *Silverhold*).

---

## 3. Kebutuhan Aset Produksi
- **Blender 5.3 Lokal (`.glb` → Open Cloud, Realistis & Bertekstur):**
  - **Kit Bangunan & Terrain:** modul tebing/pantai/rumput, dinding/menara/tangga/gerigi Fortress, dinding plester + rangka kayu + atap Lobby, dan modul dermaga (lantai papan, balok tepi, tiang pancang, palang silang).
  - **Aset Hero & Mekanik:** Kapal modular (`StarterShip` dll.), meriam, roda kemudi, Beacon.
  - **Vegetasi & Prop:** Palem pantai, pohon kanopi, 1–2 pohon raksasa (*hero tree*), barrel, peti kayu, crane kargo, lentera besi/kuningan, obor dinding, spanduk kain.
- **Native Roblox (VFX & Lighting):**
  - Menyatu langsung dengan **Lautan Skinned Mesh Gerstner** (`OceanPatch`) dan **Warm Tropical Pirate Daylight** yang sudah aktif di Place 2, ditambah titik cahaya hangat (`PointLight`) di lentera dermaga & gerbang Fort.
- **Figma / ElevenLabs:** Tidak terdampak langsung (tetap mengikuti **UI Style C** yang sudah selaras warna krem-kayu hangatnya).

---

## 4. Takeaways for Roblox Pirate Survival
- [x] **Terrain Pulau 3-Lapis Tanpa Smooth Terrain:** pasir pantai/rok bawah air + tebing berbidang tegas + pelat rumput menjorok, sebagai modul mesh Blender bertekstur untuk `GM-05` dan `LB-01` (di-merge ke [[Map_and_Exploration]], [[01_LLM_Rules]], [[Asset_Pipeline]]).
- [x] **1 Landmark Siluet per Pulau:** Setiap pulau punya 1 penanda vertikal mencolok (tebing puncak/Beacon, pohon hero besar, atau reruntuhan/menara) agar mudah dibaca dari Drone View & kejauhan.
- [x] **Arsitektur Modular Berbingkai (*Trim-Framed*) untuk Fortress, Dock & Lobby:** kit modular Blender dengan tekstur realistis, pembagian bahan 70/20/10 (di-merge ke [[Ship_and_Fortress]], [[Asset_Pipeline]], [[Design_Backlog]]).
