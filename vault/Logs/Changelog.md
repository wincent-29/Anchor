# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-30 — Hit Feedback Tahap 1: Cutlass, Tiga Jenis Musuh, & Tanda Terluka
- **Tipe:** kode + Config + VFX + SFX (baru: `HitFeedbackController`, `Vfx/{BodyFlash,HitDebris,PoseHold}`, `Ui/HurtEdge`, `Config/HitFeedbackConfig`, 5 tekstur `Hit*.png`, 15 suara `audio/impact/`; diubah: `EnemyAnimator` (`react`), `LegTwist` (`shift`), `Targets` (siaran `Hurt`), `MoveHitService`, `ToolSkillService`, `CombatService`, `LifeService:Damage` (mengembalikan boolean), `CombatFeedbackController`, `CrewAiController`, `Fx.sound`, `SpatialAudio`).
- **Permintaan user:** riset hit feedback game lain ([[Ref_Hit_Feedback]]), lalu pilihan pendekatan; user memilih **D (Campuran)**. Aturan baru: [[Combat_Feel_Rules]] 2.2.
- **Isi:** pukulan biasa = kilat badan, bintang, serpihan & suara sesuai jenis musuh; pukulan terakhir, skill, & kill + jeda dan getar. Pemain terluka = tepi layar merah dari arah serangan; kru AI & guard = kilat merah + bar berdenyut. Musuh d3–d4 tidak lagi memutar klip tersentak, hanya bergetar (semua senjata).
- **Teruji di Play (PC, 1 pemain, galeri):** combo ke Skeleton, Drowned, Pirate d2 & Bone Warden d4, kill, Slash Dash menembus 3 musuh; jeda pose terukur ±0,05 dtk, badan tidak bergeser; tepi merah benar di 4 arah; kru AI menyala merah; semua suara termuat. Serpihan dikecilkan & digelapkan setelah dilihat (awalnya seperti kertas).
- **Belum:** penilaian user (terutama **suara**, hanya diukur), guard, tembakan musuh, pukulan pemain lain, getar kamera (belum dinilai rasanya), HP, 2+ pemain, malam. Getar badan diperlambat ke 14 Hz sesudah uji, belum dilihat ulang. Senjata lain belum memakai `Feel`.

## 2026-12-30 — VFX Cutlass Disetarakan dengan Dual Dagger
- **Tipe:** VFX + kode + Config (baru: `Client/Vfx/{SlashArc,BladeFx,Warm}`, `Client/Skills/DashVfx`, `SlashArc.png`; diubah: `Moves/Cutlass` (klien & Config), `SkillRig`, `ToolSkillController`, `ToolSkillsConfig`, `VfxConfig`, `Shockwave` (memakai `Warm`)).
- **Permintaan user:** overhaul VFX Cutlass; versi pertama (sabit tiga lapis tebal) diganti: *"setarakan aja ama vfx daggernya"*. Animasi, suara, damage, & tempo tidak berubah.
- **Isi:** combo = jejak bertekstur `SlashArc` yang sama dengan pukulan biasa dagger. Slash Dash = lampu tumbuh & kilau kecil saat menahan, lalu satu sabit yang ikut badan, jejak tipis, garis angin, debu, cap cahaya, sayatan kecil di tiap musuh; angkanya sama dengan jurus dagger. `BladeArc` & teksturnya dihapus.
- **Teruji di Play (PC, 1 pemain, siang, galeri, kamera belakang):** combo & dash direkam lalu dibandingkan dengan rekaman Dual Dagger; skill dibatalkan di tengah tahanan tidak meninggalkan efek; tanpa error dari kode kita.
- **Belum:** penilaian user, malam, HP, 2+ pemain, di dek kapal, combo sambil kamera diputar. Shockwave Cleave Down belum dilihat ulang sesudah memakai `Warm`.
- **Saat branch Dual Dagger digabung:** `SlashArc.luau` bentrok; pakai versi `main` (ditambah parameter `follow`). `cut`, `wind`, `glint` di `Moves/DualDagger` bisa memakai `Vfx/BladeFx`.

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

