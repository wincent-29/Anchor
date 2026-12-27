# World Art Rules — Aturan Baku 3D Dunia & Terrain

> **Status: BAKU** (keputusan user 2026-12-13). Wajib dibaca sebelum memodelkan pulau, tebing, vegetasi, batu, bangunan, benteng, dermaga, atau prop dunia. **Lihat juga gambar referensi terkait** di `vault/References/` sebelum memodelkan (keputusan user 2026-12-22, `AGENTS.md` 1); bila bertentangan, file ini yang menang.
> Cara ekspor/impor, anggaran tris & tekstur, dan ID aset → [[Asset_Pipeline]] bagian D. Hanya user yang boleh mengubah aturan di sini; usulan baru diberi tanda *(AI)*.

## 1. Rumus Utama
**Balok besar bersiluet tegas + tekstur lembut satu warna + cahaya cerah.** *(Keputusan user 2026-12-13: tekstur yang terlalu realistis ditolak karena tidak cocok dengan lingkungan & cahaya Roblox.)*
1. **Bentuk yang bercerita, tekstur yang mendukung.** Susun dari balok dan papan besar, bevel tipis. Jangan menambah detail kecil untuk mengisi bidang kosong.
2. **Tekstur lembut (semi-realistis).** Serat kayu, retak batu, dan helai rumput tetap terlihat dari dekat, tetapi dari jauh tiap bahan terbaca sebagai **satu warna**. Tetap PBR (Base Color + Normal + Roughness), matte `0.85–1.0`.
3. **Kontras rendah di dalam satu bahan, tinggi antar-bahan.** Batu krem, rumput hijau segar, kayu cokelat, dan air biru harus langsung terbedakan.

**Ukuran "lembut" *(AI — dari contoh yang dibuat 2026-12-13)*:**
- Terang-gelap dalam satu tekstur sekitar `±8%`; antar-papan atau antar-balok `±4%`. Satu rona per bahan.
- Garis gelap hanya di celah papan dan sedikit retak batu, tidak pernah hitam. Tanpa mata kayu mencolok, karat tebal, atau noda besar.
- Normal map halus: bila relief masih terlihat dari 100 stud, terlalu kuat.
- **Tes di cahaya Lobby di Studio**, bukan hanya di render Blender. Cahaya hangat dan `Saturation` menambah oranye pada kayu.

| Pakai | Jangan |
|---|---|
| Balok dan papan besar, tepi lurus, bevel tipis | Foto-realistis: serat tajam, retak hitam, banyak noda |
| Satu warna per bahan, detail halus | Polos tanpa tekstur sama sekali, atau gradasi kartun |
| Papan lurus, rapat, lebarnya seragam | Papan miring acak dan ujung bergerigi |
| Batas rumput–batu tegas | Voxel Smooth Terrain & perbatasan yang melebur |

**Warna dasar Lobby *(AI — user belum memilih; ambil dari referensi)*:** batu krem `RGB(190,171,140)`; kayu papan `RGB(139,106,80)`; kayu tiang & rangka `RGB(116,87,65)`; rumput `RGB(52,105,38)`.

### 1.1 Permukaan Bertumpuk (WAJIB, keputusan user 2026-12-19)
Dua permukaan searah yang hampir setinggi akan berkedip dan saling tembus di game (*z-fighting*). Berlaku untuk **semua** model, prop, dan Part, juga greybox.
1. **Dilarang sebidang.** Bila dua bagian saling menumpuk, permukaannya harus berjarak **minimal `0,1` stud**. Lebih baik jauh lebih: geser jelas, atau buat satu bagian jelas lebih besar/kecil (selisih `≥ 0,2` per sisi).
2. **Kalau tidak perlu menumpuk, potong.** Dua kulit yang bertemu (sudut tembok, ujung jembatan gerbang, sambungan lantai) berhenti tepat di tepi, tidak saling masuk.
3. **Tempelan** (bingkai, strap besi, pita batu, simbol bendera) harus menonjol `≥ 0,1` dari alasnya. Goresan yang bersilangan (jangkar, palang pintu) memakai tebal yang berbeda.
4. **Part di game ikut dihitung.** Inti atau kolisi yang terlihat di dalam mesh dikecilkan `≥ 0,2` stud di tiap sisi; selain itu `Transparency = 1`.
5. **Jangan dinilai dengan mata saja.** Skrip Blender wajib memanggil `source/zfight.py` (`zcheck(mesh, balok_dari_game)`) sebelum ekspor. Selama ada tumpukan, ekspor **dibatalkan**; yang boleh diunggah hanya model dengan `PEMERIKSAAN LOLOS`. Dilarang memperlonggar `GAP` supaya lolos.
6. Model rakitan tanpa skrip (Part di Studio) diperiksa dengan aturan yang sama: cek selisih posisi mukanya lewat data, lalu gerakkan kamera pelan dari dekat dan jauh.

7. **Dilarang tembus pandang (2026-12-24, BUG-011).** Roblox tidak menggambar sisi belakang muka, jadi atap, lambung, atau kain yang hanya satu sisi tampak bolong. Kulit melengkung wajib punya sisi luar **dan** dalam, dan inti padatnya mengisi bentuknya supaya kamera tidak masuk. `source/see_through.py` memeriksanya otomatis di `island_model.py`; ekspor batal bila gagal.

## 2. Pulau = Teras Balok Batu (modul mesh Blender)
> Semua pulau mengikuti gaya pulau Lobby (keputusan user 2026-12-24). Langkah membuatnya: [[Island_SOP]].

1. **Teras balok (`CliffTerrain`):** balok batu besar bertumpuk, sisi tegak dan tepi lurus, tinggi undakan `3–8` stud. Tiap balok diputar sedikit (`±5–20°`) supaya garis pantai patah-patah, bukan melengkung. Beberapa balok kecil diletakkan di sudut dan di atas teras.
2. **Garis air (`Shoreline`):** tepi pulau berupa **hamparan pasir menyatu** bertepi lurus dan tebal, seperti lapisan rumputnya, yang langsung turun ke air sampai `Y = -10`, bertingkat supaya bisa dinaiki dari air (keputusan user 2026-12-24: bahannya pasir, **bukan batu/marmer** dan **bukan papan/ubin** yang disusun; juga bukan lereng landai). Rincian: [[Island_SOP]] 2.
3. **Pelat rumput (`TopSurface`):** slab tebal `1–1.5` stud dengan tepi lurus, menjorok `±0.5` stud dari batu. Batu tanpa rumput tetap terlihat di sisi teras & undakan; jalur dan tepi air berupa pasir.
4. **Puncak:** satu kelompok pilar batu tinggi di dekat tengah sebagai siluet (landmark) yang terbaca dari semua arah, makin ke atas makin kecil.

- **Komposisi:** ±70% teras datar untuk aktivitas, ±20% ketinggian dramatis **di tengah, turun ke segala arah** (user 2026-12-24: pulau tidak punya depan & belakang, [[Island_SOP]] 2.3), ±10% jalur naik yang jelas (undakan alami tak rata, bukan tangga batu; [[Island_SOP]] 2.2).
- **Tepat 1 landmark per pulau:** pohon raksasa, puncak balok, atau bangunan/menara. Jalan berkelok menuntun mata ke sana.
- Kontrak Part `Ground` & `Shoal` tetap ada ([[Design_Backlog]] `GM-05`).

## 3. Suasana per Pulau (tidak semuanya tropis)
Aturan bentuk balok & tekstur lembut selalu sama; yang berganti adalah **bahan, vegetasi, kabut, dan cahaya**. Tentukan tema **sebelum** modelling, lalu samakan semua isinya. Lobby = Tropis Cerah. Tema di bawah sudah disetujui user; tema lain boleh diusulkan asal tetap Pirate Murni (fantasi hanya setelah `UnlockedLateGame`).

| Tema | Batu & tanah | Vegetasi | Kabut & cahaya | Bangunan: dinding · rangka · atap *(AI)* |
|---|---|---|---|---|
| **Tropis Cerah** | Krem/abu hangat, pasir krem, rumput hijau segar | Palem, kanopi rindang, semak berbunga | Tipis, **siang cerah: langit biru, awan putih** | Plester putih/krem/kuning pucat · kayu cokelat · atap biru, merah bata, atau hijau |
| **Hutan Berkabut** | Batu tulis gelap berlumut, tanah lembap | Pohon raksasa berkulit kayu tebal, tajuk masif gelap, pakis | Tebal berlapis, hijau-abu kebiruan, teduh | Batu tulis gelap · kayu hampir hitam berlumut · sirap kayu |
| **Pine Forest** (user 2026-12-24; rincian *(AI)*) | Batu abu kebiruan, tanah hutan berjarum | Pinus biasa, bukan redwood | Berkabut kebiruan (user), teduh | Batu abu kebiruan · kayu gelap · sirap kayu |
| **Birch Meadow** (user 2026-12-24; rincian *(AI)*) | Batu abu hangat, padang rumput keemasan | Birch batang putih, sedikit oak, daun kuning-oranye (musim gugur, user) | Tipis, hangat, matahari rendah | Batu hangat · kayu pucat · jerami |
| **Bog** (user 2026-12-24, **bukan swamp**; **hanya Mossy Hollow, jangan dipakai di pulau lain**; rincian *(AI)*) | Tanah gelap, hamparan lumut, genangan dangkal | **Rimbun & serba berlumut (user, acuan [[Ref_World_Bog_ARK]])**: pohon payung rapat, pohon tua bertirai lumut, teratai, alang-alang, pakis | Hijau berkabut (user), kebiruan & tebal | Batu berlumut · kayu lapuk · alang-alang |
| **Ngarai Hijau** (user 2026-12-24, dari foto ngarai; rincian *(AI)*) | Tebing pucat krem-merah muda bercelah tegak, dasar sungai terang, rumput hijau cerah | Hutan hujan lebat di lembah dan di puncak tebing, sulur | Tipis, cerah lembap | Batu pucat · kayu cokelat · sirap kayu |
| **Hutan Redwood** (user 2026-12-27, hanya Tipe 3; rincian *(AI)*) | Batu cokelat abu hangat, tanah merah, pantai pasir | Redwood **raksasa** berkulit merah-cokelat (26–34 stud garis tengah, 260–320 tinggi), tajuk jauh di atas kamera, pakis | Tipis, cerah-teduh | Balok redwood · papan kasar · sirap kayu |
| **Ngarai Kering** | Terakota/merah bata, rumput zaitun-kuning | Pohon tajuk payung, jarang | Debu hangat tipis | Bata terakota · kayu tua kering · genteng tanah liat pudar |
| **Vulkanik** | Basal hitam, abu, retakan menyala | Pohon mati, semak kering | Asap, cahaya oranye rendah | Basal kasar · kayu hangus & besi · pelat batu gelap |

- **Karang Kapur & Tebing Dingin dicoret (user 2026-12-24).** Pulau yang tadinya memakainya menunggu tema baru ([[World_and_Enemies]] 2). **Pulau Tipe 2 memakai ulang tema Tipe 1** (user 2026-12-24; tema = *archetype*). **Redwood / pohon raksasa disimpan untuk Tipe 3** (acuan user: bioma redwood ARK), pulaunya belum dipilih.
- **Tema tanpa vegetasi (gurun, Ngarai Kering) dihindari dulu (user 2026-12-24).** Pulau `LostConvoy` bertema Ngarai Kering ditahan sampai user memilih temanya.
- Kepadatan pohon mengikuti tema, tetapi teras pertarungan & garis pandang ke landmark harus tetap terbuka.
- Kabut memakai `Atmosphere` per pulau dan harus selaras dengan kabut tipe 1 & 2 ([[Map_and_Exploration]] bagian 3). Musuh, jalur, dan Beacon wajib tetap terbaca di HP.

## 4. Vegetasi & Batu
- **Daun (semua tema):** lembar *alpha cutout* di atas inti daun, seperti kit `AO_*` (sudah disetujui user, tetap dipakai). Siluet tajuk bulat-lebar dan padat. Jangan daun kartun atau bola mulus.
- **Batang & bentuk tajuk mengikuti tema:** palem melengkung, kanopi lebar, tajuk payung, cemara bertingkat, atau **massa besar agak kotak untuk Hutan Berkabut** (tetap dibungkus lembar daun). Jangan memakai palem di pulau non-tropis.
- **Tiap tema punya set tanaman sendiri (keputusan user 2026-12-24):** Mossy Hollow pertama hanya memakai ulang tanaman Lobby yang digelapkan, dan user menilai beda tema jadi tidak terasa. Mengganti warna atau ukuran **bukan** tanaman baru. Pakai ulang lintas tema hanya bila tanamannya memang cocok. Pengecualian: pohon buah (wadah makanan) sama di semua pulau supaya langsung dikenali.
  - Tiap set = 2–3 varian pohon + 2–3 varian tanaman bawah yang **siluetnya** berbeda; satu set dipakai semua pulau setema. Gambar set disetujui user dulu, baru dipasang. Pohon ≤ ±5 ribu tris.

  | Tema | Pohon *(AI)* | Tanaman bawah *(AI)* |
  |---|---|---|
  | Tropis Cerah | Kit `AO_*` (palem, kanopi) | Semak berbunga, pakis, pisang |
  | Hutan Berkabut | Raksasa bertajuk kotak berlapis; miring berakar tinggi; mati berlumut | Pakis besar, jamur besar (tanpa cahaya), rumpun lumut |
  | Pine Forest | Pinus tegak (dibuat sedikit lebih tinggi, ±36 stud *(AI)*); varian kedua **dibuat ulang**; pinus muda kerucut (`PineForest`, disetujui user kecuali dua catatan ini) | Semak beri, rumput pucat kebiruan, batang tumbang |
  | Birch Meadow | Birch ramping; birch berumpun; oak lebar (`BirchMeadow`, gambar disetujui user 2026-12-24) | Rumput keemasan, bunga padang, semak jingga |
  | Bog | Payung rapat; payung kembar; pohon tua berdahan berkelok berlumut (`BogPlants`, disetujui user 2026-12-24, terpasang di Mossy Hollow) | Kayu melengkung berlumut, pakis, alang-alang, teratai, kantong semar jingga, hamparan lumut |
  | Hutan Redwood | Redwood raksasa (±240 stud), tinggi, muda (`RedwoodForest`, terpasang di Timberfall Chute 2026-12-27, menunggu penilaian user) | Pakis pedang, semak huckleberry, hamparan semanggi redwood |
  | Ngarai Hijau | Tajuk payung lebar berakar papan; tinggi ramping; condong bersulur (`GorgeForest`, gambar menunggu persetujuan user) | Pakis pohon, talas raksasa, semak lebat |
  | Ngarai Kering | Tajuk payung; kering bercabang | Kaktus, semak duri, rumput kuning |
  | Vulkanik | Hangus; tunggul terbakar | Semak kering, tunas di sela abu |
- **Pohon raksasa (landmark):** pangkal melebar, akar merambat ke batu, kulit kayu beralur besar dan dalam.
- **Batu yang berdiri wajib tampak alami, tidak boleh seperti buatan manusia (user 2026-12-24, wajib).** Berlaku untuk batu besar, puncak, dan batu sudut di semua pulau:
  - **Dilarang:** balok bertumpuk, sambungan mendatar, sisi lurus sejajar, puncak datar seperti tutup kotak, rumput setebal atap di atasnya.
  - **Wajib:** satu massa yang dipahat miring tak beraturan, kaki lebih lebar daripada puncak, satu bahu rompal besar, ada bongkah pendamping dan pecahan kecil di kaki, tertanam di tanah. Tekstur sama dengan teras pulaunya. Rumput hanya di bidang yang hampir datar.
  - **Cara:** `crag()` di `source/natural_rock.py`. `rock_check()` menggagalkan ekspor bila batu masih berbentuk kotak, terlalu jauh dari kolisinya, berlubang, atau tanaman puncaknya menggantung. `strata()` (berlapis) hanya untuk dinding teras & tepi air.
- **Tanpa pohon tertiup angin (user 2026-12-24).** Game ini tidak punya angin, jadi pohon yang badannya tersapu ke satu sisi tidak masuk akal (`PineWind` ditolak). Pohon condong hanya bila sebabnya terlihat, mis. tumbuh di lereng atau akar terangkat *(AI)*.
- **Anti-repetisi (arahan user):** tiap instance wajib beda rotasi Y dan ukuran (`Model:ScaleTo()`), tetap proporsional. Acuan *(AI)*: pohon/palem `0.85–1.18×`, semak `0.75–1.25×`, batu `0.70–1.35×`; tetangga sejenis beda `≥ 0.10×`; pivot dasar tetap tertanam.
- **Kelompokkan** semak–batu–pohon di tepi jalan/tebing; jangan ditebar merata.

## 5. Bangunan & Benteng
**Prinsip (keputusan user):** satu kit bentuk untuk semua pulau, bahan mengikuti tema (tabel bagian 3). Semua bangunan bisa dimasuki. Naik ke atas hanya lewat jalur yang dibuat.

### 5.1 Tampilan
- **Massa:** gabungan 2–3 kotak sederhana beda tinggi, bukan satu kotak. Bentuknya harus terbaca sebagai siluet dari laut. Lantai atas boleh menjorok `1–2` stud dengan penyangga siku.
- **Dinding bersih:** plester satu warna dengan tekstur sangat halus. Kedalaman datang dari **sedikit** elemen: jendela kotak kecil berkusen yang berjajar teratur, satu lis antar-lantai, dan tiang sudut. Rangka silang kayu hanya untuk bangunan penting (Crew Hall, gudang dermaga).
- **Kaki dinding** dari batu, melebar/miring `1–2` stud agar tertanam.
- **Warna pembeda = atap.** Rumah bertetangga memakai warna atap berbeda; dinding tetap terang. Aksen kecil: spanduk, kanopi, lentera, asap cerobong.
- **Atap:** pelana atau limas, *overhang* `1.5–2` stud, balok ujung terlihat, bidang atap lurus dan sederhana.
- **Menyatu dengan medan:** bangunan berdiri di atas teras batu atau seawall tinggi yang berpagar kayu, tersambung tangga/ramp lebar; tidak terlihat ditaruh di atas rumput.
- **Wajah bangunan:** satu fokus per fasad (pintu berlampu, papan nama, atau spanduk) yang menghadap jalan atau laut.

### 5.2 Ukuran *(AI — angka awal, tes dengan karakter di Studio)*
| Bagian | Ukuran (stud) |
|---|---|
| Grid modul | Lebar kelipatan `8` (setengah modul `4`); pivot di sudut bawah, modul saling mengunci |
| Tebal dinding | Rumah `1`; benteng `4` |
| Tinggi lantai | `14` (aula Crew Hall/Fort `18–20`) agar kamera tidak mentok plafon |
| Bukaan pintu | Biasa `6×9`; utama `10×12`; gerbang benteng `16×16` |
| Jendela | `4×5`, ambang `3.5` dari lantai |
| Tangga & lorong | Lebar `≥ 6` (jalur ramai/benteng `≥ 10`); kemiringan `≤ 35°` |
| Jalan di atas tembok | Lebar `≥ 8`; gerigi tinggi `3`, celah `3`; tempat meriam `≥ 10×10` |
| Pilar tembok panjang | Tiap `12–20`, ikut grid (`16` default) |

### 5.3 Kit Modular
- **Potongan:** dinding polos, dinding jendela, dinding pintu, sudut luar/dalam, lantai, atap (lereng, ujung, sudut), tangga, balkon/pagar, trim. Buat kit lebih dulu, baru rakit bangunan.
- **Bahan ganti per tema:** UV semua potongan mengikuti satu susunan trim sheet, jadi ganti tema cukup ganti tekstur, bukan mesh.
- **Variasi:** rumah berdekatan wajib beda minimal 2 hal: susunan massa, tinggi, atap, tone dinding, atau prop.

### 5.4 Jenis Bangunan
| Jenis | Ciri | Interior |
|---|---|---|
| **Crew Hall** (Lobby) | Aula terbesar, jendela hangat, papan nama, cerobong, teras menghadap laut | Lengkap: meja rekrutmen, meja peta, papan quest, meja kru (tanpa bar/alkohol) |
| **Toko / tenda** | Satu sisi terbuka, kanopi kain berwarna, barang dagangan sebagai penanda | Lengkap tapi ringkas; NPC langsung terlihat dari luar |
| **Rumah kota** | `2×2`–`3×3` modul, 1–2 lantai, rangka kayu | Kecil |
| **Gubuk pantai** | Bundar atau `2×2` modul, dinding papan tegak, atap jerami kerucut tebal, jemuran ikan, tungku | Kecil |
| **Gudang dermaga** | Panjang, pintu lebar, crane, peti menumpuk | Kecil, ruang terbuka untuk loot |
| **Menara jaga** | Persegi ramping, melebar di puncak, obor | Tangga saja + pos atas |
| **Benteng** | Massa bertingkat meninggi ke tengah, gerigi + bukaan meriam, ramp lebar, gerbang berlambang. *Footprint* tetap, visual naik kelas: palisade kayu → batu potong → citadel | Lengkap di ruang fungsi (Merchant, gudang barrel); sisanya kecil |
| **Reruntuhan / kuil** | Fasad simetris, lengkungan, relung, patung penjaga balok, sebagian runtuh | Satu ruang dengan fokus di ujung |

### 5.5 Interior
- **Lengkap** hanya untuk bangunan berfungsi. Tiap stasiun interaksi terlihat dari pintu masuk.
- **Kecil** untuk bangunan lain di pulau: 1 ruang (maksimal 2), `3–6` prop besar yang menempel dinding, 1 sumber cahaya, dan minimal 1 alasan masuk (loot, petunjuk, atau tempat berlindung) *(AI)*.
- Masuk langsung tanpa teleport. Pintu berupa bukaan atau daun pintu yang sudah terbuka, supaya AI dan pemain HP tidak tersangkut *(AI)*. Bagian tengah ruang wajib lega, minimal `8×8`.
- Isi ruang harus cocok dengan bentuk luarnya: jumlah lantai, letak jendela, dan tebal dinding sama.

### 5.6 Jalur & Kolisi
- Tembok benteng, balkon, dan menara dinaiki lewat tangga/ramp yang jelas. **Atap tetap solid, tetapi tidak punya akses:** jangan taruh peti, tebing, atau prop yang bisa jadi pijakan di dekatnya (tepi atap `≥ 10` stud dari pijakan terdekat).
- Kolisi memakai Part tak terlihat: dinding kotak sederhana, tangga memakai ramp halus. Trim, kusen, dan prop kecil `CanCollide = false`.
- **Inti pejal untuk bangunan yang dimasuki** *(AI — terbukti di Crew Hall)*: dinding, atap, lantai, dan segitiga gable memakai Part **terlihat** setebal `0.4–0.8` yang tersembunyi di dalam mesh. Kamera Roblox menembus kolisi tak terlihat. Hanya inti ini yang `CastShadow`; mesh besar `CastShadow = false`, karena `CollisionFidelity = Box` membuat ruangan dianggap padat dan lampunya mati.
- Benteng wajib punya minimal 2 jalur naik agar pemain dan AI tidak macet di satu tangga.

### 5.7 Urutan Kerja
**Tema Fortress = hutan tropis lebat (keputusan user 2026-12-19):** batu abu-hijau gelap berlumut, sulur, rumput & tanah, pohon besar, pakis, pisang; pasir hanya jalur tipis di tepi air. Jangan kembali ke batu krem + pasir luas (dinilai "mirip desert").

Pulau & Fortress: layout polos di game harus disetujui user dulu ([[Content_Workflow]] 2.4). Setelah itu:
Blok kasar sesuai grid → **cek skala & kamera dengan karakter di Studio** → bingkai & bevel → trim sheet → interior → prop & lampu → kolisi → cek di ukuran HP. Jangan masuk ke detail sebelum cek skala lolos.

## 6. Dermaga & Jalan Kayu
> **Pulau di Main Game tidak wajib punya dermaga (keputusan user 2026-12-24):** kapal bebas bersandar di mana saja. Dermaga hanya bagian lingkungan yang masuk akal, mis. pulau berpenghuni.

### 6.1 Bentuk
- **Papan** melintang arah jalan, lurus, rapat, lebar seragam `±1.5` stud, celah tipis.
- **Tiang balok besar** (`±2` stud persegi, puncak datar) menembus lantai setinggi lutut–pinggang, berjarak teratur di kedua tepi. Di ujung dan sudut boleh berpasangan. Ini ciri utama dermaga, pengganti pagar tali dan tudung runcing.
- **Dua rel mendatar** menghubungkan tiang di **bawah** lantai. Pagar di atas lantai hanya untuk lantai tinggi.
- **Prop besar dan sedikit** di tepi: tong rebah bertumpuk, peti, crane rangka. Jalur tengah tetap kosong.
- Urutan visual: dermaga rendah → seawall batu → panggung/teras → kota.

### 6.2 Panggung Pelabuhan Tinggi
Lantai kayu `8–12` stud di atas quay, ditopang tiang besar dan **penguat silang X** di tiap bidang, berpagar dua rel. Isinya crane, gudang/toko kecil, dan lentera lengan ganda. Harus punya tangga atau ramp lebar. Di Lobby: satu panggung di antara dua dermaga, untuk Shipwright.

### 6.3 Ukuran yang Bisa Diatur User (wajib)
*(Permintaan user: ukuran plot bisa diubah tanpa merusak model.)*
- Dermaga dirakit oleh **`ProceduralModel`** dari modul mesh pendek (papan, tiang, rel). Mengubah angka di Properties **menambah atau mengurangi modul**; mesh tidak pernah ditarik.
- Attribute *(AI)*: `PlotWidth` (air bersih per kapal), `FingerLength`, `PierWidth`, `PlotsPerSide`. Nilai dibulatkan ke kelipatan modul.
- **Cara ubah:** pilih `Workspace.Lobby.Docks.FishboneDock` → Properties → Attributes. `PierWidth` memilih 10/14/18/22; `DockOffset` digeser otomatis bila dermaga akan menabrak panggung tengah.
- `BoatSlip`, showcase, kolisi, dan lampu ikut dihitung ulang dari angka yang sama. Jangan mengedit hasil generator dengan tangan karena akan hilang; ubah generator atau modulnya.

## 7. Cahaya Hangat
Lentera, obor, dan jendela menyala menandai jalur & tempat aman: `PointLight` `RGB(255, 175, 95)`, `Range 14–22`. Di tema gelap, cahaya ini yang menuntun pemain.

## 8. Cek Sebelum Selesai
- [ ] **`zfight.py` lolos (0 tumpukan), termasuk terhadap Part yang hanya ada di game** (bagian 1.1).
- [ ] Tema pulau disebut, dan batu, vegetasi, kabut, & cahayanya selaras.
- [ ] Siluet + 1 landmark terbaca dari laut dan Drone View.
- [ ] Dari jauh tiap bahan terbaca satu warna; dari dekat seratnya masih ada. Tidak ada retak hitam, tekstur tertarik, atau ubin berulang yang mencolok.
- [ ] Dicek di Studio dengan cahaya sebenarnya, bersebelahan dengan batu, rumput, dan pohon `AO_*`.
- [ ] Tris & tekstur sesuai anggaran [[Asset_Pipeline]] D; trim sheet dipakai ulang; `CastShadow` mati pada prop kecil; kolisi sederhana.
- [ ] Bangunan: ikut grid, bisa dimasuki, kamera tidak mentok, tangga mulus, atap tidak bisa dicapai, rumah tetangga tidak kembar.
- [ ] Jalur jalan, teras tarung, dan kontrak nama/Tag/Attribute tetap utuh.
