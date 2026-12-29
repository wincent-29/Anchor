# Session Brief — Tour Guide untuk Agen Berikutnya

> **Ditulis ulang:** 2026-12-29. Dimuat di setiap sesi, jadi **maksimal ±6 KB**. Detail sistem & jebakan: [[System_Notes]] (cari, jangan baca utuh). Modul siap pakai: [[Code_Map]]. Riwayat: [[Changelog]].

## 1. Game Ini Apa
Game Roblox multiplayer *survival-adventure* bajak laut: satu kru berlayar dengan satu kapal menaklukkan lautan hexagonal berlapis sambil mempertahankan Fortress sampai **Final Siege**. Arsitektur **2-Place**: **Lobby** (16 pemain) → **Main Game** (private server per kru). Indeks GDD: [[00_Start_Here]].

## 2. Posisi Sekarang
> Ringkasan. Rincian, angka, dan keputusan user per bidang: [[System_Notes]] 7.1 (cari nama bidangnya, **wajib dibaca sebelum mengerjakan bidang itu**).

- **Musuh:** The Fog (Skeleton, Drowned) = musuh utama, Raiders (Pirate) = perampok. 3 fase: model → algoritma → animasi. **Model fase 1 ketiga faksi disetujui user (2026-12-26) & terpasang di Main Game:** Pirate rev 5 & Drowned rev 2 (blocky *Arcane Odyssey*), Skeleton rev 1. Yang ranged belum menembak / melempar. **Animasi ketujuh Skeleton + mayat The Fog larut jadi kabut terpasang (2026-12-28), menunggu penilaian user di Play**; cara mengubahnya: [[System_Notes]] "Animasi musuh". Drowned & Pirate belum beranimasi; cara mayat Raider menghilang menyusul. Lihat: `F2` → `ENEMIES` → `Enemy Gallery`. [[World_and_Enemies]] 4.2.
- **Pulau:** 6 Tipe 1 bermodel; Tipe 2: Shipbreaker Yard rev 3, Lighthouse Point rev 3, Raider Outpost rev 5; **Abandoned Harbor rev 1 terpasang** (jangan dipangkas tanpa diminta). **Sailor's Rest rev 3 & Smuggler's Den rev 2 terpasang.** **Semuanya menunggu penilaian user.** Corsair's Hollow = referensi, hanya di showcase. **Quest semua pulau Tipe 1–3 jalan (2026-12-28)** dari berlayar sampai Beacon & side quest, menunggu penilaian user: `F2` → `ISLAND QUESTS`, pilih pulau, `Finish Step` untuk melompati langkah. **Chained Island `DistressSignal`: Signal Cove, Havenbrook (dua wujud), & Redtide Hold bermodel rev 1 & terpasang (2026-12-28)**, muncul di peta, menunggu penilaian user; quest belum ada kodenya: [[Distress_Signal]]. **Pohon semua pulau & Fortress kini 1x–2,3x (2026-12-27), menunggu penilaian user.** Aturan: [[Island_SOP]] (gaya Lobby, pantai pasir, tanpa depan & belakang, undakan alami, tanjakan berbentuk bukit, Tipe 2 tanpa kemewahan). Quest: [[Island_Quests]], alatnya [[Code_Map]].
- **Senjata & animasi:** tool batch 1 (5 senjata) terpasang, menunggu penilaian user; 20 tool sisanya ditahan. **Boarding Axe baru: gambar pose menunggu persetujuan user**, belum di game. 7 skill masih jongkok, tunggu keputusan user. Mulai dari [[Animation_VFX_SFX_Workflow]] 0 & [[Combat_Feel_Rules]]: serangan selalu tegak, senjata berat dua tangan, badan memimpin, lengan/kaki boleh lepas.
- **Kapal musuh:** 3 faksi × d1–d4 (1–4 tiang) bermodel & terpasang, ukuran sama ([[World_and_Enemies]] 4.3).
- **Captain's Wheel, armada, & tabrakan kapal (menunggu penilaian user):** tahan `C` di kapal → `Sail to Mark` / `Combat`; sekutu lewat panel DEV `FLEET & ORDERS`. Semua kapal (pemain, sekutu, musuh) kini bertabrakan fisik (`ShipHullCollision` + `ShipCollisionService`), rusak/berlubang lokal sesuai kecepatan benturan (AI tanpa DOT, sekutu di-heal pakai Gold di dermaga), dan AI + autopilot memakai penghindar tabrakan prediktif (`ShipBrain`). [[Ship_and_Fortress]] 7.
- **AI combat berkelompok berbasis skor jalan (2026-12-29)** untuk musuh, Crew AI, & guard Fortress. **Revisi user terpasang:** kepung 3 arah, pukul paralel tanpa giliran, sergapan blindspot, mengitari acak per individu; **menunggu penilaian user**. Bobot: `SquadConfig`; coba di `Enemy Gallery` (+ `Crew AI Beside You`); lihat: `F2` → `COMBAT` → `Show AI States`; guard uji: `FORTRESS` → `Add Test Guards` + `Beach Raid`. [[Dynamic_Algorithms]] 4.23.
- **UI Main Game rev 2 terpasang di `StarterGui` (2026-12-28), menunggu penilaian user:** kertas bertepi terbakar & kayu tua tanpa bingkai emas (opsi A pilihan user), ikon tool = render model 3D ber-aura tier, koin datar bersegi. Ikon lain siluet, dan **Sea Chart layar penuh bisa di-zoom sampai detail pulau** (menunggu penilaian user; cubit layar HP belum dites).
- **Main Game jalan (greybox):** kapal & ombak, peta hex, kabut, Beacon, resource, Treasure, Merchant & Gold, combat, Aggressive Wave, HP, revive, bangunan & gerbang Fortress, Crew AI tahap 1, panel DEV. **Belum ada:** Final Siege & boss, kembali ke Lobby, Blacksmith, Shipwright, event laut.
- **Lobby jalan:** dunia 3D, dermaga, Play Menu + teleport, HUD, Shop 3D. **Belum ada:** NPC, leaderboard (`LB-17`), Training Dummy (`LB-18`), teleport `LB-19`, pembelian.
- **Perlu Save Place oleh user:** Lobby (pantai & celah bukit timur), juga UI baru tanpa bingkai emas di Lobby **dan** Main Game (2026-12-28).
- **Jangan:** isi lagi Terrain Water (BUG-006), buat lagi panel SIM, pasang Arcane Staff ke Main Game, buat sistem menyelinap, tandai Multiplayer Scaling selesai tanpa persetujuan user, atau menimpa properti `SurfaceAppearance` setelah impor `.glb` (memicu baking `TexturePack` / BUG-012).
- **Referensi wajib dilihat langsung** sebelum membuat apa pun. `References/Images/` masih ditolak izin `.claude/settings.json`: beri tahu user, jangan cari jalan lain.

## 3. Kerjakan Berikutnya
> Lapor prompt yang diperjelas + pendekatan, lalu tunggu persetujuan (`AGENTS.md` bagian 2). Rincian & antrian lengkap: [[System_Notes]] 7.2.

- **AI combat:** penilaian user di Play → setel `SquadConfig`. Pemain kini dipukul 3 musuh paralel (diam = tumbang ±6,6 dtk di Easy), jadi kesulitan quest pulau perlu dinilai ulang.
1. **Quest Tipe 1–3:** penilaian user di Play (kesulitan, rute, tempo; belum diuji dengan bertarung sungguhan) → revisi angka di `Config/IslandQuests/*` (tiga misi Tipe 2: `Missions`). **Tanya user:** hadiah kapal Abandoned Harbor (sekarang sementara). Sisa: suara, senjata hadiah khusus, 2+ pemain.
- **Captain's Wheel:** UI final terpasang, menunggu penilaian user. Sekutu hanya diperbaiki di dermaga Fort dengan Gold (tiang `Fleet Repair`). Kapten didapat dari cerita atau Class tertentu, tidak dijual (user 2026-12-28).
- **Kertas UI bernoda halus** terpasang di Lobby & Main Game, menunggu penilaian user. Kepekatan = `ImageTransparency` objek `Stain` ([[Asset_Pipeline]]).
- **UI Main Game:** penilaian user di Play (PC & HP sungguhan) → revisi di Studio **dan** `code/assets/ui/builders/GameHud.luau`. Cara kerjanya: [[System_Notes]] (cari "UI final Main Game").
- **Chained Island:** user menilai ketiga model (`F2` → `CHAINED ISLAND`; Havenbrook: tombol `Ruined / Rebuilt`) → revisi → script `SC-20`–`SC-27` ([[Distress_Signal]] 5). Dasar kapal sekutu (`SC-23`) sudah ada di `FleetService`.
2. **Fase 2 ketiga spesies musuh (model fase 1 sudah disetujui):** tembakan & lemparan harpun, serangan khusus d3 & d4, jarak & tempo per tingkat. Kirim pendekatan dulu. Lalu fase 3 (animasi) dan penempatan di pulau.
3. **Penilaian user atas Sailor's Rest rev 3 & Smuggler's Den rev 2** (`F2`). **Juga rev 3 Shipbreaker Yard & Lighthouse Point**, lalu hapus versi lamanya (`*OldPlan`, `_Old`).
4. **Kapal musuh:** model ketiga faksi disetujui user. Belum: awak kapal bertarung, Drowned muncul dari bawah air. Gambar user `ref_kapal*` & `ref_image(4)` belum dilihat (izin) & belum di-commit.
5. **Abandoned Harbor:** penilaian user di Play (`F2` → pulau `Abandoned Harbor`), tes HP. **Raider Outpost** sesuai penilaian user.
6. **Sisa tahap 2 Fortress (disetujui):** guard menambal, menolong, & menduduki meriam; pendaratan musuh saat wave.
- **INGATKAN USER saat membahas tools:** lanjutkan perombakan tier senjata.
- **Bug terbuka:** musuh naik ke kantong loot ([[Bugs]] BUG-013).
- **Belum dites:** HP & gamepad, 2+ pemain, simpan data & teleport live, mode selain Easy.

## 4. Cara Kerja Praktis
- **Rojo (dari `code/`):** Lobby `rojo serve lobby.project.json --port 34872`; Main Game `rojo serve game.project.json --port 34873`. Lint: `stylua src`, `selene src`.
- **Studio:** Lobby `98497258283953`, Main Game `119005176932345`, universe `9933626870`, creator `4997513896`. Buka Main Game di jendela kedua: jalankan `RobloxStudioBeta.exe -task EditPlace -placeId <id> -universeId 9933626870`.
- **Menyambung Rojo:** di `PluginGuiService`, set `Enabled = true` pada widget `Rojo 7.7.0` (bukan 7.7.1), klik Connect lewat `plugin_gui_id`, cek daftar perubahan, lalu Accept. Jendela Accept bisa punya id sendiri (`list_plugin_guis`). Setelah itu cocokkan jumlah & panjang skrip dengan repo.
- **Blender:** `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe --background --python ...` (1 unit = 1 stud). Aturan ekspor: [[Asset_Pipeline]] D.
- **Menguji:** pakai panel DEV (Remote `DevAction`); mencoba banyak tool: nyalakan `Unlimited Slots`, jangan menulis skrip sementara. Tes 2 pemain: [[System_Notes]] 5.

## 5. Jebakan Paling Sering
- Studio sedang Play: user mungkin sedang bermain. Minta izin sebelum menghentikannya. Rojo hanya menyinkronkan saat mode Edit.
- Pindahkan karakter dari **Server**, bukan Client (Server Authority). Lepas `SeatWeld` dulu bila sedang duduk.
- Semua tombol aksi benda = `E` (user, 2026-12-23), jangan beri tombol sendiri; `PromptFocusController` memilih yang terdekat ([[System_Notes]] "Tombol aksi").
- Dunia 3D gelap saat dipotret = jendela Studio diminimalkan, bukan bug.
- Attribute teks maksimal 50 huruf.
- Jangan menyentuh `StarterGui` Lobby lewat kode; ingatkan user **Save Place** setelah edit Studio.
- Jebakan lain (fisika, kabut, UI, audio, impor, teleport): [[System_Notes]] 5.
