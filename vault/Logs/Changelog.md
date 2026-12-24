# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-24 — Raider Outpost Jadi Markas Bangkai Kapal + Titik Melayang Diperbaiki
- **Tipe:** revisi model 3D (menunggu penilaian user) + bug fix ([[Bugs]] BUG-009; diubah: `World/Surface`, `World/IslandSpots`, `IslandLayoutsConfig`, `IslandPlansConfig`, `RaiderOutpostPlan` & skrip denahnya, `island_kit.py`, `island_extra_RaiderOutpost.py`, `generators/Island.luau`).
- **Keputusan user:** tanpa panji/bendera merah & karpet, tanpa kemewahan apa pun di Tipe 2, kain boleh putih kotor. Riset: [[Ref_World_Pirate_Outpost]].
- **Isi *(AI)*:** balai beratap lambung kapal terbalik, pagar tambal sulam (pancang, papan lambung, lubang meriam), atap layar bekas, jangkar di gerbang, 5 meriam menembus pagar, hammock, jaring, roda kemudi, peti laut untuk Gem, bendera hitam polos yang robek. Letak musuh & misi tetap; nama mesh bendera kini `OutpostFlag_Black`.
- **Teruji (Play 1 pemain):** 389 titik isi di 8 pulau: 388 tepat di lantainya; 1 sisanya (`E28`, menempel tiang gubuk) digeser di denah sesudahnya dan lolos `check()`, **letak barunya belum dilihat di Play**. 0 lantai kosong di balai yang terbaca sebagai atap; musuh mengejar ke halaman, pelataran, balai, bengkel; 0 permukaan bertumpuk; 60 FPS di PC. 87.331 segitiga. **Belum:** HP, 2+ pemain.

## 2026-12-24 — Raider Outpost: Rancangan, Denah, & Model
- **Tipe:** model 3D + denah, menunggu penilaian user (baru: `Plans/RaiderOutpostPlan`, `tools/island_raider_outpost.py`, `IslandRaiderOutpost`, `source/island_extra_RaiderOutpost.py`, `source/wood_kit.py`; diubah: `IslandPlansConfig`, `IslandLayoutsConfig`, `WorldConfig`, `Design`, `generators/Island.luau` (kini bisa memasang lampu lewat `LIGHTS`), `island_extra_ShipbreakerYard.py` (kit kayunya dipindah ke `wood_kit.py`)). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** pulau Tipe 2 berikutnya = Raider Outpost, **2 guard** (Lookout tanpa quest, Blacksmith's Apprentice lewat quest "Tools of the Trade"), ukuran Tipe 2 yang sudah disetujui, langsung dibuat modelnya. Rancangan & kontrak script: [[World_and_Enemies]] 2; daftar kerja: [[Design_Backlog]] `SC-09`–`SC-15`.
- **Isi *(AI)*:** markas berpagar pancang 98 × 184 (halaman, bengkel, armory, lonceng, barak, balai Kapten yang bisa dimasuki), 4 jalan masuk, menara berbendera dengan kurungan di kakinya, Beacon Hill, Timber Camp, Beach Post, Smokehouse, Supply Cove, Lookout Rise, Pine Grove. 28 titik Enemy (5 kelompok berjarak ≥ 60 stud), 9 Tool, 20 Container, 6 Mark, 2 Guard.
- **Teruji (Play 1 pemain):** 0 permukaan bertumpuk; sapuan jalur AI per 6 stud (3.734 titik), sisa hanya tempat terkunci, tiang Beacon, dan celah 0,3 stud; musuh mengejar sampai ke dalam balai & bengkel; 60 FPS di PC; ikut terundi di peta asli. Pantai → Beacon 9–20 detik (sisi timur memutari markas), Beacon terlihat dari 10 dari 12 arah. **82.563 segitiga**, jadi HP wajib dites. **Belum:** misi, quest, 28 musuh (masih angka tipenya), HP, 2+ pemain, kapal bersandar.

## 2026-12-24 — Model Shipbreaker Yard + Daftar Script Pulau
- **Tipe:** model 3D, menunggu penilaian user (baru: `IslandShipbreakerYard`, `source/island_extra_ShipbreakerYard.py`, `source/shipbreaker_hull.py`; diubah: `ShipbreakerYardPlan` & skrip denahnya, `island_model.py` (wilayah mesh 3 × 3 lewat `CELL`), `IslandPlansConfig`, `generators/Island.luau`). ID aset: [[Asset_Pipeline]]. Tanpa tekstur baru.
- **Keputusan user:** misi & musuh diprogram di sesi terpisah; daftarnya di [[Design_Backlog]] "Daftar Script Pulau" (`SC-01`–`SC-08`). Sesi desain fokus ke model.
- **Isi *(AI)*:** kapal terbelah (papan lambung, rusuk, palka terbuka, layar sobek, anjungan berjendela), bengkel, pos jaga berpancang + gudang senjata berjeruji, dua derek, tumpukan kayu, peluncur ke laut, 204 tanaman `MistForest`. Kolisi lambung kini mengikuti lengkung kapal; denah lain tetap.
- **Teruji (Play 1 pemain):** 0 permukaan bertumpuk; sapuan jalur AI per 4 stud (8.316 titik), sisa hanya tiang Beacon & bagian tinggi yang tidak bisa dicapai pemain; musuh mengejar sampai palka; 59 FPS di PC. **75.302 segitiga** (pulau Tipe 1: 16–29 ribu), jadi HP wajib dites. **Belum:** HP, 2+ pemain, kapal bersandar.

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
