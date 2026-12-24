# Session Brief — Tour Guide untuk Agen Berikutnya

> **Ditulis ulang:** 2026-12-24. Dimuat di setiap sesi, jadi **maksimal ±6 KB**. Detail sistem & jebakan: [[System_Notes]] (cari, jangan baca utuh). Modul siap pakai: [[Code_Map]]. Riwayat: [[Changelog]].

## 1. Game Ini Apa
Game Roblox multiplayer *survival-adventure* bajak laut: satu kru berlayar dengan satu kapal menaklukkan lautan hexagonal berlapis sambil mempertahankan Fortress sampai **Final Siege**. Arsitektur **2-Place**: **Lobby** (16 pemain) → **Main Game** (private server per kru). Indeks GDD: [[00_Start_Here]].

## 2. Posisi Sekarang
- **Pulau:** peluang tipe 50/30/20 dan 1 Chained Island per peta (`LostConvoy`) sudah jalan greybox. Daftar, tema, isi, & musuh: [[World_and_Enemies]] 2. Aturan & langkah: [[Island_SOP]] (gaya Lobby, pantai = hamparan pasir, tanpa dermaga khusus kapal, **tanpa depan & belakang**, batu alami, hemat waktu 4.1). Pulau tanpa vegetasi dihindari dulu.
- **6 pulau Tipe 1 bermodel & terpasang** (`F2` → `ISLAND SHOWCASE`), dites di Play 1 pemain, **menunggu penilaian user dan Save Place**: Three Palms, Mossy Hollow, Misty Pines, Amber Meadow, Old Campsite, Verdant Gorge. Belum ada kodenya: misi, guard, Skeleton bangkit dari akar, kabut per pulau, jumlah galian baru. Jumlah musuh baru: cek `IslandContentConfig.Islands`.
- **Tiap tema punya set tanaman sendiri** ([[World_Art_Rules]] 4; cetakan `Assets.ThemePlants`), gambarnya dikirim ke user dulu. **Set Bog (`BogPlants`) sudah dibuat, gambarnya menunggu persetujuan user, belum diunggah:** untuk Sunken Ruins, sekaligus menggantikan `MistForest` di Mossy Hollow (langkah pasang: [[Changelog]]).
- **Tema belum dipilih:** Prison Rock, Pirate King's Tomb, Wreck Shoals, Salvage Camp.
- **Pulau Tipe 2 ke atas (2026-12-24):** riset arena selesai, aturan & kartu alur di [[Island_SOP]] 6. **3 misi Beacon Tipe 2 (user): Broken Monolith, Missing Gem, Flame Carrier; 1 misi = 2 pulau, tema dari Tipe 1.** Pembagian & musuh misi dari kabut (draft): [[World_and_Enemies]] 2. **Shipbreaker Yard (Broken Monolith) sudah berupa layout polos** 280 × 240 (±3x luas Tipe 1, permintaan user), menunggu user berjalan & menilai; jumlah & jenis musuhnya ditentukan user setelah musuhnya jadi. Lima pulau lain belum dimulai. **Tidak ada sistem menyelinap** (user).
- **Musuh (keputusan user, 2026-12-23):** The Fog (Skeleton, Drowned) = musuh utama, Raiders (Pirate) = perampok; 3 spesies × 3 subspesies × 2 role, kapal Sloop/Brigantine/Galleon untuk semua faksi, satu faksi per pulau. Monster ditunda sampai setelah rilis. Rincian: [[World_and_Enemies]] 4. **Greybox melee** (user): `Skeleton` putih, `Pirate` merah, `Drowned` hijau. Subspesies sedang: `Marauder`, `BarnacledDrowned`. User menyebut tingkat musuh **d1 / d2 / d3** = mudah / sedang / sulit. Belum ada: ranged, subspesies lain, kapal lain; `LayerHealth` dihapus bersamaan dengan subspesies. **Dilanjutkan di sesi lain**, mulai dari Skeleton; user tidak mau formulir rinci, jadi agen mengusulkan isinya dan user tinggal menyetujui.
- **Animasi: mulai dari [[Animation_VFX_SFX_Workflow]] bagian 0** (2026-12-23, kesimpulan semua revisi user): 3 titik cek (kartu gerak → gambar pose → hasil jadi), daftar "pasti ditolak", syarat sebelum lapor. Tujuannya tidak monoton & terbaca, bukan mulus. **Semua serangan tegak, termasuk skill.** Patokan: Cutlass Slash Dash & Captain's Greatsword. Serangan biasa per **archetype** (8 kelompok, [[Ship_Components_and_Tools]] 6.3; kode: `ArchetypesConfig`; skrip: `source/weapons.py`), skill unik per senjata; Boarding Pike & Dual Dagger dikecualikan. Klip versi lama hapus hanya bila user setuju.
- **Aturan baru (user, 2026-12-24): badan memimpin, senjata mengikuti & lengan/kaki boleh lepas** ([[Combat_Feel_Rules]] 2.13). **Boarding Axe** dibuat ulang (`Idle_v8`, `Swing1_v8`, `Swing2_v8`, `Swing3_v9`, `CleaveDown_v8`): **gambar pose menunggu persetujuan user, belum terpasang di game**. Sesudah disetujui: bersihkan cacat di sela pukulan, jalan/sprint/udara, `GripTracks`, unggah, Config, tes Play. `AttackStepSimulation` perlu dicek dengan pangkal kaki yang bergeser. Senjata lain menyusul satu per satu.
- **7 skill terpasang masih jongkok** (gagal `pose_check` "tumpu"): Cleave Down, Charge Forth, Powder Kick, Lion Leap, Sweep, Crosscut Vault, Pounce. Belum diperbaiki, tunggu keputusan user.
- **Referensi wajib dilihat langsung** sebelum membuat apa pun (user, 2026-12-22): catatan `Ref_*` senjatanya, [[Ref_VFX_13_Layers]] (VFX bervolume), [[Ref_AI_Knight_Combat]] (AI & efek pukulan). Video + lembar frame hanya ada di PC user (`References/Videos/`, repo publik). `References/Images/` masih ditolak izin `.claude/settings.json` sampai user membukanya. **Elden Ring & Nightreign bukan acuan lagi** (user, 2026-12-23); aturan & angkanya tetap sebagai patokan kita.
- **AI combat berkelompok** (giliran, mundur, menutup teman; musuh + Crew AI + guard) dirancang di [[Entities_and_AI]] 3.1 & [[Dynamic_Algorithms]] 4.23. **Belum ada kodenya.** *(AI)* Sebaiknya dibuat sebelum guard; tunggu keputusan user.
- **Tool batch 1 terpasang** (Boarding Axe, Boarding Pike, Dual Dagger, Captain's Greatsword, Blunderbuss), **semua serangannya dibuat ulang (2026-12-23)** di **panggung Blender** ([[Animation_VFX_SFX_Workflow]] 2.2) dengan **kuda-kuda tegak; bergerak = langkah kecil & pelan, laju 24%** (`AttackStepSimulation`) ([[Combat_Feel_Rules]] 2.10), terpasang di Main Game, **menunggu penilaian user** ([[Ref_Expectation_Slash]]). **Greatsword `v8`**: satu pose santai, dua tangan, bilah rebah di bahu & **lurus ke belakang** (maks 15° dari atas; sebelum lapor pose wajib lihat `pose_views.py`); hantamannya `v9` tegak lurus, sudah dites di Play, menunggu penilaian user; hantaman kapak (`v8`/`v7`) juga sudah tegak lurus & dites di Play, menunggu penilaian user ([[Ref_Greatsword_Carry]]); senjata berat **selalu** dua tangan, jangan diusulkan lagi satu tangan. Pose diam dagger dibuat ulang 2026-12-23 (serangan `_v7`); kapak, tombak, senapan masih `v5`, belum diriset seperti greatsword. **20 tool sisanya ditahan** sampai disetujui. Render Blender: **maks 2 sekaligus** (user 2026-12-24).
- **Satu tombol `E` untuk semua aksi benda + jarak lebih kecil (2026-12-23):** terpasang & dites di Play 1 pemain, menunggu penilaian user (jarak: `ActivationDistance` di Config tiap benda).
- **Jalan & sprint Main Game dibuat ulang (2026-12-23, user menilai versi lama 2/10)**, 5 tool + tangan kosong: sudah dites di Play, menunggu penilaian user ([[Combat_Feel_Rules]] 2.11).
- **Shiftlock senjata (2026-12-23):** melee otomatis, senjata api saat membidik (klik kanan / `Aim` / `L1`): [[Combat_Feel_Rules]] 2.9, angka `AimConfig`. Layar baru yang butuh kursor wajib `Cursor.hold`.
- Tools fantasi sejak Mode Easy ([[Systems_and_UX]] 1.1) & aturan baku animasi, VFX, SFX ([[Combat_Feel_Rules]]): **tools fantasi belum ada kodenya**. Pola kode wajib (`ActionServer`, `Interaction`, `Safe`, `WalkSpeed`, `OnMember`): [[Code_Map]].
- **Dasar laut & pesisir** terpasang di Main Game ([[System_Notes]] "Dasar laut & pesisir"), dan **Terrain Water Roblox dihapus di kedua place** (BUG-006; jangan diisi lagi). Menunggu penilaian user; Main Game perlu **Save Place** (`IslandFoot` rev 3).
- **Arcane Staff** hanya di Magic Lab (`src/magiclab`, `magiclab.project.json`), jangan dipasang ke Main Game. Resep: [[Animation_VFX_SFX_Workflow]] 9.
- **Cutlass + Slash Dash** (tombol `R`) = senjata bawaan T1; di pulau mulai T2. **Shovel hanya menggali.**
- Fortress mulai **terbengkalai** dan berganti ke versi bersih saat Beacon-nya menyala ([[System_Notes]] "Fortress terbengkalai"). Menunggu penilaian user.
- **Monolith Beacon** terpasang ([[System_Notes]] "Beacon / monolith").
- Semua model wajib lolos `source/zfight.py` ([[World_Art_Rules]] 1.1); model Lobby & kapal belum diperiksa. **Fortress & Three Palms digeser user di `Workspace.Design` Main Game dan langsung terpakai saat Play** (2026-12-24, place `design` tidak dipakai lagi); bila user bilang **"sync"** atau agen mau mengubah `Config/Plans`, ikuti [[Rojo_and_MCP_Workflow]] 5. Meriam, Merchant, dan tiang bangunan masih greybox.
- **Border Lobby & kapal** terpasang ([[System_Notes]] 1), menunggu penilaian user. Tambalan celah bukit timur hanya ada di Studio: user perlu **Save Place**.
- **Lobby, sudah jalan:** pulau & bangunan 3D, dermaga 16 slip, Play Menu + Staging + teleport ke Main Game, HUD, Shop 3D tab Ship (pembelian belum ada), Sprint.
- **Lobby, belum ada:** NPC, data leaderboard & patung (`LB-17`), Training Dummy (`LB-18`), teleport `My Ship`/`Main Hub` (`LB-19`), pembelian di Shop.
- **Main Game, sudah jalan (greybox):** kapal & ombak, peta hex, Beacon (model final), kabut, resource & panel slot, Treasure, isi pulau, Merchant & Gold, combat (meriam, hull, senjata, musuh), Aggressive Wave, HP, bangunan & gerbang Fortress ([[Ship_and_Fortress]] 5.3–5.4), tumbang & revive, Ship Crew AI tahap 1, skala kru, mode aktivitas, panel DEV (`F2`). Panel SIM sudah dihapus (keputusan user), jangan dibuat lagi.
- **Main Game, belum ada:** Final Siege & boss (kondisi menang/kalah), kembali ke Lobby, guard Fortress, Blacksmith, Shipwright, misi Beacon, event laut, Black Pearl Chest, sinematik layer terbuka, sisa Crew AI ([[Dynamic_Algorithms]] 4.7).
- **Multiplayer Scaling** jangan ditandai selesai tanpa persetujuan user.

## 3. Kerjakan Berikutnya
> Lapor prompt yang diperjelas + pendekatan, lalu tunggu persetujuan (`AGENTS.md` bagian 2).

- **SESI BERIKUTNYA: kapal** (user 2026-12-24). Lingkupnya belum dirinci: tanyakan dulu. Ada gambar baru dari user di `References/Images/` (`ref_kapal*`), belum di-commit, belum dilihat agen, dan belum punya catatan `Ref_*`.
- **Pulau, sesudah kapal:** pasang set Bog sesudah disetujui & ganti tanaman Mossy Hollow, lalu Shipbreaker Yard sesuai penilaian user: greybox misi Broken Monolith (titik `FogSpawn` & `Guard` sudah ada) → model. Sesudahnya Raider Outpost.
- **INGATKAN USER saat mulai membahas tools:** lanjutkan perombakan tier senjata. Legendary (T3) sudah dihapus dari undian pulau biasa di kode (`IslandContentConfig.ToolDrops`, `ToolRoller`), **belum dites di Play**; hadiah legendary dari quest Tipe 3 belum ada kodenya.
- **Sesudah itu: tahap 2 Fortress (disetujui):** guard + hive mind + efek Barracks ke guard + guard menduduki meriam + pendaratan musuh otomatis saat wave ([[Entities_and_AI]] 1.2). **Tahap 3:** menyelamatkan guard di pulau.
- **Cutlass & Shovel:** masih memakai jalan/sprint tangan kosong (belum ada pose memegang).
- **Keputusan user:** jarak kena tombak 12,5 vs ujungnya 9,4 stud.
- **Animasi, VFX, SFX, musuh organik masih coba-coba:** setiap selera user dicatat di Log Gaya. **Cutlass** belum punya model pedang & ayunan biasa (`GM-27`).
- **Usulan, tunggu persetujuan user:** `MeshPart` untuk VFX bervolume ([[Animation_VFX_SFX_Workflow]] 9.6); pasang kolam lampu efek (sudah ada) di meriam, pukulan kena, dan Slash Dash ([[Combat_Feel_Rules]] 8).
- Revisi model Fortress: [[System_Notes]] "Model Fortress". SFX gerbang belum ada.
- **Menunggu penilaian user** (rincian & file Config-nya di [[System_Notes]] 4): model Fortress, Shop 3D, kapal awal, laut, dunia Lobby, skala kru, kabut, combat, revive, Aggressive Wave, Crew AI, Cutlass, Arcane Staff, Beacon (suara), retakan.
- **Butuh user:** keputusan juri AI pendengar untuk SFX (OpenRouter, berbayar); tes teleport live 1–2 pemain; batas pemain Main Game 50 → 8 di Creator Dashboard; titik spawn pulau dari `SPAWN POINTS`; pilihan Mastery Cutlass; formulir skill Flintlock, component, dan Role ([[Content_Workflow]]).
- **Belum dites:** simpan data & teleport di server live setelah audit, 3+ pemain, HP & gamepad, mode selain Easy.
- **Antrian agen:** `LB-18`, UI Hall of Fame (Figma, Style C), NPC Lobby, `LobbyStation` & `LB-19`. Urutan yang disepakati: guard → Final Siege → layout polos pulau terpilih, mulai Tipe 1 (di `Workspace.Design`, [[Content_Workflow]] 2.4).
- **Desain siap, belum ada kode:** Blacksmith + Upgrade Material ([[Systems_and_UX]] 1.1), Shipwright Fortress ([[Ship_and_Fortress]] 5.1–5.2).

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
- Attribute teks maksimal 50 huruf.
- Jangan menyentuh `StarterGui` Lobby lewat kode; ingatkan user **Save Place** setelah edit Studio.
- Jebakan lain (fisika, kabut, UI, audio, impor, teleport): [[System_Notes]] 5.
