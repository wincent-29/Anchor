# Session Brief — Tour Guide untuk Agen Berikutnya

> **Terakhir ditulis ulang:** 2026-12-11 (setelah Pre-Departure Staging). File ini selalu mencerminkan kondisi **terkini** (aturan: [[01_LLM_Rules]] bagian 6). Riwayat lengkap ada di [[Changelog]].

## 1. Game Ini Apa
Game Roblox multiplayer *survival-adventure* bajak laut: satu kru berlayar dengan satu kapal untuk menaklukkan lautan hexagonal berlapis sambil mempertahankan Fortress sampai **Final Siege**. Arsitektur **2-Place**: Lobby (15 pemain, persiapan & membentuk kru) → Main Game (private server per kru). Visi, pilar desain, dan player journey ada di [[00_Start_Here]].

## 2. Posisi Sekarang
- **Jalan & terverifikasi di Studio (Place Lobby):**
  - Fondasi Rojo Multi-Place: `code/lobby.project.json`, `code/game.project.json`, folder `src/shared`, `src/serverShared`, `src/lobby`, `src/game`.
  - `Shared`: `Config` (beku), `Net` (kontrak Remote di `Net/Definitions.luau`), `Types`, `Utils` (`Guard`, `RateLimiter`, `Loader`, `Freeze`), `Ui/Greybox`.
  - `ServerShared/Services/PlayerDataService`: profil DataStore (Pearl, Black Pearl, `UnlockedLateGame`, Stats) dengan session lock & autosave.
  - `LobbyServer/Services/CrewService` + greybox **Play Menu** & **HUD mata uang** (klien).
  - **Pre-Departure Staging:** Start (atau slot penuh) → kru dipindah ke dek kapal host di Dock → role/mode/request/kick → **Set Sail**. `PlotService` memberi tiap pemain boat slip + kapal greybox. Meja peta (`HostMapTable`) membuka Play Menu.
  - Greybox Dock/kapal/meja peta dibuat langsung di Studio (`Workspace.Lobby`, `ServerStorage.Assets`) — **hanya tersimpan jika file place disimpan/dipublish**.
- **Setengah jadi:** **Set Sail** ditolak karena **Place 2 (Main Game) belum dibuat** (`CrewConfig.MainGamePlaceId = 0`). Kustom kapal & komponen di Staging masih tombol "coming soon".
- **Belum dimulai:** Semua sistem Main Game (map hex, kapal, meriam, Fort, musuh, timer), Plot Showcase, shop, quest, monetisasi.

## 3. Kerjakan Berikutnya (Urut)
0. **Cek greybox Studio masih ada:** `Workspace.Lobby` (Docks + `HostMapTable`) dan `ServerStorage.Assets.Ships.StarterShip`. Jika hilang (place tidak disimpan), bangun ulang sesuai kontrak [[Design_Backlog]] LB-02, LB-09, SH-02 — tanpa itu `PlotService` tidak bisa memberi kapal dan Start akan gagal ("The host's ship is not ready at the dock.").
1. **Minta user membuat Place 2** di universe `9933626870` (Studio → Asset Manager → Places → Add New Place), lalu isi `MainGamePlaceId` di `code/src/shared/Config/CrewConfig.luau`. Teleport hanya bisa diuji di server live.
2. **Uji multi-pemain Crew + Staging** (Studio Test → Server & Clients, 2 pemain): Join, Invite, Ask to Join, Kick, otomatis Staging saat penuh, request anggota → host, host keluar saat Staging.
3. **Plot Showcase** (papan statistik & mannequin di slip pemain) → [[Design_Backlog]] LB-03.
4. **Mulai Main Game:** bootstrap `GameServer`, keamanan data sesi teleport ([[Inbox]] no. 5), lalu Map Generator hex ([[Map_and_Exploration]]).

## 4. Cara Kerja Praktis
- **Semua perintah Rojo/StyLua/Selene dijalankan dari folder `code/`** (manifest Rokit ada di sana):
  - Sync Lobby: `rojo serve lobby.project.json` (port `34872`) → user klik **Connect** di plugin Rojo Studio.
  - Format & lint: `stylua src` lalu `selene src`; build cek: `rojo build lobby.project.json -o <file>.rbxl`.
- **Studio:** Place `Lobby` placeId `98497258283953`, universe `9933626870`.
- **Menguji service server dari MCP/command bar:** `execute_luau` berjalan di VM terpisah (cache `require` berbeda). Pakai hook khusus Studio `ServerStorage.DevPlayerData:Invoke("<Method>", ...)` untuk PlayerDataService.
- **Menguji Crew/Staging:** jalankan Play, lalu dari datamodel `Client` panggil `ReplicatedStorage.Remotes.CrewAction:InvokeServer("<Aksi>", payload)` (tunggu ±0.55 detik antar panggilan karena rate limit). Urutan aksi: `Host` → `Start` → `SetRole`/`UpdateSettings`/`RequestChange` → `SetSail` atau `CancelStaging`.
- **Gaya kerja user:** komunikasi bahasa Indonesia; user mengirim ide/GDD mentah → rapikan sebelum masuk vault. Commit hanya saat diminta (pola commit aman di bagian 5).
- **Prinsip kerja:** kode dulu, visual greybox; teks in-game bahasa Inggris; vault & komentar bahasa Indonesia; improvisasi boleh selama adiktif, intuitif, ramah mobile ([[01_LLM_Rules]]).

## 5. Jebakan & Keputusan Terbuka
- **Mengubah `*.project.json`** butuh restart `rojo serve` + user Connect ulang. Edit file `.luau` biasa tersinkron otomatis.
- **Jangan `git checkout` ke commit lain saat `rojo serve` jalan** (file hilang sesaat → Rojo crash). Untuk commit di branch lalu memajukan `main`, pakai `git update-ref refs/heads/main HEAD` lalu `git checkout main` (tidak mengubah file).
- **Rojo di Windows kadang mengirim file baru dua kali** ke Studio (modul ganda). `Loader` akan error "Nama modul ganda" → hapus salinan ganda di Studio atau Connect ulang.
- **DataStore Studio = DataStore live:** data uji ikut tersimpan.
- **Line ending:** git mengubah LF→CRLF; belum ada `.gitattributes` (jika `stylua --check` gagal, jalankan `stylua src`).
- **Keputusan terbuka di [[Inbox]]:** Level Requirement host (sistem level belum ada), sumber data sesi tepercaya untuk Main Game, angka kuota pulau & Global Timer per mode, repair lubang vs HP hull.
