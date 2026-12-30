# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-30 — Renang Bisa Dibelokkan Lagi Sesudah Melompat di Air
- **Tipe:** kode + Config (`SwimSimulation`, `WaveConfig.Swim.SteerRate`).
- **Laporan user:** berenang hanya bisa lurus dan cepat, arahnya tidak bisa diubah.
- **Akar:** sesudah lompat keluar air lalu masuk lagi (paling jelas sambil sprint), tenaga renang bawaan Humanoid sering mati, jadi kecepatan lama (sampai 26 stud/dtk) terbawa terus; mengapa mesinnya begitu belum diketahui. Humanoid juga sering kembali ke `GettingUp` di air.
- **Isi:** kecepatan mendatar kini diatur `SwimSimulation` dari arah gerak; larangan state darat ditegakkan tiap langkah.
- **Teruji di Play (PC, 1 pemain):** sprint + 3 lompatan, belok ke 4 arah, naik ke pantai & kembali berenang: arah langsung diikuti, 16 stud/dtk, tanpa `GettingUp` di air. Menyelam diuji dengan versi sebelum penegakan state.
- **Belum:** penilaian user, HP, 2+ pemain, danau Floodgate Valley.

## 2026-12-30 — Kepala Tidak Lagi Menggeleng Saat Menyerong / Menyamping
- **Tipe:** animasi + Config (baru: `source/sidle_neck.py`; diubah: 8 klip `Tool*` & `CaptainsGreatsword*` `Strafe*` / `Diag*`, `tool_clips.py`, `clip_ids.json`, `AimConfig.Legs`, `Moves/CaptainsGreatsword`).
- **Permintaan user:** kepala geleng-geleng saat jalan / sprint `W+A` / `W+D` sambil memegang tool.
- **Akar:** klip kaki mengganti pinggul & dada tetapi tidak leher, jadi leher klip jalan / sprint melawan ayunan dada yang sudah tidak ada. Leher kini ikut di kedelapan klip; sendi lain tidak berubah.
- **Terukur di Studio (rig R15, klip digabung seperti di game; sprint Cutlass, Pike, & Greatsword + jalan Pike):** putaran kepala Cutlass ±18° → ±2°, ayunan Pike 32° → 4°; dongak 10–18° → ≤ 2°.
- **Belum:** dilihat di Play (Studio sedang dipakai user), penilaian user.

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
