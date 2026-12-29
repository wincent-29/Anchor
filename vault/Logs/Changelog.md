# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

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

## 2026-12-29 — Animasi Drowned & Pirate (14 Musuh, 145 Klip) & Bom Asap Raiders
- **Tipe:** animasi + kode + Config (diubah: `EnemyAnimationsConfig`, `EnemiesConfig` (`LandDeath`, `EscapeSmoke`), `EnemyAnimator`, `EnemyShots`, `CorpseFade`, `enemies/clips.py`; baru: `enemies/gen.sh`).
- **Permintaan user:** animasi dua faksi lainnya mengikuti catatan gaya Skeleton. Pose kunci disetujui user, termasuk cara Pirate menghilang (bom asap).
- **Isi:** jalan Drowned terhuyung & berat, Pirate tegap & ringan; combo 2–3 pukulan beda arah; harpun dilempar lalu diambil lagi dari balik bahu; pistol kembar menembak bergantian (`Shoot`, `Shoot2`). Drowned rebah lalu larut jadi kabut; Pirate berlutut, membanting bom asap cokelat, lalu hilang.
- **Teruji (galeri, 1 pemain, PC, Easy, 0 error kode kita):** 145 klip termuat; AI ke-14 musuh menyerang / menembak, bangkit, dan mati dengan klip yang benar. 72 klip Skeleton tidak berubah (beda 0).
- **Belum:** penilaian user, pulau sungguhan, HP, 2+ pemain, suara tembakan, warna akhir asap (digelapkan sesudah tes terakhir). Pada senjata dua tangan pangkal lengan lepas sekejap saat senjata berpindah sisi.

## 2026-12-29 — Floodgate Valley: Miniboss & Gate Cog, Pintu Turun, Terowongan, & Danau Pekat
- **Tipe:** kode + Config (baru: `World/WaterFlow`, `GameShared/WaterPools`, `Client/WaterScroll`; diubah: `World/Floodgates`, `Quests/{FloodgateValley,QuestCarry,QuestContext}`, `SwimSimulation`, `CameraController`, `OceanController`, `EnemyService` (`HealthScale`, `DisplayName`), `FloodgatesConfig`, `WaveConfig.Pool`, `IslandQuests/FloodgateValley`). Denah & model pulau tidak berubah.
- **Permintaan user:** miniboss d3 menjatuhkan benda untuk menurunkan pintu; jalur air harus jelas (alun-alun lebih dalam daripada pintu keluarnya); air pekat, tidak bisa diselami. **Pilihan user:** lantai tetap, sisa air keluar lewat terowongan (bukan membalik tinggi lantai).
- **Isi:** satu `Cogbearer` (Abyssal Drowned, 450 HP) per pintu → `Gate Cog` dibawa dua tangan ke roda mana saja → pintu turun ke lantai dan danau mengikuti bibirnya. Pintu kecil → deret rumah → pintu besar → sungai; sisa 12 stud lewat terowongan yang mulutnya di kaki kedua air terjun. Sesudah surut semuanya kering. Pemain mengapung dan ikut turun; teleport ke tepi dihapus.
- **Teruji (Play 1 pemain, PC, 0 error kode kita):** alur sampai Beacon; ambil & pasang cog dengan `E`, cog barat di pintu timur; cog tidak bisa ditaruh di danau; keenam tangga bisa dipakai keluar dari air; quest diulang saat pemain di dasar danau; renang & menyelam di laut tetap normal.
- **Belum:** penilaian user, bertarung sungguhan melawan `Cogbearer` (kalah lewat panel DEV), membuka kedua pintu dalam satu kunjungan, HP, 2+ pemain, suara air. Mulut terowongan, rantai, & cog masih greybox (`GM-31`).

## 2026-12-29 — Musuh Ranged Menembak & Skeleton Memegang Busur Silang
- **Tipe:** kode + Config + model + animasi (baru: `EnemyShotsConfig`, `Enemies/{Shooter,Projectiles}`, `Squad/{Duty,Shooters}`, `World/Sight`, `Client/Enemies/EnemyShots`, `source/skeleton_crossbow.py`; diubah: `Squad`, `LandBrain`, `EnemyService`, `EnemyAnimator`, `SquadConfig`, model `Skeleton_d1`–`d3`).
- **Permintaan user:** musuh ranged aktif menyerang dari luar jangkauan menurut jarak senjatanya; Skeleton d1–d2 busur silang, bukan musket; animasi untuk Skeleton dulu, faksi lain minimum.
- **Isi:** jatah penembak terpisah dari melee (2 / 3 / 3 / 4), tanpa giliran; bidik → kilat peringatan → tembak → pindah tempat sambil mengisi; mundur & memukul dengan popor bila didekati. Peluru sungguhan, bisa dihindari. Rincian: [[Dynamic_Algorithms]] 4.23 bagian 7. Nama baru: `Skeleton Crossbowman`, `Armored Crossbowman`.
- **Teruji (galeri, 1 pemain, PC, Easy, 0 error kode kita):** pemain diam kena 11 dari 11, menyamping kena 2 dari 9; penembak menjaga jarak 22–34 stud; didekati = mundur & popor; 3 Crew AI menang melawan 3 melee + 2 penembak. Pemain yang diam melawan 3 melee + 3 penembak tumbang 4,6 dtk. Pulau sungguhan: penembak Pinewatch Fort & Floodgate Valley menembak (12 dari 12 kena pemain diam, tidak ada yang tersangkut dinding) dan menjaga jarak 15–31 stud. Belum diuji: dinding / tebing di antara penembak dan pemain, Signal Cove, Havenbrook, Citadel.
- **Belum:** penilaian user, suara tembakan, animasi Drowned & Pirate, HP, 2+ pemain, mode Medium ke atas. Pulau berpenembak (Pinewatch Fort, Floodgate Valley, Citadel, Signal Cove, Havenbrook) kini lebih sulit.
