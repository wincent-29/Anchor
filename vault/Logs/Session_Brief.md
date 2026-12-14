# Session Brief — Tour Guide untuk Agen Berikutnya

> **Terakhir ditulis ulang:** 2026-12-14 (**skor pulang Aggressive Wave** memakai meter "menuju Fortress" yang terisi & turun pelan, belum di-publish. Sebelumnya: **Invite di Play Menu otomatis membuat kru**, belum di-publish. Sebelumnya: **Teleport Lobby → Main Game** tersambung, aman saat gagal, dan sudah di-publish; belum dites di server live. Sebelumnya: tumbang & revive, panel `SIM`, Aggressive Wave, HP Fortress; menunggu penilaian user. Lobby dianggap selesai oleh user). Aturan kerja tunggal ada di `AGENTS.md`. Riwayat: [[Changelog]] & [[Changelog_Archive]].

## 1. Game Ini Apa
Game Roblox multiplayer *survival-adventure* bajak laut: satu kru berlayar dengan satu kapal menaklukkan lautan hexagonal berlapis sambil mempertahankan Fortress sampai **Final Siege**. Arsitektur **2-Place**: **Lobby** (16 pemain: Crew Hall, Outpost Plaza, Fishbone Dock) → **Main Game** (private server per kru). Indeks GDD: [[00_Start_Here]].

## 2. Posisi Sekarang
- **Place 1 (Lobby):**
  - **Kode & UI:** `PlayerDataService` (profil v3), `CrewService` + Play Menu & bar Staging final (`StarterGui.PlayMenu`, kode `lobby/Client/PlayMenu/`: `State`, `Layout`, `*View`, `Text`), `PlotService` + `PlotShowcaseService` (jalan di 16 slip; papan `StatsGui` masih greybox), HUD Style C di `StarterGui` (`CurrencyHud` 2 kapsul + ikon 3D `Pearl`/`BlackPearl`, `InviteGroup` dengan caption benefit kru, `HudMotion` ringkas HP + hover kartu & tooltip adaptif, skrip Studio sudah ter-sync dengan `code/src/`).
  - **Dunia 3D:** `Workspace.Lobby.Island` (`Meshes` 13 mesh teras balok + `Colliders`; Crew Hall Y 18 → Plaza Y 9 → Quay Y 4, lebar quay 212, pantai timur/barat Y ±3), `Lobby.Ocean` (hanya pratinjau mode Edit, diganti `LobbyOceanController` saat Play) + Terrain Water renang, Lighting siang cerah (`ClockTime` 13.6), `HubSpawn`, `SpawnLocation` (−Z). Kolisi hanya di Part `Collider_*`.
  - **Fishbone Dock:** `Lobby.Docks.FishboneDock` = `ProceduralModel` (2 dermaga di X ±90, Z −76 s.d. −292, lantai Y 4). Ukuran diubah lewat Attribute `PlotWidth`, `FingerLength`, `PierWidth`, `PlotsPerSide`, `DockOffset`. Generator + modul: `ServerStorage.Assets.FishboneDockGenerator` (salinan repo `code/assets/generators/FishboneDock.luau`). Panggung tengah: `Lobby.Docks.HarbourPlatform` (lantai Y 13) berisi `ShipwrightPost`.
  - **Outpost Plaza (`LB-16`, `LB-17`):** `Lobby.Plaza` > `MysticPost` (X −46), `BlackMarketPost` (X 46), `HallOfFameEast`/`HallOfFameWest` (X ±54, Z 33). Tiap post punya Part `LobbyStation` + `NpcSpot`; papan punya `LeaderboardBoard1..2` (isi greybox) + `PodiumSpot1..3`. Skrip: `source/plaza_posts.py` + `parts.py`.
  - **Crew Hall (`LB-15`, `LB-09`):** `Lobby.CrewHall` > `Meshes`, `Colliders`, `Lights`, `Stations`, `HostMapTable`. Aula 64×40 + sayap 2 lantai dengan balkon (X −32..48, Z 91..140, lantai Y 20, loteng Y 34). Titik NPC: `RecruiterSpot`, `CrewSeats` (`FixedCrew1..6` tetap, `StockCrew1..3` high-tier bergilir, Tag `CrewSeat`). Part `LobbyStation` sudah ada; NPC dan kodenya belum. `SpawnLocation` di Z 78.
  - **Vegetasi & Batu PBR (`AO_*`):** 5 master prefab di `ReplicatedStorage.Assets.Nature` (`AO_CanopyTree` `87959916042294`, `AO_PalmTall` `107444829385642`, `AO_PalmTwin` `104812967692905`, `AO_TropicalBush` `74420958144966`, `AO_CoastalRock` `108321397360859` — ID tekstur & aturan variasi ukuran normal anti-repetisi `ScaleTo` di [[Asset_Pipeline]] D & [[World_Art_Rules]] 4) + **65 instance** tertata di `Workspace.Lobby.Nature` dengan ukuran bervariasi.
- **Teleport Lobby → Main Game:** `CrewService` (Set Sail) → `lobby/Server/Crew/Departure` (percobaan ulang & batas waktu, angka di `SessionConfig.Departure`) → `GameSessionService` (cek anggota, mode). Satu `SessionId` per kru, dipakai ulang saat menyusul. Belum ada jalan kembali ke Lobby dari Main Game.
- **Place 2 (Main Game):** Tahap 1 (kapal Server Authority + ombak Gerstner + renang permukaan) & Tahap 2 (Map Generator hex + Beacon + 4 tipe kabut) jalan greybox.
  - **Resource, panel slot, Treasure, & HUD (greybox):** 4 resource (Attribute `Bag_<Res>`), stok kru di `ReplicatedStorage.ShipStorage`, container di `World.Props`. Semua pemindahan item lewat satu aksi `Transfer` (Remote `InventoryAction`) dan satu panel (`InventoryPanelController` + `Ui/SlotGrid`); jenis resource tidak boleh bocor ke pemain. Shovel Tier 1 bawaan, 1 peta per pulau → 1–3 X → galian → **Treasure fisik** (`TreasureItemService`) → milik kru selama dipegang atau ada di dek → `ReplicatedStorage.CrewTreasures` (Attribute `HolderId` = pembawa). HUD: `Ui/TopBar`, `ShipHealthController`. Angka: `ResourcesConfig`, `ToolsConfig`, `TreasureConfig`, `GameHudConfig`, `ShipsConfig.StorageSlots`. Teks: `game/Client/Text`.
  - **Isi pulau (greybox):** `IslandContentService` mengundi jumlah (`IslandContentConfig`) lalu membaginya ke titik spawn prefab (`IslandLayoutsConfig`); peta memakai titik tool. Tata letak & acak ulang lewat panel DEV bagian `SPAWN POINTS` ([[Map_and_Exploration]] 4.1). Tool di pulau: `FlintlockT1`, `ShovelT2`.
  - **Merchant & Gold (greybox):** `MerchantService` (satu sistem untuk merchant Fortress & pulau besar, semua aturan di `MerchantConfig`), `GoldService` (Gold per pemain selama sesi), panel `Ui/MerchantPanel`. Hanya satu panel item yang boleh terbuka: daftarkan panel baru ke `Ui/Panels`.
  - **Combat (greybox):** semua damage lewat `CombatService` (musuh mendaftar sebagai target) dan satu Remote `CombatAction`.
    - Meriam: `CannonService` (kursi, timing bar) → `CannonballService` (lintasan di server, dipakai juga kapal musuh). Angka `CombatConfig`.
    - Kapal: `HullService` (6 bagian, lubang 5 tingkat, bocor, tambal `R`, pulih setelah semua tertutup). Angka `HullConfig` + `ShipsConfig`. HP kapal = Attribute `Health` di `ShipControls.<Kapal>`, diubah lewat `ShipService:ChangeHealth`.
    - Senjata genggam & Shovel: `WeaponService`, angka di `ToolsConfig`. Tool baru = 1 entri di sana + bentuk di `ToolFactory`.
    - Musuh: `EnemyService` (darat), `EnemyShipService` (kapal), otak di `Server/Enemies/`. Musuh baru = 1 entri `EnemiesConfig`.
  - **Aggressive Wave (greybox):** `ReturnIntentService` (skor peluang pulang: harta 34, persediaan menipis 14, meter "menuju Fortress" 52; wave di 68) → `AggressiveWaveService` (fase `Ready`/`Incoming`/`Active`/`Cooldown`) → `Waves/WaveStrength` (kekuatan dari persediaan kru + mode) → kapal `RaiderSloop`. Menyerang kapal pemain, dan juga Fortress bila kapal pemain masuk Layer 1. Cooldown berakhir setelah 5 menit atau saat berhenti di Fortress. Semua angka di `AggressiveWaveConfig`, desain di [[Entities_and_AI]] 2.1.
  - **HP Fortress (greybox):** `FortressService`, 3000 HP, diperbaiki dengan Wood di `RepairPost` (`R`). Wave tidak bisa menurunkannya di bawah 20%; kondisi kalah baru dibuat bersama Final Siege. Angka di `FortressConfig`.
  - **Tumbang & revive (greybox):** `LifeService` + `LifeController`, angka di `LifeConfig`, desain di [[Systems_and_UX]] 2. Damage ke pemain wajib lewat `LifeService:Damage`; cek pemain bisa beraksi lewat `CharacterCheck.aliveRoot` (jangan cek `Humanoid.Health` sendiri, pemain tumbang masih punya 1 HP).
  - **Mode Aktivitas (greybox):** `Client/Activity` + `ActivityController` mematikan UI, tombol, dan prompt lain saat mengemudi, menembak, menambal, atau mendorong kapal. Kegiatan baru = 1 entri `GameHudConfig.Activity.List`. ScreenGui sekunder baru wajib didaftarkan di `SecondaryHud`.
  - **Kabut & layer (greybox):** `FogController` + `Client/Fog/` (tipe 3 border, 2 pulau, 1 laut, 0 bening), angka di `WorldConfig.Fog`, desain di [[Map_and_Exploration]] 3. Musuh hanya dibuat di layer terbuka (`EnemiesConfig.MaxPerLayer`, `LayerRelease`).
  - **Panel developer (Studio, atau akun di `DevConfig.AllowedUserIds` saat Team Test & live; izin di `Server/DevAccess`; `F2` / tombol `DEV`):** terbang, lompat layer maju/mundur, teleport, item, tool, Treasure, panggil kapal, HP & lubang kapal, munculkan/bekukan/bunuh musuh, skor pulang + `Force Wave`/`Reset Wave`, HP Fortress. Pakai ini untuk menguji, jangan menulis skrip sementara. Tambah alat = 1 entri `HANDLERS` di `DevService` + 1 tombol di `DevPanelController`; batas angka di `DevConfig`. Layer 4: ganti `SessionConfig.StudioTestSession.Mode` ke `Hard` sebelum Play.
  - **Panel simulasi balancing (izin sama dengan panel DEV, `F3` / tombol `SIM`):** mencoba angka & bobot Config tanpa mengubah game; tab `Loot`, `Enemies`, `Return Score`, `Wave`. **Wajib diperbarui setiap algoritma dinamis dibuat atau diubah.** Cara pakai & menambah tab: [[Dynamic_Algorithms]] 8. Bila user mengirim daftar dari `Show Changes`, terapkan ke file Config yang disebut.
  - **Belum dibuat:** sinematik layer terbuka (desain siap di [[Map_and_Exploration]] 3.1, ditunda user), suara peringatan & Treasure dari Aggressive Wave, Final Siege & boss, Cannoneer/Repair AI, Instant Revive (Robux), Garrison NPC & upgrade Fort dengan Gold, Black Pearl Chest & Server Boost (desain baru, lihat [[Inbox]] 11–12), puing di laut, animasi & suara gali, menukar tool saat Hotbar penuh, tool jatuh saat mati (sekarang semua tool tetap ada).
- **Laut (kedua place):** `Shared/Ocean/OceanRenderer` + `WaveMath`, template `ReplicatedStorage.Assets.OceanPatch` v2. Warna, kejernihan, arus, dan ombak Lobby di `WaveConfig` (`Ocean`, `LobbyIntensity`).
- **Suara UI:** `Shared/Ui/UiSound`, dipanggil otomatis oleh `HudMotion` (hover, klik, buka/tutup). ID & volume di `UiConfig.Sound`. Suara cadangan + Asset ID: `code/assets/audio/README.md` (cek dulu sebelum membuat suara baru). Selera user: klik kering pendek, hover sangat pelan, tanpa kuningan nyaring.
- **Belum dibuat di Lobby:** NPC (Crew Hall & 3 post), UI + data leaderboard dan patung avatar (`LB-17`), Training Dummy (`LB-18`), teleport `My Ship`/`Main Hub` (`LB-19`) dan Sprint (`LB-20`).

## 3. Kerjakan Berikutnya (Wajib Lapor Pendekatan Dulu!)
> Sesuai `AGENTS.md` bagian 2, tunjukkan dulu prompt yang diperjelas + pendekatan singkat (modul Blender `.glb`, kontrak Tag/Attribute, file terdampak, risiko) dan **tunggu persetujuan user** sebelum eksekusi.

- **Tes live teleport (butuh user):** masuk Lobby lewat aplikasi Roblox → Host → Start → Set Sail, lalu ulangi dengan 2 pemain. User juga perlu mengubah batas pemain Main Game dari 50 ke 8 di Creator Dashboard.
- **Utama (Main Game):** user sedang mencoba-coba letak & jumlah isi pulau (`SPAWN POINTS`); titik hasil cetakannya ditempel ke `IslandLayoutsConfig`. Lalu: konfirmasi keputusan *(AI)* yang masih terbuka di [[Changelog]], tes 2 pemain (memberi item, pembagian & kirim Gold, menjual peti yang dipegang teman, dua orang berebut meriam), tes combat di HP & gamepad, dan mode 4 layer.
- **Balancing lewat panel `SIM`:** user mencoba angka di sana, lalu mengirim daftar `Show Changes`.
- **Penilaian user atas kabut:** ketebalan, warna, & siluet Layer 3 (`WorldConfig.Fog`); cek performanya di HP.
- **Penilaian user atas combat:** rasa meriam & timing bar, kekuatan musuh, kecepatan bocor, dan peluang Flintlock (angkanya ada di Config).
- **Penilaian user atas revive:** lama menahan `H`, HP setelah bangkit, kecepatan merayap (`LifeConfig`).
- **Penilaian user atas Aggressive Wave:** waktu isi & turun meter (`FillSeconds`, `DrainSeconds`), ambang & bobot skor, kekuatan tiap mode, kerusakan Fortress, lama cooldown (lihat skornya di panel DEV). Belum dites: 2+ pemain, mode selain Easy, cooldown yang habis karena waktu.
- **Usulan fitur berikutnya *(AI)*:** Final Siege (kondisi menang & kalah, termasuk saat semua kru tumbang).

0. **Penilaian user atas laut baru** (warna: `WaveConfig.Ocean.SurfaceColor` untuk Main Game, `LobbySurfaceColor` untuk Lobby), lalu cek performa HP.
   **Penilaian user atas post Plaza, Hall of Fame, Crew Hall, pulau, & 2 dermaga** (warna, ukuran, letak). Skrip Blender: `code/assets/models/source/` (`common.py`, `parts.py`, `dock.py`, `island.py`, `crew_hall.py`, `plaza_posts.py`).
1. **Langkah Desain 3 Lobby:** Training Dummy `LB-18`, UI papan Hall of Fame (Figma, Style C), lalu NPC post & Crew Hall (Recruiter + kru tetap; kru stok menunggu sistem shop, lihat [[Entities_and_AI]]).
2. **Kode Lobby:** tombol **Sprint** `LB-20` (keputusan user untuk jarak dermaga), stasiun interaksi `LobbyStation`, & shortcut teleport `LB-19`.

3. **Sisa Play Menu & dermaga:** uji dengan 2+ pemain dan di HP (Staging 1 pemain di kapal sudah lolos). Slot AI & Quick Stats AI sudah siap tampil; tinggal isi `State.AiCrew` saat sistem Ship Crew AI dibuat.
   Ubah letak/ukuran di Studio (versi HP = Attribute `Compact*`), teks di `PlayMenu/Text`, angka di `UiConfig.PlayMenu`.

## 4. Cara Kerja Praktis
- **Kode (`code/`):** Lobby `rojo serve lobby.project.json` (`34872`); Main Game `rojo serve game.project.json --port 34873`. Lint: `stylua src` & `selene src` (`BypassSandbox: true`).
- **Studio:** Lobby `98497258283953`, Main Game `119005176932345`, universe `9933626870`, creator `userId: 4997513896`.
- **Blender 5.3 Lokal:** `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe --background --python ...` (`scale_length = 1.0` → `1 unit = 1 stud`). Untuk *alpha cutout*: `TexImage.Alpha → Math(GREATER_THAN, 0.5) → PrincipledBSDF.Alpha`; di Studio set `SurfaceAppearance.AlphaMode = Transparency`, `DoubleSided = true`, dan lepas `PackageLink` prefab.

## 5. Jebakan & Keputusan Terbuka
- **Raycast & collision group:** raycast mengabaikan grup yang tidak bertabrakan dengan `Default`. Jangan memberi musuh atau kapal grup seperti itu; cukup `CanCollide = false`.
- **`ProximityPrompt`:** Roblox hanya menampilkan satu prompt per tombol. Prompt baru yang bisa berdekatan dengan yang lain perlu tombol sendiri.
- **Alat tes Studio:** `InputHoldBegin` tidak memicu prompt; pakai tombol sungguhan dengan kamera menghadap objeknya. Pindahkan karakter dari Server, bukan Client.
- **Tes 2+ pemain tanpa bantuan user:** dari mode Edit jalankan `StudioTestService:ExecuteMultiplayerTestAsync(2, {})` di dalam `task.delay`; ±30 detik kemudian server & tiap klien muncul di `list_roblox_studios`. Tutup dengan `EndTest` dari server.
- **Tes teleport di Studio:** Set Sail jalan di Play biasa (1 pemain); simpan Main Game dulu karena tujuannya versi tersimpan. Tes 2 klien lokal menolak teleport ("Cannot Teleport in the current Studio context").
- **Team Test:** server tampaknya bukan Studio (`RunService:IsStudio()` di server = false, berbeda dari dokumentasi). Jangan memakai `IsStudio` untuk alat uji di server; pakai `DevAccess`.
- **Rojo tampak tersambung padahal tidak:** cek isi skrip di Studio. Setelah Studio dibuka ulang, klik Connect di plugin 7.7.0 lalu Accept di kedua place. Agen bisa melakukannya: `Enabled = true` pada widget `Rojo 7.7.0` di `PluginGuiService`, klik lewat `plugin_gui_id` (jendela Accept punya id sendiri); bandingkan isi yang berbeda dengan repo sebelum Accept.
- **Screenshot alat Studio tidak merekam `BillboardGui` `AlwaysOnTop`** (termasuk `ProximityPrompt`); cek lewat data.
- **Attribute teks Roblox maksimal 50 huruf:** lebih dari itu error, dan loop di `Start` service berhenti.
- **Kabut `Neon`:** tampil jauh lebih terang daripada `Color`-nya; ubah warnanya sedikit demi sedikit.
- **Kapal terseret saat tes di layer terkunci:** itu dorongan kabut batas, bukan bug. Set Attribute `UnlockedLayer` di Workspace dulu.
- **Main Game (Server Authority):** objek `Tool` bawaan tidak dipakai (model dilas ke tangan). `InputContext` khusus klien ditaruh di `ReplicatedStorage.Inputs`, bukan di bawah `Player` (server mencetak `Unknown action nil`). Saat tes, teleport jauh butuh beberapa detik streaming sebelum prompt muncul.
- **Memindahkan kapal:** lewat `ShipService:MoveShip` (diterapkan di dalam `ShipSimulation`), bukan `PivotTo`. Memindahkan karakter yang sedang duduk ikut menyeret kapal; lepas `SeatWeld` dulu.
- **Studio sedang Play:** user sering bermain sendiri di sana. Cek dulu dan minta izin sebelum menghentikannya (progres hilang). Rojo hanya menyinkronkan kode saat mode Edit.
- **Klik lewat alat tes Studio:** koordinat `user_mouse_input` = posisi di screenshot dikurangi 58 px (topbar).
- **Las objek yang baru dipindah:** pakai `Weld` + `C0`, bukan `WeldConstraint` sesudah `PivotTo` (mengunci letak lama).
- **Rojo Main Game:** perlu plugin Rojo **7.7.0** (bukan 7.7.1) di port `34873`, lalu Accept di jendela konfirmasi.
- **Laut:** Main Game wajib solid (`SurfaceTransparency = 0`); air tembus pandang memotong dinding kabut. `TextureRepeat` harus kelipatan ukuran sel ubin (24), kalau tidak tekstur melompat lagi. Modul terakhir ditulis langsung ke Studio dengan isi sama seperti repo (Rojo belum tersambung).
- **Audio:** 3 SFX UI masih `Reviewing` di moderasi Roblox saat dipasang (2026-12-13). Dibuat dengan ElevenLabs paket Free; cek lisensi komersial sebelum monetisasi.
- **Batas server:** Lobby sudah 16; Main Game masih 50 (dicek 2026-12-13), ubah ke 8 di Creator Dashboard.
- **Screenshot Studio hitam (hanya UI):** jendela Studio sedang diminimalkan; 3D baru dirender setelah ditampilkan.
- **Impor `.glb`:** importir memberi `MetalnessMap` putih; kosongkan untuk bahan bukan logam ([[Asset_Pipeline]] D). Pulau, dermaga, dan tanaman masih memakainya.
- **Undo Studio:** pemasangan Crew Hall pertama pernah hilang karena undo. Setelah perubahan besar, cek lagi objeknya sesudah Play dan segera **Save Place**.
- **Bangunan berinterior:** pakai inti pejal terlihat + `CastShadow` hanya di inti ([[World_Art_Rules]] 5.6). Sisi `Paper` hanya terlihat dari depan (satu muka).
- **Generator dermaga:** jangan mengedit isi `Generated` dengan tangan. Setelah mengubah **Source** generator, modul pernah dobel (32 slip); ubah satu Attribute lalu kembalikan, dan pastikan `BoatSlip` tetap 16.
- **Hemat Konteks (`AGENTS.md` 1 & 4):** Jangan buka `vault/References/` sama sekali kecuali user memberi filenya; gaya dunia 3D sudah lengkap di [[World_Art_Rules]]. Update rutin per-milestone cukup [[Changelog]] (maks 5 entri) + [[Session_Brief]].
- **`UIScale`:** Roblox hanya memakai satu per objek; jangan tambah `UIScale` sendiri pada objek yang dianimasikan `HudMotion` (pakai `setLayoutScale`).
- **UI Place 1:** Jangan sentuh `StarterGui` & `ReplicatedStorage.HudPreviewStyle`; ingatkan user **Save Place** setelah edit 3D Studio.
- **Terbuka ([[Inbox]]):** Detail balancing pra-coding (#2–#5).
