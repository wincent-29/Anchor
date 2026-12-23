# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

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

## 2026-12-23 — Kaki Terkunci Saat Menyerang + Semua Serangan Tool Batch 1 Dibuat Ulang (`v6`/`v7`)
- **Tipe:** revisi user (baru: `stage/{stance,relegs,sketch,chain}.py`, 14 klip `v6` + 3 klip kapak `v7`, [[Ref_Locked_Leg_Attacks]]; diubah: `MoveSimulation`, `AimSimulation`, `GripSimulation`, `CombatConfig`, `GripTracks`, `Config/Moves/*`, `stage/{build,relax,rig}.py`, `tool_clips.py`, `grip_tracks.py`).
- **Kata user:** kaki dikunci di semua serangan, jalannya agak lambat, terapkan ke semua tool.
- **Hasil:** satu kuda-kuda lebar selama menyerang, badan melaju 75% (16 → ±12,6 stud/dtk), kaki bebas 0,15 dtk sesudah `CancelAt`. Kapak, dagger, tombak, greatsword, blunderbuss memakai klip baru; pose bidik Blunderbuss ikut dibuat ulang. Damage, jarak, dan waktu kena tidak berubah.
- **Cacat yang ditemukan saat uji Play:** tangan kiri tombak lepas dari batang karena letak genggaman dianggap tetap; kini geserannya ikut klip (`GripTracks.Keys` angka ketiga). Mundur sambil menyerang tidak lagi tersentak maju.
- **Teruji:** 17 klip lulus `pose_check` di boneka & avatar; Play 1 pemain, direkam: kelima tool, combo sambil jalan, semua skill + tekan lagi (Pounce, Sweep), bidik & isi ulang. Tangan kiri rata-rata 0,01–0,02 stud dari gagang (kapak, tombak, greatsword). **Belum:** kena musuh sungguhan, HP, gamepad, 2+ pemain, di atas kapal yang bergerak.
- **Diketahui:** ujung tombak kini sampai 9,4 stud, padahal jarak kenanya 12,5 (angka balancing, tunggu user). Skill `R` tertelan di dekat gerbang rusak: BUG-009. PC user sempat kehabisan RAM karena render paralel; batasnya di [[Animation_VFX_SFX_Workflow]] 2.2.

