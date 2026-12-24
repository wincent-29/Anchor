# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-24 — Misi Beacon Tipe 2, Musuh Misi, & Legendary Keluar dari Undian
- **Tipe:** keputusan desain + perubahan kecil kode (`IslandContentConfig.ToolDrops`, `ToolRoller`), lolos lint, **belum dites di Play**.
- **Keputusan user:** syarat Beacon Tipe 2 = Broken Monolith, Missing Gem, Flame Carrier, 1 misi = 2 pulau, tema diambil dari Tipe 1; guard pertama Tipe 2 tanpa quest, Tipe 3 selalu lewat quest dengan bonus legendary; legendary (T3) dihapus dari undian pulau biasa (Final Island tetap 45/55 *(AI)*).
- **Musuh misi (draft, belum ada kodenya):** terus muncul dari kabut sampai batas waktu atau tujuan tercapai; berhenti saat lentera ditaruh. Missing Gem tidak memunculkan musuh, jadi penjaganya lebih banyak & berat.
- **Isi:** [[World_and_Enemies]] 2 (pembagian 6 pulau, jumlah musuh *(AI)*). Alur Tipe 2 versi lama dihapus.
- **Tanaman Bog:** dibuat baru, dipakai Sunken Ruins dan menggantikan `MistForest` di Mossy Hollow (belum dibuat).

## 2026-12-24 — Empat Pulau Lama Didenah Ulang Tanpa Depan/Belakang
- **Tipe:** revisi denah + model 3D, menunggu penilaian user (diubah: Plan, skrip denah, dan model Three Palms, Mossy Hollow, Old Campsite, Verdant Gorge; `source/island_extra_{OldCampsite,VerdantGorge}.py`; `generators/Island.luau`). ID aset: [[Asset_Pipeline]]. Dikerjakan 4 agen paralel.
- **Keputusan user:** empat pulau bermodel yang tadinya dibiarkan kini ikut aturan [[Island_SOP]] 2.3.
- **Sebelum → sesudah** (12 arah; tertutup dinding / Beacon terlihat): Three Palms 6 / 8 → 0 / 11; Mossy Hollow 10 / 5 → 0 / 10; Old Campsite 10 / 8 → 0 / 11; Verdant Gorge 8 / 5 → 0 / 10.
- **Three Palms:** bintang tiga lengan, satu palem raksasa di tiap ujung, tiga teluk pasir. **Mossy Hollow:** rendah & terbuka ke arah Bog, batang berongga dan tunggul berdampingan; tanamannya masih `MistForest`. **Old Campsite:** kemah di bukit tengah, tenda besar tembus dua ujung. **Verdant Gorge:** empat tebing lepas, sungai tapal kuda. Jumlah musuh, tool, container, dan X tetap.
- **Teruji (Play 1 pemain, 0 error skrip):** sapuan jalur AI per 3 stud termasuk di dalam batang berongga (3.073 / 3.149 / 3.336 / 3.457 titik), sisa hanya kaki Beacon dan pucuk palem; dikejar di 2–4 arah per pulau; badan tidak tenggelam di tebing ngarai; 60 FPS di PC. Strip aman 1 stud di belakang tenda Old Campsite ditemukan dan ditutup. Segitiga 23–29 ribu per pulau (semula 27–33 ribu). **Belum:** HP, 2+ pemain, kapal bersandar, naik dari laut.

## 2026-12-24 — Model Misty Pines & Amber Meadow Tanpa Depan/Belakang
- **Tipe:** revisi denah + model 3D, menunggu penilaian user (baru: `IslandMistyPines`, `IslandAmberMeadow`, `source/island_extra_{MistyPines,AmberMeadow}.py`, `AmberGrass_Color`; diubah: kedua Plan & skrip denahnya, `PineForest`, `island_kit.py`, `island_model.py`, `common.py`, `natural_rock.py`, `Design` (`HOSTED`), kedua generator). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** pulau tidak boleh punya depan & belakang ([[Island_SOP]] 2.3), berlaku untuk kedua pulau ini dan semua pulau baru; empat pulau yang sudah dimodel dibiarkan; langsung model Blender tanpa greybox ulang.
- **Misty Pines:** puncak Beacon Y 9 di tengah, teras lingkar, 10 tanjakan, tiga pilar camar di dekat tengah. **Amber Meadow:** teras Beacon Y 7,8 di tengah, 9 tangga, batu kepiting pahatan. `PineWind` diganti `PineTwin` (bercabang dua), `PineTall` ±36 stud.
- **Teruji (Play 1 pemain, 0 error skrip):** `around()` 12 arah lolos (Beacon terlihat dari 11 & 12 arah); sapuan jalur AI per 3 stud (3.723 & 3.573 titik), sisa hanya di tiang Beacon; semua titik isi terjangkau; musuh mengejar di kedua pulau. Warna batu Misty Pines dinetralkan karena jadi biru tua di cahaya game. **Belum:** kapal bersandar, naik dari laut di Play, HP, kabut tema.
- **Pembuatan model dipercepat (user: terlalu lama):** satu putaran 8 arah 53 → 10 detik. Pahatan batu yang lolos disimpan (`crag_cache.json` di folder kerja, dulu dicari ulang tiap dijalankan) dan render memakai GPU.

## 2026-12-24 — Greybox Misty Pines & Amber Meadow
- **Tipe:** fitur greybox, menunggu penilaian user (baru: `Plans/MistyPinesPlan`, `Plans/AmberMeadowPlan`, `tools/island_misty_pines.py`, `tools/island_amber_meadow.py`; diubah: `IslandPlansConfig`, `IslandContentConfig`, `WorldConfig`, `Design`). `T1_Reef` keluar dari undian pulau; titiknya masih dipakai `C2_WreckShoals`.
- **Keputusan user:** nama pulau mengikuti tema (Gull's Perch → Misty Pines, Crab Rock → Amber Meadow; nama *(AI)*); set `PineForest` & `BirchMeadow` disetujui, kecuali `PineWind` (game tidak punya angin, varian kedua dibuat ulang) dan `PineTall` ditinggikan sedikit; render Blender boleh 2 sekaligus.
- **Misty Pines** 160 × 150: didaki dari dua sisi (Y 5–6 → 10–11) ke Beacon di puncak Y 15,5, Gull Pillar Y 64, 8 Pirate. **Amber Meadow** 164 × 146: padang landai (undakan ≤ 1), teluk pasir sampai kaki teras Beacon Y 2,7, bukit batu kepiting Y 9,5, 6 Drowned.
- **Teruji (Play 1 pemain, 0 error skrip):** sapuan jalur AI per 3 stud (±3.500 titik per pulau), sisa hanya di tiang Beacon dan titik mepet dinding yang ujung jalur AI-nya ±2 stud; kantong di balik batu ditutup sesudah sapuan pertama; semua titik isi terjangkau; dikejar di 4 tempat per pulau; keduanya terundi di peta. **Belum:** kapal bersandar, naik dari laut langsung di Play, HP, kabut tema.
- **Untuk model nanti:** batu kepiting perlu dipahat khusus sebagai satu kelompok (`crag()` otomatis menghilangkan bentuk kepitingnya); balok `Nest` belum dikenal `island_model.py`; jenis tiap pohon ada di `KIND` skrip denahnya.

## 2026-12-24 — Tema Pine Forest, Birch Meadow & Bog + 2 Set Tanaman
- **Tipe:** keputusan desain + model 3D, gambar menunggu persetujuan user, **belum diunggah atau dipasang** (baru: `PineForest`, `BirchMeadow`, `source/{pine_forest,birch_meadow}{,_tex}.py`, `textures_pine/`, `textures_birch/`).
- **Keputusan user:** Gull's Perch = Pine Forest (pinus biasa, kabut kebiruan); Crab Rock = Birch Meadow (musim gugur, kuning-oranye); Mossy Hollow = Bog, bukan swamp (modelnya belum diubah); Karang Kapur & Tebing Dingin dicoret; redwood disimpan untuk Tipe 2 atau 3.
- **Isi *(AI)*:** Pine 12.180 tris (`PineTall`, `PineWind`, `PineYoung`, `PineBerry`, `PineGrass`, `PineLog`); Birch 14.882 tris (`BirchTall`, `BirchClump`, `BirchOak`, `BirchGrass`, `BirchFlower`, `BirchShrub`). Semua lolos `zfight.py`.
- **Belum:** dilihat di Studio, HP, dan kabut temanya; kolisi `PineLog`; denah kedua pulau. Sisi balik daun masih gelap di Blender, cek ini dulu saat dipasang.
