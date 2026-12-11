# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **implementasi `code/src/`**. Wajib diperbarui per-milestone oleh agen di workspace utama ([[01_LLM_Rules]]). Kembali ke [[00_Start_Here]].

---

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
  - **NPC Fort & Scope MVP:** `daftar npc` digabung ke tabel Fortress Garrison NPC di [[Roles_and_Buffs]]; target MVP langsung mencakup **Place 1 (Lobby) dan Place 2 (Main Game)** sekaligus ([[00_Start_Here]], [[Rojo_and_MCP_Workflow]]).

## 2026-12-09 — Inisialisasi Vault & Protokol T3 Code
- **Tipe:** `Docs / Setup` (Belum ada perubahan pada `code/src/`)
- **Ringkasan:**
  - Membuat file instruksi sinkron `CLAUDE.md` & `AGENTS.md` di root workspace dan `code/CLAUDE.md` & `code/AGENTS.md` untuk mode subfolder/Git Worktree.
  - Menginisialisasi struktur Obsidian Vault: [[00_Start_Here]], [[01_LLM_Rules]], 5 dokumen desain modular di `Design/`, 3 template daftar kosong di `Content_Lists/`, 3 panduan arsitektur di `Architecture/`, template `References/` & `Tasks_Handoff/`, serta `Logs/` (`Changelog`, `Bugs`, `Inbox`).
  - Menyinkronkan aturan musuh final: tidak ada serangan berkala ke Fort saat eksplorasi; `Aggressive Wave` adalah random event penyerang kapal (khusus saat semua pemain dekat kapal); serangan besar ke Fort hanya saat **Final Siege**.
  - Menandai seluruh sistem di [[00_Start_Here]] sebagai `[ ] Planned` (audit `code/src/` saat ini kosong; `code/default.project.json` masih template `"RojoTutorial"`).
  - Mencatat poin desain yang masih ambigu ke [[Inbox]] untuk keputusan sebelum produksi.
