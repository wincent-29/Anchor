# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-30 — Boarding Pike Rev 2: Model, Combo 3 Pukulan, Charge Forth Tegak, VFX Angin
- **Tipe:** aset + kode + Config (baru: `Client/Vfx/ThrustWind`, `stage/spear.py`, `source/pose_card.py`; diubah: `Moves/BoardingPike` (Config & klien), `GripTracks`, `Icons`, `VfxConfig`, `ToolsConfig` (`OwnCombo` Pike dihapus), `ArchetypesConfig` (Spear: pukulan 2 = `RightToLeft`)).
- **Disetujui user:** kartu gerak, model, & 10 pose kunci.
- **Isi:** `Thrust` → `Sweep` → `LongThrust`, tanpa dorongan / stagger, satu sasaran. Ke-7 klip LULUS `pose_check` di boneka & avatar. Model & ikon baru terpasang.
- **Teruji di Play:** combo menyambung, satu kena per pukulan, Charge Forth membawa & mendorong musuh, debu + gelombang kejutnya tampil.
- **Belum:** tekstur kerucut angin (`131852275551581`, saat ditulis masih ditinjau moderasi) belum dilihat di Play; sapuan & tusukan ke-3 belum dilihat dari dekat; jalan / sprint / kamera diputar, HP, 2+ pemain belum diuji; suara masih yang lama.

## 2026-12-30 — Panel DEV: Full Resource, dan Tiga Alat Uji Menyala Sejak Awal
- **Tipe:** kode + Config (baru: `GameShared/FreeResources`; diubah: `DevConfig` (`OnByDefault`, `Unlimited`), `DevService`, `DevPanelController`, `InventoryService` (`GetSpendable`), `GoldService`, `StorageService`, pemakai biaya resource & tampilannya).
- **Permintaan user:** mode resource tanpa batas supaya apa pun tidak memakai material; Full Resource, God Mode, & No Cooldown menyala dari awal.
- **Isi:** tombol `Full Resource` di samping `No Cooldown`. Amunisi, tambal, makan, belanja, bangunan Fortress, & perbaikan kapal sekutu gratis; isi Backpack & saldo Gold asli tidak berubah. Kru AI tetap memakai stok kapal.
- **Teruji di Play (PC, 1 pemain):** ketiganya menyala saat masuk; dengan tas & Gold 0: beli 4 barang, makan 2x beruntun, tambal lubang kapal, Flintlock, meriam 3x beruntun, bangunan Fortress level 1. Mode dimatikan: makan, Flintlock, & meriam kembali ditolak.
- **Belum:** perbaikan kapal sekutu, tambal tembok Fortress, HP, 2+ pemain.

## 2026-12-29 — Cleave Down Jadi Serangan Area + Shockwave, Greatsword Jadi Draft
- **Tipe:** kode + Config + VFX (baru: `Client/Vfx/Shockwave`, `Config.Vfx.Shockwave`, `ShockWall.png`, `ShockRing.png`; diubah: `MoveHitService`, `EnemyService`, `Knock`, `Fx` (`crack`, `onSurface`), `Moves/BoardingAxe` (Config, klien, server), `Balancing/{Weapons,LootAndEconomy}`, `ToolsConfig`, `FloodgateValley`).
- **Permintaan user:** Greatsword dihapus / jadi draft; skill Boarding Axe mementalkan d1–d3, radiusnya membesar per tier, plus VFX shockwave.
- **Cleave Down:** sasaran utama damage penuh, musuh lain di radius 6 / 7,5 / 9 / 11 stud (T1–T4) kena 50%. Terpental 9 / 7 / 5 stud (d1 / d2 / d3) keluar dari titik hantaman, sama untuk semua faksi; d4 tidak bergeming. Mastery T4 hanya terisi bila sasaran utama tumbang.
- **Greatsword:** `Draft = true` di `ToolsConfig`, keluar dari loot & panel DEV; berkasnya tetap ada. Hadiah Floodgate Valley sementara `BoardingAxeT3`.
- **Teruji di Play (PC, 1 pemain, musuh dibekukan):** T4 vs 10 musuh (3 faksi, d1–d4): geser ±9,3 / ±7 / ±4,5 / 0 stud; T2: 36 ke sasaran utama, 18 ke sampingnya; Mastery dua arah. Efek dilihat dari belakang, samping, & atas; terang layar 125 → 131.
- **Belum:** penilaian user, HP, 2+ pemain, malam, di dek kapal, hadiah baru Floodgate Valley di Play.

## 2026-12-29 — Boarding Axe & Cutlass Dipanjangkan, Ayunan Lebar Diperbolehkan
- **Tipe:** aset + animasi + Config (diubah: `boarding_axe.py`, `cutlass.py`, `no_wrist.py` (`WIDE`), `soft_hands.py`, `tool_clips.py`, 16 klip, `Moves/{BoardingAxe,Cutlass}`, `ToolSkillsConfig`, `GripTracks`, ikon Cutlass).
- **Permintaan user:** batalkan pemendekan senjata melee dan larangan ayunan lebar; serangan biasa tetap satu sasaran.
- **Isi:** Boarding Axe 3,8 → 4,9 stud (bentuk semula), Cutlass 3,6 → 4,3 (gagang tetap, bilah memanjang). Pike, Greatsword, Dual Dagger, & Blunderbuss tidak pernah dipendekkan; rencananya dibatalkan. Genggaman Axe 0,65 → 0,42. Busur Axe 146° / 103° / 104°, Cutlass 120° / 129° / 92°. Damage, jangkauan, & tempo tetap.
- **Teruji di Play (galeri, PC, 1 pemain, 2 musuh dibekukan berdempetan):** Axe 9 / 9 / 12,6 + Cleave Down 27, Cutlass 8 / 8 / 8, semuanya satu musuh; Slash Dash 24 ke keduanya. Axe dengan kamera berputar: pergelangan ≤ 0,4°, tangan kiri ≤ 0,02 stud dari garis gagang. Cutlass sekali terukur 3,3° saat baru dipegang.
- **Pemeriksa cacat:** di badan avatar semua klip lulus. Sisa di boneka (selisih kecil dari batas): Axe jalan, sprint, pukulan 1, Cleave Down; Cutlass pukulan 3 (bilah tertinggal dari dada). Slash Dash tidak diperiksa alat ini.
- **Belum:** penilaian user, HP, 2+ pemain, Cutlass (combo, jalan, sprint) sambil kamera berputar.

## 2026-12-29 — Semua Animasi Senjata Tanpa Pergelangan, Batas Gerak Torso Dihapus
- **Tipe:** animasi + kode + Config (baru: `source/no_wrist.py`; diubah: 56 klip, `soft_hands.py`, `pose_check.py`, `motion_check.py`, `grip_tracks.py`, `weapons.py`, `LimbIk.reach`, `ArmIk.carry`, `GripSimulation`, `Config/Moves/*`, `GripTracks`, `MovementConfig`, `ToolSkillsConfig`; dihapus: `soft_hands.json`).
- **Permintaan user:** jangan memakai pergelangan di animasi apa pun; hapus batas gerak torso; semua senjata sekaligus, langsung terpasang.
- **Isi:** Cutlass, Flintlock, Dual Dagger = senjata kaku di tangan dengan kemiringan tetap; Boarding Axe, Boarding Pike, Greatsword, Blunderbuss = `FreeWeapon`, tangan lurus menyusul gagang. Jalan & sprint tangan kosong ikut. Batas kepala (≤ 12°) tetap.
- **Teruji di Play (PC, 1 pemain, kamera berputar):** ketujuh senjata diam, jalan, sprint, lompat, combo, skill, bidik: pergelangan ≤ 0,5°, tangan kiri ≤ 0,07 stud dari gagang; semuanya mengenai musuh; console tanpa error dari kode kita. Sekali, saat klip baru pertama dimuat, terukur 6° sesaat (Axe) & 4,6° (Dagger), tidak terulang.
- **Sisa kecil dari `pose_check`:** bilah Cutlass pukulan 3 sedikit miring & pulangnya berputar jauh; lengan menyentuh badan / gagang sampai ±0,1 stud melewati batas di Axe, Pike, Blunderbuss, Greatsword; siku kiri terangkat 66–75° di jalan & sprint Pike dan sprint Blunderbuss.
- **Belum:** penilaian user, HP, 2+ pemain. Animasi 21 musuh & Arcane Staff belum diubah.

