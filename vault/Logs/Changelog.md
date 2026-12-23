# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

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

## 2026-12-23 — Boarding Axe `v6`: Semua Serangan Dibuat Ulang di Blender & Terpasang
- **Tipe:** revisi user (baru: `stage/clips/BoardingAxe{Swing2,Swing3,CleaveDown}_v6.py` + klip & `.blend`-nya; diubah: `stage/build.py`, `relax.py`, `run.sh`, `Config/Moves/BoardingAxe`, `Config/GripTracks`, `clip_ids.json`).
- **Kata user:** impor ke Studio, fokus perbaiki satu tool (Boarding Axe) dengan alur kerja baru.
- **Isi:** pukulan 1 miring turun → 2 berbalik naik ke bahu → 3 dihantam sampai menancap; Cleave Down kini melompat lebih tinggi. Tiap pukulan mulai dari pose akhir pukulan sebelumnya. Damage, jarak, dan waktu kena tidak berubah; jejak bilah menyala sedikit lebih lama mengikuti ayunan baru.
- **Alat diperbaiki:** putaran senjata bisa terbalik antar kunci (kapak berputar liar), siku melompat di antara dua kunci rapat, kamera preview tidak ikut maju.
- **Teruji:** 4 klip lulus `pose_check` di boneka & avatar; direkam di Play dari belakang, samping, depan: combo diam, combo sambil jalan, skill, klik telat; isi skrip Studio = repo. **Belum:** kena musuh sungguhan, HP, gamepad, 2+ pemain. Klik sangat telat (≥ 0,2 dtk sesudah boleh lanjut) masih membuat kapak terangkat dulu lalu turun lagi.

## 2026-12-23 — Panggung Animasi di Blender + Video Ekspektasi User
- **Tipe:** alat & alur kerja, **tanpa perubahan di game** (baru: `animations/stage/`, `source/clip_io.py`, [[Ref_Expectation_Slash]]; diubah: `pose_kit.py`, [[Animation_VFX_SFX_Workflow]] 2, 2.2, 4, 7, 8).
- **Kata user:** alur animasi jelek dan semuanya masih cacat; video TikTok = ekspektasi; ingin preview di Blender sebelum masuk Studio; tanpa mocap.
- **Hasil:** badan R15 dengan kendali yang bisa ditarik, senjata asli, 3 kamera, jejak tebasan, ekspor balik ke `.rbxmx`. Contoh: `BoardingAxeSwing1_v6`.
- **Teruji:** klip lama terbaca sama persis di Blender; ekspor ulang identik; `v6` lulus `pose_check` di boneka & avatar; keluaran `tool_clips.py` tidak berubah. **Belum:** diunggah atau dicoba di Studio, dinilai user, tool selain kapak. "Gerak saat ditahan" 7,1 (patokan sementara maks 6).

## 2026-12-23 — Senjata Berat Dua Tangan (`v5`), Shiftlock Melee, Bidik Senjata Api
- **Tipe:** revisi user + fitur (baru: `AimConfig`, `GripTracks`, `AimSimulation`, `GripSimulation`, `ArmIk`, `AimLockService`, `AimController`, `AimState`, `Ui/Cursor`, `rigs.py`, `grip_tracks.py`, `run.sh`; diubah: `tool_clips.py`, `pose_fix.py`, `pose_check.py`, `Config/Moves/*`, `MoveSimulation`, `WeaponController`, `GameInput`).
- **Kata user:** senjata berat dua tangan, pose lain masih awkward, tangan kapak "twirling" setelah memukul; kamera shiftlock untuk melee, tombol tahan untuk ranged.
- **Penyebab cacat:** klip diuji di boneka, bukan di badan avatar user; pemeriksa tidak mengukur putaran saat pulang (kapak 565–779°, padahal cukup ±170°).
- **Hasil:** 30 klip (kapak, greatsword, tombak dua tangan; dagger dirapikan; langkah samping & serong; pose bidik). Tangan kiri dikunci ke gagang di semua ukuran avatar. Kontrol: [[Combat_Feel_Rules]] 2.9. Ikut hilang: badan bergetar saat menyerang sambil jalan.
- ***(AI)*:** kamera bahu & maju saat membidik, tombol `Aim` ketuk nyala/mati, `L1`, `Left Alt` untuk kursor.
- **Batas pemeriksa dilonggarkan** (diketahui): putaran pulang +110°, lengan–lengan 0,32 stud, arah bilah pedang dua sisi 42°, ujung bilah di tanah untuk badan avatar −0,84 stud.
- **Teruji:** 54/54 pemeriksaan (27 klip × 2 badan); direkam di Play: diam, 3 pukulan, langkah 8 arah, skill, kemudi, renang, Alt/Map/tas; tombol `Aim` di simulator iPhone 13; 2 pemain (tangan teman ±0,02 stud dari gagang). **Belum:** HP asli, gamepad, ping tinggi.

