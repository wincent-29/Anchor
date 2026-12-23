# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-23 — Acuan Elden Ring & Nightreign Dicabut
- **Tipe:** desain & aturan, tanpa perubahan game (dihapus: `Ref_Nightreign_Attacks` + 33 lembar frame, ada di Recycle Bin PC user; diubah: [[Combat_Feel_Rules]], [[Animation_VFX_SFX_Workflow]], [[Content_Workflow]], [[Ship_Components_and_Tools]] 6.2, [[Ref_Greatsword_Carry]], [[Ref_Locomotion_and_Attack_Steps]], `AGENTS.md`, 3 komentar skrip animasi).
- **Keputusan user:** kedua game bukan acuan lagi, tetapi aturan & angka turunannya tetap dipakai sebagai patokan kita sendiri.
- **Tetap:** animasi & VFX yang terpasang, serta sebutan di riwayat dan kutipan Log Gaya.

## 2026-12-23 — Jalan & Sprint Dibuat Ulang + Pergelangan Tidak Lemas Lagi
- **Kata user:** cara jalan 2/10; pergelangan tiba-tiba lemas saat berjalan.
- **Sebab:** arah tangan ditulis terhadap dunia, terpisah dari lengan bawah, jadi pergelangan tertekuk 62–77° begitu klip jalan mulai. Pemeriksa tidak pernah mengukur pergelangan.
- **Diubah:** lengan tangan kosong & dagger dibuat dari sendi (`arm`, `SWING`); pantulan, miring, dan anggukan badan (`GAIT`); senjata berat turun setelah kaki mendarat (`SETTLE`); 18 klip diunggah ulang (jalan, sprint, langkah samping, `ToolStride`). Alat baru: `pro_clips.py`, `pose_curves.py`, batas pergelangan di `pose_check.py`.
- **Teruji:** semua klip jalan & sprint lulus di boneka dan avatar; di Studio, avatar asli user: pergelangan 62–76° → 1–8°. Play Main Game (1 pemain): laju 16 & 26, pergelangan tangan kosong ≤ 9°, dagger ≤ 31°, selip telapak ±0,2 stud per langkah, peralihan jalan–sprint–berhenti mulus. **Temuan:** ujung jari masuk lantai ±0,2 stud saat menolak. **Belum:** 2+ pemain, HP, gamepad.
- **Dagger (lanjutan, disetujui user):** pose diam & udara dibuat ulang (`hanging`), pergelangan 88° → 35°. Empat serangan jadi `_v7`: tebasannya sama, hanya ujungnya dibaurkan ke pose baru (`rejoin.py`). Teruji di Play: diam → jalan → SlashR/SlashL, Crosscut Vault, dan Pounce kembali ke pose diam tanpa lompatan.

## 2026-12-23 — Kuda-kuda Ditegakkan + Jalan Custom & Sprint Main Game
- **Tipe:** revisi user + fitur (baru: `SprintSimulation`, `SprintService`, `SprintController`, `MovementConfig`, `Vfx/Fov`, `ShiftLockKey`, 6 klip `Sprint`, `BareWalk`; dibuat ulang: 5 klip `Walk`, `ToolStride`, 5 klip langkah samping/serong; diubah: `AttackStepSimulation`, `MoveSimulation`, `World/WalkSpeed`, `CameraKick`, `ToolSkillController`, `CombatConfig.AttackWalk`, `pose_kit.py`, `pose_check.py`).
- **Kata user:** langkah serangan terlalu cepat, banyak, dan kurang lambat; kaki menekuk konyol; sekalian lanjut jalan custom & sprint.
- **Hasil:** serangan (diam maupun bergerak) berdiri tegak; laju saat menyerang 55% → 24% *(AI)*, 6 → 4 langkah/dtk. Jalan baru tegak (lutut terbesar 124° → 87°). Sprint 26 stud/dtk: `Shift` / `L3` / tombol HP, untuk 5 tool + tangan kosong. Damage, jarak, dan waktu combo tidak berubah.
- **Kenapa versi lama lolos:** dinilai dari boneka kotak kecil, dan yang diukur hanya sentakan lutut. Sekarang tekukan lutut & turunnya pinggul diperiksa `pose_check.py`.
- **Teruji (Play 1 pemain, avatar asli):** jalan, sprint, serang sambil maju di 5 tool; serong, menyerang di tengah sprint, menyerang ke samping & mundur dengan kapak, dengan lag ±120 ms: tanpa hentakan. **Belum:** 2+ pemain, kapal bergerak, HP, gamepad, avatar berbentuk lain.

## 2026-12-23 — Langkah Kecil Saat Menyerang Sambil Bergerak + Riset Jalan & Sprint
- **Tipe:** revisi user (baru: `AttackStepSimulation`, `LimbIk`, [[Ref_Locomotion_and_Attack_Steps]]; diubah: `ArmIk` (memakai `LimbIk`), `CombatConfig.AttackWalk`, `AimLockService`, `AimController`).
- **Kata user:** daripada kaki dikunci dan meluncur, buat langkah kecil yang mempertahankan kuda-kuda.
- **Hasil:** semua serangan ber-`Walk` di kelima tool: bergerak = kaki bergantian melangkah pendek di sekitar kuda-kudanya; diam = tetap terkunci. Laju saat menyerang 75% → 55% *(AI)*. Damage, jarak, dan waktu combo tidak berubah.
- **Cacat yang ditemukan sendiri:** kaki depan terentang melayang (langkah melebihi jangkauan kaki) dan lutut menyentak 64° per bingkai; kini maks 37° di kapak & greatsword (menyerang diam: 32°).
- **Teruji (Play 1 pemain, avatar asli):** versi akhir: kapak & greatsword maju. Versi sebelum penyetelan terakhir: kapak ke samping & mundur, dagger, tombak, Blunderbuss. **Belum:** 2+ pemain (kaki pemain lain), di kapal bergerak, lag, HP, gamepad.
- **Riset saja, belum dibuat:** klip jalan baru & sprint Main Game.

## 2026-12-23 — Captain's Greatsword Dipikul di Bahu (`v7`) + Riset Pose Jadi Langkah Wajib
- **Tipe:** revisi user (baru: [[Ref_Greatsword_Carry]], `source/carry_fit.py`, `carry.json`, 5 klip serangan `v7`; diubah: klip diam/jalan/udara greatsword, `ArmIk`, `GripSimulation`, `GripTracks`, `Config/Moves/CaptainsGreatsword`, `pose_check.py`, `rigs.py`, `grip_tracks.py`, `stage/build.py`).
- **Kata user:** pose diam greatsword masih cacat, jangan disamakan dengan kapak; riset game lain dulu, jangan menebak; tanyakan "apakah normal dilihat pemain?" berulang kali.
- **Hasil:** pedang bersandar di bahu kanan dengan dua tangan (seperti Nightreign, Elden Ring, Deepwoken). Serangan berangkat dari bahu dan pulang ke bahu. `Length` 4 serangan sedikit lebih panjang untuk jalan pulang; damage, jarak, waktu kena, dan `CancelAt` tidak berubah.
- **Cacat yang ditemukan sendiri saat uji Play:** pedang melayang 0,84 stud di avatar asli walau pas di boneka; kini tangan kanan ikut ditaruh kode (0,32). Lengan melompat ±20° saat kembali ke bahu dan saat combo bersambung; sudah hilang.
- **Teruji:** 7 klip lulus `pose_check` di boneka & avatar; Play 1 pemain: diam, jalan, samping, lompat, combo 3, Lion Leap → Sweep. **Belum:** kena musuh sungguhan, 2+ pemain (tangan pemain lain), HP, gamepad, avatar berbentuk lain.
