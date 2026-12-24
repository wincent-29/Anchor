# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-24 — Pantai Lobby Jadi Pasir + Batu Alam di Fortress
- **Tipe:** revisi model 3D di kedua place, menunggu penilaian user (diubah: `source/island.py`, `source/fortress.py`, `generators/Fortress.luau`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** pantai Lobby masih terbaca marmer, disamakan dengan pantai pulau; enam batu kotak Fortress diganti batu alam.
- **Lobby:** 28 lempeng batu rendah di tepi laut jadi satu hamparan pasir bertingkat (3,2 / 2,7 / 2,0 / 1,0). **Hanya ada di Studio (perlu Save Place):** 28 `Collider_Rock` menjadi `Collider_Sand` dengan tinggi baru, 3 kolisi petak pasir lama dibuang. Dermaga batu, plaza, dan tangga tetap.
- **Susulan (user):** 27 batu kotak Lobby jadi batu alam bertudung rumput (`N()`/`rocks()`); kolisinya tetap kotak. Pipi tangga & plaza tetap, karena bangunan. Model Lobby 11 → 35 ribu segitiga, 60 FPS di PC.
- **Teruji (Play 1 pemain):** Lobby: 0 error skrip, berjalan di pantai timur & barat, tidak ada tanaman melayang. Fortress: 0 permukaan bertumpuk, batunya dilihat di dua sudut. **Belum:** HP, tumpukan lama di model Lobby selain pantai.

## 2026-12-24 — Pantai Fortress Disamakan dengan Pulau Lain
- **Tipe:** revisi denah + model 3D, menunggu penilaian user (baru: `tools/fortress_beach.py`, `source/shore_kit.py`; diubah: `FortressPlan`, `WorldConfig` (`FortressWidth` 172), `ShoreFoam`, `source/fortress.py`, `island_model.py`, `generators/Fortress.luau`). ID aset: [[Asset_Pipeline]].
- **Isi:** 8 balok `BeachSlope`/`BeachCorner` diganti 39 pelat pasir `Shore` (tingkat 0 / -1 / -2), tekstur pasir sama dengan pulau, tepi tanah hutan patah-patah, jalan pasir dari dermaga ke gerbang. Tembok, gerbang, titik bangun, dan penanda lain tetap.
- **Teruji (Play 1 pemain):** naik ke depan gerbang tanpa lompat dari 72 arah; kapal awal tetap di sandarnya, air di bawahnya ≥ 3 stud (batas kandas 1,5); 0 permukaan bertumpuk. **Belum:** kapal berlayar pergi & kembali bersandar, pendaratan musuh, HP.

## 2026-12-24 — Tangga Batu Jadi Undakan Alami di 8 Pulau
- **Tipe:** revisi model 3D, menunggu penilaian user (baru: `source/natural_slope.py`, `slope_fix.py`, `slope_seed.json`; diubah: `island_model.py`, `see_through.py`, `island_extra_{MistyPines,ShipbreakerYard,RaiderOutpost}.py`, 8 model pulau). ID aset: [[Asset_Pipeline]]. Denah & kolisi tidak berubah.
- **Keputusan user:** tangga batu terlihat buatan manusia; lereng halus ditolak karena merusak gaya; jadinya undakan kecil tak rata ([[Island_SOP]] 2.2).
- **Teruji (Play 1 pemain):** jalur AI naik 158 dari 158 tanjakan di 8 pulau; dilihat dekat di 4 pulau; 0 permukaan bertumpuk; 60 FPS di PC (Raider Outpost). **Segitiga naik:** pulau Tipe 1 17–32 ribu, Shipbreaker Yard 83 ribu, Raider Outpost 97 ribu, jadi HP makin wajib dites. **Belum:** HP, Fortress & Lobby (tangganya tidak diubah).

## 2026-12-24 — Raider Outpost Jadi Markas Bangkai Kapal + Titik Melayang Diperbaiki
- **Tipe:** revisi model 3D (menunggu penilaian user) + bug fix ([[Bugs]] BUG-010; diubah: `World/Surface`, `World/IslandSpots`, `IslandLayoutsConfig`, `IslandPlansConfig`, `RaiderOutpostPlan` & skrip denahnya, `island_kit.py`, `island_extra_RaiderOutpost.py`, `generators/Island.luau`).
- **Keputusan user:** tanpa panji/bendera merah & karpet, tanpa kemewahan apa pun di Tipe 2, kain boleh putih kotor. Riset: [[Ref_World_Pirate_Outpost]].
- **Isi *(AI)*:** balai beratap lambung kapal terbalik, pagar tambal sulam (pancang, papan lambung, lubang meriam), atap layar bekas, jangkar di gerbang, 5 meriam menembus pagar, hammock, jaring, roda kemudi, peti laut untuk Gem, bendera hitam polos yang robek. Letak musuh & misi tetap; nama mesh bendera kini `OutpostFlag_Black`.
- **Teruji (Play 1 pemain):** 389 titik isi di 8 pulau: 388 tepat di lantainya; 1 sisanya (`E28`, menempel tiang gubuk) digeser di denah sesudahnya dan lolos `check()`, **letak barunya belum dilihat di Play**. 0 lantai kosong di balai yang terbaca sebagai atap; musuh mengejar ke halaman, pelataran, balai, bengkel; 0 permukaan bertumpuk; 60 FPS di PC. **Belum:** HP, 2+ pemain.
- **Susulan hari yang sama:** atap balai tembus pandang diperbaiki ([[Bugs]] BUG-011; baru: `source/see_through.py`, balok `HallCore`), ujung gelondong jadi kayu, dan pagar geladak Shipbreaker Yard ditutup (78.254 segitiga). Raider Outpost kini 88.372 segitiga. Teruji di Play dari sudut rekaman user: 65 titik isi tepat di lantainya, musuh mengejar ke balai & pojok buritan.

## 2026-12-24 — Raider Outpost: Rancangan, Denah, & Model
- **Tipe:** model 3D + denah, menunggu penilaian user (baru: `Plans/RaiderOutpostPlan`, `tools/island_raider_outpost.py`, `IslandRaiderOutpost`, `source/island_extra_RaiderOutpost.py`, `source/wood_kit.py`; diubah: `IslandPlansConfig`, `IslandLayoutsConfig`, `WorldConfig`, `Design`, `generators/Island.luau` (kini bisa memasang lampu lewat `LIGHTS`), `island_extra_ShipbreakerYard.py` (kit kayunya dipindah ke `wood_kit.py`)). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** pulau Tipe 2 berikutnya = Raider Outpost, **2 guard** (Lookout tanpa quest, Blacksmith's Apprentice lewat quest "Tools of the Trade"), ukuran Tipe 2 yang sudah disetujui, langsung dibuat modelnya. Rancangan & kontrak script: [[World_and_Enemies]] 2; daftar kerja: [[Design_Backlog]] `SC-09`–`SC-15`. **Diralat user di hari yang sama:** pulau dengan lebih dari 1 guard = semuanya lewat quest, jadi Lookout juga perlu quest; **Shipbreaker Yard jadi 1 guard** tanpa quest (titik `G02` dihapus dari `ShipbreakerYardPlan`).
- **Isi *(AI)*:** markas berpagar pancang 98 × 184 (halaman, bengkel, armory, lonceng, barak, balai Kapten yang bisa dimasuki), 4 jalan masuk, menara berbendera dengan kurungan di kakinya, Beacon Hill, Timber Camp, Beach Post, Smokehouse, Supply Cove, Lookout Rise, Pine Grove. 28 titik Enemy (5 kelompok berjarak ≥ 60 stud), 9 Tool, 20 Container, 6 Mark, 2 Guard.
- **Teruji (Play 1 pemain):** 0 permukaan bertumpuk; sapuan jalur AI per 6 stud (3.734 titik), sisa hanya tempat terkunci, tiang Beacon, dan celah 0,3 stud; musuh mengejar sampai ke dalam balai & bengkel; 60 FPS di PC; ikut terundi di peta asli. Pantai → Beacon 9–20 detik (sisi timur memutari markas), Beacon terlihat dari 10 dari 12 arah. **82.563 segitiga**, jadi HP wajib dites. **Belum:** misi, quest, 28 musuh (masih angka tipenya), HP, 2+ pemain, kapal bersandar.
