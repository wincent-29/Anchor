# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **implementasi `code/src/`**. Wajib diperbarui per-milestone oleh agen di workspace utama ([[01_LLM_Rules]]). Kembali ke [[00_Start_Here]].

---

## 2026-12-11 — Aturan Agen Disatukan ke AGENTS.md
- **Tipe:** `Workflow` (Belum ada perubahan pada `code/src/`)
- **Ringkasan:**
  - `AGENTS.md` (root dan `code/`) kini menjadi **satu-satunya sumber aturan** agen. `CLAUDE.md` tidak lagi berupa salinan identik, melainkan hanya mengimpor `@AGENTS.md` (Claude Code membaca `CLAUDE.md`, agen lain membaca `AGENTS.md`).
  - `CLAUDE.md` juga mengimpor [[Session_Brief]] agar Claude memuatnya otomatis di awal sesi. Session Brief tetap tinggal di vault (bukan dipindah ke `AGENTS.md`) karena isinya berubah tiap sesi, sedangkan `AGENTS.md` berisi aturan permanen.

## 2026-12-11 — Spesifikasi Sistem & Animasi UI
- **Tipe:** `Reference` + `Design Decision` (Belum ada perubahan pada `code/src/`)
- **Ringkasan:**
  - Membuat [[Ref_UI_Animation_System]]: spesifikasi lengkap sistem animasi UI (4-Way HUD Retraction, Dimming & Blur + Two-Step Reveal, transisi kamera 3D Stage & Directional Edge Slide-In, Carousel Elevation, Panel Cross-Fade, Staggered List, Micro-Interactions, konsistensi World-to-UI, koreografi timing, tabel parameter Luau `TweenService`, serta disiplin `CanvasGroup` & pembatalan tween untuk mobile).
  - Di-merge ringkasannya ke [[Systems_and_UX]] (bagian 0), [[Asset_Pipeline]] (bagian 2B), [[Design_Backlog]] (`LB-04`, `SH-01`), dan peta navigasi [[00_Start_Here]].

## 2026-12-11 — Referensi UI Tematik, Layout Minimal & Preferensi UX Lobby
- **Tipe:** `Reference` + `Design Decision` (Belum ada perubahan pada `code/src/`)
- **Referensi Visual:**
  - Menyimpan 5 screenshot referensi *100 Crimson Nights* (Loading Screen, Lobby HUD & 3D World, Daily Rewards, Class Shop 3D Stage, Quests Master-Detail) ke `References/Images/Ref_UI_Thematic_Layout_*_2026-12-11.jpg`.
  - Membuat catatan [[Ref_UI_Thematic_Layout_and_Lobby]] dengan bedah per layar, adaptasi ke tema Pirate Murni, dan kebutuhan aset Figma/Blender/Roblox.
- **Preferensi Desain UI/UX User (Di-merge ke Single Source of Truth):**
  - [[01_LLM_Rules]] (bagian 1), [[Systems_and_UX]] (bagian 0 baru), dan [[Asset_Pipeline]]: standar UI tematik penuh karakter (bukan flat korporat), layout minimal & tidak overwhelm (tengah layar terbuka, ±3 tombol tepi per sisi, 1 CTA `PLAY`, modal blur + Master-Detail/Grid/3D Stage Preview), Loading Screen atmosferik, dan 3D Lobby atraktif dengan signage diegetik.
  - Ditautkan ke [[Design_Backlog]] (`LB-01`, `LB-04`, `LB-05`, `LB-07`, `LB-08`, `SH-01`) dan peta navigasi [[00_Start_Here]].

## 2026-12-11 — Referensi Beginner Ship Hull & Keputusan Universal Ship Barrel
- **Tipe:** `Reference` + `Design Decision` (Belum ada perubahan pada `code/src/`)
- **Referensi Visual & Merge:**
  - Menyimpan lembar referensi orthographic & perspektif kapal awal ke `References/Images/Ref_Ship_Beginner_Hull_2026-12-11.jpg` dan membuat catatan [[Ref_Ship_Beginner_Hull]].
  - Seluruh *takeaways* di-merge ke [[Ship_and_Fortress]] (arsitektur modular *flat-deck*, slot komponen termasuk `FigureheadSlot`, lokasi Ship Nameplate di buritan, tangga tali), [[Ship_Components_and_Tools]] (`StarterHull`: 2 Cannon, 2 Universal Barrel), [[Asset_Pipeline]] (gaya visual 3D kartun kayu hangat), [[Design_Backlog]] (ekstensi kontrak modular `SH-02`), dan peta navigasi [[00_Start_Here]].
- **Keputusan Desain (Universal Ship Barrel):**
  - Barrel di kapal kini bersifat **universal** (satu barrel dapat menampung semua jenis raw resource: Makanan, Kayu, dan Amunisi sekaligus). Di-merge ke [[Systems_and_UX]], [[Ship_and_Fortress]], dan [[Ship_Components_and_Tools]].

## 2026-12-11 — Place 2 (Main Game): Bootstrap & Sesi Kru Tepercaya
- **Tipe:** `Feature` (Main Game) + `Security` + `Cleanup`
- **Keputusan ([[Inbox]] no. 5 lama, diselesaikan *(AI)*):** data sesi Main Game diambil dari **MemoryStore**, bukan TeleportData. Di-merge ke [[Core_Loop_and_Progression]] (Place 2 — Keamanan Sesi).
- **Kode:**
  - `Shared.Config.Session` (`SessionConfig.luau`, baru): `LobbyPlaceId`, nama HashMap `CrewSessions_v1`, TTL 6 jam, retry, `RejectDelay`, `StudioTestSession.Mode`.
  - `ServerShared/CrewSession` (modul baru, bukan service): `write`/`read`/`sanitize`/`isMember` (MemoryStore HashMap, data diperlakukan tidak terpercaya). `Types.CrewSession` baru.
  - Lobby `CrewService.SetSail`: membuat `SessionId` (= `ReservedServerId`), menulis sesi ke MemoryStore **sebelum** teleport (gagal tulis → batal teleport), TeleportData kini hanya `{ SessionId }`.
  - `GameServer/Services/GameSessionService` (baru): ikat sesi dari `game.PrivateServerId`/TeleportData → MemoryStore; hanya anggota yang diterima, lainnya dikembalikan ke Lobby (fallback kick); server publik Place 2 selalu menolak; sesi uji otomatis di Studio. API `GetSession`, `GetMode`, `IsMember`, `IsTestSession`, sinyal `SessionReady`, `MemberJoined`. Attribute Workspace `SessionMode`, `SessionCrewSize`, `SessionIsTest`.
  - `GameClient/Controllers/SessionHudController` (baru): greybox HUD sesi ([[Design_Backlog]] GM-01).
- **Studio Place 2 (`119005176932345`):** prototipe lama (BoatControl, Cannon, InventoryService, ContainerService, ServerInit, itemconfig, Events, RayPos, InventoryController, GUI StarterGui, Script di Boat & WaterBlock) **diarsipkan** ke `code/legacy/place2-prototype/` (referensi untuk sistem Kapal, Inventory, Container; tidak di-sync) lalu dihapus dari place. Terrain laut diisi permanen dari `WaterBlock` (Part dihapus). Objek 3D lama (Island, Boat, Barrel, Model, PlanePart) dibiarkan. Sisa `LobbyServer`/`LobbyShared`/`LobbyClient` yang sempat ter-sync (salah port Rojo) dihapus.
- **Verifikasi (Studio):** Place 2 Play → sesi uji Easy terikat, HUD `Voyage: Easy (Test)` / `Crew aboard: 1/1`; profil pemain v3 termuat di Place 2 (class `Deckhand`); MemoryStore asli: tulis-baca sesi berhasil, `isMember` benar/salah sesuai daftar, sesi tidak ada / tipe salah / mode palsu / tanpa anggota / NaN → ditolak. StyLua & Selene bersih.
- **Belum diuji:** teleport live Lobby → Place 2 (perlu publish kedua place) dan penolakan pemain non-anggota di server live.

## 2026-12-11 — Klarifikasi Istilah: Role → Class (Pemain) + Class Gratis Pemula
- **Tipe:** `Design Decision` + `Code` + `Data Schema`
- **Keputusan user:** yang dimiliki pemain adalah **Class**; istilah **Role** hanya untuk **Ship Crew AI**.
- **Vault:** `Content_Lists/Roles_and_Buffs.md` di-rename menjadi [[Classes_and_Buffs]] (semua wikilink diperbarui); "Player Roles" → "Player Classes"; kolom Ship Crew AI menjadi "Role (Peran di Kapal)"; istilah role pemain diganti class di [[00_Start_Here]], [[01_LLM_Rules]], [[Core_Loop_and_Progression]], [[Systems_and_UX]], [[Config_Design]] (`RolesConfig` → `ClassesConfig`), [[Inbox]], [[Design_Backlog]]. Pertanyaan baru di [[Inbox]] no. 6: istilah untuk NPC Fort.
- **Class gratis pemula *(AI)*:** **Deckhand** — generalis Pirate tier Starter, kapasitas Bag standar, otomatis dimiliki semua pemain.
- **Kode:**
  - `Shared.Config.Classes` (`ClassesConfig.luau`, baru): `Order`, `DefaultClass`, `Classes.Deckhand` (`Free`, `BagCapacityMultiplier`).
  - `CrewConfig.Roles`/`DefaultRole` dihapus.
  - Profil **skema v3**: `Classes = { Owned, Equipped }`; class gratis selalu dimiliki, class tak dikenal dibuang saat sanitasi; statistik v2 tetap utuh.
  - `PlayerDataService`: `OwnsClass`, `GetEquippedClass`, `GrantClass`, `SetEquippedClass` (hanya class yang dimiliki).
  - `CrewService`: aksi `SetRole` → **`SetClass`** (`{ Class }`, cek kepemilikan di server, class tersimpan di profil); `CrewMemberInfo.Role` → `Class`. Kontrak `Net/Definitions` diperbarui.
  - `PlayMenuController`: `RoleButton` → **`ClassButton`** (cycle hanya class yang dimiliki, dari `ProfileChanged`).
- **Verifikasi (Studio, 1 pemain):** profil termigrasi ke v3 (owned `Deckhand`, statistik lama tetap); `SetClass` ditolak di luar kru/di luar Staging, class palsu/angka ditolak, `SetRole` lama → "Unknown action."; `SetClass Deckhand` di Staging berhasil, tombol `Class: Deckhand` & label anggota `- Deckhand` tampil; `GrantClass`/`SetEquippedClass` class palsu ditolak. Selene 0 error.

## 2026-12-11 — Fix Invite "Player not found" & Place 2 Terdaftar
- **Tipe:** `Bugfix` + `Config`
- **Bugfix ([[Bugs]] BUG-001):** `CrewService.playerFromUserId` kini menerima UserId negatif (pemain uji Studio Server & Clients). Memperbaiki Invite, Kick, RespondJoinRequest, RespondStagingRequest saat uji multi-pemain di Studio.
- **Config:** `CrewConfig.MainGamePlaceId = 119005176932345` (Place 2 "Game" di universe `9933626870`, dibuat user). Set Sail kini bisa teleport di server live (di Studio tetap ditolak karena TeleportService tidak jalan di Studio).
- **Verifikasi:** Selene 0 error, perubahan tersinkron ke Studio. **Belum diuji:** alur Invite 2 pemain (butuh Test → Server & Clients) dan teleport live.

## 2026-12-11 — Plot Showcase (Papan Statistik + Mannequin) & Statistik Profil v2
- **Tipe:** `Feature` (Lobby) + `Data Schema`
- **Data (`ServerShared/Services/PlayerDataService`):**
  - Skema profil **v2** (`DataConfig.SchemaVersion = 2`, `MaxStatValue = 1e12` baru): `Stats.Modes[Mode] = { Played, Won, WinStreak, BestWinStreak, LoseStreak }`, `Stats.Totals = { EnemyDamage, ShipDamage, EnemiesKilled, Repairs, PlaytimeSeconds }`. Stats v1 (`GamesPlayed`/`GamesWon`) dibuang saat migrasi (hanya data uji).
  - API baru `RecordMatchResult(player, mode, won)` (streak menang/kalah, best streak). `IncrementStat` kini hanya untuk `Stats.Totals` (1..1e9, PlaytimeSeconds ditolak). Playtime dicatat otomatis setiap autosave & saat keluar *(AI)*.
  - Sinyal server baru `PlayerDataService.ProfileUpdated` (dipicu bersama `ProfileChanged` ke klien). `Types`: `ModeStats`, `TotalStatName`, `PlayerStats` baru.
- **Lobby:**
  - `PlotService`: sinyal `PlotAssigned`/`PlotReleased` + `GetSlip(player)`.
  - `PlotShowcaseService` (baru): papan statistik `SurfaceGui` (Extreme tampil "Locked" jika belum `UnlockedLateGame`) + mannequin avatar (`Players:CreateHumanoidModelFromUserIdAsync`, di-anchor, retry) di showcase slip pemilik; refresh papan digabung (`LobbyConfig.Showcase.BoardRefreshDelay`); dibersihkan saat pemain keluar.
  - Greybox Studio baru: `Workspace.Lobby.Showcases` (15 Model `Showcase<i>`) — [[Design_Backlog]] LB-03. **Tersimpan hanya jika file place disimpan.**
- **Verifikasi (Studio, 1 pemain, DataStore asli):** profil v2 termuat, papan & mannequin muncul di Showcase1; input ilegal `RecordMatchResult`/`IncrementStat` ditolak (mode palsu, `won` bukan boolean, PlaytimeSeconds manual, stat asing, NaN, negatif, pecahan); 2 menang + 1 kalah Easy → Played 3 / Won 2 / WinStreak 0 / Best 2 / Lose 1 dan papan ikut ter-refresh (1 SurfaceGui). Selene 0 error/warning.
- **Catatan:** profil uji `BoiledSwan` kini berisi statistik uji (Easy 2/3, EnemyDamage 12345, EnemiesKilled 3). Screenshot visual tidak bisa diambil saat Play (viewport tidak merender lewat MCP) — cek visual manual disarankan.

## 2026-12-11 — Pre-Departure Staging di Kapal Host + Greybox Dock
- **Tipe:** `Feature` (Lobby)
- **Koreksi alur dari user:** Start sebelumnya langsung teleport ke Place 2. Sekarang mengikuti GDD: kumpul kru → slot penuh / host Start → **semua anggota dipindah ke kapal host di Dock** → kustomisasi terakhir → **Set Sail** → teleport.
- **Greybox Studio (disimpan di file place, bukan Rojo):** `Workspace.Lobby.Docks` (3 Dock, 15 `BoatSlip`), `Workspace.Lobby.HostMapTable`, `ServerStorage.Assets.Ships.StarterShip` ([[Design_Backlog]] LB-02, LB-09, SH-02).
- **Kode:**
  - `LobbyServer/Services/PlotService` (baru): setiap pemain mendapat 1 boat slip + kapal sendiri; `GetShip`, `GetDeckSpawns`.
  - `CrewService`: status baru `Staging`; aksi `Start` (naik kapal), `CancelStaging`, `SetRole`, `RequestChange` (Mode / ShipCustomization / Component), `RespondStagingRequest`, `SetSail` (teleport). Otomatis Staging saat slot penuh; host keluar saat Staging → kembali ke Lobby.
  - `CrewConfig`: `Roles` (placeholder *(AI)*), `DefaultRole`, `StagingRequestKinds`, `StagingRequestCooldown`, `StagingRequestExpiry`. `Types`: `CrewStatus` + `Staging`, `CrewMemberInfo.Role`, notifikasi `StagingRequest`.
  - `PlayMenuController`: panel Staging (role, mode, request, Back to Lobby, Set Sail), panel terbuka otomatis saat naik kapal, ProximityPrompt di meja peta.
- **Verifikasi (Studio, 1 pemain):** Host → Start memindahkan karakter ke dek kapal; SetRole (ditolak di luar Staging, role asing ditolak); host tidak bisa RequestChange; ganti mode saat Staging; Set Sail ditolak dengan pesan Place 2 belum ada; Back to Lobby mengembalikan karakter ke spawn; Selene 0 error.
- **Belum diuji:** alur multi-pemain (otomatis Staging saat penuh, request anggota → host) dan teleport live.

## 2026-12-11 — Hapus Protokol Antigravity, Session Brief & Penyelarasan Vault dengan GDD
- **Tipe:** `Docs / Workflow` (Tidak ada perubahan `code/src/`)
- **Ringkasan:**
  - **Protokol multi-agent dihapus:** aturan Lead/Executor, Tier A/B, handoff ke Antigravity, Mode Fallback, dan kunci file dihapus dari [[01_LLM_Rules]] (bagian 6 lama), `CLAUDE.md`/`AGENTS.md`, dan `code/CLAUDE.md`/`code/AGENTS.md` (pasangan file tetap identik).
  - **Session Brief:** `Logs/Active_Work.md` diganti menjadi [[Session_Brief]] — tour guide singkat untuk agen di chat baru (game apa, posisi sekarang, kerjakan berikutnya, cara kerja, jebakan). Aturan baru [[01_LLM_Rules]] bagian 6: setiap selesai pekerjaan besar, update vault seperti biasa lalu **tulis ulang** Session Brief. `CLAUDE.md` kini menyuruh agen membaca Session Brief lebih dulu.
  - Folder `Tasks_Handoff/` diganti menjadi `Tasks/` dengan [[_Task_Template]] umum (tanpa Tier/agen).
  - **Penyelarasan dengan GDD user** (`Roblox Pirate Survival (6).docx`):
    - [[01_LLM_Rules]] bagian 1: **Wewenang Improvisasi** (desain bukan aturan kaku; lengkapi & perbaiki selama adiktif, intuitif, ramah mobile), pola tema Fantasi ala *Clash of Clans*, dan UI tematik yang konsisten.
    - [[00_Start_Here]]: ringkasan game diperjelas + bagian baru **Pilar Desain** dan **Perjalanan Pemain (Player Journey)**.
    - [[Core_Loop_and_Progression]]: klarifikasi urutan alur Start (kumpul kru → staging di kapal host → Set Sail → teleport) dan aturan Join per visibilitas yang sudah diimplementasi.
    - Audit: isi Design/Content Lists lainnya sudah sesuai dokumen; tidak ada poin GDD yang hilang.

## 2026-12-11 — Aturan Bahasa In-Game: Bahasa Inggris
- **Tipe:** `Docs / Workflow` + `Code (Tier B: teks)`
- **Ringkasan:**
  - [[01_LLM_Rules]] bagian **1.0** baru: semua teks yang dilihat pemain (UI, notifikasi, pesan error/kick, nama konten) wajib bahasa Inggris; vault, komentar kode, dan komunikasi dengan user tetap bahasa Indonesia. Ringkasan disalin ke `CLAUDE.md`/`AGENTS.md` dan `code/CLAUDE.md`/`code/AGENTS.md` (tetap identik).
  - Menerjemahkan semua teks pemain yang sudah ada ke bahasa Inggris: pesan `CrewService`, label/tombol/toast `PlayMenuController` (misal `Create Crew`, `Your Crew`, `Active Crews`, `Leave Crew`, `Set Sail!`), dan pesan kick `PlayerDataService`. Nama instance/kontrak UI tidak berubah.
  - Terverifikasi di Studio (screenshot Play Menu & pesan error server berbahasa Inggris).

## 2026-12-11 — Hosting / Crew Lobby & Greybox Play Menu
- **Tipe:** `Code (Tier A)` + greybox UI
- **Ringkasan:**
  - **Kontrak Remote baru** (`Net/Definitions`): `CrewAction` (RemoteFunction, klien→server, `(action, payload) -> { Ok, Error }`), `CrewListChanged` (Event, server→klien, daftar kru per pemain), `CrewNotify` (Event, server→klien, undangan/permintaan/kick/error). Hanya dibuat di Place `Lobby`.
  - `Shared.Config.Crew` (`CrewConfig.luau`) *(AI)*: `MainGamePlaceId = 0` (belum ada Place 2), kapasitas default 4 (sementara sampai Hull ada), visibilitas `Public`/`Friends`/`InviteOnly`, masa berlaku & cooldown undangan/Ask to Join, rate limit aksi. `ModesConfig`: `Extreme.RequiresLateGame = true`.
  - `Shared.Types`: `CrewInfo`, `CrewMemberInfo`, `CrewNotification`, `CrewVisibility`, `CrewStatus`.
  - `LobbyServer/Services/CrewService`: aksi `Host`, `UpdateSettings`, `Join`, `AskToJoin`, `RespondJoinRequest`, `Invite`, `RespondInvite`, `Leave`, `Kick`, `Start`. Validasi server: rate limit, tipe/rentang argumen, hak host, status kru, kapasitas, unlock mode Extreme untuk **semua** anggota *(AI)*, cooldown anti-spam, cek ulang state setelah yield. Host keluar → host pindah ke anggota berikutnya; kru kosong dihapus.
  - Aturan visibilitas *(AI)*: `Public` = Join langsung; `Friends` = teman host Join langsung, lainnya Ask to Join; `InviteOnly` = lewat undangan atau Ask to Join yang disetujui host.
  - `Start`: `TeleportAsync` semua anggota sekaligus ke `MainGamePlaceId` dengan `TeleportOptions.ReservedServerId = GenerateGUID` (pengganti `ReserveServer` yang deprecated); gagal teleport → status kru kembali `Open` + notifikasi. Ditolak di Studio dan saat `MainGamePlaceId = 0`.
  - `Shared.Ui.Greybox`: helper UI greybox (frame, label, tombol ≥44px untuk mobile, list, row).
  - Greybox Play Menu `LobbyClient/Controllers/PlayMenuController` ([[Design_Backlog]] LB-04 → `Greybox`).
  - **Verifikasi Studio (1 pemain):** semua input ilegal ditolak (aksi tak dikenal, mode palsu, Extreme terkunci, NaN/99 pemain, payload string, kick diri sendiri, undang pemain palsu); Host → UpdateSettings → Leave berjalan dan UI ikut berubah; Start ditolak dengan pesan jelas; spam 12× → 5 kena rate limit. **Belum diuji:** alur multi-pemain (Join/Invite/Ask/Kick antar 2 klien) dan teleport live.
  - Catatan: di Windows, Rojo kadang mengirim file **baru** dua kali ke Studio (modul ganda); `Loader` mendeteksinya. Solusi: hapus salinan ganda di Studio atau Connect ulang plugin.

## 2026-12-11 — Player Data (Profile DataStore) & Greybox HUD Mata Uang
- **Tipe:** `Code (Tier A)`
- **Ringkasan:**
  - Folder baru `src/serverShared` → `ServerScriptService.ServerShared` (dipasang di `lobby.project.json` & `game.project.json`) untuk modul server yang dipakai kedua Place.
  - `ServerShared/Services/PlayerDataService`: DataStore `PlayerData_v1`, key `User_<UserId>` (siap RTBF; `userIds` dikirim di setiap `UpdateAsync`), **session lock** per `JobId` (retry saat profil dikunci server lain, ambil alih di percobaan terakhir atau jika lock basi > `LockStaleAfter`), save batal jika lock sudah diambil server lain, autosave berkala, simpan + lepas lock saat leave & `BindToClose`, kick jika load gagal total, **mode mock** otomatis di Studio jika akses API ditolak.
  - `Profile.luau`: template default + sanitasi data DataStore (angka finite, integer, 0..batas) + titik migrasi `SchemaVersion`.
  - API server: `GetProfile` (salinan), `IsLoaded`, `AddCurrency` (validasi integer & saldo 0..`MaxCurrencyBalance`), `SetUnlockedLateGame`, `IncrementStat`, sinyal `ProfileLoaded`. Setiap mutasi mengirim snapshot via `ProfileChanged`.
  - `Shared.Config.Data` (`DataConfig.luau`) baru: nama store, prefix key, interval autosave, parameter lock & retry *(AI)*.
  - `Utils.Loader.loadFolders` (multi-folder, cek nama modul ganda).
  - Greybox HUD mata uang `LobbyClient/Controllers/CurrencyHudController` ([[Design_Backlog]] LB-05 → `Greybox`).
  - Hook uji khusus Studio: `ServerStorage.DevPlayerData` (BindableFunction, hanya dibuat jika `RunService:IsStudio()`) untuk memanggil API PlayerDataService dari command bar/MCP.
  - **Verifikasi Studio:** profil dimuat dari DataStore asli (bukan mock), lock terpasang lalu dilepas saat stop; HUD menampilkan nilai server; `AddCurrency` menolak NaN, inf, pecahan, saldo negatif, dan mata uang tak dikenal; Pearl 250 & `GamesPlayed` 1 tetap ada setelah rejoin (Pearl dikembalikan ke 0 setelah uji).

## 2026-12-11 — Design Backlog & Aturan Merapikan Tulisan User
- **Tipe:** `Docs / Workflow` (Tidak ada perubahan `code/src/`)
- **Ringkasan:**
  - Membuat [[Design_Backlog]]: daftar semua model 3D, UI, ikon, VFX, SFX, dan animasi yang perlu dibuat versi final, lengkap dengan kontrak (nama/Tag/Attribute), status (`Planned` → `Greybox` → `Ready for Final` → `In Production` → `Final`), dan kolom `Task` untuk handoff. Diisi awal dengan 8 item Lobby + 1 item gaya UI bersama.
  - [[01_LLM_Rules]] bagian 1.1: setiap greybox/kebutuhan aset wajib dicatat di [[Design_Backlog]]. Bagian 5.1 baru: tulisan user wajib dirapikan sebelum masuk vault tanpa mengubah makna; bagian ambigu masuk [[Inbox]]. Bagian 7: [[Design_Backlog]] masuk daftar update per-milestone.
  - Ringkasan kedua aturan disalin ke `CLAUDE.md`/`AGENTS.md` dan `code/CLAUDE.md`/`code/AGENTS.md` (tetap identik).
  - Verifikasi fondasi di Studio Lobby: sync Rojo berhasil, playtest mencetak `[Lobby] Server siap` & `[Lobby] Klien siap`, `ReplicatedStorage.Remotes.ProfileChanged` terbuat, `Shared.Config` terbukti read-only.

## 2026-12-11 — Fondasi Rojo Multi-Place & Kerangka `shared`
- **Tipe:** `Code / Architecture (Tier A)` — perubahan pertama pada `code/src/`
- **Ringkasan:**
  - Toolchain: menambah `StyLua@2.6.0` & `selene@0.33.0` ke `rokit.toml`, membuat `stylua.toml`.
  - Rojo: menghapus `default.project.json` template, membuat `lobby.project.json` (Lobby) & `game.project.json` (MainGame). Mount: `src/shared` → `ReplicatedStorage.Shared`, `src/<place>/Server` → `ServerScriptService.<Lobby|Game>Server`, `Client` → `StarterPlayerScripts.<Lobby|Game>Client`, `Replicated` → `ReplicatedStorage.<Lobby|Game>Shared`.
  - `shared/Config`: agregator beku + `BalancingConfig`, `EconomyAndBuffsConfig` (Pearl/BlackPearl, `MaxCurrencyBalance = 1e12` *(AI)*, Instant Revive 10 Robux), `ModesConfig` (layer per mode), `LobbyConfig` *(AI)*.
  - `shared/Net`: **kontrak Remote** di `Definitions.luau` (remote pertama: `ProfileChanged`, Event, Server→Client, Lobby+Game) + `Net.initServer/event/unreliableEvent/func`.
  - `shared/Types` (`PlayerProfile`, `CurrencyName`, `ModeName`), `shared/Utils` (`Freeze`, `Guard`, `RateLimiter`, `Loader`).
  - Bootstrap `Main.server.luau`/`Main.client.luau` untuk Lobby & Game (Loader Services/Controllers).
  - Studio Lobby: menghapus folder kosong lama `ReplicatedStorage.Events` (digantikan `ReplicatedStorage.Remotes` dari `Shared.Net`).
  - Validasi: `stylua --check`, `selene src` (0 error/warning), `rojo build` kedua project berhasil.

## 2026-12-11 — Aturan "Kode Dulu, Visual Greybox" & Koneksi Tool MCP
- **Tipe:** `Docs / Workflow` (Belum ada perubahan pada `code/src/`)
- **Ringkasan:**
  - Menambah [[01_LLM_Rules]] bagian **1.1 Prioritas Pengerjaan**: kode/logika diutamakan; model 3D, UI, peta, dan VFX yang belum final cukup di-greybox dengan nama/Tag/Attribute final; polish visual menyusul tanpa mengubah kode. Ringkasannya disalin ke `CLAUDE.md`/`AGENTS.md` dan `code/CLAUDE.md`/`code/AGENTS.md` (tetap identik).
  - Memverifikasi koneksi MCP: Roblox Studio (Place `Lobby`, placeId `98497258283953`), Blender, Figma (seat `View`) — dicatat di [[Rojo_and_MCP_Workflow]] bagian 3.1.
  - Audit Studio Lobby: hanya `Baseplate`, `SpawnLocation`, dan folder kosong `ReplicatedStorage.Events`; DataModel masih bernama `RojoTutorial`.
  - Menetapkan urutan prioritas MVP di [[00_Start_Here]] (Rojo Multi-Place → kerangka `shared` → Player Data → greybox Lobby).

## 2026-12-10 — Protokol Pembagian Kerja AI & Mode Fallback
- **Tipe:** `Docs / Workflow` (Belum ada perubahan pada `code/src/`)
- **Ringkasan:**
  - Menulis ulang [[01_LLM_Rules]] bagian 6: peran **Claude Code = Lead** (Tier A kritis/cornerstone) dan **Antigravity (Gemini) = Executor** (Tier B), kriteria Tier A/B, aturan eskalasi, alur handoff, **Mode Fallback** saat limit Claude habis, dan alur Claude kembali (review perubahan `*(Fallback)*`).
  - Membuat papan status bersama [[Active_Work]] (Lead, Mode, checkpoint, file dikunci, antrian review Fallback) yang wajib diperbarui di setiap checkpoint kecil.
  - Memperbarui `CLAUDE.md`/`AGENTS.md` (tetap identik), `code/CLAUDE.md`/`code/AGENTS.md`, [[00_Start_Here]], dan [[_Task_Template]] (field `Tier`).

## 2026-12-10 — Referensi UI: Gaya Ikon & Tombol
- **Tipe:** `Reference` (Belum ada perubahan pada `code/src/` maupun `Design/`)
- **Ringkasan:**
  - Menyimpan screenshot referensi ke `References/Images/` dan membuat catatan [[Ref_UI_Pirate_Sailing_HUD]] yang **hanya** membedah gaya tematik ikon & tombol (sesuai arahan user): ikon objek ilustratif kartun 3D, outline gelap, warna hangat, label serif ber-outline, material kayu/perkamen/besi/emas.
  - Takeaways bertanda `*(AI)*` menunggu persetujuan user sebelum di-merge ke [[Systems_and_UX]] / [[Asset_Pipeline]].

## 2026-12-09 — Keputusan Desain Pra-Produksi (Batch 1)
- **Tipe:** `Design Decision` (Belum ada perubahan pada `code/src/`)
- **Ringkasan (Merge ke Single Source of Truth):**
  - **Skip Time:** Dipicu lewat **voting kru** ([[Core_Loop_and_Progression]], [[Systems_and_UX]]).
  - **Hull & Kapasitas Kru:** Max pemain per sesi dan jumlah bagian hull kapal bersifat **dinamis mengikuti komponen Hull** (makin besar Hull, makin banyak bagian & slot) ([[Core_Loop_and_Progression]], [[Ship_and_Fortress]], [[Ship_Components_and_Tools]]).
  - **Jumlah Layer per Mode:** Easy `3 Layer`, Medium `3 Layer`, Hard `4 Layer`, Extreme `4 Layer` ([[Core_Loop_and_Progression]], [[Map_and_Exploration]], [[World_and_Enemies]]).
  - **Aggressive Wave Proximity:** Radius dibuat modular di `BalancingConfig.luau` (default sementara `80 studs` `*(AI)*`); pemain mati/incapacitate tetap dihitung dari lokasi badannya, pemain DC diabaikan ([[Entities_and_AI]], [[Config_Design]]).
  - **Paid Courier & Starter Bundle:** Fitur Paid Courier ditunda (*deferred*) pasca-MVP; tool Starter Bundle diperlakukan sama dengan tool lain (tetap drop saat mati, hanya langsung didapat di spawn) ([[Core_Loop_and_Progression]], [[Systems_and_UX]], [[Ship_Components_and_Tools]]).
  - **Reroll, Proficiency & Black Pearl:** Item Early–Mid ikut bisa di-reroll setelah `UnlockedLateGame` (kecuali Buff); Role Proficiency naik dari aktivitas in-game (mengalahkan musuh, dll.); Black Pearl dapat dibeli pakai Robux selain Quest/Event ([[Core_Loop_and_Progression]]).
  - **NPC Fort & Scope MVP:** `daftar npc` digabung ke tabel Fortress Garrison NPC di [[Classes_and_Buffs]]; target MVP langsung mencakup **Place 1 (Lobby) dan Place 2 (Main Game)** sekaligus ([[00_Start_Here]], [[Rojo_and_MCP_Workflow]]).

## 2026-12-09 — Inisialisasi Vault & Protokol T3 Code
- **Tipe:** `Docs / Setup` (Belum ada perubahan pada `code/src/`)
- **Ringkasan:**
  - Membuat file instruksi sinkron `CLAUDE.md` & `AGENTS.md` di root workspace dan `code/CLAUDE.md` & `code/AGENTS.md` untuk mode subfolder/Git Worktree.
  - Menginisialisasi struktur Obsidian Vault: [[00_Start_Here]], [[01_LLM_Rules]], 5 dokumen desain modular di `Design/`, 3 template daftar kosong di `Content_Lists/`, 3 panduan arsitektur di `Architecture/`, template `References/` & `Tasks_Handoff/`, serta `Logs/` (`Changelog`, `Bugs`, `Inbox`).
  - Menyinkronkan aturan musuh final: tidak ada serangan berkala ke Fort saat eksplorasi; `Aggressive Wave` adalah random event penyerang kapal (khusus saat semua pemain dekat kapal); serangan besar ke Fort hanya saat **Final Siege**.
  - Menandai seluruh sistem di [[00_Start_Here]] sebagai `[ ] Planned` (audit `code/src/` saat ini kosong; `code/default.project.json` masih template `"RojoTutorial"`).
  - Mencatat poin desain yang masih ambigu ke [[Inbox]] untuk keputusan sebelum produksi.
