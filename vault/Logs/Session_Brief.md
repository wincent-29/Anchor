# Session Brief — Tour Guide untuk Agen Berikutnya

> **Terakhir ditulis ulang:** 2026-12-11 (akhir sesi: bootstrap Place 2 & sesi kru tepercaya selesai; user berikutnya mencari referensi visual untuk memperbagus greybox). File ini selalu mencerminkan kondisi **terkini** (aturan: [[01_LLM_Rules]] bagian 6). Riwayat lengkap ada di [[Changelog]].

## 1. Game Ini Apa
Game Roblox multiplayer *survival-adventure* bajak laut: satu kru berlayar dengan satu kapal untuk menaklukkan lautan hexagonal berlapis sambil mempertahankan Fortress sampai **Final Siege**. Arsitektur **2-Place**: Lobby (15 pemain, persiapan & membentuk kru) → Main Game (private server per kru). Visi, pilar desain, dan player journey ada di [[00_Start_Here]].

## 2. Posisi Sekarang
- **Jalan & terverifikasi di Studio:**
  - Fondasi Rojo Multi-Place: `code/lobby.project.json`, `code/game.project.json`, folder `src/shared`, `src/serverShared`, `src/lobby`, `src/game`.
  - `Shared`: `Config` (beku), `Net` (kontrak Remote di `Net/Definitions.luau`), `Types`, `Utils` (`Guard`, `RateLimiter`, `Loader`, `Freeze`), `Ui/Greybox`.
  - `ServerShared/Services/PlayerDataService`: profil DataStore **skema v3** (Pearl, Black Pearl, `UnlockedLateGame`, `Stats.Modes` per mode + `Stats.Totals`, playtime otomatis, `Classes`) dengan session lock & autosave. API statistik untuk Main Game: `RecordMatchResult(player, mode, won)`, `IncrementStat(player, name, amount)`; sinyal server `ProfileUpdated`.
  - `LobbyServer/Services/CrewService` + greybox **Play Menu** & **HUD mata uang** (klien).
  - **Pre-Departure Staging:** Start (atau slot penuh) → kru dipindah ke dek kapal host di Dock → class/mode/request/kick → **Set Sail**. `PlotService` memberi tiap pemain boat slip + kapal greybox. Meja peta (`HostMapTable`) membuka Play Menu.
  - **Plot Showcase:** `PlotShowcaseService` memasang papan statistik (SurfaceGui) + mannequin avatar di showcase tiap slip ([[Design_Backlog]] LB-03).
  - **Place 2 (Main Game):** `GameServer/Services/GameSessionService` mengikat sesi kru dari MemoryStore (`ServerShared/CrewSession`, ditulis Lobby saat Set Sail); hanya anggota kru yang diterima, lainnya dikembalikan ke Lobby; di Studio otomatis sesi uji `Easy`. Greybox HUD sesi (`SessionHudController`). Profil pemain ikut termuat di Place 2.
  - Greybox Dock/kapal/meja peta/showcase dibuat langsung di Studio (`Workspace.Lobby`, `ServerStorage.Assets`) — **hanya tersimpan jika file place disimpan/dipublish**.
- **Setengah jadi:** Teleport Lobby → Place 2 belum diuji di server live (perlu publish kedua place). Place 2 baru punya bootstrap sesi; belum ada gameplay. Place 2 masih punya objek 3D prototipe lama (Island, Boat, Barrel, Model, PlanePart) + terrain laut — boleh dipakai/diganti saat map generator dibuat. Fix Invite UserId negatif (BUG-001) belum dikonfirmasi lewat uji 2 pemain. Kustom kapal & komponen di Staging masih tombol "coming soon".
- **Referensi prototipe lama:** `code/legacy/place2-prototype/` (logika kapal belok dinamis + grounding, RayPos menempel di dek bergerak, Bag stack cap + barrel Take All). Tidak di-sync; tulis ulang sesuai aturan saat sistemnya dibangun.
- **Belum dimulai:** Gameplay Main Game (map hex, pergerakan kapal, meriam, Fort, musuh, timer), shop, quest, monetisasi, nametag longest winstreak, achievements.

## 3. Kerjakan Berikutnya (Urut)
> **Rencana user untuk sesi berikutnya:** mencari **referensi visual** untuk memperbagus greybox. Jika user mengirim gambar/video/link:
> 1. Simpan ke `References/Images/` dan buat catatan baru dari [[_Reference_Template]] (aturan [[01_LLM_Rules]] bagian 4): bedah gaya visual, layout, kebutuhan aset (Blender/Figma/Studio native), dan bagian **"Takeaways for Roblox Pirate Survival"** bertanda *(AI)*.
> 2. Petakan tiap takeaway ke item greybox yang ada di [[Design_Backlog]]: **LB-02** Dock, **LB-03** Plot Showcase, **LB-04** Play Menu, **LB-05** HUD mata uang, **LB-09** meja peta, **SH-02** kapal awal, **GM-01** HUD sesi, **SH-01** gaya UI bajak laut (sudah ada referensi awal: [[Ref_UI_Pirate_Sailing_HUD]]).
> 3. Polish visual **wajib memakai kontrak yang sama** (nama, Tag, Attribute di kolom Kontrak backlog) agar kode tidak berubah. Ubah status backlog ke `Ready for Final` / `In Production` dan buat task di `Tasks/` bila user setuju.
> 4. Greybox 3D Lobby & Place 2 hidup di file place (bukan Rojo) — edit lewat Studio MCP, lalu minta user **menyimpan place**.

0. **Cek greybox Studio masih ada:** `Workspace.Lobby` (Docks, `HostMapTable`, `Showcases`) dan `ServerStorage.Assets.Ships.StarterShip`. Jika hilang (place tidak disimpan), bangun ulang sesuai kontrak [[Design_Backlog]] LB-02, LB-03, LB-09, SH-02 — tanpa itu `PlotService` tidak bisa memberi kapal (Start gagal) dan showcase hanya mencetak warning.
1. **Uji teleport live:** minta user publish Lobby & Place 2, lalu Host → Start → Set Sail di server live; pastikan kru mendarat di Place 2 dengan mode benar dan pemain luar ditolak.
2. **Uji multi-pemain Crew + Staging + Showcase** (Studio Test → Server & Clients, 2 pemain): Join, Invite, Ask to Join, Kick, otomatis Staging saat penuh, request anggota → host, host keluar saat Staging; tiap pemain punya showcase sendiri. Cek visual papan/mannequin secara manual (screenshot MCP saat Play tidak merender 3D).
3. **Gameplay inti Main Game (urut usulan):** spawn kru di kapal sesi (pakai `GameSessionService.MemberJoined`) → pergerakan kapal (Helm, Dynamic Turn, Grounding — lihat arsip `BoatControl`/`RayPos`) ([[Ship_and_Fortress]]) → Map Generator hex ([[Map_and_Exploration]]).

## 4. Cara Kerja Praktis
- **Semua perintah Rojo/StyLua/Selene dijalankan dari folder `code/`** (manifest Rokit ada di sana):
  - Sync Lobby: `rojo serve lobby.project.json` (port `34872`); Sync Main Game: `rojo serve game.project.json --port 34873`. User klik **Connect** di plugin Rojo **pada Studio yang sesuai dengan port-nya** (salah port = folder Lobby masuk ke Place 2).
  - Format & lint: `stylua src` lalu `selene src`; build cek: `rojo build lobby.project.json -o <file>.rbxl`.
- **Studio:** Place `Lobby` placeId `98497258283953`; Place `game` (Main Game) placeId `119005176932345`; universe `9933626870`. MCP `list_roblox_studios` menampilkan keduanya — pilih `studio_id` yang benar.
- **Menguji service server dari MCP/command bar:** `execute_luau` berjalan di VM terpisah (cache `require` berbeda). Pakai hook khusus Studio `ServerStorage.DevPlayerData:Invoke("<Method>", ...)` untuk PlayerDataService.
- **Menguji Crew/Staging:** jalankan Play, lalu dari datamodel `Client` panggil `ReplicatedStorage.Remotes.CrewAction:InvokeServer("<Aksi>", payload)` (tunggu ±0.55 detik antar panggilan karena rate limit). Urutan aksi: `Host` → `Start` → `SetClass`/`UpdateSettings`/`RequestChange` → `SetSail` atau `CancelStaging`.
- **Istilah wajib:** pemain punya **Class** (`Config.Classes`, profil `Classes.Owned/Equipped`); **Role** hanya untuk Ship Crew AI. Class gratis pemula: `Deckhand` ([[Classes_and_Buffs]]).
- **Gaya kerja user:** komunikasi bahasa Indonesia; user mengirim ide/GDD mentah → rapikan sebelum masuk vault. Commit hanya saat diminta (pola commit aman di bagian 5).
- **Prinsip kerja:** kode dulu, visual greybox; teks in-game bahasa Inggris; vault & komentar bahasa Indonesia; improvisasi boleh selama adiktif, intuitif, ramah mobile ([[01_LLM_Rules]]).

## 5. Jebakan & Keputusan Terbuka
- **Mengubah `*.project.json`** butuh restart `rojo serve` + user Connect ulang. Edit file `.luau` biasa tersinkron otomatis.
- **Jangan `git checkout` ke commit lain saat `rojo serve` jalan** (file hilang sesaat → Rojo crash). Untuk commit di branch lalu memajukan `main`, pakai `git update-ref refs/heads/main HEAD` lalu `git checkout main` (tidak mengubah file).
- **Rojo di Windows kadang mengirim file baru dua kali** ke Studio (modul ganda). `Loader` akan error "Nama modul ganda" → hapus salinan ganda di Studio atau Connect ulang.
- **DataStore Studio = DataStore live:** data uji ikut tersimpan (profil `BoiledSwan` berisi statistik uji). Mengubah bentuk profil = naikkan `DataConfig.SchemaVersion` + migrasi di `Profile.sanitize`.
- **Line ending:** git mengubah LF→CRLF; belum ada `.gitattributes` (jika `stylua --check` gagal, jalankan `stylua src`).
- **MemoryStore Studio = MemoryStore live** (sama seperti DataStore). Sesi uji Studio TIDAK memakai MemoryStore.
- **Keputusan terbuka di [[Inbox]]:** Level Requirement host (sistem level belum ada), angka kuota pulau & Global Timer per mode, repair lubang vs HP hull, istilah untuk NPC Fort.
