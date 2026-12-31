# Reference: 10 Set Komponen Kapal (SKETSA DISETUJUI USER, 2026-12-31)

> **Status: terkunci.** User: "simpan semua sketsa ini karna sudah cocok semua", dan sesi berikutnya **wajib memakai sketsa ini**. Jangan merancang ulang bentuk, warna, lambang, atau nama set tanpa permintaan user.
> **Terkait:** [[Ship_Components_and_Tools]] 5.1 (angka & harga, masih usulan *(AI)*) | [[Ref_Ship_Cosmetics]] | [[Asset_Pipeline]] D | [[Ship_and_Fortress]] 1

## 1. Cara memakai saat modelling
1. **Buka lembar komponennya** (bagian 3): gambar besar = sasaran akhir, enam gambar kecil = depan, samping, belakang, atas, 3/4 depan, 3/4 belakang. Ukuran & kode warna ada di lembar itu.
2. **Mulai dari geometri sketsanya, jangan dari nol:** `code/assets/models/sketches/ShipSets_Sketch.blend`, satu koleksi per komponen (`a_s_*` Sail, `a_c_*` Cannon, `a_h_*` Helm, `a_f_*` Figurehead; nama kunci set di tabel bagian 2). Di Blender Z = atas; 1 unit = 1 stud; posisinya sudah di tempat pasang kapal awal, jadi koleksi saling bertumpuk: tampilkan satu per satu.
3. **Kain layar:** gambar lambangnya siap pakai di `code/assets/models/textures_ship_sets/<kunci>.png`.
4. **Bentuk dasar tiap slot tetap sama.** Yang boleh ditambah saat model final: tekstur lembut, sambungan yang rapi, detail kecil. Yang tidak boleh berubah: siluet, warna, lambang, letak hiasan.
5. **Cannon wajib diperbesar ±1,25×:** sketsa dibuat sebelum meriam level 1 diperbesar (laras 5,3 → 6,65 stud, tebal 2). Samakan ukuran, poros, & titik pasang dengan `source/ship_cannon.py`, supaya meriam upgrade tidak lebih kecil dari meriam awal. Ukuran di tabel & lembar = ukuran sketsa.
6. **Aura** (Lantern Maiden, Ember Bull = halus; Stormcaller, Moontide = penuh) dibuat dari VFX Roblox, bukan mesh. Bagian menyala = warna `amber`, `ember`, `glow`, `moon`.
7. Sebelum melapor: render dari enam sudut yang sama, **bandingkan berdampingan dengan lembarnya**, lalu cek `zfight.py`.

**Cek Wavebreaker (2026-12-31):** kesepuluh Figurehead muat di bawah tiang haluannya; tanduk Stormcaller menyentuh tiang itu, sayap Sea Eagle & semua sulur terbenam di lambungnya yang lebih gemuk. Karena itu sulur & sayap dibuat per kapal, dan Sail punya dua ukuran + side sail.

### 1.1 Membuat model set berikutnya (contoh jadi: Marlin)
1. `ship_sets_tex.py`: warna set di `HEX`, `GAME` (koreksi cahaya game: putih & baja dibuat lebih hangat / gelap, biru diredam), & `BANDS` (8 baris); gambar side sail: `jib()` di `ship_sets_flags.py`. Lalu `python ship_sets_tex.py <set> ../textures_ship_sets`.
2. Satu entri + fungsi hiasan di tiap modul slot: `ship_sets_sail.py` (`LOOK`, `EXTRA`), `ship_sets_cannon.py` (`SETS`), `ship_sets_helm.py` (`BASES`, `WHEELS`), `ship_sets_figurehead.py` (`fig_<set>`, `SCROLL`). Bisa dikerjakan paralel, satu orang per slot.
3. Pratinjau `ship_set.py -- <out> <kerja> <set> <slot>`, banding dengan sketsa `ship_sets_compare.py`, lalu `EXPORT` jadi satu `.glb`: **sebut kelimanya** (`sail cannon helm figurehead cannonball`), tanpa nama slot bola meriamnya tidak ikut.
4. Unggah, **tunggu ±2 menit sebelum dimasukkan ke Studio** *(AI)* (Reefshark yang langsung dimasukkan macet putih), isi `KITS` di `generators/ShipSet.luau`, jalankan, tambah entri `ShipPartsConfig`. Bila tekstur tetap putih setelah ±1 menit & Play diulang, geser warna satu tingkat di `ship_sets_tex.py` lalu ekspor & unggah lagi (BUG-012).

**Membuat ulang lembar:** `ship_sets_sketch.py` (render `s c h f` + `a_*`) → `ship_sets_angles.py`; lembar ringkasan: `ship_sets_sheet.py`. Semua di `code/assets/models/source/`.

## 2. Ringkasan & ukuran (lebar × tinggi × panjang, stud)

| Set | Kunci | Tingkat | Sail | Cannon | Helm | Figurehead |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Marlin | `marlin` | I | 19,0 × 19,7 × 8,8 | 3,3 × 4,1 × 5,3 | 5,0 × 5,6 × 2,0 | 7,2 × 9,2 × 13,6 |
| Ironshell | `turtle` | I | 19,0 × 19,7 × 8,8 | 3,3 × 3,2 × 5,3 | 4,3 × 5,2 × 2,0 | 8,5 × 7,8 × 11,4 |
| Ramhorn | `ram` | I | 19,0 × 19,7 × 8,8 | 3,7 × 3,2 × 5,7 | 4,0 × 5,1 × 3,9 | 7,2 × 8,2 × 10,3 |
| Reefshark | `shark` | II | 19,0 × 19,6 × 8,8 | 4,3 × 4,0 × 5,8 | 4,3 × 5,2 × 2,0 | 7,4 × 8,6 × 11,0 |
| Sea Eagle | `eagle` | II | 19,0 × 19,7 × 8,8 | 3,3 × 4,0 × 5,7 | 4,9 × 5,7 × 2,3 | 8,9 × 8,0 × 11,4 |
| Lionheart | `lion` | II | 19,0 × 19,7 × 8,8 | 3,3 × 3,6 × 5,3 | 4,2 × 5,2 × 2,3 | 7,2 × 8,6 × 10,1 |
| Lantern Maiden | `lantern` | III | 19,0 × 19,7 × 8,8 | 4,1 × 3,2 × 5,3 | 4,3 × 5,2 × 2,0 | 7,2 × 8,5 × 10,8 |
| Ember Bull | `bull` | III | 20,6 × 19,5 × 8,8 | 3,7 × 3,5 × 5,8 | 5,3 × 6,1 × 2,1 | 7,2 × 8,3 × 10,6 |
| Stormcaller | `storm` | Fantasi | 20,2 × 19,5 × 8,8 | 3,3 × 3,5 × 6,7 | 4,6 × 5,5 × 2,6 | 7,2 × 9,8 × 10,8 |
| Moontide | `moon` | Fantasi | 21,3 × 19,7 × 8,8 | 3,3 × 3,9 × 5,3 | 4,7 × 5,4 × 2,2 | 7,2 × 8,8 × 10,0 |

![[ShipSets_0_Kapal_Lengkap.jpg]]
**Deskripsi gambar:** Kesepuluh set terpasang lengkap di kapal awal.

![[ShipSets_1_Sail.jpg]]
**Deskripsi gambar:** Sepuluh layar: potongan sama, beda warna, lambang, tepi, & cahaya.

![[ShipSets_2_Cannon.jpg]]
**Deskripsi gambar:** Sepuluh meriam: laras & kereta sama, beda ukiran & nyala.

![[ShipSets_3_Helm.jpg]]
**Deskripsi gambar:** Sepuluh kemudi, masing-masing satu ciri khas.

![[ShipSets_4_Figurehead.jpg]]
**Deskripsi gambar:** Sepuluh patung haluan yang menerjang ke depan, plus tampak samping.

## 3. Lembar banyak sudut

### Marlin (Tingkat I)
**Deskripsi gambar:** ikan marlin biru-putih, sirip & paruh panjang. Urutan: Sail, Cannon, Helm, Figurehead.
![[Marlin_Sail.jpg]]
![[Marlin_Cannon.jpg]]
![[Marlin_Wheel.jpg]]
![[Marlin_Figurehead.jpg]]

### Ironshell (Tingkat I)
**Deskripsi gambar:** kura-kura hijau-perunggu, sisik tempurung segi enam. Urutan: Sail, Cannon, Helm, Figurehead.
![[Ironshell_Sail.jpg]]
![[Ironshell_Cannon.jpg]]
![[Ironshell_Wheel.jpg]]
![[Ironshell_Figurehead.jpg]]

### Ramhorn (Tingkat I)
**Deskripsi gambar:** domba cokelat, tanduk melingkar. Urutan: Sail, Cannon, Helm, Figurehead.
![[Ramhorn_Sail.jpg]]
![[Ramhorn_Cannon.jpg]]
![[Ramhorn_Wheel.jpg]]
![[Ramhorn_Figurehead.jpg]]

### Reefshark (Tingkat II)
**Deskripsi gambar:** hiu abu-abu, deretan gigi & mulut merah. Urutan: Sail, Cannon, Helm, Figurehead.
![[Reefshark_Sail.jpg]]
![[Reefshark_Cannon.jpg]]
![[Reefshark_Wheel.jpg]]
![[Reefshark_Figurehead.jpg]]

### Sea Eagle (Tingkat II)
**Deskripsi gambar:** elang hitam-putih-emas, sayap terbentang. Urutan: Sail, Cannon, Helm, Figurehead.
![[SeaEagle_Sail.jpg]]
![[SeaEagle_Cannon.jpg]]
![[SeaEagle_Wheel.jpg]]
![[SeaEagle_Figurehead.jpg]]

### Lionheart (Tingkat II)
**Deskripsi gambar:** singa merah-emas, surai runcing. Urutan: Sail, Cannon, Helm, Figurehead.
![[Lionheart_Sail.jpg]]
![[Lionheart_Cannon.jpg]]
![[Lionheart_Wheel.jpg]]
![[Lionheart_Figurehead.jpg]]

### Lantern Maiden (Tingkat III)
**Deskripsi gambar:** perempuan pembawa lentera, biru-emas, cahaya kuning hangat. Urutan: Sail, Cannon, Helm, Figurehead.
![[LanternMaiden_Sail.jpg]]
![[LanternMaiden_Cannon.jpg]]
![[LanternMaiden_Wheel.jpg]]
![[LanternMaiden_Figurehead.jpg]]

### Ember Bull (Tingkat III)
**Deskripsi gambar:** banteng arang bertanduk, retakan bara jingga. Urutan: Sail, Cannon, Helm, Figurehead.
![[EmberBull_Sail.jpg]]
![[EmberBull_Cannon.jpg]]
![[EmberBull_Wheel.jpg]]
![[EmberBull_Figurehead.jpg]]

### Stormcaller (Fantasi)
**Deskripsi gambar:** naga laut hijau kebiruan & tembaga, kilat biru muda. Urutan: Sail, Cannon, Helm, Figurehead.
![[Stormcaller_Sail.jpg]]
![[Stormcaller_Cannon.jpg]]
![[Stormcaller_Wheel.jpg]]
![[Stormcaller_Figurehead.jpg]]

### Moontide (Fantasi)
**Deskripsi gambar:** kuda laut perak-ungu, bulan sabit & bintang menyala. Urutan: Sail, Cannon, Helm, Figurehead.
![[Moontide_Sail.jpg]]
![[Moontide_Cannon.jpg]]
![[Moontide_Wheel.jpg]]
![[Moontide_Figurehead.jpg]]
