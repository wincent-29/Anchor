# Reference: Belati Ganda (The Forge, Deepwoken, latihan animasi Roblox)

> **Sumber:** video YouTube, dilihat bingkai demi bingkai 2026-12-30 (jarak antar bingkai 0,067 dtk). Videonya tidak disimpan.
> **Terkait Design:** [[Combat_Feel_Rules]] 2.7, 2.13, 2.14 / [[Ref_Roblox_Fast_Melee]] / [[Ship_Components_and_Tools]] 6.2 (Dual Dagger) & 6.3 (Twin Blades)
> Yang diambil tempo & bentuk gerak; klip aslinya **tidak** disalin.

## 1. Yang Terlihat
| Game | Video | Temuan |
|---|---|---|
| The Forge, dagger (**satu** belati, bukan sepasang) | https://www.youtube.com/watch?v=U2oKNT40v3k (2:28 panel senjata, 3:24–3:27) | Panel di game: `ATK Speed 0.35s`, jangkauan 6. Belati ditarik **rendah ke belakang** dan ditahan ±0,3 dtk (206,1–206,4), lalu menyapu dalam 1 bingkai (206,50). Berhenti di sisi seberang. Jejak = sabit putih tipis mengelilingi badan, hilang ±0,2 dtk. Musuh menyala merah sekejap |
| The Forge, dagger | https://www.youtube.com/watch?v=mtHcg-zGREE (17:00) | Sabit putih yang sama; muncul dan hilang dalam ±0,2 dtk. Armor & rune menutupi badan, jadi posenya tidak terbaca |
| Deepwoken, dagger | https://www.youtube.com/watch?v=41cqb_g82kM (0:20–0:23) | Tangan naik 21,60, tebasan pertama 21,67, tebasan balik 21,87: jarak **±0,2 dtk**. Pose akhir ditahan ±0,25 dtk. Jejak sabit pucat, transparan, pudar ±0,25 dtk |
| Deepwoken, dual daggers | https://www.youtube.com/watch?v=sy6jEpkNDjM (1:08–1:33) | Diam & jalan: kedua lengan menggantung agak menjauh dari badan, siku lembut, bilah menunjuk ke bawah-luar. Badan tegak, simetris |
| Latihan animasi dagger di Studio (R6/R15) | https://www.youtube.com/watch?v=wIQPc_YzIKg (0:01–0:04) | **Acuan utama bentuk pukulan.** Lengan menyilang di dada (1,97–2,17) → ayun 1 bingkai (2,23) → **kedua lengan terbuka lebar** dan ditahan (2,30–2,50). Badan ikut berputar penuh, siluetnya langsung terbaca dari belakang |
| Latihan dual dagger R6 | https://www.youtube.com/watch?v=VKp_LzNLsBE (0:07–0:10) | Kedua lengan dibuka ke atas (8,93) lalu dihantam bersama (9,13). Jongkoknya dalam: **tidak ditiru** |
| Dual Dagger Attack (demo animasi, bukan Roblox) | https://www.youtube.com/watch?v=vcZDGvj3s3E | Satu tangan menyerang, tangan lain **ditarik ke belakang** sebagai penyeimbang (0,27–0,60), lalu bergantian. Penutupnya kedua bilah sekaligus (2,13–2,27) dengan dua jejak sejajar |
| Salto mundur Roblox | https://www.youtube.com/watch?v=_ItGdg1Db0s (0:00–0:02) | Lengan melempar ke atas dulu, kepala & dada menyusul ke belakang, lutut ditarik di puncak, melayang **±0,5 dtk**. Mendarat jongkok lama: **tidak ditiru** |

**Bentuk asli:** naval dirk di National Maritime Museum: bilah lurus dua mata 375 × 21 mm (Prancis ±1800, [78904](https://rmg.co.uk/collections/objects/rmgc-object-78904)) dan 406 × 29 mm ([78725](https://rmg.co.uk/collections/objects/rmgc-object-78725)); dirk melengkung 387 × 32 mm, panjang total 505 mm ([78465](https://rmg.co.uk/collections/objects/rmgc-object-78465)). Jadi bilahnya ±12–18 kali lebih panjang daripada lebarnya. Angka dari katalog; fotonya belum dilihat.

**Kesimpulan:** belati ganda terbaca karena **dua lengan selalu berlawanan** (satu menebas, satu ditarik) dan karena pose akhirnya **terbuka lebar**. Kesan cepatnya datang dari ayunan 1 bingkai + pose yang ditahan.

## 2. Patokan Lolos Dual Dagger (semua wajib ya)
1. Diam: santai, simetris, kedua siku turun, bilah menunjuk bawah-depan-luar; dari belakang **kedua** belati terlihat.
2. Tiap pukulan: tangan yang tidak menebas jelas ditarik ke sisi sebaliknya, tidak menggantung diam.
3. Ayunan ≤ 0,1 dtk; kena 0,15; jarak antar pukulan 0,32.
4. Tangan yang menebas bisa disebut (kanan / kiri / dua-duanya) dari siluet kamera belakang, tanpa VFX.
5. Kedua bilah dan kedua lengan tidak pernah saling menembus, di boneka maupun avatar.
6. Pergelangan 0°, kepala ≤ 12° (di luar salto), kaki tegak termasuk saat skill mendarat.
7. Skill: salto terbaca sebagai salto (lengan memimpin, lutut ditarik, melayang ±0,45–0,5 dtk) dan mendarat **berdiri**, bukan jongkok.
8. Jejak pukulan biasa tipis & pucat, hilang ≤ 0,15 dtk; badan pemain & musuh tetap terlihat.

## Hasil jadi (2026-12-30, terpasang di Studio Main Game, menunggu penilaian user)
- **Model:** naval dirk lurus 3,92 stud (`code/assets/models/source/dual_dagger.py`).
- **Klip:** `code/assets/animations/source/dual_dagger_moves.py` (tanpa Blender): `clips` membuat, `timing` mencocokkan Config, `clash` memeriksa bilah & lengan kiri-kanan, `film` membuat video. Pemeriksa lengkap: `bash check_dd.sh`.
- **Waktu:** jarak pukulan 0,32; hitbox 0,13-0,20. Tebasan X 0,18-0,25; salto 0,31-0,76; tekan lagi 0,92-1,68; Pounce kena 0,08-0,35.
- **VFX:** jejak sabit tipis di pukulan biasa; `Client/Vfx/SlashArc` (dua pita Beam tegak lurus, tekstur `SlashArc.png`) untuk tebasan X; bayangan lantai selama salto; dua jejak panjang sejajar untuk Pounce.

### Pelajaran
- **Pukulan silang:** kedua tangan harus berbeda tinggi >= 1 stud dan >= 1,7 stud di depan dada, kalau tidak lengan & bilah beradu. Pulang dari silang = buka ke depan dulu, baru turun.
- **Dari kamera belakang**, tangan yang menebas menyilang badan tertutup torso. Bilahnya harus lewat jauh melewati sisi badan supaya terbaca.
- **Awal klip = pose klip sebelumnya di `CancelAt`**, dikunci persis. Selisih sambungan sekarang <= 0,01 stud.
- **Partikel `VelocityParallel`:** `Squash` positif memanjang MELINTANG arah gerak; pakai nilai negatif untuk garis kecepatan.
- **`sparkles_main.dds` berbentuk bintang**, jadi tidak cocok untuk bayangan; pakai `assets/vfx/Glow.png` (`rbxassetid://134387116015875`).
- **Jejak bilah lebar tanpa tekstur terlihat seperti potongan kertas.** Lebar = beri tekstur goresan; polos = maksimal ±0,5 stud dan meruncing.
- **Bahu tidak boleh ikut naik (user 2026-12-30, "goofy"):** lengan lepas hanya boleh bergeser ke depan / samping. Pencari lengan dulu mengangkat bahu sampai 0,44 stud untuk mencapai sasaran; sekarang dibatasi `SHOULDER` di `dual_dagger_moves.py` dan diperiksa perintah `bahu` (ikut di `check_dd.sh`).
