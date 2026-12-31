# Session Brief — Tour Guide untuk Agen Berikutnya

> **Ditulis ulang:** 2026-12-31. Dimuat di setiap sesi, jadi **maksimal ±6 KB**. Detail sistem & jebakan: [[System_Notes]] (cari, jangan baca utuh). Modul siap pakai: [[Code_Map]]. Riwayat: [[Changelog]].

## 1. Game Ini Apa
Game Roblox multiplayer *survival-adventure* bajak laut: satu kru berlayar dengan satu kapal menaklukkan lautan hexagonal berlapis sambil mempertahankan Fortress sampai **Final Siege**. Arsitektur **2-Place**: **Lobby** (16 pemain) → **Main Game** (private server per kru). Indeks GDD: [[00_Start_Here]].

## 2. Posisi Sekarang
> Ringkasan. Rincian, angka, dan keputusan user per bidang: [[System_Notes]] 7.1 (cari nama bidangnya, **wajib dibaca sebelum mengerjakan bidang itu**).

- **Angka balancing** (HP, damage, harga, cooldown, peluang, per mode) dikumpulkan di `Config/Balancing/` (user 2026-12-29); `<Domain>Config` hanya merujuk ke sana. [[Config_Design]] 2.1.
- **Musuh:** The Fog (Skeleton, Drowned) = musuh utama, Raiders (Pirate) = perampok. Model ketiga faksi disetujui user & terpasang. **Ke-21 musuh beranimasi penuh (Drowned & Pirate terpasang 2026-12-29, posenya disetujui user);** Skeleton d1–d2 ranged memegang busur silang (user), bukan musket. Kalah: The Fog larut jadi kabut, Pirate membanting bom asap. Menunggu penilaian user di Play. Lihat: `F2` → `ENEMIES` → `Enemy Gallery`. [[World_and_Enemies]] 4.2; mengubah gerak: [[System_Notes]] "Animasi musuh".
- **Pulau:** Tipe 1 (6) & Tipe 2 (Shipbreaker Yard, Lighthouse Point, Raider Outpost, Abandoned Harbor (jangan dipangkas tanpa diminta), Sailor's Rest, Smuggler's Den) bermodel & terpasang; Corsair's Hollow hanya referensi di showcase. **Floodgate Valley direvisi (2026-12-29):** `Cogbearer` d3 → `Gate Cog` → pintu turun, terowongan, danau pekat tanpa menyelam; mulut terowongan masih greybox. **Quest semua pulau Tipe 1–3 jalan** (`F2` → `ISLAND QUESTS`, `Finish Step` melompati langkah). **Chained Island `DistressSignal`:** Signal Cove, Havenbrook (dua wujud), Redtide Hold bermodel rev 1, quest belum ada kodenya ([[Distress_Signal]]). Pohon 1x–2,3x. **Semuanya menunggu penilaian user.** Aturan: [[Island_SOP]]; quest: [[Island_Quests]].
- **Senjata & animasi:** 6 senjata terpasang; 20 tool sisanya ditahan. Serangan cepat & satu sasaran, **ayunan lebar boleh; Boarding Axe 4,9 & Cutlass 4,3 stud terpasang, menunggu penilaian user** (user membatalkan pemendekan, 2026-12-29; [[Combat_Feel_Rules]] 2.14). **Pergelangan tidak pernah dianimasikan & batas gerak torso dihapus (user 2026-12-29):** ke-56 klip dihitung ulang (`source/no_wrist.py`) dan terpasang, **lolos tes di Play, menunggu penilaian user**; kepala tetap ≤ 12°. Geleng kepala saat menyerong / menyamping diperbaiki (2026-12-30), menunggu dilihat user di Play. Model & combo baru: Cutlass, Flintlock (aman menurut user), Boarding Axe rev 2; **VFX Cutlass disetarakan dengan Dual Dagger (user 2026-12-30), menunggu penilaian user** (`Vfx/SlashArc`, `Vfx/BladeFx`, `Skills/DashVfx`); **Boarding Pike rev 2 terpasang (2026-12-30): lanjutkan uji di Play & VFX, lihat [[Changelog]]**; Dagger & Blunderbuss di sesi/branch lain, menunggu user (**Greatsword = draft**, user 2026-12-29). **Cleave Down kini area** (d1–d3 terpental, radius per tier, shockwave), menunggu penilaian user; angka: `Balancing/Weapons`. **Tanya user:** animasi musuh juga tanpa pergelangan? Pukulan biasa senjata lain juga tanpa stagger? 7 skill masih jongkok. Mulai dari [[Animation_VFX_SFX_Workflow]] 0 & [[Combat_Feel_Rules]]: serangan selalu tegak, senjata berat dua tangan, badan memimpin, lengan/kaki boleh lepas.
- **Hit feedback (pilihan user: D "Campuran"):** Cutlass & Slash Dash + tanda pemain / kawan terluka terpasang, **menunggu penilaian user** (suara juga). Senjata lain menyusul dengan mengisi `Effects.Feel`. [[Combat_Feel_Rules]] 2.2.
- **Kapal musuh:** 3 faksi × d1–d4 (1–4 tiang) bermodel & terpasang, ukuran sama. **d2–d4 diperbesar & dilebarkan (60 × 26, 80 × 35, 104 × 46; 2026-12-31), menunggu penilaian user** ([[World_and_Enemies]] 4.3).
- **Kapal pemain kedua (Wavebreaker berkabin) terpasang di Main Game (2026-12-31), menunggu penilaian user:** `F2` → `SHIP` → `Use Wavebreaker`. 3 pemain, 4 meriam, 1 tiang + **side sail** (stat layar × 1,5). Belum bisa dibeli / dipilih di Lobby. Dek bawah ditunda user (`Bilge Test Ship`). [[Ship_and_Fortress]] 1.1–1.3.
- **Meriam level 1 rev 2** (±1,4x lebih besar, 2026-12-31) terpasang di kedua place, teruji tembak di Main Game, menunggu penilaian user.
- **Komponen kapal (Sail, Cannon, Helm, Figurehead) & gaya semi-realistis (2026-12-31):** patokan baku = semi-realistis (*Sea of Thieves* → sedikit lebih realistis seperti *Arcane Odyssey*, anti-kartun; [[World_Art_Rules]] 1.2, [[Combat_Feel_Rules]] 4.9). **Tier Bridging (Ironbound, Naval Brass, Gilded; Sail, Cannon, Helm + VFX & bola meriam `r = 1.2`, tanpa Figurehead) terpasang di Main Game (2026-12-31), menunggu penilaian user:** `F2` → `SHIP` → `Ironbound (B1)` / `Naval Brass (B2)` / `Gilded (B3)`; logam dibuat matte/sikat sesuai catatan user, plus lampu L3 pada tembakan bawaan (`Config/CannonVfxConfig`, [[Ref_Ship_Bridging]], [[Ref_Cannon_VFX]]). **10 set tematik:** tema dikunci tanpa sketch ulang, wajib di-tailor semi-realistis saat modelling ([[Ref_Ship_Sets]]); **Marlin rev 4 semi-realistis + VFX meriam terpasang** (`F2` → `SHIP` → `Marlin Set`), **disetujui user**; **Livery Marlin terpasang di kedua kapal, menunggu penilaian user**. 9 set berikutnya mencontoh Marlin (model, VFX, Livery). **VFX Meriam:** peluru wajib tetap bola (`r = 1.2`), ledakan & trail realistis tidak lebay. [[Ship_Components_and_Tools]] 5.0–5.2.
- **Livery (cat, motif, ornamen lambung; user 2026-12-31):** tampilan saja, terbuka dengan mengoleksi satu set (kode koleksi belum). 3 Bridging rev 2 terpasang di Main Game, ikut tombol set (`F2` → `SHIP`), **lolos tes di Play, menunggu penilaian user**. Perlu Save Place. **Hull baru = buat semua Livery-nya; Livery baru = buat untuk semua Hull** ([[Ref_Ship_Livery]] 3).
- **Tangga tali kapal = tombol `E`, langsung ke dek** (user 2026-12-31), terpasang di Main Game, menunggu penilaian user.
- **Captain's Wheel, armada, & tabrakan kapal (menunggu penilaian user):** tahan `C` di kapal → `Sail to Mark` / `Combat`; sekutu lewat panel DEV `FLEET & ORDERS`. Semua kapal bertabrakan fisik & rusak lokal; AI memakai penghindar prediktif. [[Ship_and_Fortress]] 7.
- **AI combat berkelompok berbasis skor jalan (2026-12-29)** untuk musuh, Crew AI, & guard, **menunggu penilaian user**. Melee: kepung 3 arah, paralel tanpa giliran, sergapan blindspot, mengitari acak. **Musuh ranged kini menembak** (jatah terpisah 2/3/3/4, jaga jarak menurut senjata, kilat peringatan, peluru bisa dihindari, popor bila didekati). Bobot: `Balancing/EnemyTactics`; senjata: `Balancing/Enemies`. Coba: `Enemy Gallery` (+ `Crew AI Beside You`), `COMBAT` → `Show AI States`, `FORTRESS` → `Add Test Guards` + `Beach Raid`. [[Dynamic_Algorithms]] 4.23.
- **Peti tidak bisa ditumpuk + bayangan titik jatuh hijau / merah** (2026-12-31) terpasang, menunggu penilaian user. Coba: `F2` → beri Treasure.
- **Minimap zoom dekat otomatis di pulau** (2026-12-31) terpasang, menunggu penilaian user. Angka: `GameHudConfig.Minimap.Land`.
- **Membuang tool:** seret keluar dari Hotbar (`Ui/DragOut`); tool bawaan tidak bisa dibuang. HP belum dites.
- **UI Main Game rev 2 & Sea Chart layar penuh terpasang, menunggu penilaian user:** kertas bertepi terbakar & kayu tua tanpa emas, ikon tool = render 3D ber-aura tier. Cubit layar HP belum dites.
- **Main Game jalan (greybox):** kapal & ombak, peta hex, kabut, Beacon, resource, Treasure, Merchant & Gold, combat, Aggressive Wave, HP, revive, bangunan & gerbang Fortress, Crew AI tahap 1, panel DEV. **Belum ada:** Final Siege & boss, kembali ke Lobby, Blacksmith, Shipwright, event laut.
- **Tenda Blacksmith & Shipwright** (low poly, disetujui user) terpasang di pojok miring Fortress, menunggu penilaian user di Play; NPC & panelnya belum ada. [[System_Notes]] "Tenda Blacksmith".
- **Lobby jalan:** dunia 3D, dermaga, Play Menu + teleport, HUD, Shop 3D. **Belum ada:** NPC, leaderboard (`LB-17`), Training Dummy (`LB-18`), teleport `LB-19`, pembelian.
- **Perlu Save Place oleh user:** Lobby (pantai & celah bukit timur, UI baru, meriam baru) dan Main Game (UI baru, busur silang Skeleton, model Cutlass, Flintlock, & Boarding Axe, meriam baru + part `Bore`, tenda Fortress, kapal Wavebreaker, 9 kapal musuh d2–d4 baru, set Marlin rev 4 + bola meriam & Livery-nya, 3 tingkat Bridging + bola meriam & VFX).
- **Jangan:** isi lagi Terrain Water (BUG-006), buat lagi panel SIM, pasang Arcane Staff ke Main Game, buat sistem menyelinap, tandai Multiplayer Scaling selesai tanpa persetujuan user, atau menimpa properti `SurfaceAppearance` setelah impor `.glb` (memicu baking `TexturePack` / BUG-012).
- **Referensi wajib dilihat langsung** sebelum membuat apa pun. `References/Images/` sudah bisa dibuka (2026-12-30).

## 3. Kerjakan Berikutnya
> Lapor prompt yang diperjelas + pendekatan, lalu tunggu persetujuan (`AGENTS.md` bagian 2). Rincian & antrian lengkap: [[System_Notes]] 7.2.

- **AI combat:** penilaian user di Play → setel `Balancing/EnemyTactics` & `Balancing/Enemies`. Pemain yang diam di Easy tumbang ±6,6 dtk (3 melee) atau ±4,6 dtk (3 melee + 3 penembak), jadi kesulitan pulau perlu dinilai ulang. Belum ada: suara tembakan.
- **Floodgate Valley:** penilaian user di Play → model mulut terowongan, rantai pintu, & Gate Cog (`GM-31`).
1. **Quest Tipe 1–3:** penilaian user di Play (kesulitan, rute, tempo; belum diuji dengan bertarung sungguhan) → revisi angka di `Balancing/Quests`. **Tanya user:** hadiah kapal Abandoned Harbor (sekarang sementara). Sisa: suara, senjata hadiah khusus, 2+ pemain.
- **Captain's Wheel:** UI final terpasang, menunggu penilaian user. Sekutu hanya diperbaiki di dermaga Fort dengan Gold (tiang `Fleet Repair`). Kapten didapat dari cerita atau Class tertentu, tidak dijual (user 2026-12-28).
- **Kertas UI bernoda halus** terpasang di Lobby & Main Game, menunggu penilaian user. Kepekatan = `ImageTransparency` objek `Stain` ([[Asset_Pipeline]]).
- **UI Main Game:** penilaian user di Play (PC & HP sungguhan) → revisi di Studio **dan** `code/assets/ui/builders/GameHud.luau`. Cara kerjanya: [[System_Notes]] (cari "UI final Main Game").
- **Chained Island:** user menilai ketiga model (`F2` → `CHAINED ISLAND`; Havenbrook: tombol `Ruined / Rebuilt`) → revisi → script `SC-20`–`SC-27` ([[Distress_Signal]] 5). Dasar kapal sekutu (`SC-23`) sudah ada di `FleetService`.
2. **Musuh, berikutnya:** penilaian user atas animasi ketiga faksi, lalu serangan khusus d3 & d4, suara tembakan. Kirim pendekatan dulu.
3. **Penilaian user atas Sailor's Rest rev 3 & Smuggler's Den rev 2** (`F2`). **Juga rev 3 Shipbreaker Yard & Lighthouse Point**, lalu hapus versi lamanya (`*OldPlan`, `_Old`).
4. **Kapal musuh:** model ketiga faksi disetujui user. Belum: awak kapal bertarung, Drowned muncul dari bawah air. 
5. **Abandoned Harbor:** penilaian user di Play (`F2` → pulau `Abandoned Harbor`), tes HP. **Raider Outpost** sesuai penilaian user.
6. **Sisa tahap 2 Fortress (disetujui):** guard menambal, menolong, & menduduki meriam; pendaratan musuh saat wave.
- **INGATKAN USER saat membahas tools:** lanjutkan perombakan tier senjata.
- **Bug terbuka:** musuh naik ke kantong loot (BUG-013); klip baru pernah sekali tidak tergambar (BUG-014). [[Bugs]]
- **Belum dites:** HP & gamepad, 2+ pemain, simpan data & teleport live, mode selain Easy.

## 4. Cara Kerja Praktis
- **Rojo (dari `code/`):** Lobby `rojo serve lobby.project.json --port 34872`; Main Game `rojo serve game.project.json --port 34873`. Lint: `stylua src`, `selene src`.
- **Studio:** Lobby `98497258283953`, Main Game `119005176932345`, universe `9933626870`, creator `4997513896`. Main Game belum terbuka (jangan buka place yang sama dua kali, jendela pertama terputus): jalankan `RobloxStudioBeta.exe -task EditPlace -placeId <id> -universeId 9933626870`.
- **Awas (2026-12-30):** Studio Main Game berisi Dual Dagger & Blunderbuss dari sesi lain yang belum ada di `main`. Jangan Accept Rojo dari `main` (tertimpa); pasang skrip yang berubah saja sampai branch-nya digabung.
- **Menyambung Rojo:** di `PluginGuiService`, set `Enabled = true` pada widget `Rojo 7.7.0` (bukan 7.7.1), klik Connect lewat `plugin_gui_id`, cek daftar perubahan, lalu Accept. Jendela Accept bisa punya id sendiri (`list_plugin_guis`). Setelah itu cocokkan jumlah & panjang skrip dengan repo.
- **Blender:** `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe --background --python ...` (1 unit = 1 stud). Aturan ekspor: [[Asset_Pipeline]] D.
- **Menguji:** pakai panel DEV (Remote `DevAction`); **`Full Resource`, `God Mode`, & `No Cooldown` menyala sejak awal** (user 2026-12-30, `DevConfig.OnByDefault`), matikan dulu saat menguji damage ke pemain, cooldown, atau biaya; mencoba banyak tool: nyalakan `Unlimited Slots`, jangan menulis skrip sementara. Tes 2 pemain: [[System_Notes]] 5.

## 5. Jebakan Paling Sering
- Studio sedang Play: user mungkin sedang bermain. Minta izin sebelum menghentikannya. Rojo hanya menyinkronkan saat mode Edit.
- Pindahkan karakter dari **Server**, bukan Client (Server Authority). Lepas `SeatWeld` dulu bila sedang duduk.
- Semua tombol aksi benda = `E` (user, 2026-12-23), jangan beri tombol sendiri; `PromptFocusController` memilih yang terdekat ([[System_Notes]] "Tombol aksi").
- Dunia 3D gelap saat dipotret = jendela Studio diminimalkan, bukan bug.
- Attribute teks maksimal 50 huruf.
- Jangan menyentuh `StarterGui` Lobby lewat kode; ingatkan user **Save Place** setelah edit Studio.
- Jebakan lain (fisika, kabut, UI, audio, impor, teleport): [[System_Notes]] 5.
