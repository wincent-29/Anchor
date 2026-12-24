# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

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

## 2026-12-24 — Mossy Hollow: Layout + Model
- **Vegetasi Hutan Berkabut (gambar disetujui user):** semua tanaman daur ulang diganti set baru `MistForest` `140680684419679` (lolos `zfight.py`): 9 pohon (3 jenis) + 77 tanaman bawah (3 jenis), diputar & diskalakan berbeda; pohon buah tetap. Kolisi batang disesuaikan. **Teruji (Play 1 pemain, sudah dilihat di Studio):** 1.037 titik (jarak 5 stud), hanya 1 di dalam tiang Beacon tak terjangkau; 9 batang menahan pemain; 60 FPS di PC, 0 error. Sesudah tes itu helai daun & lumut yang sebidang digeser (kolisi tidak berubah; hasilnya sudah dilihat di Studio, belum diulang di Play). **Belum:** HP, 2+ pemain.
- **Model (layout disetujui user):** `IslandMossyHollow` `89544529803636`, batu & rumput gelap berlumut, batang berongga, tunggul patah, akar melilit, 9 pohon gelap; lolos `zfight.py`. **Teruji (Play 1 pemain):** 734 titik, hanya 1 di dalam tiang Beacon yang tak terjangkau AI; dikejar & dipukul di batang, puncak bukit, dan pantai. **Belum:** tampilan & tekstur di Studio belum dilihat (jendela diminimalkan), performa, HP, 2+ pemain.
- **Tipe:** fitur greybox, denah disetujui user (baru: `Plans/MossyHollowPlan`, `tools/island_mossy_hollow.py`; diubah: `IslandPlansConfig.IslandTones`, `IslandLayout.tones`, `IslandContentConfig`, `WorldConfig`, `Design`, `tools/island_reach.luau`).
- **Isi:** 150 × 140 stud; cekungan Beacon Y 3, punggung bukit tapal kuda Y 7 / 11 / 15, batang rebah berongga (lorong 13 × 12,5) ke belakang monolith, tunggul raksasa Y 56, 8 Skeleton melee. Menggantikan `T1_Cove` di undian pulau.
- **Warna per pulau:** `IslandTones`; pulau tanpa entri memakai warna bawaan.
- **Teruji (Play 1 pemain):** 2.873 titik pijak disapu, hanya 4 di dalam tiang Beacon yang tak terjangkau AI; dikejar & dipukul di 10 tempat termasuk dalam batang; kapal merapat di 4 sisi tanpa tersangkut. **Belum:** pulang diukur angka (hanya terlihat di gambar), naik dari laut langsung di Play (pemeriksa: 41% tepi mudah), ranged, bangkit dari akar, kabut, 2+ pemain, HP.

## 2026-12-24 — Layout Digeser Langsung di Main Game, Place Design Dipensiunkan
- **Tipe:** alat + sinkron otomatis, cara main tidak berubah (baru: `Shared/Design/{LivePlans,PlanRead}`; dipindah: `src/design` → `game/Server/Design`, `design.project.json` → `magiclab.project.json`; diubah: `Config/init`, `FortressLayout`, `IslandLayout`, `tools/design_plan.py`).
- **Keputusan user:** aset place design pindah ke Main Game supaya bisa digeser manual dan langsung terpakai saat bermain. Place design diperiksa dulu: 0 geseran yang belum masuk repo, asetnya versi lama.
- **Cara pakai & batasan:** [[Rojo_and_MCP_Workflow]] 5. Titik musuh, tool, container, dan X kini boleh digandakan & dihapus.
- **Teruji (Play 1 pemain, 0 error skrip):** geser musuh, spawn, Beacon, dan pohon; gandakan tool; hapus container; geser, tambah, dan hapus balok (pulau jadi polos, Fortress tetap); Lobby tetap normal. **Belum:** server live, 2+ pemain.
- **Pulau per potongan: dicoba, dibatalkan user demi performa.** Three Palms sempat dipecah 1 balok = 1 potongan (draw call 88 → 155, 60 FPS di PC, HP belum dites), lalu kembali ke model menyatu `126693942125669`. Kodenya ada di git `3b6efb8`, asetnya `102951644686600`. Yang dipertahankan: satu klik memilih satu benda, kolisi palem kecil ikut pohonnya.
