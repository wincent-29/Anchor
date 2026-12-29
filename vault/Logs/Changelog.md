# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-29 — Stutter Semua Senjata Diperbaiki (Badan Berebut Arah dengan Kamera)
- **Tipe:** kode + Config + animasi (baru: `GameShared/BodyTurn`; diubah: `MoveSimulation`, `DashSkillSimulation`, `AimController`, `CombatConfig.AttackWalk` (`SlowRate`, `ReturnTurn`), `FadeIn` di `Moves/{BoardingAxe,Cutlass,DualDagger,CaptainsGreatsword}`, `clip_io.py`, `soft_hands.py`, 4 klip serangan Axe).
- **Laporan user (video):** masih stuttering, di semua senjata.
- **Penyebab utama:** sesudah `LockAt`, `MoveSimulation` memaksa arah badan sementara PlayerModule memutarnya ke kamera: badan bergetar 3–8° tiap 3 bingkai selama kamera diputar.
- **Perbaikan bersama:** pukulan biasa membiarkan badan mengikuti kamera (arah damage tetap terkunci di `LockAt`); skill yang melesat mengunci badan dengan benar lalu berputar balik halus; dari lari ke langkah serangan melambat bertahap, bukan dalam satu bingkai; `FadeIn` 0,05–0,08 → 0,1.
- **Klip Axe:** goyangan ±0,5 stud selama kapak ditahan dihapus, putaran 86° per bingkai saat pulang dari pukulan 2 → maks 15°, klip serangan diekspor 60 gambar per detik (dulu 30 di awal & akhir).
- **Teruji di Play (galeri, PC, 1 pemain, kamera berputar 100°/dtk sambil berjalan):** ketujuh senjata, pukulan biasa 0 bingkai badan berbalik arah (sebelumnya terus-menerus); skill 0–4 bingkai di saat badan mulai terkunci. Axe 9 / 9 / 12,6 dan stagger hanya dari Cleave Down.
- **Belum:** penilaian user, HP, 2+ pemain, latensi internet sungguhan. Sesudah skill, badan masih menyusul kamera ±11° dalam satu bingkai bila kamera diputar secepat itu. Klip senjata selain Axe belum diekspor ulang.

## 2026-12-29 — Boarding Axe Rev 2: Tangan Mengikuti Gagang, Kapak Tenang, Stagger Hanya dari Skill
- **Tipe:** kode + Config + animasi (baru: `animations/source/{soft_hands,arm_solve}.py`; diubah: `ToolFactory`, `GripSimulation`, `ArmIk`, `Moves/init` (`FreeWeapon`), `Moves/BoardingAxe`, `GripTracks`, 8 klip, alat pemeriksa pose).
- **Permintaan user:** tangan cukup mengikuti gagang (terlihat memelintir), senjata bergetar saat jalan, pukulan biasa tanpa stagger.
- **Isi:** kapak punya sendi sendiri di klip, kedua tangan hanya menyusul titiknya di gagang. Puntiran pergelangan maks 96–167° → ≤ 18° di klip. Gerak kapak & waktu kena combo tetap. Anggukan kapak saat jalan ±9° → 1,7°, sprint ±11° → 0,7° (diukur di Play). `Push` ketiga pukulan biasa dihapus karena dorongan sekecil apa pun membatalkan serangan musuh.
- **Teruji di Play (galeri, PC, 1 pemain, Bone Warden bergerak bebas):** 8 pukulan biasa 9 / 9 / 12,6 tanpa stagger dan tidak ada serangan musuh yang batal; Cleave Down 27 + stagger, 2 dari 2; jalan, sprint, lompat; Pike & Cutlass tetap memakai sambungan lama; tanpa error dari kapak.
- **Pemeriksa cacat:** 13 dari 14 lulus. Sisa: pukulan 1 di badan boneka, lengan bawah bersilang 0,34 (batas 0,32); di badan avatar lulus.
- **Belum:** penilaian user, HP, 2+ pemain. Pukulan biasa Cutlass, Flintlock, Pike, Dagger, Greatsword, dan Blunderbuss masih mendorong / menyentak (tunggu keputusan user).

## 2026-12-29 — Boarding Axe Terpasang (Model 3,8 Stud, Combo Cepat, Cleave Down)
- **Tipe:** aset + Config + alat animasi (baru: `clips/Heavy/BoardingAxe{Idle,Swing1,Swing2,Swing3,CleaveDown}.py`, `stage/heavy.py`, `previews/BoardingAxe_play.mp4`, [[Ref_Axe_Two_Handed]]; diubah: `boarding_axe.py`, model, `Moves/BoardingAxe`, `ToolsConfig`, `GripTracks`, `tool_clips.py`, `weapons.py`, `led.py`, `build.py`).
- **Permintaan user:** revisi Axe sesudah Cutlass & Flintlock aman; The Forge jadi acuan animasi tambahan. Kartu gerak dan pose kunci disetujui.
- **Isi:** panjang 4,9 → 3,8 stud; genggaman 0,9 → 0,65. Pukulan 1 kanan atas → kiri bawah, 2 balik ke kanan dengan mata dibalik, 3 hantaman lurus. Jarak 0,55 / 0,55 / 0,70 dtk, tanpa maju. Cleave Down kena ±0,75 dtk, maju 1,5 stud (dulu 3). Damage tetap; `UseCooldown` (NPC) 0,8 → 0,55.
- **Teruji di Play (galeri, PC, 1 pemain, musuh dibekukan):** 9 / 9 / 12,6 berjarak ±0,6 dtk, satu sasaran walau dua musuh bertumpuk, skill 27, jalan, sprint, lompat, tanpa error dari kapak.
- **Pemeriksa cacat:** 13 dari 14 lulus. Sisa: pukulan 2 di badan boneka, lengan bawah bersilang 0,34 (batas 0,32) dan gagang ke lengan kiri 0,18 (batas 0,17); di badan avatar lulus.
- **Belum:** memukul sambil berjalan dengan klip baru, HP, 2+ pemain, musuh bergerak, suara dinilai user. Ikon tool masih render model lama.

## 2026-12-29 — Flintlock Rev 2: Ricochet Shot, Damage Turun, Jalan Bidik 20%
- **Tipe:** kode + Config + aset (baru: `Server/Moves/Flintlock`, klip `FlintlockRicochetShot_v1`, suara `FlintlockReady/Strong/Ping`; diubah: `AimSimulation`, `AttackStepSimulation`, `MoveSimulation`, `SprintSimulation`, `AimController`, `WeaponController`, `GunFx`, `GunBlast`, `MoveHitService`, `ShotCast`, `AimConfig`, `ToolsConfig`, `AICrewConfig`, `generators/Tools`).
- **Permintaan user:** mode tanpa shiftlock juga untuk senjata api, tutup lubang laras, jalan sambil membidik 20%, perbaiki animasi bidik yang nyangkut, skill Ricochet Shot, damage diturunkan ("4x hit buat t1 musuh").
- **Ricochet Shot:** angkat pistol, bidik ±0,5 dtk, satu tembakan 24 / 27 / 30 / 36 yang memantul ke 2 musuh terdekat (≤ 25 stud, 60% damage *(AI)*), cooldown 10 dtk *(AI)*, tanpa peluru. Mastery T4 belum ada.
- **Damage biasa:** 10 / 13 / 17 / 22 → **8 / 9 / 10 / 12** (d1 tumbang 8 / 7 / 6 / 5 tembakan). User waktu itu memegang Flintlock T4. Damage Crew AI tetap (`ToolDamageRatio.Ranged` 2,1875).
- **Jalan 20%** (`AimConfig.WalkScale`) selama membidik & menembak untuk semua senjata api, dengan langkah kecil dan stance utuh.
- **Bug:** klip bidik tool lama tidak pernah dihentikan saat berganti tool; kini semua klip bidik yang tidak diminta dihentikan. Dinding dalam laras tidak digambar; ditutup Part hitam `Bore`.
- **Teruji di Play (galeri, PC, 1 pemain, musuh dibekukan):** 24 + 14 + 14 ke 3 musuh, tembakan biasa 8, jalan 16 → 3,2, ganti ke Cutlass / Shovel / Blunderbuss sambil menahan bidik, kamera bebas (badan & arah tembak tidak ikut kamera), Blunderbuss membidik & berjalan.
- **Belum:** HP, 2+ pemain, musuh bergerak, pantulan tertahan dinding; suara belum dinilai user.

## 2026-12-29 — Flintlock Terpasang (Stance Duelis dari Gambar User)
- **Tipe:** aset + kode + Config (baru: `Config/Moves/Flintlock`, `Config/GunBlast`, `Client/Moves/Flintlock`, `Client/Vfx/GunFx`, `World/ShotCast`, `clips/Pistol/*`, `flintlock_mix.py`; diubah: `ToolsConfig`, `MoveHitService`, `AimSimulation`, `AttackStepSimulation`, `MoveSimulation`, `WeaponController`, `WeaponService`, `Fx`, `Moves/Blunderbuss`).
- **Permintaan user:** pose menembak seperti gambar (badan sangat menyamping, lengan lurus, tangan bebas santai), lalu "pasang ke game".
- **Isi:** model 2,3 stud + ikon; klip diam, jalan, sprint, udara, bidik (berdiri = seluruh badan, melangkah = badan atas), tembak + isi ulang. Kilat mesiu, api, asap, lampu L2, garis peluru, getar kecil, suara sendiri (letusan lebih tinggi & kering dari Blunderbuss). Tanpa skill (belum ada rancangannya).
- **Angka:** langsung kena, jarak 90, jeda 1,1 dtk, 10 damage T1; meleset ≤ 1,5 stud tetap kena; tertahan dinding.
- **Teruji di Play (galeri, PC, 1 pemain):** 10 damage & 1 peluru per tembakan, klik terlalu cepat ditolak, dinding menahan peluru, pesan peluru habis, bidik sambil berdiri & melangkah, Blunderbuss tetap normal.
- **Belum:** kapal musuh, HP, 2+ pemain, garis peluru Crew AI (kodenya ikut dipindah); suara belum dinilai user.
