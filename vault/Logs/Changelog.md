# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-25 — Pirate d1–d4 Bermodel (Rev 5: Gaya Arcane Odyssey)
- **Tipe:** model 3D + Config, menunggu penilaian user (baru/dirombak: `source/pirate_{tex,kit,d1,d2,d3,d4}.py`, `textures_pirate/`; diubah: `EnemiesConfig`, `generators/EnemyRigs.luau`, `source/{enemy_luau,skeleton_kit,drowned_kit}.py` (senjata tangan kiri)). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** senjata d4 = Broadside Lance (meriam putar + bilah tombak). Rev 1–4 ditolak (rev 4 dinilai terlalu prosedural/AI & tidak cocok di Studio: pauldron cincin berlapis, pipa trim di semua tepi, rambut sosis, wajah 3D kaku, tekstur flat polos). **Rev 5 (terpasang):** dirombak total di Blender mengikuti gaya NPC *Arcane Odyssey* — balok R15 Roblox tajam berbevel tipis (tanpa jempol & sepatu kotak besar), **Face Decal 2D** unik per tier di UV kepala, pakaian dasar di tekstur UV 2D, aksesori 3D tajam/faceted (bahu kulit tunggal d2, tanpa zirah bahu d3, epaulette kapten d4, topi miring, rambut & jenggot faceted). Rincian: [[World_and_Enemies]] 4.2.
- **Isi:** 7 musuh (4 melee, 3 ranged), badan jauh lebih ringan: **2.538 / 3.582 / 4.380 / 6.874 segitiga** (sebelumnya 10,7–19,8 ribu). ID `Pirate` & `Marauder` tetap, jadi pulau yang sudah memakainya otomatis memakai rev 5. Angka `Corsair` & `BroadsideCaptain` *(AI)*.
- **Teruji:** `zfight.py` 0 tumpukan di semua 4 tier; ketujuhnya terakit di `ServerStorage.Assets.Enemies` Main Game (kaki rata `minY` 0,007–0,012). **Belum:** penilaian user di Play (user sedang mengetes sendiri), HP, 2+ pemain, performa di pulau. Ranged belum menembak, semuanya diam posenya (fase 2 & 3).

## 2026-12-25 — Drowned d1–d4 Bermodel
- **Tipe:** model 3D + Config, menunggu penilaian user (baru: `source/drowned_{sketch,kit,tex,d1,d2,d3,d4}.py`, `textures_drowned/`; diubah: `EnemiesConfig`, `skeleton_{kit,tex}.py` (kini bisa dipakai spesies lain); ganti nama: `skeleton_luau.py` → `enemy_luau.py`, `generators/Skeletons.luau` → `EnemyRigs.luau`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** baju selam & zirah bulky d3 ditolak (jadi pemburu palung bertudung), senjata d4 = pedang moncong hiu gergaji, satu agen per tingkat secara paralel. Rincian: [[World_and_Enemies]] 4.2.
- **Isi:** 7 musuh (4 melee, 3 ranged): badan 9.398 / 11.960 / 10.966 / 14.872 segitiga. `Drowned` & `BarnacledDrowned` di pulau otomatis memakai model baru; angka `BarnacledDrowned` disesuaikan dengan palu dua tangan (jarak 5 → 7, ancang-ancang 0,65 → 0,75, jeda 1,7 → 1,9) *(AI)*.
- **Teruji (Play 1 pemain):** ketujuhnya muncul, mengejar, menyerang, dan bisa dimatikan; kaki pas di lantai; 0 permukaan bertumpuk. **Belum:** warna akhir (sudah diredam) dilihat di game, HP, 2+ pemain, performa di pulau. Ranged belum melempar, semuanya diam posenya (fase 2 & 3). Sisa kecil: lengan kiri d2 sedikit menembus papan dada saat memegang palu.
- **Ditemukan:** musuh naik ke kantong loot ([[Bugs]] BUG-013).

## 2026-12-25 — Skeleton d1–d4 Bermodel + Enemy Gallery
- **Tipe:** model 3D + kode, **model disetujui user 2026-12-25** (baru: `source/skeleton_{kit,tex,d1,d2,d3,d4,luau}.py`, `textures_skeleton/`, `generators/Skeletons.luau`, `EnemyGalleryService`; diubah: `EnemiesConfig`, `EnemyFactory`, `LandBrain`, `EnemyService`, `EnemyController`, `DevService`, `DevPanelController`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** d3 = Fog Captain dari gambar user (6,5 stud), d2 halberd, d4 claymore menyala dua tangan, rig R15, 3 fase (ini fase 1). Rincian: [[World_and_Enemies]] 4.2.
- **Isi:** 7 musuh (4 melee, 3 ranged), badan 5.734 / 5.976 / 7.492 / 9.972 segitiga. Panel DEV (`F2`) bagian `ENEMIES`: tombol spawn per tingkat dan `Enemy Gallery` (semua musuh jadi patung berlabel + pembanding setinggi pemain + lapangan uji).
- **Teruji (Play 1 pemain):** ketujuhnya muncul, berdiri pas di tanah, mengejar, memberi aba-aba, dan bisa dimatikan; 0 permukaan bertumpuk. **Belum:** HP, 2+ pemain, di pulau. Ranged belum menembak dan semuanya masih diam posenya (fase 2 & 3).

## 2026-12-25 — Shipbreaker Yard & Lighthouse Point Rev 3 (Teknik Denah Rumit)
- **Tipe:** revisi denah + model 3D, menunggu penilaian user (baru: `source/cliff_kit.py`, `tools/island_floors.py`, `Plans/{ShipbreakerYard,LighthousePoint}OldPlan`; diubah: kedua Plan, skrip denah & `island_extra_*`-nya, `IslandPlansConfig` (`CliffFrom`, `Core.Cliff`), `PlanCore`, `IslandLayout`, `WorldConfig`, `IslandContentConfig`, `island_kit.py`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** dua pulau Tipe 2 direvisi dengan teknik Corsair's Hollow, performa diutamakan; dikerjakan dua agen paralel.
- **Isi *(AI)*:** Shipbreaker Yard = tiga bukit batu (15,4–16,8 stud) menutupi galangan, musuh kabut keluar dari selanya. Lighthouse Point = puncak 12,6 → 24 stud, tebing, dan lorong berlentera di bawah bukit sebagai jalan kedua pembawa api (±315 stud, lewat puncak ±450). Titik yang berubah tinggi: [[Island_Quests]] 5.1.
- **Beban:** 83.379 → 83.090 dan 86.297 → 86.170 segitiga; total dengan tanaman Lighthouse Point 412 → 245 ribu setelah **pohon birch ringan dipasang (disetujui user 2026-12-25**, ±separuh segitiga, `previews/BirchTreesLight_compare.jpg`); Amber Meadow ikut memakainya.
- **Pembanding:** versi lama ada di showcase sebagai `... (old)`; gambar: `previews/Island*_compare.jpg`. Hapus Plan, entri `_Old`, dan modelnya setelah user memilih.
- **Bug fix:** peti C16 Shipbreaker Yard muncul di atas tumpukan kayu; garis inti pucat di bawah bibir rumput tebing (juga Corsair's Hollow).
- **Teruji (Play 1 pemain):** sapuan jalur AI per 5 stud di kedua pulau (sisa hanya atap, tiang Beacon, batang pohon, dan dua titik lereng curam); musuh mengejar menembus lorong, naik ke puncak, Lookout Hill, dan Gull Rock; 0 permukaan bertumpuk; 60 FPS di PC. **Belum:** HP, 2+ pemain, misi, kapal bersandar. Tekstur Birch yang putih diperbaiki ([[Bugs]] BUG-012).

## 2026-12-24 — Corsair's Hollow: Pulau Berlaguna Pertama
- **Tipe:** denah + model 3D + fondasi kode, menunggu penilaian user (baru: `Plans/CorsairsHollowPlan`, `Plans/CorsairsHollowCoast`, `tools/island_corsairs_hollow.py`, `source/island_extra_CorsairsHollow.py`, `source/island_foot_hollow.py`, `generators/IslandFootHollow.luau`; diubah: `IslandPlansConfig` (`Hollow`, `Coasts`), `WorldConfig`, `IslandContentConfig`, `IslandLayout`, `Seabed`, `WorldService`, `ShowcaseService`, `LandBrain`, `ShoreFoam`, `island_model.py`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** meniru rasa Thieves' Haven dengan gaya pulau kita, langsung dimodelkan. "Tanpa depan & belakang" = tidak boleh terasa ada sisi yang benar untuk didatangi; laguna boleh ([[Island_SOP]] 1 & 2.4).
- **Isi *(AI)*:** 540 × 520, tiga daratan melingkari laguna, 3 celah kapal (satu terbuka, dua di bawah lengkungan), pantai dalam beratap batu dengan kapal setengah jadi & derek, air terjun, ngarai, lorong, Beacon di puncak utara. 82.693 segitiga + dasar laut 18 ribu.
- **Rev 3 (user, hari yang sama):** pulau ini hanya referensi, jadi dikeluarkan dari undian (`WorldConfig.Map.References`, showcase saja). Tanjakannya membaur jadi bukit berundak: `flank()` & `shrub()` di `island_kit.py`, `mound()` & `settle()` di `natural_slope.py`, balok `Flank`; berlaku untuk pulau berikutnya ([[Island_SOP]] 2.2). Kini 104.248 segitiga.
- **Teruji (Play 1 pemain, peta asli):** kapal masuk laguna lewat ketiga celah tanpa kandas; 69 titik isi terjangkau musuh sampai Beacon; musuh mengejar lewat lorong dan tidak menyerang pemain di dek; 0 permukaan bertumpuk. **Belum:** HP, 2+ pemain, sapuan jalur seluruh permukaan, misi, jumlah musuh, kapal pemain yang lebih besar. Pasir landai sudah tampil krem. Rev 3: 281 dari 285 titik uji (termasuk lereng bukit) terjangkau musuh, sisanya titik di dalam dinding; karakter naik lewat sisi bukit tanpa macet.

