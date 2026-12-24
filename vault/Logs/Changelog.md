# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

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

## 2026-12-24 — Riset Rancangan Arena & Aturan Pulau Tipe 2 ke Atas
- **Tipe:** riset + rancangan, tanpa perubahan game (baru: [[Ref_Island_Arena_Design]]; diubah: [[Island_SOP]] 6, [[World_and_Enemies]] 2 "Alur Tipe 2", [[Inbox]] #11).
- **Permintaan user:** riset cara desainer profesional merancang arena dan membuat pemain betah, lalu disesuaikan dengan pulau kita.
- **Hasil *(AI)*, menunggu penilaian user:** satu ide per pulau dalam 4 babak, 3–5 kelompok musuh berjarak ≥ 60 stud, ukuran arena, kartu alur, dan alur untuk 6 pulau Tipe 2. Angkanya dihitung dari Config, belum diuji di game.
- **Temuan:** di bangunan bertingkat semua lantai terpancing bersamaan (`LandBrain` hanya jarak mendatar); timer Hard & Extreme kemungkinan kurang; tema Raider Outpost & Salvage Camp bertentangan dengan larangan gurun.
- **Koreksi user:** tidak ada sistem menyelinap; semua yang menyiratkannya dihapus, lonceng Raider Outpost jadi pelari yang harus dihentikan saat bertarung *(AI)*.

## 2026-12-24 — Model Old Campsite & Verdant Gorge
- **Tipe:** model 3D, menunggu penilaian user (baru: `IslandOldCampsite`, `IslandVerdantGorge`, set tanaman `GorgeForest`, `source/island_extra_*.py`; diubah: `Plans/VerdantGorgePlan` (tanaman), `Design` (`HOSTED`), `generators/Island.luau`; `MistForest.luau` menjadi `ThemePlants.luau`). ID aset: [[Asset_Pipeline]].
- **Diperbaiki sesudah dilihat di Studio:** retakan tebing yang tampak seperti tambalan kotak diruncingkan; kaki tebing diratakan karena badan pemain tenggelam di dalamnya.
- **Teruji (Play 1 pemain, 0 error skrip):** sapuan jalur AI per 4 stud, Old Campsite 1.789 titik & Verdant Gorge 1.817 titik, tak terjangkau hanya 2 titik per pulau, di tiang Beacon; dikejar di 2 tempat per pulau (ngarai: pada rev 1); 60 FPS di PC; semua mesh lolos `zfight.py`. **Belum:** kapal merapat, musuh pulang ke pos, naik dari laut di Play, HP, 2+ pemain.
- **Batu alami (user: batu bertumpuk tampak buatan manusia):** semua batu berdiri di Old Campsite, Mossy Hollow, dan Verdant Gorge diganti pahatan alami (`source/natural_rock.py`: `crag()` + pemeriksa `rock_check()`); `strata()` kini hanya untuk teras; inti `Boulder/Peak/Corner/BendRock` disembunyikan (`IslandPlansConfig.Core.Hidden`). Aturan: [[World_Art_Rules]] 4. **Teruji (Play 1 pemain, 0 error skrip):** sapuan jalur 1.592 / 1.759 / 1.817 titik, tak terjangkau hanya 2 per pulau di tiang Beacon; 60 FPS di PC. Segitiga kini 27–33 ribu per pulau (semula 19–26 ribu); **HP belum dites**.
- **Three Palms juga diganti (keputusan user)**, termasuk batu pijakan rendah; pecahan batu yang melayang di bibir teras dihapus di keempat pulau. **Bug lama ditemukan & diperbaiki:** pantai belakang Three Palms setinggi 1,1 stud (sejak `ff25a2e`) tidak bisa dijalani musuh, jadi diturunkan ke 1,0; batas undakan di `island_kit.py` 1,15 → 1,05. **Teruji (Play 1 pemain):** 2.909 titik (jarak 3 stud), sisa hanya tiang Beacon, pucuk palem, dan celah selebar 2 stud di antara dua teras (33, 0, 10); dikejar di dua tempat di pantai belakang; 60 FPS di PC.

## 2026-12-24 — Layout Polos Old Campsite & Verdant Gorge
- **Tipe:** fitur greybox, menunggu penilaian user (baru: `Plans/OldCampsitePlan`, `Plans/VerdantGorgePlan`, `tools/island_old_campsite.py`, `tools/island_verdant_gorge.py`, draf tanaman `GorgeForest`; diubah: `IslandPlansConfig`, `IslandContentConfig`, `WorldConfig`, `Design`).
- **Keputusan user:** Powder Rock diganti nama & tema mengikuti foto ngarai berhutan; pulau tanpa vegetasi dihindari dulu; Old Campsite 10 Pirate, ngarai 10 Skeleton.
- **Old Campsite** 165 × 135: Beacon Y 3, dua langkan samping, kemah Y 15 dengan tenda besar yang bisa dimasuki. Tanaman set Mist. **Verdant Gorge** 160 × 150: sungai bercabang mengitari Beacon Y 4, teras hutan Y 5–12, dinding tebing Y 27–46, 5 tumpukan barrel mesiu (belum bisa meledak).
- **Teruji (Play 1 pemain, 0 error skrip):** sapuan jalur AI per 3 stud: tersisa hanya di dalam tiang Beacon & puncak tiang bendera (celah belakang kemah ditutup sesudahnya dan dicek berpenghalang); semua titik isi terjangkau; dikejar di 6 tempat per pulau; 60 FPS di PC; Verdant Gorge terundi di peta asli. **Belum:** kapal merapat, pulang ke pos, naik dari laut di Play (pemeriksa: 44% & 43% tepi mudah), HP, 2+ pemain. Pirate belum benar-benar bersembunyi (perlu kode).
- **Revisi user (2026-12-24):** barrel mesiu Verdant Gorge dihapus; Old Campsite 6 Pirate + 1 Marauder; Verdant Gorge 4 Drowned + 2 `BarnacledDrowned` (baru: 110 HP, 22 damage, angka *(AI)*). **Teruji (Play 1 pemain):** jumlah & jenis benar, semua jenis mengejar, sapuan jalur ngarai bersih.
