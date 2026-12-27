# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-27 — Layout Polos Pinewatch Fort (Tipe 3)
- **Tipe:** denah + Config, tanpa model & misi (baru: `Plans/PinewatchFortPlan`, `tools/island_pinewatch_fort.py`; diubah: `island_big.py`, `IslandPlansConfig`, `WorldConfig`, `IslandContentConfig`, `ShowcaseService`, `Server/Design`).
- **Isi:** benteng bertingkat 740 × 636, 4 menara meriam, 3 baterai, halaman Beacon bergerbang, pantai duel Bone Warden, 35 musuh Skeleton, 4 Man o' War diam untuk menilai jarak. Rincian: [[World_and_Enemies]] 2.
- **Teruji (Play 1 pemain, PC):** 60 fps; semua titik isi terjangkau musuh; musuh halaman selatan mengejar.
- **Belum:** penilaian user, Save Place, HP, 2+ pemain, semua script misi (menara & kapal menembak, meriam rebutan, hitung mundur, kapal kandas).

## 2026-12-27 — Layout Polos Floodgate Valley (Tipe 3) & Konsep Pinewatch Fort
- **Tipe:** denah + Config + script pintu air, tanpa model (baru: `Plans/FloodgateValleyPlan`, `FloodgatesConfig`, `Server/World/Floodgates`, `tools/{island_big,island_floodgate_valley}.py`; diubah: `IslandPlansConfig`, `WorldConfig`, `IslandContentConfig`, `ShowcaseService`, `Server/Design`).
- **Permintaan user:** Floodgate Valley langsung dibuat greybox berukuran 740 × 636; ide baterai meriam diubah jadi benteng Skeleton. Rincian keduanya: [[World_and_Enemies]] 2.
- **Isi:** desa terendam di tengah lembah, 2 pintu air besar, 2 pintu kecil, alun-alun Beacon, 35 musuh Drowned. Hanya di showcase.
- **Teruji (Play 1 pemain, PC):** 60 fps; pintu besar lalu pintu kecil mengeringkan air di sisi barat dan timur; pemain tercebur kembali ke bibir; semua titik isi terjangkau musuh.
- **Belum:** penilaian user, Save Place, HP, 2+ pemain, misi & UI, guard, Beacon terkunci.

## 2026-12-27 — Timberfall Chute Diperkecil & Bermodel di Main Game (Rev 1)
- **Tipe:** denah ulang + model 3D + Config (baru: `Island{,Foot}TimberfallChute.{blend,glb}`, `RedwoodForest.{blend,glb}`, `Plans/TimberfallChute{Bulge,Coast}`, `source/{island_extra_TimberfallChute,redwood_forest,redwood_forest_tex}.py`; diubah: `TimberfallChutePlan`, `IslandPlansConfig`, `WorldConfig`, `Server/Design`, `generators/{Island,ThemePlants,IslandFootHollow}.luau`, `source/{island_model,island_foot_hollow,body_check,see_through,zfight}.py`). ID aset: [[Asset_Pipeline]].
- **Permintaan user:** 1480 × 1272 kebesaran → **740 × 636** (4x luas Tipe 2), langsung dimodelkan tanpa menunggu persetujuan layout.
- **Isi:** 854 balok; 17 redwood raksasa, 28 tinggi, 34 muda; 3 menara derek, sangkar Beacon, 3 gerbang barikade, penggergajian & rumah Bram, menara Mira, lapak di tunggul raksasa, batang berongga, 4 kabel. 184.964 segitiga / 199 mesh. Muat di sel peta, `HexRadius` tetap 960.
- **Teruji (Blender):** 0 permukaan bertumpuk, pemeriksa lubang lolos. **Teruji (Play 1 pemain, PC):** 60 fps dari 4 sudut, 35 musuh, jalur musuh dari pantai utara sampai ke pedagang, papan peta, 8 titik X, pasak terakhir, dan peti legendary.
- **Sisa:** `body_check` 804 kelompok sentuhan & 473 kaki terbenam dari 630 ribu titik pijak (umumnya 1–2 stud, terdalam di celah tebing); Beacon terlihat dari 9 dari 12 arah laut; atap Bram & menara Mira tidak terjangkau musuh (disengaja). **Belum:** penilaian user, Save Place, HP, kapal bersandar, semua script quest (barikade & pasak masih bisa ditembus, jadi hanya di showcase).

## 2026-12-27 — Layout Polos Timberfall Chute (Tipe 3 Pertama)
- **Tipe:** denah + Config + kode kecil, tanpa model (baru: `Plans/TimberfallChutePlan`, `tools/island_timberfall_chute.py`, [[Ref_World_Redwood_Doghole]]; diubah: `IslandPlansConfig`, `WorldConfig`, `IslandContentConfig`, `ShowcaseService`, `Server/Design`, `Shared/Design/{PlanRead,PlanDiff}`, `PlanBlocks`, `IslandCatalog`, `tools/{island_kit,design_plan,plan_shot}.py`).
- **Keputusan user:** 1480 × 1272; tanpa kayu meluncur & tanpa tabrakan ke kapten; sangkar roboh lewat pasak terakhir; 35 musuh; redwood besar sekali. Rincian: [[World_and_Enemies]] 2.
- **Isi:** dataran bawah berhutan → 3 gerbang tebing → dataran tengah (26) dengan 3 menara derek → lapangan puncak (60). 1.402 balok, 152 redwood (terbesar 34 × 320 stud).
- **Hanya di showcase:** belum muat di sel peta (`HexRadius` 960 → ±1.250 sebelum diundi).
- **Alat:** balok Plan boleh miring lewat `Pitch` (hanya kabel); lebar laut showcase mengikuti ukuran pulau; Plan > 1.000 balok ditulis satu baris per balok karena batas skrip Studio 200 ribu huruf (sekarang 190 ribu).
- **Teruji (Play 1 pemain, PC, 60 fps):** 35 musuh muncul; semua titik isi & lantai yang disampel terjangkau tanpa lompat; musuh mengejar di puncak, gerbang utara, dan menara selatan. Pemeriksa denah: selama barikade tertutup, dataran tengah tidak bisa dicapai dari pantai. **Belum:** penilaian user, Save Place, HP, kapal bersandar, semua script quest (barikade & pasak masih bisa ditembus).

## 2026-12-27 — Pohon Semua Pulau & Fortress Beragam 1x–2,3x
- **Fortress (menyusul, permintaan user):** 24 pohon di luar tembok, 6 di antaranya > 2x, 9 digeser; batangnya sekarang berkolisi setinggi 9 stud (balok `TreeTrunk` / `SmallPalmTrunk` di `FortressPlan`, `Tones` & `Core.Hidden` di `FortressLayoutConfig`). Alatnya menjaga jalur gerbang, jalan di atas tembok, dan pandangan meriam. Teruji (Play 1 pemain, PC, 60 fps): 0 garis tembak dari 6 titik meriam tertahan batang; dari pantai ke ketiga gerbang luar bisa dijalani musuh. Laut dari menara meriam lebih terbuka daripada sebelumnya (tajuk naik di atas garis tembak). **Belum:** wave sungguhan, HP.
- **Tipe:** letak & ukuran tanaman + kolisi (baru: `tools/tree_sizes.py`; diubah: 13 `Plans/*Plan`). Mesh pulau tidak berubah.
- **Permintaan user:** pohon jauh lebih besar, maksimal 2,3x ukuran lama, sebagian tetap kecil, berlaku untuk semua pulau, tabrakannya dibereskan. Pohon contoh user di Sailor's Rest (1,53x) dipertahankan.
- **Isi:** ±20% pohon 1–1,25x, sisanya merata sampai ±30% di 2,05–2,3x. 75 pohon digeser (paling jauh 10 stud) supaya muat. Palem Abandoned Harbor & Corsair's Hollow sekarang berkolisi. Tidak diubah: versi lama (`*OldPlan`), dan 3 palem raksasa Three Palms (menyatu dengan mesh pulau, sudah ±45 stud).
- **Teruji (mesh asli):** 0 batang saling tembus; tajuk paling banyak 19% masuk ke tetangganya. **Teruji (Play 1 pemain, PC):** semua batang berkolisi, semua titik isi terjangkau musuh kecuali `G01` Raider Outpost & `T08` Abandoned Harbor (sudah begitu sebelumnya), 60 fps di Smuggler's Den. **Sisa:** Beacon terlihat dari lebih sedikit arah laut (dari 12): Raider Outpost 9 → 7, Lighthouse Point 7 → 5, Verdant Gorge jadi 8 (sebelumnya minimal 10). **Belum:** penilaian user, Save Place, HP.
