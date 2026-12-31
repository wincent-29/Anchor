# Content Workflow — Formulir & Alur Membuat Konten

> **Status: BAKU** (permintaan user 2026-12-14). Berlaku untuk **semua isi `Content_Lists/`** yang terus bertambah: kapal, komponen kapal, ship component sesi, pulau, musuh, tool & tier-nya, event, class, kru AI, buff, dan mode.
> Terkait: [[Ship_Components_and_Tools]] | [[World_and_Enemies]] | [[Classes_and_Buffs]] | [[Asset_Pipeline]] | [[World_Art_Rules]] | [[Config_Design]]

## 1. Kapan Dipakai
Begitu user mengajak membuat atau melanjutkan konten (contoh: *"ayo lanjutkan pembuatan kapal"*, *"bikin musuh baru"*), agen **langsung mengirim formulirnya** (bagian 3 + 4). Jangan bertanya satu-satu dan jangan langsung membuat model.

## 2. Alur Kerja
| # | Langkah | Hasil | Berhenti? |
|---|---|---|---|
| 1 | **Formulir.** Gabungkan Formulir Umum + formulir jenisnya jadi satu blok siap salin. (Tool: cukup tabel 4.5.) Isi dulu yang sudah diketahui dari vault, sisanya kosong. | Formulir di chat | **Tunggu isian user** |
| 2 | **Olah isian.** Baca `Catatan tambahan` (aturan di 2.1), lalu tulis ringkasan singkat: yang dipahami + pilihan *(AI)* untuk isian kosong. | Baris di `Content_Lists/` + aturan di `Design/` | Hanya bila ada yang saling bertentangan |
| 3 | **Sketsa.** Lihat 2.2. Ukuran diambil dari Config & greybox yang sudah ada. | Lembar sketsa berlabel | **Tunggu persetujuan user** |
| 4 | **Model final** di Blender ([[Asset_Pipeline]] D), memakai ukuran dari sketsa. | `.blend` + `.glb` + render | **Tunggu persetujuan user** |
| 5 | **Pasang:** upload, ganti greybox, isi Config, tes di Studio. | Konten jalan di game | — |
| 6 | **Catat:** status di `Content_Lists/`, kontrak di [[Design_Backlog]], [[Changelog]], dan perbarui formulir (2.3). | Vault sinkron | — |

- Revisi kecil yang sudah jelas (contoh: "barrel 1 saja") langsung dikerjakan, lalu lanjut ke langkah berikutnya tanpa persetujuan ulang.
- Bila langkah 3 atau 4 ditolak, perbaiki di langkah itu. Jangan mengulang formulir.

### 2.1 Mengolah `Catatan tambahan`
Catatan ini boleh ditulis bebas dan berantakan. Agen memilahnya:
- cocok dengan satu isian → masukkan ke isian itu;
- aturan main baru → file `Design/` terkait;
- angka → Config, ditandai *(AI)* bila angkanya dari agen;
- belum jelas → satu pertanyaan singkat, atau [[Inbox]] bila tidak menahan pekerjaan;
- jenis informasi yang belum punya isian → calon isian baru (2.3).

Bila catatan bertentangan dengan isian, **catatan yang dipakai** dan agen menyebutkannya di ringkasan *(AI)*.

### 2.2 Bentuk Sketsa per Jenis
| Jenis | Isi sketsa |
|---|---|
| Kapal, musuh, tool, komponen | Samping, depan, belakang, atas, perspektif + komponen terpisah + pembanding pemain 5 stud |
| Pulau, Fortress, bangunan | **Layout polos yang bisa dijalani di game**, bukan gambar (2.4) |
| Event, mode | Diagram alur: pemicu → kejadian → akhir → hadiah |
| Class, kru AI, buff, NPC Fort | Kartu ringkas (kemampuan, angka per level) + contoh hitungan; tambah sketsa bentuk bila punya model baru |

- **Cara membuat:** bentuk kasar berskala di Blender yang dirender jadi gambar garis. Semua tampak berasal dari satu bentuk, jadi ukurannya pasti cocok. Alatnya umum: `code/assets/models/source/sketch_kit.py` (bentuk, kamera, garis) + `sketch_sheet.py` (lembar & label). Contoh pemakaian: `starter_ship_sketch.py` + `starter_ship_sheet.py`. **Musuh:** `figure_kit.py` (tokoh R15) + `enemy_sheet.py` (lembar & render), contoh `pirate_sketch.py`.
- Simpan hasilnya di `code/assets/models/sketches/<NamaKonten>_<n>_<Isi>.png`.
- Bila ada pilihan bentuk yang penting, tampilkan **maksimal 2 versi (A/B)** dengan satu saran.
- Gambar AI hanya untuk mencari ide (lambang, figurehead, suasana), bukan acuan ukuran. Tanyakan dulu karena memakai kredit.

### 2.3 Formulir yang Terus Berkembang
Isian baru ditambahkan ke formulir bila salah satu terjadi:
1. agen terpaksa bertanya hal yang sama di luar formulir;
2. `Catatan tambahan` memuat jenis informasi yang belum punya isian;
3. sketsa atau model direvisi karena sesuatu yang tidak ditanyakan;
4. sistem baru di game butuh datanya.

Agen langsung menambahkannya di file ini, memberi tanda **(baru)** saat formulir berikutnya dikirim, dan mencatatnya di bagian 5. Isian yang tiga kali berturut-turut dikosongkan user dipindah ke nilai bawaan *(AI)*. Maksimal **±15 baris** per formulir supaya tetap cepat diisi.

### 2.4 Pulau & Fortress: Layout Polos Dulu (keputusan user 2026-12-19)
Untuk pulau, Fortress, dan bangunan besar, langkah 3 (sketsa gambar) diganti **layout polos yang bisa dijalani di dalam game**. Ukuran dan serunya tempat hanya bisa dinilai dengan berjalan di sana.

> **Pulau: ikuti [[Island_SOP]]** (resep bentuk, ukuran, urutan kerja, showcase). Bagian ini berlaku umum.

1. **Formulir** (3 + 4.3), lalu ringkasan singkat denah: zona, jalur, landmark, titik spawn, titik bangun.
2. **Layout polos di Main Game:** balok dan tanjakan polos **tanpa tekstur & tanpa model**, ditulis sebagai data di `Config/Plans` (contoh: `FortressPlan` + `World/FortressLayout`) dan ditampilkan di `Workspace.Design` Main Game supaya user bisa menggesernya sendiri ([[Rojo_and_MCP_Workflow]] 5). Warna abu-abu hanya untuk membedakan lantai, tembok, dan tanjakan. Bagian penting diberi tulisan.
3. **Cek agen sebelum diserahkan:**
   - [ ] semua tempat bisa dicapai jalan kaki, tanjakan ≤ 35°, dan tidak ada celah tempat pemain terjebak;
   - [ ] pintu & lorong ≥ 12 stud, lantai berjalan ≥ 8 stud;
   - [ ] kapal bisa bersandar di tiap sisi tanpa kandas, dan pemain bisa naik dari air (pulau **tanpa** dermaga khusus kapal, keputusan user 2026-12-24);
   - [ ] fitur yang sudah ada (Beacon, Merchant, peti, musuh, titik bangun) berfungsi di letak barunya;
   - [ ] waktu jalan dari tepi air (Fortress: dermaga) ke titik terjauh dicatat.
4. **User berjalan di sana** lalu menilai ukuran, jarak, dan serunya. Ulangi 2–4 sampai user bilang setuju. **Dilarang membuat model sebelum itu.**
5. **Model Blender skala 1:1** dari layout yang disetujui: posisi, ukuran, dan jalur tidak berubah; hanya bentuk, bahan, dan detail. Aturan bentuk: [[World_Art_Rules]] 5–6.
6. **Pasang** menggantikan balok polos, jalankan lagi cek langkah 3, lalu catat (langkah 6 di tabel).

### 2.5 Nilai Sendiri Dulu (permintaan user 2026-12-22)
Sebelum sketsa, model, animasi, VFX, UI, atau layout apa pun dikirim ke user: **lihat hasilnya, tulis apa yang jelek, perbaiki, lihat lagi**, sampai tidak ada temuan baru. Bandingkan dengan referensinya, dan baca Log Gaya supaya hal yang pernah ditolak tidak terulang. **Ukur juga dengan alat, jangan hanya dilihat:** animasi `pose_check.py` (tembus, arah bilah), model `zfight.py`. Bila ada cacat yang lolos sampai ke user, buat pemeriksanya supaya jenis cacat itu tidak bisa lolos lagi. Cara & alat: [[Animation_VFX_SFX_Workflow]] 2.1.

## 3. Formulir Umum (dipakai semua jenis)
> **Cara isi:** tulis sesingkat mungkin. **Kosong = terserah agen.** Baris yang tidak relevan dihapus agen sebelum dikirim.

```
Nama:
Fase (awal / tengah / akhir / fantasi):
Kesan (2-3 kata):
Beda dari yang sudah ada:
Cara didapat / muncul:
Gambar referensi (bagian mana yang ditiru):
Jangan ada:
```
Diakhiri, di paling bawah formulir gabungan:
```
Catatan tambahan (bebas):
```

## 4. Formulir per Jenis
### 4.1 Kapal (Hull)
```
Jumlah player:
Jumlah cannon (total, kiri = kanan):
Jumlah layar:
Jumlah barrel:
Jumlah slot kru AI bonus:
Besar dibanding kapal sebelumnya (mis. 1,5x):
Dek (datar / bertingkat / ada kabin):
Unggul di (HP / kapasitas / cepat):
```
> **Hull baru wajib dibuatkan semua Livery yang sudah ada, dan Livery baru wajib dibuat untuk semua Hull** (keputusan user 2026-12-31). Tabel kelengkapan & langkah: [[Ref_Ship_Livery]] 3.

### 4.2 Komponen Kapal Permanen (Helm / Sail / Cannon / Figurehead)
```
Jenis komponen:
Buff / stat utama:
Seberapa kuat dibanding versi sebelumnya:
Kelemahan (kalau ada):
Efek khusus / VFX:
Warna & bahan:
Didapat berapa sekaligus (Sail & Cannon):
```
> Helm = buff kapal, Figurehead = buff pemain, Sail = kecepatan & belok, Cannon = damage.

### 4.3 Pulau
```
Tipe (1 resource / 2 quest & bangunan / 3 cerita / final):
Suasana (pilih dari World_Art_Rules bagian 3):
Landmark (1 saja):
Besar (kecil / sedang / besar):
Kunci Beacon (Guarded / Broken Monolith / Missing Gem / Flame Carrier / Blocked Path) & alasannya:
Musuh & jumlah:
Barrel / Crate / pohon buah:
Jumlah tool & titik galian (X):
Guard & cara didapat (wajib di Tipe 2+), NPC lain:
Isi outpost musuh (Tipe 2, daftar di World_and_Enemies 2):
Isi / hadiah khusus:
Bangunan:
Kejutan / rahasia:
```
### 4.4 Musuh (darat / kapal / boss)
```
Darat / kapal / boss:
Muncul sebagai (berkeliaran / wave / Final Siege):
Layer muncul:
Cara menyerang:
Seberapa kuat (lemah / sedang / kuat, atau dibanding Skeleton / Pirate Sloop):
Cepat / lambat:
Kelemahan / cara melawannya:
Kemampuan khusus:
Drop:
```
### 4.5 Tool & Senjata
> Sebelum animasi & VFX: buka catatan `Ref_*` senjata itu beserta lembar framenya (belum ada = riset dulu, [[Animation_VFX_SFX_Workflow]] 2 langkah 0c), lalu sebutkan ke user mana yang jadi acuan.
> **Sesudah tabel diisi:** agen menyusun **kartu gerak** (urutan arah pukulan dan apa yang harus terbaca, [[Animation_VFX_SFX_Workflow]] 3.1), lalu **gambar pose** (3.2), masing-masing menunggu persetujuan user sebelum membuat animasi.
> **Bentuk tabel (permintaan user 2026-12-22):** satu baris = satu tool, kolomnya sama dengan daftar di [[Ship_Components_and_Tools]] 6.2, jadi isian langsung bisa dipindah. Formulir Umum (bagian 3) **tidak dipakai** untuk tool. Kirim hanya tabel jenis yang diminta.

**Melee**

| Tool | Archetype | Tier | Serangan biasa | Active Skill (cooldown) | Mastery (Tier 4) | Inspirasi | Catatan |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| | | | | | | | |

**Ranged**

| Tool | Archetype | Tier | Jenis peluru | Jumlah per tembakan | Serangan biasa | Active Skill (cooldown) | Mastery (Tier 4) | Inspirasi | Catatan |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| | | | | | | | | | |

**Utility** (tanpa serangan biasa)

| Tool | Tier | Active Skill (cooldown) | Tiap upgrade menambah | Mastery (Tier 4) | Inspirasi | Catatan |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| | | | | | | |

**Cara isi** (kosong = terserah agen):
- **Archetype** = pilih dari daftar di [[Ship_Components_and_Tools]] 6.3 (`Blade`, `Heavy`, `Spear`, `Twin Blades`, `Pistol`, `Long Gun`, `Bow`, `Thrown`). Kosong = agen yang memilih. Tidak cocok di mana pun = agen memberi tahu dulu, tidak memaksakan.
- **Tier** = tier dasar: 1 putih, 2 biru, 3 ungu. Tier 4 hanya dari upgrade ([[Systems_and_UX]] 1.1). Tambah ✦ di nama bila fantasi.
- **Jenis peluru** = `Bullet`, `Arrow`, `Cannonball`, charge (terisi sendiri), atau tanpa. **Jumlah** = yang terpakai sekali tembak. Skill tidak memakan peluru, kecuali ditulis.
- **Serangan biasa** = cepat/lambat, jangkauan, dan satu sifat yang membedakannya dari senjata lain. Arah pukulannya sudah ditentukan archetype.
- **Active Skill** = nama, yang terjadi, dan cooldown S / M / L. Tulis "2 stack" bila bisa disimpan dua kali, atau "tidak ada" bila tanpa skill.
- **Mastery** = yang berubah dari skill-nya di Tier 4.
- **Catatan** = bebas: gambar referensi, larangan, perubahan tampilan tiap tier, gaya gerak, efek, dan suara.

**Bawaan tanpa ditanya:** damage naik tiap tier dan setara tool lain setier; satu model & satu nama untuk semua tier (`+N` otomatis); biaya upgrade memakai angka umum di Config; tool fantasi bentuknya cocok di dunia bajak laut dan tidak lebih kuat.
### 4.6 Event Laut
```
Pemicu (acak / kondisi):
Yang terjadi:
Ancaman bagi (kapal / pemain / Fortress):
Cara mengatasi / menghindar:
Lama:
Hadiah:
Boleh bersamaan dengan Aggressive Wave?:
```
### 4.7 Class Pemain
```
Tier (awal / tinggi):
Tugas di kru:
Passive:
Active skill (hanya tier tinggi):
Kelemahan:
Harga / syarat buka:
Penampilan:
```
### 4.8 Kru AI & NPC Fortress
```
Untuk (kapal / Fortress):
Tugas:
Gimmick:
Seberapa bagus dibanding pemain:
Kelemahan:
Harga & mata uang:
Penampilan:
```
### 4.9 Buff Permanen
```
Efek per level:
Level maksimal:
Gratis / premium:
Biaya awal & kenaikannya:
```
### 4.10 Mode Permainan
```
Jumlah layer:
Lama sesi:
Yang membuatnya lebih sulit:
Syarat buka:
Pengali hadiah:
```
### 4.11 Tier Tool yang Sudah Ada (Upgrade di Blacksmith)
Dipakai untuk melengkapi tool yang sudah jadi. Dikirim tanpa Formulir Umum; kolom tier dasar diisi agen dari Config.
```
Nama tool:
Tier dasar & isinya sekarang (diisi agen):
Tiap upgrade menambah:
Active skill, ada sejak didapat (tulis "tidak ada" kalau tanpa skill):
  Yang terjadi saat dipakai:
  Cooldown (singkat / sedang / lama):
  Efek visual / suara:
Mastery di Tier 4 (yang berubah dari skill-nya):
Perubahan tampilan tiap tier:
Biaya khusus (kosong = biaya umum):
```
### 4.12 Ship Component Sesi (Shipwright Fortress)
```
Nama roleplay (mis. Sturdier Wood):
Efek & angkanya (mis. +150 HP kapal):
Kelangkaan (biasa / langka / sangat langka):
Tahap pulau muncul (awal / tengah / akhir):
Boleh dipasang lebih dari satu?:
Kelemahan (kalau ada):
Bentuk saat dibawa (peti / gulungan / balok, dll.):
```
> Tanpa perubahan tampilan kapal, jadi sketsanya hanya bentuk benda yang dibawa.

> **Jenis baru** yang belum ada di sini: pakai Formulir Umum, susun 5–8 pertanyaan khusus dari kolom tabelnya di `Content_Lists/`, lalu simpan sebagai bagian 4.x baru.

## 5. Riwayat Formulir
| Tanggal | Formulir | Perubahan & alasan |
|---|---|---|
| 2026-12-14 | Semua | Versi pertama |
| 2026-12-14 | Kapal | `Jumlah layar` dan `Jumlah barrel` ditanya sejak awal, karena sketsa `StarterShip` direvisi soal itu |
| 2026-12-22 | Tool & Senjata, Tier Tool | Sistem 4 tier +N: tier dasar, skill sejak didapat, dan Mastery di Tier 4. Isian "beda serangan biasa" ditambah supaya senjata tidak hanya beda di skill |
| 2026-12-22 | Tool & Senjata | Diubah jadi tabel per jenis (Melee, Ranged, Utility) dengan kolom Tier, jenis & jumlah peluru, dan Inspirasi, atas permintaan user. Isian gaya gerak, efek, suara, dan tampilan pindah ke `Catatan` |
| 2026-12-22 | Tool & Senjata | Pilihan amunisi (`Arrow`, charge) dan jumlah stack skill, dari catatan user untuk 25 tool baru |
| 2026-12-20 | Tool & Senjata | Isian gaya gerak, efek, & suara ditambah karena terpaksa ditanyakan terpisah untuk Cutlass |
| 2026-12-15 | Tool, Tier Tool (baru), Ship Component Sesi (baru) | Tool punya 3 tier dengan active skill opsional di Tier 3, dan kapal bisa diperkuat selama sesi. Isian "Tier & layer ditemukan" dihapus karena tier mengikuti urutan pulau |
| 2026-12-22 | Pulau | `Layer muncul` dihapus (tipe tidak tergantung layer). Kunci Beacon, jumlah container/tool/X, dan guard ditambah. Alur baru: user memilih ide, agen langsung mengisi rinciannya. Chained Island ditulis sebagai satu tabel per cerita |
| 2026-12-19 | Pulau | Sketsa gambar diganti layout polos di dalam game (2.4) |

## 6. Contoh Terisi (`StarterShip`)
```
Nama: Starter Ship
Fase: awal
Kesan: sederhana, masih pemula
Beda dari yang sudah ada: kapal pertama
Cara didapat: bawaan semua pemain
Gambar referensi: bentuk dari gambar hull, gaya dari kapal Arcane Odyssey
Jangan ada: figurehead, hiasan
Jumlah player: 4
Jumlah cannon: 2 (sejajar)
Jumlah layar: 1
Jumlah barrel: 1
Jumlah slot kru AI bonus:
Besar dibanding kapal sebelumnya: -
Dek: datar
Unggul di: -
Catatan tambahan: layar putih, helm kayu biasa, cannon biasa, supaya kelihatan baru main dan ruang upgrade-nya besar
```
