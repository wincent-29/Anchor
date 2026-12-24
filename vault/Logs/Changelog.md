# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-24 — Layout Polos Shipbreaker Yard (Pulau Tipe 2 Pertama)
- **Tipe:** fitur greybox, **ukurannya disetujui user ("sudah pas", 2026-12-24)** (baru: `Plans/ShipbreakerYardPlan`, `tools/island_shipbreaker_yard.py`; diubah: `IslandPlansConfig`, `IslandContentConfig`, `IslandLayoutsConfig`, `WorldConfig`, `Design`, `PlanRead`, `IslandSpots`, `SpotEditor`, `ShowcaseService`, `island_kit.py`).
- **Keputusan user:** pulau Tipe 2 pertama = Shipbreaker Yard; luasnya ±3x pulau Tipe 1, lalu di hari yang sama diminta **1,5–1,8x lebih besar lagi** (dipakai 1,75x luas = ±5x Tipe 1); jumlah & jenis musuh ditentukan user setelah musuhnya selesai dibuat.
- **Bentuk *(AI)*:** 370 × 318 (semula 280 × 240). Galangan 114 × 98 (Y 5, kosong sampai jari-jari 48) dengan monolith di tengah, diapit kapal yang terbelah dua (haluan timur laut, buritan barat daya, palkanya terbuka). Sekelilingnya: Timber Yard, Lookout Hill, Slipway, Shipwright's Workshop, Watch Post, Salvage Heap, Cargo Flats.
- **Titik:** 25 Enemy (6 kelompok berjarak ≥ 60 stud), 8 Tool, 20 Container, 6 Mark. Jenis titik baru **`Guard`** (2) & **`FogSpawn`** (8, tempat musuh misi muncul): baru tiang di showcase, belum ada kodenya. Titik Enemy yang kosong tampil sebagai tiang oranye.
- **Teruji (Play 1 pemain):** sapuan jalur AI per 5 stud (5.302 titik), sisa hanya tiang Beacon & lengan derek; musuh mengejar sampai ke palka buritan; terundi di peta asli (versi 280 × 240). Pantai → Beacon 11–14 detik, Beacon terlihat dari 10 dari 12 arah. **Belum:** misi Broken Monolith, kapal bersandar, HP, 2+ pemain.

## 2026-12-24 — Set Tanaman Bog Rimbun, Terpasang di Mossy Hollow
- **Tipe:** model 3D, gambar disetujui user, **terpasang di Main Game** (baru: `source/bog_plants_tex.py`, `source/bog_plants.py`, `BogPlants`, `textures_bog/`; diubah: `Plans/MossyHollowPlan` & skrip denahnya, `ThemePlants.luau`, `Design` (`HOSTED`), `island_kit.py`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** versi pertama (pohon kerdil & mati yang jarang) ditolak, "kurang lebat dan mossy"; acuannya bioma bog ARK ([[Ref_World_Bog_ARK]]). Model versi pertama dihapus.
- **Isi:** `BogUmbrella` & `BogTwin` (pohon payung rapat), `BogElder` (pohon tua, dahan berkelok berlumut, tirai lumut), `BogLog` (kayu melengkung berlumut), `BogFern`, `BogReed`, `BogLily` (teratai, untuk genangan), `BogPitcher` (kantong semar jingga), `BogMoss`. 17.497 tris (terberat `BogElder` 5.513), dua set tekstur `1024`, lolos `zfight.py`.
- **Mossy Hollow:** semua `Mist*` diganti; pohon 7 → 16 (3 tua, 8 payung, 5 kembar) + 224 tanaman bawah. Balok teras, musuh, dan titik isi tidak berubah. Skrip denahnya kini memeriksa tajuk yang menembus batu.
- **Teruji (Play 1 pemain, 0 error skrip):** sapuan jalur AI per 4 stud (1.743 titik), sisa hanya tiang Beacon; 60 FPS di PC. **Belum:** HP, kabut hijau kebiruan (kabut per pulau belum ada kodenya), `BogLog` belum dipakai (belum punya kolisi).
- **Genangan & lumut kayu (user setuju dicoba):** 3 genangan sedalam ±0,5 stud berisi teratai (balok `PondPad` + `Stream`), kayu raksasa memakai `WoodMoss` + tirai lumut (`source/island_extra_MossyHollow.py`). Play 1 pemain: 60 FPS di PC, jalur AI menembus ketiga genangan. **Belum:** sapuan jalur AI penuh sesudah genangan, HP, penilaian user.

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
