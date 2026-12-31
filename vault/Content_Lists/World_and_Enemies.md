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
- Semua angka untuk **1 pemain**. Tambahan tool & musuh menurut ukuran kru tetap dari `Balancing/Modes.CrewScaling`.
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
- Tabel ini hanya pulau biasa; pulau cerita: [[Distress_Signal]]. Barrel per pulau yang pasti butuh kode kecil di `IslandPlanner` (belum ada).

### 2.0 Kunci Beacon (arahan user 2026-12-22)
Syarat menyalakan Beacon **harus masuk akal**: ada alasan fisik kenapa monolith belum bisa dinyalakan. Setelah kuncinya terbuka, Beacon dinyalakan seperti biasa (tahan `E`).

| Kunci | Alasan fisik | Dipakai di |
| :--- | :--- | :--- |
| **Guarded** | Musuh berjaga di monolith. Kalahkan semuanya | Semua Tipe 1 |
| **Broken Monolith** (user 2026-12-24) | Monolith rusak dan harus dinyalakan ulang seperti generator. Selama mengisi daya, gelombang musuh menyerbu; jaga supaya monolith tidak dirusak sampai Beacon menyala | Tipe 2 |
| **Missing Gem** *(AI: nama)* | Batu inti monolith hilang dan disimpan di dalam **outpost musuh** (user 2026-12-24). Rebut **Beacon Gem**, bawa kembali, lalu pasang sebagai pengisi daya lampunya. Dibawa seperti Treasure, jadi tangan penuh | Tipe 2, Tipe 3 |
| **Flame Carrier** (user 2026-12-24) | Lampu monolith padam. Ambil api dari kuil di pulau itu dalam bentuk **lentera** dan bawa ke Beacon. Pembawanya tidak bisa menyerang dan harus dilindungi; saat solo, api bisa ditaruh dulu untuk bertarung | Tipe 2 |
| **Blocked Path** | Monolith terlihat, tetapi jalannya tertutup. Buka lewat quest | Tipe 3, Havenbrook |

- **Tipe 1 selalu pertarungan saja.** Tipe 2 = pertarungan + satu syarat tambahan. Tipe 3 = dibuka lewat beberapa babak cerita.
- **Syarat Tipe 2 selalu campuran, tidak pernah murni pertarungan (user 2026-12-24).** Tiga syaratnya: **Broken Monolith, Missing Gem, Flame Carrier**. **1 syarat = 2 pulau** untuk sekarang (user).
- **Pulau Missing Gem (user 2026-12-24):** musuhnya padat, outpost-nya lebih besar & lebih bagus, dan musuh di outpost lebih banyak **dan lebih berat** daripada di pulau tanpa Missing Gem, karena misi ini tidak memunculkan musuh baru sama sekali.
- *(AI)* Broken Monolith yang HP-nya habis tidak gagal permanen: pengisian berhenti dan sebagian daya hilang, lalu bisa dinyalakan ulang.
- *(AI)* Beacon Gem yang jatuh ke laut atau ditinggal pembawanya kembali ke tempat asalnya, supaya pulau tidak pernah buntu.

#### Musuh Misi / *Spawning Enemies* (Draft, user 2026-12-24, belum ada kodenya)
Musuh yang terus bermunculan selama misi Beacon berjalan. **Berbeda dari musuh penjaga / *roaming* seperti di Tipe 1**, yang sudah ada di pulau dan tidak bertambah.

| Misi | Mulai muncul | Berhenti muncul | Musuh yang sudah ada di pulau |
| :--- | :--- | :--- | :--- |
| **Broken Monolith** | Monolith dinyalakan ulang | Batas waktu habis = daya penuh | Sedikit |
| **Flame Carrier** | Lentera **diangkat** | Lentera **ditaruh** (jeda), atau sampai di Beacon (selesai) | Sedikit |
| **Missing Gem** | Tidak ada | – | **Banyak & berat**, penyeimbang dua misi lain |

- **Muncul terus-menerus** dari pemicu sampai batas waktu atau tujuannya tercapai (user), bukan sejumlah gelombang tetap.
- **Lentera ditaruh = tidak ada musuh baru** (user), supaya pertarungannya bisa selesai. Musuh yang sudah muncul tetap menyerang; diangkat lagi = mulai muncul lagi.
- **Animasi muncul: musuh keluar dari kabut** (user).
- *(AI)* Kabut mengepul `≥ 1,5` detik sebelum musuh keluar, `≥ 25` stud dari pemain ([[Island_SOP]] 6.1).
- *(AI)* Angka awal, cara memilih titik kabut, dan state tiap misi: [[Island_Quests]] 2.7, 3–5.
- *(AI)* Musuh misi tidak menjatuhkan Gold atau item, supaya lentera tidak dipakai untuk mencari Gold tanpa batas.
- *(AI)* Lentera yang jatuh ke laut kembali ke kuil. Lentera yang ditaruh tidak bisa dirusak musuh.
- *(AI)* Dua misi ini memakai faksi The Fog, supaya "keluar dari kabut" masuk akal. Missing Gem memakai Raiders, pembuat outpost.

### Pulau Tipe 1 (Kecil: Fokus Resource)
Tidak ada guard di Tipe 1.

| ID Prefab | Nama | Suasana · Landmark | Kunci Beacon | Ciri khas | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `T1_Palms` | **Three Palms** | Tropis Cerah · 3 palem raksasa | Guarded: 2 Marauder + 3 Pirate di Beacon, 2 Pirate bersembunyi di Hidden Cove (jumlah: user 2026-12-24) | X selalu di bawah salah satu palem; bayangan palem menunjuk yang benar | `[/]` Denah & model baru, terbuka dari semua arah (2026-12-24), menunggu penilaian user |
| `T1_AmberMeadow` | **Amber Meadow** *(AI: nama; dulu Crab Rock, ganti nama sesuai tema: user 2026-12-24)* | **Birch Meadow** (user 2026-12-24) · batu mirip kepiting | Guarded: Drowned mengepung monolith | Drowned bersembunyi di pasir basah, terlihat dari gelembungnya | `[/]` Model terpasang (2026-12-24, terbuka dari semua arah), menunggu penilaian user |
| `T1_MossyHollow` | **Mossy Hollow** | **Bog** (user 2026-12-24; tanaman Bog terpasang, batu & tanah masih warna Hutan Berkabut) · batang pohon raksasa berongga | Guarded: Skeleton bangkit dari sela akar di sekitar monolith | Batang berongga = jalan memutar untuk menyergap dari belakang | `[/]` Denah & model baru, terbuka dari semua arah (2026-12-24), menunggu penilaian user |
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
**Guard (user 2026-12-24):** pulau dengan **1 guard** = langsung bisa diajak tanpa quest; pulau dengan **lebih dari 1 guard** = **semuanya lewat quest**, tidak ada yang langsung ikut ([[Entities_and_AI]] 1.2). **Raider Outpost = 2, Lighthouse Point = 2, Shipbreaker Yard = 1** (user); *(AI)* pulau Tipe 2 biasa lainnya juga paling banyak 2, supaya Tipe 3 (2 guard + legendary) tidak kalah. **Hadiah lain:** kadang Treasure, tidak pernah senjata legendary (tier 3).

#### Isi Outpost Musuh (user 2026-12-24)
Tipe 2 berisi beberapa outpost buatan musuh, dan tool disembunyikan di dalamnya. **Pakai daftar ini saat merancang atau mencari ide pulau.** Ide di tabel *(AI)*, diminta user untuk dicatat.

| Isi | Cara main | Pemakaian *(AI)* |
| :--- | :--- | :--- |
| **Locked Armory** | Tool terlihat di balik jeruji. Kuncinya dibawa satu musuh bertanda, atau masuk lewat lubang di dinding belakang | Tetap |
| **War Table** | Peta di meja komandan menandai satu Treasure atau pulau terdekat | Tetap |
| **Claim the Outpost** | Ganti bendera musuh dengan bendera kru, lalu muncul peti hadiah | Tetap |
| **Hidden Stash** | Tool di balik lukisan, bawah lantai papan, atau atas menara; selalu ada petunjuk visual | Variasi |
| **Alarm Bell** | Hentikan pelari sebelum ia membunyikan lonceng. Lonceng memanggil kelompok musuh lain yang **sudah ada** di pulau, tidak memunculkan musuh baru *(AI)* | Variasi |
| **Mounted Cannon** | Rebut meriam outpost, pakai melawan musuh atau untuk membuka jalan | Variasi |
| **Zipline / Cargo Lift** | Jalan cepat antar menara, terbuka setelah outpost direbut | Variasi |
| **Supply Sabotage** | Rusak gudang musuh, Aggressive Wave berikutnya lebih lemah | Variasi |

**Pembagian (user 2026-12-24):** 1 misi = 2 pulau, dan temanya diambil dari tema Tipe 1 (tema = *archetype*, dipakai ulang beserta set tanamannya). Pilihan pulau, tema, dan rincian di bawah *(AI)*, diserahkan user ke agen; tiap tema dipakai sekali.

| ID Prefab | Nama | Tema · Landmark | Misi Beacon | Guard | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `T2_Harbor` | **Abandoned Harbor** | Tropis Cerah · kapal andalan Drowned di dermaga (user 2026-12-26) | **Broken Monolith:** monolith di alun-alun batu (`Harbor Square`) padam. Nyalakan ulang, lalu jaga selagi musuh datang dari air dan sela gudang. **Setelah itu kru bebas pergi** (user) | 1 guard (user): Harbormaster di kantornya, langsung bisa diajak. Pengganti guard kedua = side quest kapal (rincian di bawah tabel) | `[/]` 370 × 318; model rev 1 **terpasang di Main Game** (2026-12-26, 138 ribu segitiga), menunggu penilaian user & Save Place |
| `T2_ShipbreakerYard` | **Shipbreaker Yard** | Hutan Berkabut · kapal setengah dibongkar | **Broken Monolith:** monolith berdiri di tengah galangan yang terbuka ke banyak arah. Musuh datang dari kabut di antara rangka kapal | Tukang kapal di bengkelnya, satu-satunya guard di sini (user 2026-12-24); misi & susunan musuh: [[Island_Quests]] 3 | `[/]` 370 × 318, ukuran disetujui; model rev 3 "galangan tersembunyi" terpasang (2026-12-25: Lookout Hill 16,8, Gull Rock 15,4, Broken Tooth 15,4), menunggu penilaian user; script: [[Design_Backlog]] `SC-*` |
| `T2_Outpost` | **Raider Outpost** | Pine Forest · menara kayu | **Missing Gem:** Gem disimpan di markas utama yang dijaga Kapten. Rebut, lalu bawa ke monolith di luar markas | 2 guard, jadi keduanya lewat quest: pengintai di kurungan bawah menara dan murid pandai besi (rincian di bawah tabel) | `[/]` 370 × 318; alur, 2 guard, & quest disetujui user; model terpasang (2026-12-24), menunggu penilaian user; script: [[Design_Backlog]] `SC-09`–`SC-15` |
| `T2_SmugglersDen` | **Smuggler's Den** | Ngarai Hijau · lambung kapal melintang di atas ngarai sebagai jembatan | **Missing Gem:** Gem di gudang ujung ngarai, monolith di luar. Tiga jalan masuk: dasar sungai, jalan tebing, jembatan kapal (rincian di bawah tabel) | 1 guard: mantan penyelundup, langsung bisa diajak | `[/]` 370 × 318; model rev 2 terpasang di Main Game (2026-12-27), menunggu penilaian user & Save Place |
| `T2_SailorsRest` | **Sailor's Rest** (ganti Sunken Ruins) | Hutan Berkabut · bukit penuh makam, satu nisan besar di arena kapten (haluan kapal raksasa **dihapus user 2026-12-27**) | **Flame Carrier:** ambil lentera di rumah api, bawa ke monolith lewat jalan makam yang melingkari bukit (rincian di bawah tabel) | 1 guard: Gravekeeper, langsung bisa diajak | `[/]` 370 × 318; model rev 3 terpasang di Main Game (2026-12-27), menunggu penilaian user & Save Place |
| `T2_Lighthouse` | **Lighthouse Point** | Birch Meadow · mercusuar mati | **Flame Carrier:** kuil api di satu ujung pulau, monolith di ujung seberangnya (user 2026-12-24). Bawa lentera melewati bukit mercusuar | 2 guard (user 2026-12-24), jadi keduanya lewat quest: penjaga mercusuar & penjaga lonceng (rincian di bawah tabel) | `[/]` 370 × 318; model rev 3 "tebing & lorong" terpasang (2026-12-25), menunggu penilaian user; rincian di bawah tabel; script: [[Design_Backlog]] `SC-16`–`SC-18` |

| Nama | Barrel | Crate | Pohon buah | Total | Tool (titik) | X | Musuh yang sudah ada *(AI)* | Musuh misi, solo *(AI)* |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **Abandoned Harbor** | **4** | 6 | 2 | 12 | 0–3 (8) | 2–3 | Banyak **Drowned** (user 2026-12-26). *(AI)* **29** titik: 18 di dermaga, 10 di kapal, 1 kapten `Tide Warden` di kabin | ±15 |
| **Shipbreaker Yard** | **5** | 7 | 0 | 12 | 0–3 (8) | 2–3 | Ditentukan user setelah musuhnya jadi (2026-12-24); 25 titik disiapkan | ±15 |
| **Raider Outpost** | **5** | 5 | 1 | 11 | 0–3 (8) | 2–3 | **28** Pirate: 19 M (termasuk Kapten), 9 R; 16 di markas utama, separuhnya subspesies sedang | – |
| **Smuggler's Den** | **5** | 8 | 0 | 13 | 0–3 (8) | 2–3 | **26** Pirate: 18 M, 8 R; 14 di bagian dalam ngarai, separuhnya subspesies sedang | – |
| **Sailor's Rest** | **4** | 4 | 3 | 11 | 0–3 (8) | 2–3 | **14** Skeleton: 11 M, 3 R | ±10 |
| **Lighthouse Point** | **4** | 5 | 0 | 9 | 0–3 (8) | 2–3 | **14**: 8 Skeleton (6 M, 2 R), 6 Drowned (5 M, 1 R); letak: Beacon Point 3, Fire Shrine 5, Boathouse 3, Oil House 3 | ±10 |

- **Alur per pulau** (Kenal → Uji → Puncak → Lega) versi lama dihapus karena misinya berubah. Dibuat ulang lewat kartu alur [[Island_SOP]] 6.3 sebelum denah.
- **Abandoned Harbor (arahan user 2026-12-26):** pulaunya memang sebuah dermaga, daratan alami hanya sedikit. Drowned menghuninya dan sedang memanen komponen kapal: 8 bangkai kapal, tumpukan tiang, papan, meriam, layar, kemudi, dan jangkar. Ide pelabuhan yang hidup lagi ditolak user.
  - **Side quest opsional (user):** tidak memengaruhi monolith, hanya menambah hadiah. Masuki kapal d4 Drowned yang bersandar (tidak berlayar, berinterior), basmi isinya, ambil bahan upgrade kapal lebih banyak dari biasanya. Jumlah hadiahnya **belum ditentukan**.
  - **Kapal *(AI)*:** 2 lubang muat setinggi dermaga, jalan kedua lewat panggung muat ke geladak. Isi: gudang curian, sarang Drowned, geladak utama, kabin kapten. 7 titik loot.
  - **Warna sebagai cerita *(AI)*:** hijau kelabu = milik Drowned; cokelat & merah = hasil curian.
- **Shipbreaker Yard** pindah dari Raiders ke The Fog *(AI)*, supaya musuh misinya keluar dari kabut.
- **Tema Bog hanya untuk Mossy Hollow** (user 2026-12-24): model buatan kita belum bisa menangkap suasananya dengan akurat, jadi jangan dipakai di pulau lain. `MistForest` untuk Old Campsite, Shipbreaker Yard, & Sailor's Rest (user 2026-12-27).

#### Sailor's Rest (ide disetujui user 2026-12-27; rincian *(AI)*)
> **Ide utama:** makam pelaut di bukit berkabut, dan penghuninya bangun saat apinya dibawa pergi.

- **Cerita:** rumah api menyimpan api peringatan untuk pelaut yang hilang di laut. Pulaunya penuh makam (115). Nisannya **batu alam bergores garis**; jangkar, kemudi, dan patung **ditolak user (2026-12-27)**. **Tanpa simbol agama**.
- **Bentuk:** jalan makam melingkari bukit dengan beberapa jalan potong. Beda dari Lighthouse Point yang menyeberang lurus. Musuh misi keluar dari kabut di antara nisan.
- **Faksi:** The Fog, semuanya Skeleton.
- **Side quest opsional "Restless Captains" (dari Gravekeeper, tidak menyentuh monolith):** 2 dari 6 makam menyala, diundi tiap kunjungan. Kalahkan Skeleton d2 di tiap makam, loot langsung keluar; lalu Fog Captain (d3) bangkit di Captain's Ground (depan nisan besar).
- **Kartu alur:** Kenal = Driftwood Landing di tenggara (3 musuh) → Uji = Fire House di selatan (5 musuh, ambil lentera) → Puncak = naik melingkar sambil diserang musuh kabut, 2 musuh di Captain's Ground, 4 di monolith (puncak 25 stud) → Lega = monolith menyala, lompat dari tepi selatan ke dekat Fire House.
- **Jalan pembawa lentera:** utama 432 stud, barat 385, lewat Captain's Ground 326, timur 226. **Jalan timur mungkin terlalu enak:** nilai saat dijalani, lalu persempit bila perlu.
- **Sisa *(AI)*:** tanpa haluan, dari laut penandanya tinggal monolith; beberapa petak rumput di pantai masih persegi; lentera jalan makam padam (menyatu dalam mesh `TrailPost`).
- **Atmosfer (user 2026-12-27):** dicatat sebagai pilihan bila nanti mau diubah jadi **gelap mencekam**. Awalnya memakai suasana Hutan Berkabut biasa. Bahan untuk versi gelapnya *(AI)*:

| Bagian | Versi gelap mencekam |
| :--- | :--- |
| Cahaya | Senja menuju malam, bulan pucat, bayangan biru kelabu |
| Kabut | Lebih pekat dan rendah di antara nisan; monolith tetap menembus kabut dari laut |
| Sumber terang | Hanya lentera, api rumah api, dan makam yang menyala (warna Beacon), jadi pembawa lentera benar-benar jadi penerang |
| Suara | Angin pelan, kayu berderit, lonceng jauh; musik menipis |
| Batas | Ramah anak: tanpa darah, mayat, atau kejutan mendadak. Musuh, jalan, & Beacon tetap terbaca di HP |
| Teknis | Suasana per pulau belum ada kodenya: `Lighting.Atmosphere` sekarang satu untuk seluruh pandangan (`FogController`). Perlu transisi halus di klien saat masuk & keluar pulau, angkanya di Config |

#### Smuggler's Den (ide disetujui user 2026-12-27; rincian *(AI)*)
> **Ide utama:** markas penyelundup yang menempel di dua sisi ngarai, direbut bagian demi bagian.

- **Perubahan dari draft lama:** gua gelap & pintu rahasia dihapus, karena sempit untuk kamera HP dan hanya seru sekali.
- **Bentuk:** memanjang mengikuti ngarai berhutan. Beda dari Raider Outpost yang dikepung dari segala arah. Kedua ujung & sisi pulau tetap terbuka dan menarik.
- **Tinggi ngarai (user 2026-12-27, rev 2):** dinding 20–23 stud (semula 13–16), kapal jembatan ikut naik, Beacon Hill 27,4. Angkanya `UP` & `MIDUP` di `tools/island_smugglers_den.py`.
- **Tiga jalan masuk:** dasar sungai (lapang), jalan tebing, jembatan lambung kapal. **Jalurnya bersebelahan, bukan bertumpuk**, karena AI musuh belum membedakan lantai ([[Island_SOP]] 6.5).
- **Kartu alur:** Kenal = salah satu dari 3 gudang luar (4 musuh) → Uji = River Landing di mulut ngarai (5 musuh) → Puncak = The Hideout di ujung buntu (9 musuh, Gem) → Lega = bawa Gem ±190 stud ke Beacon Hill, tanpa musuh baru. Tempat melihat arena: geladak kapal.
- **Catatan *(AI)*:** River Landing agak kecil (jari-jari lapang 17 stud) untuk 5 musuh; jalan tebing lebih cepat daripada jembatan untuk membawa Gem.
- **Side quest opsional "Double Cross" (dari mantan penyelundup, tidak menyentuh monolith):** rebut 3 gudang mantan rekannya, urutan bebas. Tiap gudang langsung memberi loot; yang terakhir direbut selalu dijaga bosnya (d3).

**Cadangan ide Tipe 2 *(AI, 2026-12-27)*:** Sunken Fort (benteng miring di laguna tropis, Flame Carrier; airnya dekat dengan Abandoned Harbor).
#### Lighthouse Point: Kartu Alur (rev 3, 2026-12-25, menunggu penilaian user)
> **Arahan user:** 2 guard dengan misi menyalakan mercusuar memakai Eternal Flame; mercusuarnya bisa dinaiki; warna Eternal Flame = warna Beacon; monolith dan api di dua ujung yang berseberangan; tengah pulau diisi lonceng. Selebihnya *(AI)*.

| Kartu alur | Isi |
| :--- | :--- |
| **Ide utama** | Bawa Eternal Flame dari satu ujung pulau ke ujung lainnya, selagi musuh kabut berdatangan |
| **Bentuk** | Dua ujung + pusat: Fire Shrine (tenggara) → bukit mercusuar & lonceng → Beacon Point (barat laut) |
| **Kenal** | Boathouse atau Oil House: 3 musuh |
| **Uji** | Fire Shrine: 5 musuh, lalu ambil lentera |
| **Tengah jalan (opsional)** | Naik mercusuar dan nyalakan lampunya dengan lentera yang sama |
| **Puncak** | Menyeberangi bukit sambil membawa lentera; 8 titik musuh kabut; 3 penjaga di Beacon Point |
| **Lega** | Monolith menyala, musuh kabut berhenti |
| **Penuntun jalan** | Batu pijakan & tiang lentera padam dari kuil sampai Beacon Point |
| **Dua jalan (rev 3)** | Lorong di bawah bukit (±315 stud, lurus) atau lewat puncak 24 stud & mercusuar (±450 stud) |
| **Kerja yang bisa dibagi kru** | Satu membawa lentera, sisanya mengawal; atau satu mencari pemukul lonceng |

**Titik, mesh yang digerakkan, misi, dan quest kedua guard:** [[Island_Quests]] 5 (sumber tunggal; jangan ditulis ulang di sini).

- **Bisa dimasuki:** pondok penjaga dan mercusuar (tangga putar 72 anak, ±9 detik jalan ke balkon; pagarnya punya penghalang, jadi tidak bisa melompat keluar).

#### Raider Outpost: Kartu Alur (disetujui user 2026-12-24)
> Usulan agen yang disetujui user. Bahan untuk sesi scripting: [[Island_Quests]] 4.

| Kartu alur | Isi |
| :--- | :--- |
| **Ide utama** | Rebut Gem dari markas Kapten, lalu bawa pulang ke monolith |
| **Bentuk** | Pusat: markas berpagar di tengah pulau, bisa didekati dari segala arah |
| **Kenal** | Beach Post: 3 Pirate |
| **Uji** | Timber Camp: 4 Pirate. Watchtower Hill: 5 Pirate, guard pertama di kurungan |
| **Puncak** | Markas: 7 Pirate di halaman, lalu Kapten + 8 di pelataran dan balai Kapten tempat Gem disimpan |
| **Lega** | Keluar lewat gerbang belakang dan jembatan pendek ke Beacon Hill. Tanpa musuh baru |
| **Jalan masuk markas** | Gerbang depan (lapang); celah pagar di samping bengkel; jembatan dari Watchtower Hill (dari atas); gerbang belakang (langsung ke Kapten, paling berat) |
| **Kerja yang bisa dibagi kru** | Satu merebut Gem, satu mencari palu, satu membebaskan pengintai |
| **Beda dari Shipbreaker Yard** | Menyerbu dan membawa barang, bukan bertahan di satu tempat |

**Gaya (user 2026-12-24):** markas kumuh dari bangkai kapal, **tanpa kemewahan apa pun** (berlaku untuk semua pulau Tipe 2): tanpa panji atau bendera merah dan karpet; kain = putih kotor. Balai Kapten beratap lambung kapal terbalik. Riset: [[Ref_World_Pirate_Outpost]].

**Titik, mesh yang digerakkan, misi, dan quest kedua guard:** [[Island_Quests]] 4 (sumber tunggal; jangan ditulis ulang di sini).

### Pulau Tipe 3 (Cerita / Event Besar, Berdiri Sendiri)
**Tipe 3 bukan berarti Chained Island** (keputusan user 2026-12-22). Empat pulau ini ceritanya selesai di satu pulau. Selalu ada **2 guard**. **Hadiah (user 2026-12-24):** guard selalu lewat quest, dan quest-nya juga memberi bonus senjata legendary (tier 3). *(AI)* 1 senjata per pulau.

| ID Prefab | Nama | Suasana · Landmark | Alur & Kunci Beacon | Guard | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `T3_TimberfallChute` | **Timberfall Chute** (user 2026-12-27) | Hutan Redwood · tiga menara derek & sangkar Beacon | **Blocked Path**, 4 babak; rincian di bawah | **Quest:** Sawyer Bram & Lookout Mira | `[/]` model rev 1 + quest jalan & diundi di peta (2026-12-28), menunggu penilaian user |
| `T3_FloodgateValley` | **Floodgate Valley** (user 2026-12-27) | Tropis Lembah Hijau (tanaman Verdant Gorge) · menara jam di tengah danau & dua pintu air raksasa | **Blocked Path**: desa beserta Beacon terendam; rincian di bawah | **Quest:** Gatekeeper & Boatwright | `[/]` model rev 2 + quest jalan & diundi di peta (2026-12-28), menunggu penilaian user |
| `T3_PinewatchFort` | **Pinewatch Fort** (ide user 2026-12-27) | Hutan Pinus · benteng Skeleton & empat menara meriam | **Blocked Path**: gerbang halaman Beacon; rincian di bawah | **Quest:** Old Gunner & Fort Prisoner *(AI)* | `[/]` model rev 1 + quest jalan & diundi di peta (2026-12-28), menunggu penilaian user |
| `T3_Village` | **Village Under Siege** | Tropis Cerah · balai desa | **Blocked Path:** monolith di halaman balai yang dikunci warga. (1) Usir Pirate dari pasar. (2) Pasang 4 barikade, 5 Wood per barikade. (3) Tahan 3 gelombang dari pantai; gelombang terakhir dipimpin Kapten. (4) Kepala desa membuka halaman | **Quest:** 2 warga ikut setelah desa aman | Dilebur ke Havenbrook ([[Distress_Signal]]) *(AI)*; greybox lamanya tidak diundi lagi |
| `T3_Temple` | **Forgotten Temple** | Hutan Berkabut · kuil bertingkat | **Blocked Path:** monolith di atap kuil. (1) Cari 3 kunci batu di 3 ruang. (2) Lewati lorong jebakan. (3) Kalahkan Skeleton penjaga kuil, tangga ke atap terbuka. (4) Setelah Beacon menyala, ruang bawah runtuh: keluar lewat perosotan batu dalam 90 detik. Terlambat = dipindah ke pantai, tanpa hukuman lain | **Selamatkan:** 2 penjelajah di ruang jebakan | `[ ] Draft` |
| `T3_PrisonRock` | **Prison Rock** | **Tema belum dipilih** (bekas Tebing Dingin) · penjara di tebing | **Blocked Path:** monolith di halaman dalam; kuncinya dibawa kepala penjara. (1) Ambil kunci sel. (2) Bebaskan 4 tahanan, mereka ikut bertarung. (3) Kalahkan kepala penjara bersama-sama | **Selamatkan:** 2 dari 4 tahanan ikut, sisanya pulang | `[ ] Draft` |
| `T3_KingsTomb` | **Pirate King's Tomb** | **Tema belum dipilih** (bekas Karang Kapur) · makam berbentuk kapal | **Missing Gem:** (1) Rebut 3 potongan peta dari musuh. (2) Susun peta, buka 3 ruang. (3) Ambil Gem dari singgasana: pengawal raja (Skeleton) bangkit. (4) Bawa Gem keluar ke monolith di geladak makam | **Quest + Selamatkan:** peneliti di kemah (minta peta disusun) dan asistennya yang terkurung | `[ ] Draft` |

| Nama | Barrel | Crate | Pohon buah | Total | Tool (titik) | X | Musuh | NPC lain |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **Village Under Siege** | **6** | 6 | 5 | 17 | 1–4 (10) | 3–5 | **38** Pirate: pasar 12 (9 M, 3 R), gelombang 6 (5 M, 1 R) / 8 (6 M, 2 R) / 12 (9 M termasuk Kapten, 3 R) | Kepala desa, 4 warga; boleh ada Merchant |
| **Forgotten Temple** | **5** | 6 | 4 | 15 | 1–4 (10) | 3–5 | **26**: 18 Skeleton (13 M termasuk Kapten, 5 R), 8 Drowned (6 M, 2 R) di ruang bawah yang tergenang | – ; boleh ada Merchant |
| **Prison Rock** | **6** | 8 | 0 | 14 | 1–4 (10) | 3–5 | **30** Pirate: 20 M (termasuk kepala penjara), 10 R | 2 tahanan lain; tanpa Merchant |
| **Pirate King's Tomb** | **5** | 8 | 2 | 15 | 1–4 (10) | 3–5 | **30**: 22 Skeleton (16 M termasuk kepala pengawal, 6 R), 8 Drowned (6 M, 2 R) di ruang yang terendam | – ; boleh ada Merchant |

> **Corsair's Hollow (`T3_CorsairsHollow`) = pulau referensi, bukan isi game (keputusan user 2026-12-24).** Dibuat untuk menguji apakah gaya kita cocok untuk denah rumit berlaguna ([[Ref_World_Hidden_Lagoon]]); hasilnya cocok. Hanya ada di showcase panel DEV (`WorldConfig.Map.References`), tidak diundi, tanpa misi, guard, atau jumlah musuh.

#### Timberfall Chute (`T3_TimberfallChute`, ide user, disetujui 2026-12-27; rincian *(AI)*)
> **Ide utama:** potong pasak, kayu raksasa meluncur, halangan hancur. Referensi: [[Ref_World_Redwood_Doghole]]. Denah: `tools/island_timberfall_chute.py`.

| Keputusan user | Isi |
| :--- | :--- |
| Ukuran | **740 × 636** = 4x **luas** Tipe 2 (1480 × 1272 dicoba dan ditolak: kebesaran). Muat di sel peta, `HexRadius` tetap 960 |
| Puncak | Kapten **dibunuh biasa oleh pemain**. Tanpa tabrakan kayu, tanpa tuas `Flip Switch`, tanpa kayu meluncur di arena |
| Sangkar Beacon | Kapten kalah → potong **pasak terakhir** → sangkar roboh |
| Musuh | **35** Raiders, belum ada skala kru |
| Redwood | **Besar sekali**: yang terbesar ±240 stud, batang bawah ±25 stud |

- **Cerita:** Raiders membajak pelabuhan kayu untuk membangun kapal perang. Supaya markasnya tidak terbongkar dari laut, Broadside Captain mengurung Beacon dengan sangkar balok redwood yang ditahan dua kabel dari menara derek.
- **Kunci Beacon:** Blocked Path.

| Babak | Tujuan (teks game) | Isi | Musuh |
| :--- | :--- | :--- | :---: |
| 1 Kenal | `Fell a timber wedge to climb the bluff` | 3 gerbang tebing (utara, tenggara, barat daya) ditutup barikade. Potong pasak (`Cut Wedge`: 3 tebasan atau tahan `E` 1 dtk), kayu menghancurkan barikadenya. **Satu gerbang saja sudah cukup** | 7 (3 / 2 / 2) |
| 2 Uji | `Redirect two chutes into the winch towers` | 2 dari 3 menara derek (timur laut, selatan, barat laut) mengikat sangkar, diundi tiap kunjungan. Di tiap menara: `Switch Track`, lalu `Release Log` | 16 (8 / 8) |
| 3 Puncak | `Defeat the Broadside Captain` | Duel di lapangan puncak; di 50% HP datang bala bantuan. Lalu potong pasak terakhir | 9 (kapten + 4, bantuan 4) |
| 4 Lega | `Light the Beacon at Timberfall Peak` | Beacon menyala, peti legendary terbuka, 4 kabel turun (`Ride Chute`) ke utara, timur, selatan, barat | 0 |

- **Guard (letaknya tetap):** **Sawyer Bram** di atap Sawmill Yard, timur (`Free Sawyer Bram`: 3 Raiders, lalu potong tali katrol). **Lookout Mira** di menara barat daya (`Clear Mira's Tower`: potong 2 pasak).
- **NPC lain:** pedagang kayu di tunggul raksasa, barat. Papan Treasure Map di selatan.
- **Hadiah:** **Redwood Swivel-Pike** (jarak dekat + tembakan meriam putar), dari peti di dasar sangkar.
- **Tanpa jalan buntu:** gerbang & menara yang sudah hancur tetap hancur; kayu yang meleset diganti dalam 6 detik.
- **Kode (2026-12-28):** semua babak & guard. Pasak hanya dipotong dengan `E` (tebasan belum). Hadiah sementara `BoardingPikeT3`.

#### Floodgate Valley (`T3_FloodgateValley`, ide *(AI)* dipilih user 2026-12-27; rincian *(AI)*)
> **Ide utama:** desa di dasar lembah ditenggelamkan Drowned. Turunkan pintu air, danau surut bertahap, desa muncul. Denah: `tools/island_floodgate_valley.py`. Ukuran **740 × 636** (user).

| Babak | Tujuan (teks game) | Isi | Musuh |
| :--- | :--- | :--- | :---: |
| 1 Kenal | `Climb the rim` | Naik dari pantai mana saja ke bibir lembah. Danau menutup desa, hanya menara jam yang muncul | 6 (utara 3, selatan 3) |
| 2 Uji | `Defeat the Cogbearer` → `Fit the Gate Cog` | Pintu Barat atau Timur, bebas pilih. Kalahkan miniboss d3 `Cogbearer` di jembatannya (450 HP; penjaga lain tidak wajib), bawa `Gate Cog` ke roda, pintu turun (user 2026-12-29). Air sisi itu tumpah ke laut dan satu deret rumah muncul. Pintu kedua tidak wajib, tetapi membuka jarahan & jalan masuk kedua | 10 (5 / 5) |
| 3 Puncak | `Open the inner sluice` → `Defeat the Tide Warden` | Pintu kecil di deret yang kering mengeringkan alun-alun. Duel biasa, tanpa gimmick arena | 14 di dua deret + Tide Warden & 4 pengawal |
| 4 Lega | `Light the Beacon` | Beacon di alun-alun, gudang kota terbuka, tangga batu & lift jadi jalan pulang | 0 |

- **Kedalaman & cara turun (user 2026-12-28; bentuknya *(AI)*):** deret rumah 22 stud dan alun-alun 34 stud di bawah permukaan danau. Turun lewat 6 tangga batu tua, atau 2 lift katrol di samping pintu air besar (jalan setelah sisi itu surut).
- **Jalur air (user 2026-12-29):** alun-alun → pintu kecil → deret rumah → pintu besar → air terjun → sungai → laut. Sisa 12 stud di bawah lantai deret rumah keluar lewat terowongan; mulutnya di kaki kedua air terjun. Sesudah surut, sungai kering.
- **Air (user):** pekat, hanya direnangi di permukaan, tidak bisa menyelam. Keluar lewat 6 tangga batu.
- **Tanpa jalan buntu:** air tidak pernah naik lagi; cog tidak bisa hilang dan cocok di roda mana saja; penjaga yang tercebur dikembalikan.
- **Kode (2026-12-29):** semua babak, guard (`Keeper's Crank`, `Mend the Stranded Boat`), & hadiah sementara `BoardingAxeT3`.

#### Pinewatch Fort (`T3_PinewatchFort`, ide user 2026-12-27; lanjutan *(AI)*, konsep disetujui user)
> **Ide utama:** masuk ke benteng Skeleton di bawah tembakan, rebut meriamnya, lalu pakai meriam itu melawan armada yang datang menolong. Denah: `tools/island_pinewatch_fort.py`. Ukuran **740 × 636**. Di dalam tembok: 8 pinus, 16 tunggul, 2 batang tumbang (user: tunggul lebih banyak daripada pinus, total di bawah 30).

| Babak | Tujuan (teks game) | Isi |
| :--- | :--- | :--- |
| 0 Mendekat (user) | `Reach the fort shore` | Meriam di 4 menara menembaki kapal. Lingkaran di air menandai tempat jatuh peluru. Dekat pantai tembakan berhenti: laras tidak bisa menunduk sejauh itu |
| 1 Kenal (user + AI) | `Capture the batteries` · `Reinforcements in 2:30` | Begitu kru mendarat, alarm berbunyi & hitung mundur mulai. Ada 3 baterai meriam (barat, timur, selatan). Kalahkan penjaganya, baterai jadi milik kru. Rebut satu saja sudah bisa lanjut |
| 2 Uji (user + AI) | `Sink the Man o' War` | 2 Skeleton Man o' War datang **bergantian**, sisinya ditandai di kompas. Kapal menembaki baterai; meriam yang kena macet sebentar (`Repair Cannon`). Kapal tenggelam = tembakan ke sisi itu berhenti |
| 3 Puncak (user) | `Defeat the Bone Warden` | Kapal ketiga kandas di pantai, Bone Warden (d4) turun membawa kunci gerbang. Duel biasa |
| 4 Lega (user) | `Light the Beacon` | Gerbang halaman terbuka, jalan ke Beacon aman, bangkai kapal tetap di sekeliling pulau |

- **Tanpa jalan buntu:** peluru di baterai gratis & tak habis. Kapal yang belum tenggelam saat waktu habis tidak menggagalkan misi. Tumbang = kembali ke kapal, kemajuan tetap.
- **Sendirian vs kru:** sendirian kapal datang satu per satu; kru ramai boleh dua sekaligus. Menembak dari kapal sendiri juga sah.
- **Main ulang:** sisi datangnya kapal diundi tiap kunjungan.
- **Guard *(AI)*:** meriam tua di menara selatan (Quest: ambilkan sumbu & peluru) dan tawanan di sel bawah (Selamatkan).
- **Kode baru:** menara menembak kapal, kapal menembak darat, meriam rebutan, hitung mundur di HUD, kapal kandas. Sudah ada: meriam darat (`CannonService:Install`), model kapal d1–d4.
- **Risiko:** pertarungan kapal lawan darat paling mahal kodenya, jadi diuji di layout polos lebih dulu.
- **Sudah di greybox:** tembok & 4 menara meriam, 3 baterai (masing-masing 3 meriam), halaman Beacon dengan 2 gerbang jeruji (terbuka), pantai utara tempat kapal kandas, 35 musuh Skeleton *(AI)*, 4 Man o' War diam sebagai pembanding jarak (`WorldConfig.Showcase.Ships`). **Kode (2026-12-28):** semua babak & guard. Kapal kru tidak bocor dari mendarat sampai Beacon menyala *(AI)*. Hadiah sementara `BlunderbussT3`.

### Chained Island (Maksimal 1 Cerita per Sesi)
> **Aturan (keputusan user 2026-12-22):** satu cerita = **satu paket pulau yang tidak bisa dipisah**. Pulaunya tidak pernah muncul sendiri dan tidak masuk undian pulau biasa. **Layer tiap pulau ditentukan ceritanya (user 2026-12-27).**
>
> **Untuk sekarang hanya satu cerita: `DistressSignal` (user 2026-12-27)**, menggantikan `LostConvoy`. Alur, algoritma, titik, dan daftar script: **[[Distress_Signal]]** (sumber tunggal; jangan ditulis ulang di sini).

| Urutan | Pulau | Tipe | Layer | Mode | Status |
| :---: | :--- | :---: | :---: | :--- | :--- |
| 1 | **Signal Cove** (`DS1_SignalCove`) · Pine Forest | 1 | 2 | Semua | `[/]` model rev 1 terpasang, menunggu penilaian user |
| 2 | **Havenbrook** (`DS2_Havenbrook`) · Tropis Cerah, dua wujud | 3 | 3 | Semua | `[/]` model rev 1 (dua wujud) terpasang, menunggu penilaian user |
| 3 | **Redtide Hold** (`DS3_RedtideHold`) · Hutan Berkabut, dua menara & tiga jembatan | 2 | 4 | Hard & Extreme | `[/]` model rev 1 terpasang, menunggu penilaian user |

### Final Island (Layer Terluar — Terkunci Sampai Semua Pulau Selesai)
| ID Prefab | Nama Final Island | Penjaga (Vessel/Darat) | Hadiah | Mode | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TBD` | — | The Fog *(AI)*: armada Fog Brigantine & Galleon; Skeleton + Drowned subspesies sedang & sulit di darat | Tools Tier Tinggi (tanpa buff kru; Beacon-nya melemahkan boss & armadanya) | Semua / Per Mode | `[ ] Draft` |

### Cadangan Ide (belum dipilih)
- **Tipe 1:** Hidden Cove, Broken Reef, Driftwood Bay, Echo Cave, Dusty Bluff, Cinder Rock, Tidepool Flats, Lone Lookout, Orchard Isle.
- **Tipe 2:** Sawmill Isle, Stone Quarry, Windmill Farm, Ash Foundry.
- **Tipe 3:** Volcano Refuge, Two Banners Canyon, Hidden Armada.
- **Chained Island** (sudah tidak ada di kode):
  - `LostConvoy` `1→2→3`: Wreck Shoals (pelaut selamat memberi cap rombongan) → Salvage Camp (cap membuka pintu belakang kamp, dapat bendera curian) → Blackmast Hold (bendera membuka gerbang laut, bebaskan awak, lawan komandan).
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
  - **The Fog:** Amber Meadow, Mossy Hollow, Verdant Gorge, Sailor's Rest, Abandoned Harbor, Lighthouse Point, Shipbreaker Yard, Forgotten Temple, Pirate King's Tomb, Final Island.
  - **Raiders:** Three Palms, Misty Pines, Old Campsite, Raider Outpost, Smuggler's Den, Village Under Siege, Prison Rock, seluruh `DistressSignal`.

### 4.2 Musuh Darat (3 spesies × 3 subspesies × 2 role = 18)
| Spesies | Ciri khas | Mudah (60 HP) | Sedang (85 HP) | Sulit (130 HP) | Melee | Ranged | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Skeleton** | Seimbang, musuh dasar | `Skeleton` | Armored Skeleton | Fog Captain | Cutlass / halberd / sabre | Busur silang / busur silang / arbalest | `[/]` Model rev 1 disetujui user; animasi & tembakan jalan (menunggu penilaian user); belum ada serangan khusus |
| **Drowned** | Lambat, sulit dipentalkan | Drowned | Barnacled Drowned | Abyssal Drowned | Jangkar, hantaman berat | Lemparan harpun | `[/]` Model rev 2 disetujui user (gaya blocky *Arcane Odyssey*) |
| **Pirate** | Cepat, menerjang lalu mundur | Deckhand | Marauder | Corsair | Cutlass | Flintlock sambil bergerak | `[/]` Model rev 5 disetujui user (gaya blocky *Arcane Odyssey*) |

- **Subspesies harus terbaca dari jauh:** mudah = polos; sedang = zirah sebagian, combo lebih panjang atau isi ulang lebih cepat; sulit = zirah penuh berwarna mencolok + satu serangan khusus.
- **Drowned ramah anak:** kulit kebiruan, rumput laut, teritip, mata menyala; tanpa luka atau darah.
- **Kapten, kepala penjara, komandan, kepala pengawal** = subspesies sulit dengan topi khusus dan HP lebih besar, bukan jenis baru.
- `Skeleton` di game sekarang: 12 damage; drop 10 Gold untuk kru, 50% menjatuhkan Bullet/Food.

#### Skeleton d1–d4 (rev 1 disetujui user 2026-12-25, dipertahankan 2026-12-26)
> Keputusan user: sampai **d4**, rig **R15**, tinggi **5 / 5,5 / 6,5 / 8 stud**, d4 = **miniboss pulau Tipe 3, kadang muncul di Final Siege**. d3 = **Fog Captain** dari gambar user. Senjata: d2 **halberd**, d4 **claymore menyala** (longsword ramping seperti aslinya, bukan bilah lebar), keduanya dua tangan. Percobaan rev 2 blocky dibatalkan atas permintaan user (2026-12-26) dan dikembalikan ke rev 1 yang sudah cocok. Dikerjakan 3 fase: **1. model (selesai & disetujui user) → 2. algoritma (berikutnya) → 3. animasi**. Isi lain di tabel ini *(AI)*.

| | d1 `Skeleton` | d2 `ArmoredSkeleton` | d3 `FogCaptain` | d4 `BoneWarden` (miniboss) |
| :--- | :--- | :--- | :--- | :--- |
| Tinggi | 5 | 5,5 | 6,5 (ujung topi 7,2) | 8 (ujung kemudi 9,7) |
| Tampilan | Tulang polos, sisa kain pelaut | Helm besi, pelat dada, satu pelindung bahu | Mantel perwira navy berlis emas, topi tricorn, lentera menyala | Zirah gelap, mahkota, roda kemudi patah di punggung, inti kabut menyala di rusuk |
| HP | 60 | 85 | 130 | 600 (× skala kru) |
| Melee | `RustyCutlass`, 12 | `IronHalberd`, 16 | `OfficerSabre`, 22 | `GlowingClaymore`, 30 + serangan khusus (dirinci di fase 2) |
| Ranged | `SkeletonGunner`: `OldCrossbow`, 14 | `ArmoredSkeletonGunner`: `SteelCrossbow`, 19 | `FogCaptainArbalest`: `NavalArbalest`, 32 | – (satu bentuk saja) |
| Gold | 10 | 18 | 30 | 150 |

- **Skeleton d1–d2 memegang busur silang, bukan musket (user 2026-12-29).** Tembakan semua musuh ranged jalan ([[Dynamic_Algorithms]] 4.23 bagian 7); Drowned & Pirate versi minimum (user): menembak dengan pose diam, tanpa animasi. **Belum ada:** serangan khusus. Angka: `EnemiesConfig.Land`, `EnemyShotsConfig`.
- Mata menyala biru pucat = tanda semua musuh The Fog. Kalah = tulang runtuh lalu jadi kabut.
- Pirate d4: sketsa diminta user (2026-12-25), lihat di bawah. Drowned d4: diminta user (2026-12-25), lihat di bawah.

#### Animasi Skeleton: daftar produksi & kartu gerak (2026-12-28)
> **Ketentuan user:** sederhana saja, tidak perlu keren atau bergaya, tetapi mulus, tidak aneh, dan tidak kaku. Rincian di bawah *(AI)*. Status: `[ ]` belum · `[~]` pose kunci menunggu persetujuan user · `[/]` klip jadi, belum di game · `[x]` di game.
> Alat: `code/assets/animations/enemies/` (`kit.py` pose + pemeriksa di model asli, `poses/<EnemyId>.py`). Sendinya sama untuk Drowned & Pirate, jadi alatnya dipakai lagi. **Titik kena = `AttackWindup` di `EnemiesConfig.Land`** (d1 0,45 · d2 0,55 · d3 0,45 · d4 0,8 dtk): satu sumber waktu dengan damage.

| Kelompok | Klip | Dipakai saat | Status |
| :--- | :--- | :--- | :--- |
| **Semua (7 musuh)** | `Idle` | diam, napas pelan | `[x]` |
| | `Walk` | berkeliaran (0,4 × kecepatan) | `[x]` |
| | `Chase` | mengejar | `[x]` |
| | `Hit` | kena pukul, ±0,3 dtk | `[x]` |
| | `Stagger` | terdorong / tersentak lama (`StaggerUntil`) | `[x]` |
| | `Death` | kalah: tulang runtuh, lalu memudar jadi kabut | `[x]` |
| | `Rise` | muncul: bangkit dari tanah | `[x]` |
| **Melee** (d1, d2, d3, d4) | `Attack1`, `Attack2` (d1); + `Attack3` (d2–d4) | bergantian, tiap pukulan beda arah | `[x]` |
| **Ranged** (d1–d3) | `Aim`, `Shoot`, `Reload` | membidik, menembak, mengisi sambil berjalan (`Reload` hanya badan atas) | `[x]` |
| | `Bash` | pukulan popor saat didekati | `[x]` |

Jumlah: 7 × 7 bersama + 11 serangan melee + 3 × 4 ranged = **72 klip**. Kaki dan badan klip bersama dirancang sekali lalu dipakai semua; hanya lengannya mengikuti cara memegang senjata. Serangan khusus d3 & d4 **belum termasuk**: menunggu algoritmanya.

| Musuh | Pukulan | Arah | Harus terbaca |
| :--- | :--- | :--- | :--- |
| **d1** `RustyCutlass` | 1 | kanan → kiri, mendatar | "Menebas ke kiri" |
| | 2 | kiri → kanan, sedikit turun | "Membalik tebasan ke kanan" |
| **d2** `IronHalberd`, dua tangan | 1 | kanan → kiri, mendatar | "Menyapu dengan tombak kapak" |
| | 2 | belakang → depan, lurus | "Menusuk" |
| | 3 | atas → bawah, tegak lurus | "Menghantam ke tanah" |
| **d3** `OfficerSabre` | 1 | kanan atas → kiri bawah | "Menebas miring, badan tegap seperti perwira" |
| | 2 | kiri → kanan, mendatar | "Membalik tebasan" |
| | 3 | belakang → depan, lurus | "Menusuk, ini penutupnya" |
| **d4** `GlowingClaymore`, dua tangan | 1 | kanan → kiri, mendatar lebar | "Sapuan berat" |
| | 2 | kiri → kanan, mendatar lebar | "Sapuan balik" |
| | 3 | atas → bawah, tegak lurus | "Mengangkat pedang tinggi, lalu menghantam" |
| **Ranged** | `Aim` → `Shoot` | popor di bahu, laras lurus → badan terdorong ke belakang | "Membidik", "Menembak" |
| | `Reload` | busur diturunkan, tangan menarik tali & memasang anak panah | "Sedang mengisi, ini saatnya menyerang" |
| | `Bash` | popor didorong ke depan | "Memukul dengan popor" |

**Terpasang di Main Game (2026-12-28), menunggu penilaian user di Play.** Pose kunci disetujui user. Pemutarnya `Client/Enemies/EnemyAnimator`, angka & id klip di `EnemyAnimationsConfig`. Cara mengubah gerak: [[System_Notes]] "Animasi musuh". Kelemahan yang diketahui: lengan kiri d4 menyentuh zirah sekejap saat pedang berpindah sisi, kaki belakang Fog Captain masuk mantel yang kaku, dan tangan kiri lepas ±0,2 dtk di awal `Reload`.

**Cara mayat menghilang (`EnemiesConfig.LandDeath`):**
- **Skeleton & Drowned (keputusan user 2026-12-28):** perlahan larut menjadi kabut, lalu kabutnya ikut hilang. Terpasang. Keduanya rebah dulu, baru larut.
- **Raiders (Pirate, disetujui user 2026-12-29):** berlutut, membanting bom asap, lalu hilang di balik asap cokelat keabu-abuan (`EnemiesConfig.EscapeSmoke`). Terpasang.

#### Animasi Drowned & Pirate: kartu gerak (2026-12-29)
> Lanjutan gaya Skeleton di atas (sederhana, mulus, tegak; badan memimpin senjata). Rancangan *(AI)*. **Status: `[x]` pose kunci disetujui user (2026-12-29); 145 klip terpasang di Main Game, menunggu penilaian user di Play.** Lembar pose: `code/assets/animations/previews/Drowned_poses.jpg` & `Pirate_poses.jpg`.

**Beda rasa antar faksi:** Skeleton = seimbang. **Drowned = berat:** selalu bungkuk, senjata menyeret badannya, ancang-ancang panjang. **Pirate = ringan:** tegap, menyamping, kaki kanan maju, tebasan miring & cepat.

| Musuh | Pukulan 1 | Pukulan 2 | Pukulan 3 |
| :--- | :--- | :--- | :--- |
| **Drowned d1** jangkar | sapuan mendatar, kanan → kiri | jangkar diangkat, menghantam lurus | – |
| **d2** palu tiang, dua tangan | sapuan, kanan → kiri | sapuan balik, kiri → kanan | hantaman lurus ke tanah |
| **d3** sabit jangkar, dua tangan | menuai, kanan → kiri | menjangkau, mengait, lalu menarik | ujung bilah menancap dari atas |
| **d4** pedang gergaji, dua tangan | tebasan miring, kanan atas → kiri bawah | sapuan balik mendatar | hantaman dari atas kepala |
| **Pirate d1** cutlass | tebasan miring, kanan atas → kiri bawah | tebasan balik yang naik, kiri → kanan | – |
| **d2** sepasang kapak | kapak kanan, miring | kapak kiri, miring sebaliknya | kedua kapak dari atas |
| **d3** rapier + belati | tusukan, badan menyamping | belati menyabet, kiri → kanan | rapier menyabet panjang, kanan → kiri |
| **d4** Broadside Lance, dua tangan | sapuan badan meriam, kanan → kiri | sapuan balik | moncong diangkat, lalu ditusukkan |

- **Harpun & trisula:** dibawa dua tangan, dilempar satu tangan dari atas bahu. `Reload` = tangan meraih harpun baru dari balik bahu. `Bash` = tusukan pendek dua tangan.
- **Pistol, blunderbuss, sepasang pistol:** `Bash` = memukul dengan senjatanya. Sepasang pistol menembak bergantian (`Shoot` kanan, `Shoot2` kiri).
- **Kalah:** Drowned rebah, lalu larut jadi kabut (keputusan user). **Pirate (disetujui user 2026-12-29):** berlutut, membanting bom asap, lalu hilang di balik asap cokelat keabu-abuan.
- **Muncul:** Drowned bangkit dari tanah. Pirate cukup berdiri dari berlutut.
- **Yang masih terlihat:** pada senjata dua tangan (d2 & d4 Drowned, d4 Pirate), pangkal lengan lepas sampai ±1,2 satuan rig sekejap saat senjata berpindah sisi, dan tangan menyentuh lengan sendiri 1–5 bingkai.

#### Drowned d1–d4 (rev 2 gaya *Arcane Odyssey*, disetujui user 2026-12-26)
> **Sketsa disetujui user (2026-12-25), senjata d4 = pedang moncong hiu gergaji (pilihan user).** Isi tabel dirancang *(AI)*. **Rev 2 (2026-12-25, permintaan user menyamakan gaya dengan Pirate rev 5):** dirombak total menjadi R15 Blocky Roblox (sedikit kekar & membungkuk, d3 ramping) + kepala silinder Roblox dengan Face Decal 2D ramah anak & mata Neon biru-toska + pakaian UV 2D + aksesori faceted (2,4–4,3 ribu tris, 0 z-fight). Gambar: `code/assets/models/sketches/Drowned_0`–`4`, model: `previews/Drowned_models.jpg`. **Belum ada:** lemparan harpun (yang ranged masih memukul dari dekat), serangan khusus, animasi; d2 ranged, d3, dan d4 belum masuk undian pulau.

| | d1 `Drowned` | d2 `BarnacledDrowned` | d3 `AbyssalDrowned` | d4 `TideWarden` (miniboss) |
| :--- | :--- | :--- | :--- | :--- |
| Tinggi | 5 | 5,5 | 6,5 | 8 (tiang & karang menambah di atasnya) |
| Tampilan | Kelasi: baju garis sobek, rambut rumput laut, sirip di lengan | Papan lambung kapal di dada, bahu kanan bongkah teritip, jenggot rumput laut | Pemburu palung laut, **ramping tanpa zirah**: tudung sobek, umpan menyala di dahi (seperti anglerfish), kulit gelap bertitik cahaya, sirip punggung, jaring ikan di pinggul | Mahkota karang, bahu cangkang berduri, mantel laksamana, tiang patah berlentera di punggung |
| Melee | Jangkar sekoci, satu tangan | Palu tiang tambat, dua tangan | Sabit dari lengan jangkar patah, dua tangan | **Sawfish Greatsword** (pilihan user): pedang moncong hiu gergaji, dua tangan; usulan serangan khusus *(AI)*: tebasan berputar lebar |
| Ranged | Harpun kayu (`DrownedHarpooner`) | Harpun besi berkait ganda (`BarnacledHarpooner`) | Trisula (`AbyssalHarpooner`) | – (satu bentuk saja) |
| HP / damage / Gold *(AI)* | 60 / 16 / 10 | 85 / 22 / 18 | 130 / 26 / 30 | 600 / 34 / 150 |

#### Pirate d1–d4 (rev 5 terpasang 2026-12-25, menunggu penilaian user)
> **Senjata d4 = Broadside Lance (pilihan user, 2026-12-25); sketsa lain tidak direvisi. Revisi user (hari yang sama): rev 1–4 ditolak karena kurang seperti Roblox / terlalu prosedural AI. **Rev 5 (terpasang) dirombak ke gaya *Arcane Odyssey* blocky:** badan R15 Roblox tajam berbevel tipis (tanpa jempol & sepatu kotak besar), Face Decal 2D ekspresif per tier di UV kepala, baju dasar di tekstur UV 2D, aksesori 3D tajam/faceted tanpa pauldron cincin berlapis & tanpa pipa berlebihan (bahu kulit tunggal d2, tanpa zirah bahu d3, epaulette kapten d4).** Isi tabel dirancang *(AI)*. Siluet: **manusia ramping & sigap**, kuda-kuda terbuka, senjata ringan atau sepasang (lawan dari Drowned yang bungkuk & berat). Tanda faksi Raiders = **merah marun**. Zirah hanya kulit, tanpa pelat. Gambar: `code/assets/models/sketches/Pirate_0`–`4`, model: `previews/Pirate_models.jpg`. **Belum ada:** tembakan (yang ranged masih memukul dari dekat), serangan khusus, animasi; d3, d4, dan versi ranged belum dipasang di pulau.

| | d1 **Deckhand** (`Pirate`) | d2 `Marauder` | d3 `Corsair` | d4 `BroadsideCaptain` (miniboss) |
| :--- | :--- | :--- | :--- | :--- |
| Tinggi | 5 | 5,5 | 6,5 (topi & bulu menambah) | 8 (galah bendera menambah) |
| Tampilan | Kelasi: ikat kepala & selempang merah, kemeja putih, rompi gelap, bot rendah | Penyerbu kapal: janggut, penutup mata, rompi & bahu kulit, gulungan tali + kait serbu | Pendekar pedang: topi lebar berbulu, kain penutup wajah, jubah di bahu kiri, bot tinggi | Mantel merah, topi berpinggiran depan tegak, janggut kepang dua, kaki kayu, tiga bendera rampasan di punggung |
| Melee | Cutlass | Sepasang kapak serbu | Rapier + belati penangkis | **Broadside Lance** (pilihan user): meriam putar + bilah tombak, dua tangan; usulan serangan khusus *(AI)*: menerjang, lalu menembak dan terlontar mundur |
| Ranged | Flintlock (`PirateGunner`) | Blunderbuss (`MarauderGunner`) | Sepasang flintlock (`CorsairGunner`) | – (satu bentuk saja) |
| HP / damage / Gold *(AI)* | 60 / 10 / 10 | 85 / 14 / 18 | 130 / 20 / 30 | 600 / 30 / 150 |

### 4.3 Musuh Laut (3 faksi × 4 tingkat = 12)
**Kapal punya 3 faksi (user 2026-12-26): Skeleton, Drowned, dan Pirate**, masing-masing dengan kapalnya sendiri. **Tingkatnya d1–d4 = jumlah tiang 1–4** (user 2026-12-26; layar samping tidak dihitung). Tingkat ini berlaku untuk semua faksi *(AI)*; nama & HP d4 *(AI)*.

| Faksi | Ciri khas | d1 Sloop (300 HP) | d2 Brigantine (600 HP) | d3 Galleon (1.000 HP) | d4 Man o' War (1.600 HP) | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Skeleton** (The Fog) | Lambat, tebal, berani mendekat | Skeleton Sloop | Skeleton Brigantine | Skeleton Galleon | Skeleton Man o' War | `[/]` d1–d4 bermodel (rev 3, diterima user 2026-12-26) & terpasang di Main Game |
| **Drowned** (The Fog) | Kapal karam yang naik lagi; sifat *(AI, usulan)*: muncul dari bawah air di dekat pemain, lalu menembak | Drowned Sloop | Drowned Brigantine | Drowned Galleon | Drowned Man o' War | `[/]` d1–d4 bermodel (rev 1, disetujui user 2026-12-26) & terpasang di Main Game; sifat muncul dari bawah air belum dibuat |
| **Pirate** (Raiders) | Cepat, tipis, menjaga jarak | Pirate Sloop | Pirate Brigantine | Pirate Galleon | Pirate Man o' War | `[/]` d1–d4 bermodel (rev 3, disetujui user 2026-12-26) & terpasang di Main Game |

**Ukuran baku kapal, sama untuk ketiga faksi (keputusan user 2026-12-26; d2–d4 diperbesar & jauh dilebarkan atas permintaan user 2026-12-31, angkanya *(AI)*, menunggu penilaian user).** Sebabnya: Wavebreaker (46,5 × 21) sudah lebih lebar daripada Brigantine lama (54 × 20). Kapal pemain tertinggi nanti hanya sedikit lebih besar dari d4 (±110 × 48 *(AI)*, [[Ship_and_Fortress]] 1.1). Perbandingan: `previews/EnemyShips_scale.jpg`. Drowned & Pirate memakai angka ini; yang membedakan faksi adalah bentuk hiasan, bahan, warna, dan sifatnya, bukan ukurannya.

| Ukuran (stud) | d1 Sloop | d2 Brigantine | d3 Galleon | d4 Man o' War |
| :--- | :--- | :--- | :--- | :--- |
| **Panjang × lebar lambung** | **38 × 14** | **60 × 26** | **80 × 35** | **104 × 46** |
| Panjang total (ujung tiang haluan – lentera) | 53 | 87 | 116 | 151 |
| Tinggi geladak dari air / bagian di bawah air | 4,4 / 3,4 | 7,6 / 5,8 | 9,8 / 7,4 | 12,8 / 8,8 |
| Tiang (haluan → buritan), tinggi dari air | 29 | 49 · 50 | 55 · 60 · 50 | 64 · 72 · 65 · 47 |
| Meriam per sisi (= peluru per salvo) | 2 | 3 | 5 | 7 |
| Awak patung | 2 | 3 | 4 | 6 |

- Sumber angka: `SPEC` di `code/assets/models/source/skeleton_ship_shape.py` (`W` = setengah lebar; juga berisi lengkung lambung, buritan, dan pagar). Tiang, layar, meriam, & hiasan di skrip kapal masih ditulis dalam satuan rev 3 dan dikalikan `K_` per tingkat; `legacy()` = ukuran rev 3, dipakai kapal besar Abandoned Harbor supaya pulaunya tidak berubah. **Pakai ulang untuk faksi lain, jangan membuat ukuran baru.** Bentuknya wajib berhaluan tumpul & berperut penuh: rev 1 yang sempit ditolak user ("kurus banget, ga realistis"), rev 2 diminta "lebih panjang lagi".
- HP di atas adalah dasar kelas; faksi menggesernya sedikit.
- Pirate = layar merah tua. Skeleton dan Drowned **tidak lagi berbagi kapal** (user 2026-12-26).
- **Kapal Skeleton, model (2026-12-26)** *(AI)*: `code/assets/models/SkeletonShip_d1..d4.{blend,glb}`, gambar `previews/SkeletonShips.jpg` & `SkeletonShips_detail.jpg`, script `source/skeleton_ship{,_kit,_shape,_tex}.py`, 17,3 / 24,4 / 33,5 / 41,4 ribu segitiga (d2–d4 rev 4, 2026-12-31). Sketsa rev 2: `sketches/SkeletonShip_*`. Titik awak, moncong meriam, lentera, jendela, & inti: `SkeletonShip_d*_slots.json`. Ukuran: tabel baku di atas. 1 lentera di buritan.
  - Bentuk dari [[Ref_Ship_Brig_Beam_Reach]] (revisi user: buritan melengkung, layar samping, lentera sedikit, **satu jendela besar** di buritan, kepala haluan **hanya d3–d4** dengan letak yang jelas).
  - Tulang bertambah tiap tingkat: d1 tanpa tulang luar → d2 3 pasang rusuk & gelungan haluan tulang → d3 5 pasang rusuk, kepala haluan (kepala Skeleton d1, separuh belakang terbenam di haluan & agak gepeng) di atas tulang belakang, inti kabut kecil & redup → d4 7 pasang rusuk, kepala haluan sama dengan d3 tetapi lebih besar (user: tanpa helm/mahkota), inti kabut besar di rongga lambung (seperti Galleon rev 1), dua geladak meriam, tiang belakang patah, lambang roda kemudi patah (sama dengan punggung Bone Warden).
- **Kapal Drowned, sketsa rev 1 (disetujui user 2026-12-26)** *(AI)*: `code/assets/models/sketches/DrownedShip_0`–`4`, script `source/drowned_ship_{sketch,sheet}.py`. Lambung hijau keabu-abuan berlumut di garis air, layar hijau pucat yang tepi bawahnya bergelombang & berlumut (Skeleton: biru, sobek runcing). Tiap tingkat = pasangan tokoh Drowned setingkat: d1 rumput laut & jangkar → d2 bongkah teritip di haluan kanan, jenggot rumput laut, jaring → d3 kepala ikan laut dalam tertanam di haluan (umpannya = lentera), layar & pagar bersirip, titik cahaya redup → d4 tanduk hiu gergaji dijepit capit, cangkang berduri di bahu haluan, mahkota karang di buritan, lentera di tiang patah, lambang jangkar bermahkota karang. Satu lentera per kapal.
- **Kapal Drowned, model rev 1 (2026-12-26, disetujui user, terpasang)** *(AI)*: `code/assets/models/DrownedShip_d1..d4.{blend,glb}`, gambar `previews/DrownedShips.jpg` & `DrownedShips_detail.jpg`, script `source/drowned_ship{,_kit,_tex}.py`, 19,6 / 29,6 / 35,4 / 46,2 ribu segitiga (d2–d4 rev 2, 2026-12-31). Titik awak, moncong, dan lentera: `DrownedShip_d*_slots.json`.
- **Kapal Pirate, sketsa rev 1 (disetujui user 2026-12-26, dengan revisi: tanpa meriam di kepala haluan; hiasannya lalu digugurkan, lihat model rev 3)** *(AI)*: `code/assets/models/sketches/PirateShip_0`–`4`, script `source/pirate_ship_{sketch,sheet}.py`. **Arahan user: hindari kemewahan ala kerajaan, cukup gagah & seram**, jadi tanpa emas, kuningan, ukiran, dan singa. Kayu hitam berlapis ter, pita cat merah terkelupas, besi tempa, layar merah kusam bertambal dengan tepi bawah menghitam, bendera hitam, 1 lentera & jendela kuning hangat (The Fog: biru). Tiap tingkat = pasangan tokoh Pirate setingkat: d1 tambalan & jangkar → d2 mata kapak besi di linggi, kulit berpaku, kait serbu, papan penyeberangan bercakar → d3 kepala burung pemangsa hitam tertanam di haluan, sayap menyapu di kedua sisi, ujung tiang haluan = mata tombak → d4 kepala banteng menggeram bercincin hidung besi, pelat besi berpaku, pancang penolak, tiga bendera rampasan robek, lambang meriam bersilang.
- **Kapal Skeleton, angka di game** *(AI)*: Gold 60 / 120 / 220 / 400, kejar 34 / 31 / 28 / 25 stud/dtk, damage per peluru 20 / 22 / 24 / 26 × jumlah meriam satu sisi per 7–9 dtk. Bobot kemunculan: `EnemiesConfig.ShipSpawn.ClassWeights` (d4 belum muncul sendiri). Kapal bertingkat tidak memakai `LayerHealth`.
- **Kapal Drowned, angka di game** *(AI)*: sama dengan Skeleton setingkat, kecuali kejar 36 / 33 / 30 / 27 stud/dtk dan jarak tempur 95 / 105 / 120 / 135 stud (Skeleton 75 / 85 / 100 / 115).
- **Kapal Pirate, model rev 3 (2026-12-26, disetujui user, terpasang)** *(AI)*: `code/assets/models/PirateShip_d1..d4.{blend,glb}`, gambar `previews/PirateShips.jpg` & `PirateShips_detail.jpg`, script `source/pirate_ship{,_kit,_tex}.py`, 16,3 / 21,8 / 29,5 / 35,6 ribu segitiga (d2–d4 rev 4 lebih lebar, 2026-12-31). **Acuan yang berlaku (user): polos, cukup kayu merah, jangan seperti habis perang.** Lambung kayu merah gelap dengan satu pita kayu merah, layar merah utuh, bendera puncak hitam; tanpa tambalan, sobekan, jangkar, kait, pelat besi, atau bendera rampasan. d3 & d4 berkepala banteng (d4 lebih besar) dan d4 berlambang meriam bersilang di layar. Titik awak, moncong, dan lentera: `PirateShip_d*_slots.json`.
- **Kapal Pirate, angka di game** *(AI)*: HP, meriam, damage, & Gold sama dengan Skeleton setingkat, tetapi paling cepat & lincah (kejar 40 / 37 / 34 / 31 stud/dtk) dan menembak dari jarak terjauh (110 / 120 / 130 / 140 stud). `PirateSloop` kini 2 peluru × 20 damage (dulu 1 × 35).
- `RaiderSloop` = Pirate Sloop versi Aggressive Wave, bukan kelas baru: memakai model Pirate Sloop (`Model = "PirateSloop"` di Config), 300 HP (×0,6–1,4), 2 peluru × 18 damage *(AI)*, 90 Gold.
- Kapal yang tenggelam meninggalkan puing berisi Wood, Cannonball, Bullet.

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
