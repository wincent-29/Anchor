# Session Brief — Tour Guide untuk Agen Berikutnya

> **Terakhir ditulis ulang:** 2026-12-11 (Main Game Tahap 1 selesai: kapal bisa dilayarkan dengan Server Authority — kemudi, 3 tingkat layar, Dynamic Turning, kandas, Push, respawn dermaga). File ini selalu mencerminkan kondisi **terkini** (aturan: [[01_LLM_Rules]] bagian 6). Riwayat lengkap ada di [[Changelog]].

## 1. Game Ini Apa
Game Roblox multiplayer *survival-adventure* bajak laut: satu kru berlayar dengan satu kapal untuk menaklukkan lautan hexagonal berlapis sambil mempertahankan Fortress sampai **Final Siege**. Arsitektur **2-Place**: Lobby (15 pemain, persiapan & membentuk kru) → Main Game (private server per kru). Visi, pilar desain, dan player journey ada di [[00_Start_Here]].

## 2. Posisi Sekarang
- **Jalan & terverifikasi di Studio:**
  - Fondasi Rojo Multi-Place (`code/lobby.project.json`, `code/game.project.json`; `src/shared`, `src/serverShared`, `src/lobby`, `src/game`). `Shared`: `Config` (beku; termasuk `Config.Ui`), `Net`, `Types`, `Utils`, `Ui/Greybox`, `Ui/HudMotion`.
  - `PlayerDataService` (profil skema v3, session lock, autosave, statistik per mode). `CrewService` + Play Menu + **Pre-Departure Staging** di kapal host + `PlotService` + **Plot Showcase**.
  - **HUD Lobby v2 Style C:** objek nyata di **`StarterGui`** (`LobbyHud`, `CurrencyHud`, `LobbyModals`) memakai aset Figma — **user mengatur tampilannya langsung di Studio**; tersimpan di file place. `LobbyHudController`, `CurrencyHudController`, dan PLAY di `PlayMenuController` hanya **menyambung lewat nama** (klik, animasi, data). Asset ID & alur impor: [[Asset_Pipeline]] bagian B; PNG di `code/assets/ui/`.
  - **Sistem animasi UI v2** `Shared/Ui/HudMotion` sesuai [[Ref_UI_Animation_System]] (bagian 10–11 = analisis frame): 4-way HUD retraction, blur + dim (tap dim = tutup), modal **tilt-settle**, **modal swap** (modal tidak pernah bertumpuk; `openModal(m, true)` untuk dialog di atas modal), sub-panel ber-Attribute **`MotionEdge`** meluncur dari tepi, stagger, popover, hover/press, tooltip (hanya mouse), `scrollTo` (tab → section), `crossFade`, `pop` + `countTo` (aktif di HUD mata uang), `screenTransition(onCovered)` untuk 3D Stage, skala HUD otomatis untuk HP.
  - **Place 2:** `GameSessionService` mengikat sesi kru dari MemoryStore; greybox HUD sesi.
  - **Place 2 — kapal (Tahap 1):** `Workspace.AuthorityMode = Server`. Simulasi bersama `GameShared/ShipSimulation` (`BindToSimulation`, state di Attribute `Hull`, kontrol server di `ReplicatedStorage.ShipControls.<Ship>`), `ShipService` (spawn di dermaga Fort, `InputContext` "ShipControls" per pemain, Take the Helm / Push Ship, kru di `DeckSpawn`, respawn saat HP 0), `WorldService` (laut terrain + Fort + pulau uji berbeting di `World.Landmasses`), `ShipController` (Drone View, HUD kapal & tombol sentuh greybox). Terverifikasi 1 pemain.
- **Setengah jadi:**
  - Ikon **Logbook, Shop, Quest** belum diekspor dari Figma (batas panggilan Figma MCP paket Starter) → masih glyph emoji (TextLabel `Glyph` di dalam `Icon`); setelah diupload, isi `Icon.Image` di Studio lalu hapus `Glyph`. Komponen sumbernya: `Icon2/Logbook` (12:502), `Icon2/Shop` (10:109), `Icon2/DailyQuest` (10:112).
  - Isi panel Play Menu (Create Crew / Active Crews / Staging) masih greybox — belum didesain di Figma.
  - Shop, Classes, Inventory, Quests, dan isi Logbook masih membuka modal "coming soon".
  - Teleport Lobby → Place 2 belum diuji di server live; uji multi-pemain Crew/Staging belum; BUG-001 belum dikonfirmasi.
  - Kapal belum diuji multi-pemain (prediksi di klien non-juru-mudi) dan di HP sungguhan.
- **Belum dimulai:** gameplay Main Game lainnya (map hex, meriam, Fort, musuh, timer, repair, barrel), shop, quest, monetisasi, achievements.

## 3. Kerjakan Berikutnya (Urut)
0. **Pastikan place Lobby sudah disimpan** — `StarterGui` harus berisi `LobbyHud`, `CurrencyHud`, `LobbyModals`. Jika hilang, bangun ulang dari aset di [[Asset_Pipeline]] bagian B dengan nama sesuai kontrak [[Design_Backlog]].
1. **Lengkapi 3 ikon** (Logbook, Shop, Quest): ekspor PNG dari Figma (atau minta user mengekspor), buang latar putih, upload, pasang di Studio. Lihat jebakan ekspor di bagian 5.
2. **Desain panel Play Menu & Staging di Figma** (Style C, aturan [[01_LLM_Rules]] bagian 1; Staging ikuti pola party pad di [[Ref_UI_Animation_System]] bagian 10–11 + kontrak [[Design_Backlog]] `LB-04`), lalu impor sebagai objek `StarterGui` dan ubah `PlayMenuController` jadi penyambung (isi daftar dinamis seperti member/crew list boleh tetap dibuat kode dari template di Studio).
3. **Uji teleport live + multi-pemain** (Host → Start → Set Sail; Join/Invite/Kick; showcase per pemain).
4. **Gameplay inti Main Game (rencana 3 tahap disetujui user):** ~~Tahap 1 kapal berlayar~~ selesai → uji 2 pemain di Place 2 (Test → Server & Clients) → **Tahap 2 Map Generator hex** (ganti pulau uji `Config.World.TestIslands`; kuota pulau sementara tandai *(AI)*, [[Inbox]] #2 masih terbuka) → **Tahap 3 meriam bird's-eye** ([[Ship_and_Fortress]], [[Map_and_Exploration]]).

## 4. Cara Kerja Praktis
- **Semua perintah dari folder `code/`:** sync Lobby `rojo serve lobby.project.json` (port `34872`); Main Game `rojo serve game.project.json --port 34873` (Connect di Studio yang sesuai port). Format & lint: `stylua src` lalu `selene src`.
- **Studio:** Lobby placeId `98497258283953`, Main Game `119005176932345`, universe `9933626870`.
- **Figma:** file `pJp7FXk2DIMR8mJ1wzcjwR`, halaman `Lobby HUD v2` (9:109). Komponen UI di section `Components v2` (10:115), potongan tanpa teks siap ekspor di section `RobloxExport`. Panggilan `use_figma` memakai skillNames `resource:figma-use`.
- **Pipeline aset UI:** potongan Figma tanpa teks → PNG 2x → buang latar putih (skrip color-to-alpha terhadap warna sudut, hanya area yang tersambung ke tepi) → sajikan via `python -m http.server` di localhost → `upload_image` (Studio MCP) → pasang di objek `StarterGui` (`SliceCenter` dalam piksel gambar, `SliceScale` 0.5). Detail: [[Asset_Pipeline]] bagian B.
- **Menguji UI:** Play, lalu `user_mouse_input` dengan `instance_path` ke tombol; screenshot MCP saat Play kini merender HUD. HUD juga terlihat di mode Edit (StarterGui).
- **Istilah:** pemain punya **Class**; **Role** hanya untuk Ship Crew AI. Class gratis: `Deckhand`.
- **Gaya kerja user:** lihat [[01_LLM_Rules]] bagian 8 (bahasa Indonesia santai & singkat, pendapat dulu, enhance prompt lalu konfirmasi untuk desain besar, user memeriksa sebelum masuk vault, bersihkan sisa). Commit hanya saat diminta.

## 5. Jebakan & Keputusan Terbuka
- **ScreenGui dari skrip default `ZIndexBehavior.Global`** → gambar latar menimpa isi. Selalu set `Sibling`.
- **Anak selalu digambar di atas induk** (mode Sibling): jangan taruh gambar latar di dalam TextLabel/TextButton — pakai Frame/ImageButton dengan anak `Label` (contoh plakat `Title` > `Label`).
- **HUD hidup di file place:** lupa menyimpan place = HUD hilang. Mengganti nama elemen di Studio memutus sambungan kode.
- **UIListLayout ikut mengatur `Art`** → isi kontainer berlayout dipisah ke frame dalam (contoh `CurrencyHud` > `Container` > `Items`).
- **Ekspor Figma MCP datang di atas latar putih** (alpha 255) → wajib dibuang sebelum upload. `upload_image` menolak URL Figma ("not trusted"); pakai localhost. Batas panggilan Figma MCP (Starter) bisa habis; kredit Figma AI reset harian.
- **Aset Image Roblox tidak bisa dihapus/di-archive** lewat API — 12 upload awal berlatar putih tertinggal (tidak dipakai).
- Mengubah `*.project.json` butuh restart `rojo serve`. Jangan `git checkout` ke commit lain saat `rojo serve` jalan (pakai `git update-ref refs/heads/main HEAD`). Rojo di Windows kadang mengirim modul ganda.
- DataStore & MemoryStore Studio = live. Mengubah bentuk profil → naikkan `DataConfig.SchemaVersion` + migrasi.
- Line ending LF→CRLF (belum ada `.gitattributes`); jika `stylua --check` gagal, jalankan `stylua src`.
- Pesan `rbxassetid://203785492 ... Asset type does not match` di console berasal dari file place, bukan kode.
- **Keputusan terbuka di [[Inbox]]:** Level Requirement host, kuota pulau & Global Timer per mode, repair lubang vs HP hull, istilah NPC Fort.
- **Animasi:** semua angka di `Config.Ui.Motion`; desainer cukup memberi Attribute `MotionEdge` / nama `StaggerList` di Studio. `require(HudMotion)` dari `execute_luau` = instance modul terpisah (tidak berbagi state dengan controller) — uji alur nyata lewat `user_mouse_input`.
- **Server Authority (Place 2):** kode di dalam fungsi `BindToSimulation` hanya boleh menulis Attribute instance terprediksi; `Destroy`/reparent dilarang (catat niat di Attribute, eksekusi di `PostSimulation`). Gunakan `time()`, bukan `os.clock`. Server menulis kontrol non-prediksi (helm, push, respawn) di `ReplicatedStorage.ShipControls`. `AuthorityMode` hanya bisa diubah manual di Properties Workspace.
- **Place 2 dibangun kode:** `WorldService` memanggil `Terrain:Clear()` lalu mengisi laut — terrain buatan tangan di place akan hilang saat Play. Daratan baru wajib di `World.Landmasses` agar kapal bisa kandas.
- **Belum di-commit:** pekerjaan kapal Tahap 1 (`code/src/game/*`, `Config.Ships`, `Config.World`) + update vault ini (jangan ikutkan `vault/.obsidian/workspace.json`). **Place 2 belum disimpan** (template `StarterShip`, `LegacyPrototype`, `AuthorityMode`).
