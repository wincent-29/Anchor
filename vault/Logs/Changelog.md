# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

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

## 2026-12-29 — Menjatuhkan Tool dengan Menyeretnya Keluar Hotbar
- **Tipe:** kode + Config (baru: `Ui/DragOut`; diubah: `InventoryHudController`, `HotbarService`, `ToolPickupService`, `InventoryActionService`, `Text`, `GameHudConfig.DragOut`, `ToolsConfig.Drop`).
- **Permintaan user:** item bisa dibuang dengan menyeretnya dari Hotbar ke luar.
- **Isi:** tekan slot, seret keluar (ikon ikut kursor + tulisan `Drop`), lepas = tool jatuh 3 stud di depan pemain dan bisa diambil siapa saja; di dek dilas ke kapal. Dilepas di area Hotbar = batal. Slot kini memegang tool saat **dilepas**, bukan saat ditekan. *(AI)* Tool bawaan (Cutlass T1, Shovel T1) tidak bisa dibuang; membuang Cutlass tier tinggi mengembalikan Cutlass T1. *(AI)* Di laut ditolak supaya tool tidak hilang.
- **PC:** senjata jarak dekat mengunci kursor, jadi tahan `Left Alt` atau buka Backpack (`Q`) dulu.
- **Teruji (Play 1 pemain, PC, input mouse sungguhan):** jatuh, batal, ketuk biasa, tool bawaan ditolak, senjata yang sedang dipegang, pungut lagi, dek kapal, laut, dan nomor slot palsu.
- **Belum:** layar sentuh sungguhan, 2+ pemain; gamepad belum punya cara membuang tool.

## 2026-12-29 — Perombakan Senjata: Satu Sasaran & Damage Kecil, serta Cutlass Terpasang
- **Tipe:** Config + kode + aset (diubah: `ToolsConfig`, `ToolSkillsConfig`, `Moves/*`, `CombatConfig`, `EnemiesConfig`, `AICrewConfig`, `FortGuardsConfig`, `MoveSimulation`, `AttackStepSimulation`, `WeaponService`; baru: `models/source/cutlass.py`, `stage/one_hand.py`, `clips/Blade/Cutlass*.py`, `Config/Moves/Cutlass`, `Client/Moves/Cutlass`).
- **Permintaan user:** animasi lebih cepat & ayunan sempit, pukulan biasa satu sasaran supaya tidak bisa hit and run, d1 tumbang dalam 6–8 pukulan, jalan saat menyerang diperlambat lagi. Seluruh angka & kartu gerak disetujui user.
- **Isi:** semua pukulan biasa mengenai 1 musuh; laju menyerang 12% , mundur 0% (lalu diubah user: 24% ke semua arah, termasuk mundur); HP darat d2–d4 85 / 130 / 600; damage Crew AI & guard tidak berubah. Angka lengkap: [[Combat_Feel_Rules]] 2.14; riset: [[Ref_Roblox_Fast_Melee]].
- **Teruji:** hitungan dari Config di Studio (d1 tumbang 6–8 pukulan T1), lint bersih. Cutlass: 6 klip lolos `pose_check` di boneka & avatar, model tanpa permukaan bertumpuk, Config termuat di Studio.
- **Cutlass (pose disetujui user):** model 3,6 stud, combo kanan → kiri, kiri → kanan, naik (kena 0,20 dtk, tiap 0,42 dtk), klip diam/jalan/sprint, ikon baru; Slash Dash tetap. Suara pukulan sementara memakai rekaman Dual Dagger.
- **Revisi user (hari yang sama):** kepala & torso terlalu banyak bergerak. Combo, jalan, & sprint dibuat ulang: per pukulan kepala 52–70° → ≤ 8°, dada 69–91° → 26–35°, ayunan pedang tetap. Jadi aturan semua animasi ([[Combat_Feel_Rules]] 2.13b), diukur `motion_check.py`. Revisi berikutnya: ayunan sedikit dilebarkan (94–107°) & torso diberi gerak tipis (37–48°).
- **Panel DEV:** `MOVEMENT` → `Free Camera (no shift lock)`: tanpa shiftlock, kamera diputar biasa, serangan mengikuti arah badan (teruji di Play: badan tetap saat kamera 128° menyamping, shiftlock kembali saat dimatikan).
- **Teruji di Play (galeri, PC, 1 pemain):** combo 3 pukulan tiap 0,43 dtk, d1 (60 HP) 8 damage per pukulan, satu musuh per pukulan, jalan 16 → 2,4 saat menyerang, Slash Dash memotong ayunan & cooldown-nya tampil. Sekali saja, `CutlassSlash1` tidak tergambar pada Play pertama sesudah diunggah (BUG-014).
- **Belum:** melawan musuh yang bergerak di pulau sungguhan, HP, 2+ pemain, animasi baru enam senjata lain (klip lama masih bertempo lama).

