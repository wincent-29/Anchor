# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---


## 2026-12-19 — Fortress Hutan Tropis, Barrel Stok, & Area Barracks / Workshop
- **Tipe:** fitur + model (baru: `World/BuildArea`, `Fort/CrewTraining`, `source/fortress_{jungle,jungle_tex,yards}.py`; diubah: `FortressPlan`, `FortBuildsConfig`, `FortressConfig.Barrels`, `FortBuildService`, `FortStorageService`, `WeaponService`, `CrewAi/Fight`, `FortressSim`, `fortress*.py`, `generators/Fortress.luau`).
- **Keputusan user:** Storehouse diganti barrel di 4 titik tiap lantai yang beda dari barrel pulau; Barracks & Workshop menjadi area terbuka yang dibeli (awalnya kosong); tangga teras 3 ke pinggir kiri sejajar tembok; batu lebih gelap & suasana hutan tropis, bukan gurun; silau di depan benteng utama dikurangi.
- ***(AI)*:** sampai guard ada, Barracks menaikkan damage senjata kru 10 / 20 / 30%.
- **Teruji (Play 1 pemain):** jalur ke 12 barrel, atap, belakang area, dan dari pantai tembus; membeli Barracks level 1–2 dengan Gold; area level 3 tampil; 60 FPS di PC; 0 permukaan bertumpuk. **Belum:** HP, 2+ pemain, berjalan & kamera langsung oleh pemain.

## 2026-12-19 — Permukaan Bertumpuk di Model Fortress Diperbaiki + Aturan Ketat
- **Tipe:** perbaikan model + aturan (baru: `source/zfight.py`; diubah: `source/fortress*.py`, `common.py`, `parts.py`, `FortressLayout`, `FortressLayoutConfig.Core`, `generators/Fortress.luau`).
- **Keputusan user:** bagian yang bertumpuk harus digeser jelas atau beda ukuran, dan dijaga aturan ketat ([[World_Art_Rules]] 1.1).
- **Sebab:** muka atas pagar tembok tepat sebidang dengan balok abu-abu yang hanya ada di game, jadi tidak terlihat di Blender. Pemeriksa juga menemukan tumpukan tipis lain (pita batu, strap, lantai, bendera).
- **Isi:** balok layout kini tak terlihat, intinya lebih kecil 0,2 stud per sisi (`Fortress.Core`); semua tumpukan di mesh dipisah `≥ 0,1` stud. Pemeriksa membatalkan ekspor bila ada pelanggaran.
- **Teruji:** 0 tumpukan (gerbang utuh & jebol); Play 1 pemain dilihat dari 7 sudut (dekat & jauh). **Belum:** model Lobby & kapal belum diperiksa, jalan kaki & kamera pemain sesudah perubahan.

## 2026-12-19 — Place Design: Fortress Bisa Diedit di Studio
- **Tipe:** alat + refactor, cara main tidak berubah (baru: `Config/Plans/FortressPlan`, `src/design/`, `design.project.json`, `tools/design_plan.py`; diubah: `FortressLayout`, 6 Config yang kini membaca letak dari Plan, `luau_config.py`, `generators/Fortress.luau`).
- **Keputusan user:** place ketiga untuk desain pulau & Fortress yang bisa diedit langsung; mulai dari Fortress.
- **Isi:** 234 balok, 32 penanda, dan 14 tanaman bisa digeser; contoh jadinya di sebelahnya. Cara sinkron: [[Rojo_and_MCP_Workflow]] 5.
- **Teruji:** data lama = data baru (selisih < 0,001 stud). Geser, putar, ubah ukuran, gandakan, hapus, penanda, dan tanaman terbaca lalu tampil di Main Game saat Play (1 pemain); editan uji sudah dikembalikan. **Belum:** pulau, dan menjalankan ulang skrip Blender dari Plan.

## 2026-12-19 — Model 3D Fortress & Gerbang Berayun
- **Tipe:** aset + fitur (baru: model `Fortress` & `FortGates`, skrip Blender `source/fortress*.py` + `luau_config.py`, `generators/Fortress.luau`, `World/{AssetStore,GateLeaves}`, `FortGateController`; diubah: `FortressLayout`, `FortGateService`, `FortGatesConfig.Swing`, `FortressLayoutConfig.Core`, `FortressConfig.Crack.Lift`).
- **Keputusan user:** pendekatan disetujui (tembok batu krem, atap merah bata, gerbang 3 keadaan; balok layout tetap menjadi kolisi; meriam & Merchant masih greybox). Hasil akhirnya **belum dinilai user**.
- **Isi:** 86 mesh, 41.396 tris (target awal ±30.000), ukuran & jalur tidak berubah. Ditambahkan palem, semak, dan 27 lentera.
- **Teruji (Play, 1 pemain, PC, Easy):** 28 jalur ke semua tempat, pemain berjalan ke atap 14 dtk, kru AI menyusul ke atap, gerbang buka/tutup/jebol/utuh lagi, `Beach Raid` menjebol Front lalu menyerang Inner Gate, `Raid the Fort` merusak tembok, retakan terlihat, kamera di dalam keep. **Belum:** menembak meriam Fortress setelah model terpasang, FPS di HP, 2+ pemain.

## 2026-12-19 — Kastil Dirampingkan, Pantai Keliling, & Gerbang (greybox)
- **Tipe:** fitur + perbaikan (baru: `FortGatesConfig`, `FortGateService`, `Enemies/{Barriers,Route}`, `World/Surface`; diubah: `FortressLayoutConfig`, `LandBrain`, `EnemyService`, `CrewAi/{Body,Places}`, `FortBuildsConfig.MaxPerFort`, panel DEV, tab `SIM` `Fortress`).
- **Keputusan user:** pantai di semua sisi; kastil lebih kecil dan teras 2 & 3 di tengah; tanpa rongga; Barracks & Workshop maksimal 1 per Fortress; gerbang bisa dibuka-tutup pemain dan harus dihancurkan musuh darat; sisanya disetujui, lanjut ke model 3D.
- **Isi:** kastil 160 × 172 → 128 × 132, teras 2 118 × 112 → 82 × 70, 4 gerbang ([[Ship_and_Fortress]] 5.4). Jalan reruntuhan ke atas tembok dihapus supaya gerbang tidak bisa dilewati.
- **Diperbaiki:** kru AI yang macet dipindah ke dalam balok teras; kru AI tidak bisa menaiki tanjakan; musuh bisa memukul pemain di lantai lain.
- **Teruji (Play, 1 pemain, PC, Easy):** 0 rongga tertutup (pindai 2 stud), semua tempat tercapai jalan kaki (dermaga → atap 206 stud, → meriam belakang 256 stud), 4 Skeleton menjebol East lalu Inner Gate, buka/tutup/tambal gerbang, kru AI mengikuti ke 7 tempat berbeda lantai, jalur peluru 6 meriam bersih pada 180–340 stud, Raider merusak tembok, tab `SIM`. **Belum:** 2+ pemain, HP & gamepad, mode lain, balancing HP gerbang.
