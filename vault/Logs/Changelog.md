# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---


## 2026-12-19 — Retakan Universal Tingkat 1–5
- **Tipe:** model + refactor (baru: `World/DamageMark`, `World/GateMarks`, `source/damage_mark{,_sheet}.py`, `generators/DamageMarks.luau`; dihapus: `World/HoleDisc`; diubah: `HullService`, `FortressService`, `FortGateService`, `HullConfig`, `FortressConfig`, `FortGatesConfig`).
- **Keputusan user:** lubang bulat diganti satu desain retakan yang cocok di semua bahan dan dipakai di semua yang bisa di-repair; ukurannya mengikuti komponen (kapal kecil, tembok besar).
- ***(AI)*:** gerbang Fortress ikut retak di kedua sisi daunnya; arah tiap retakan diputar supaya tidak kembar.
- **Teruji (Play 1 pemain):** tingkat 1–5 di tembok, tingkat 1 & 5 di kapal (dek & lambung), tambal sebagian lalu sampai hilang, retakan gerbang ikut berayun. **Belum:** gerbang rusak karena serangan musuh sungguhan, HP, 2+ pemain.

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

