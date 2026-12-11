# Session Brief — Tour Guide untuk Agen Berikutnya

> **Terakhir ditulis ulang:** 2026-12-11 (Sesi poles Main Game Tahap 1 + visual laut & pipeline Blender selesai: `DeckCarry` lompat di kapal, keluar kemudi mulus tanpa lompat, orbit kamera Drone View 360° dengan zoom tetap, gerak kapal 2 mode `Anchored`/`Sailing` throttle W/S ±1, Lighting tropis Place 2, pipeline 3D Blender 5.3 lokal → Open Cloud, dan Lautan Semi-Stylized Skinned Mesh + Ombak Gerstner 4-titik). File ini selalu mencerminkan kondisi **terkini** (aturan: [[01_LLM_Rules]] bagian 6). Riwayat lengkap ada di [[Changelog]].

## 1. Game Ini Apa
Game Roblox multiplayer *survival-adventure* bajak laut: satu kru berlayar dengan satu kapal untuk menaklukkan lautan hexagonal berlapis sambil mempertahankan Fortress sampai **Final Siege**. Arsitektur **2-Place**: Lobby (15 pemain, persiapan & membentuk kru) → Main Game (private server per kru). Visi, pilar desain, dan player journey ada di [[00_Start_Here]].

## 2. Posisi Sekarang
- **Jalan & terverifikasi di Studio:**
  - **Fondasi Rojo Multi-Place** (`code/lobby.project.json`, `code/game.project.json`; `src/shared`, `src/serverShared`, `src/lobby`, `src/game`). `Shared`: `Config` (beku: `Balancing`, `Classes`, `Crew`, `Data`, `Economy`, `Lobby`, `Modes`, `Session`, `Ships`, `Ui`, `Waves`, `World`), `Net`, `Types`, `Utils`, `Ui/Greybox`, `Ui/HudMotion`.
  - **Place 1 (Lobby):** `PlayerDataService` (profil skema v3, session lock, autosave, statistik per mode), `CrewService` + Play Menu + **Pre-Departure Staging** di kapal host + `PlotService` + **Plot Showcase**.
  - **HUD Lobby v2 Style C & Animasi v2:** objek nyata di **`StarterGui`** (`LobbyHud`, `CurrencyHud`, `LobbyModals`, aset Figma — user mengatur tampilannya langsung di Studio; kode hanya menyambung lewat nama) + `Shared/Ui/HudMotion` sesuai [[Ref_UI_Animation_System]] (4-way HUD retraction, blur/dim, modal tilt-settle & swap, `MotionEdge`, stagger, popover, tooltip mouse-only, `scrollTo`, `crossFade`, `pop`/`countTo`, `screenTransition`).
  - **Place 2 — Sesi, Kapal (Tahap 1), Lautan Ombak & Lighting:**
    - `GameSessionService` (sesi kru MemoryStore + greybox HUD sesi).
    - `Workspace.AuthorityMode = Server`. Simulasi bersama `GameShared/ShipSimulation` + `GameShared/WaveMath` (`BindToSimulation`, 100% sinkron `time()`): **2 mode gerak** (`Anchored` saat `TargetSpeed == 0`, `Sailing` saat `> 0`; `W`/`S` ±1 dengan auto-repeat & bertahan saat dilepas), Dynamic Turning, kandas + damage bila masih `Sailing`, Push Ship, **apung 4-titik kapal** (Y + pitch `±6.5°` / roll `±5.5°` mengikuti ombak Gerstner), dan **`DeckCarry`** (`LinearVelocity` XZ agar melompat di kapal yang melaju/berbelok tidak terpental; otomatis lepas saat keluar sisi kapal).
    - `ShipService`: spawn kapal di dermaga Fort, `InputContext` `ShipControls` (`Sink = true`, termasuk **`LeaveHelm`** `E`/`Space`/`ButtonB` tanpa lompat), `HelmSeat.CanTouch/CanCollide = false`, `Jumping` dinonaktifkan selama memegang kemudi, respawn saat HP 0.
    - `ShipController`: kamera **Drone View orbit 360° & pitch `18°..72°`** dengan jarak zoom konstan (klik kanan `GetMouseDelta` / seret sentuh multi-touch / stik kanan gamepad), transisi masuk/keluar *ease-out* kubik, HUD kapal & tombol sentuh greybox (`Speed +/-`, `<`/`>`, `Leave Helm`).
    - **Lautan Semi-Stylized ala *Sea of Thieves* (`OceanController` + `WorldService`):** `2 × 2` ubin Skinned Mesh `ReplicatedStorage.Assets.OceanPatch` (`560 × 560` stud, 225 bone/ubin, snap per 20 stud) dengan peredaman tepi persegi mulus menuju 4 bidang horizon luar (`4200` stud) + VFX busa haluan/buritan (`ParticleEmitter` native) + tint bawah air + Terrain Water tersembunyi di `SeaLevel - 3.8` untuk renang native. Attribute `Workspace.WaveIntensity` siap dipakai Event Badai.
    - **Lighting Tropis Place 2:** Warm Tropical Pirate Daylight (`ClockTime = 15.6`, `Atmosphere`, `ColorCorrection`, `Bloom`/`SunRays` tipis, `Terrain.Clouds`, `DepthOfField` mati agar ringan di HP).
    - **Pipeline 3D Blender 5.3 Lokal → Open Cloud → Studio:** terverifikasi (`PirateBarrel` `139578843051711` di `Workspace.PirateBarrel`, `OceanPatch` `104191155213467` di `ReplicatedStorage.Assets.OceanPatch`).
- **Setengah jadi:**
  - Ikon **Logbook, Shop, Quest** belum diekspor dari Figma (batas panggilan Figma MCP Starter) → masih emoji `Glyph` di dalam `Icon` (`Icon2/Logbook` 12:502, `Icon2/Shop` 10:109, `Icon2/DailyQuest` 10:112).
  - Isi panel Play Menu & Staging masih greybox (belum didesain di Figma); Shop, Classes, Inventory, Quests, Logbook masih modal placeholder.
  - Teleport live Lobby → Place 2, uji multi-pemain (Crew/Staging + kapal 2 pemain di Place 2), BUG-001, dan uji HP sungguhan belum dilakukan.
  - Model 3D masih greybox: `StarterShip` (`SH-02`), Dock (`LB-02`), Plot Showcase (`LB-03`), Meja Peta (`LB-09`), pulau Fortress/uji (`GM-02`). Lighting tropis baru dipasang di Place 2 (belum di Lobby).
- **Belum dimulai:** gameplay Main Game Tahap 2 (Map Generator hex + 2 kabut + Beacon) & Tahap 3 (meriam bird's-eye), sistem repair hull, Fort upgrade/Merchant, barrel gameplay, AI kru/musuh, Global Timer & Final Siege, shop, quest, monetisasi.

## 3. Kerjakan Berikutnya (Urut)
0. **Pastikan kedua place sudah disimpan & commit bila diminta user:**
   - Place 1 (`Lobby`): `StarterGui` berisi `LobbyHud`, `CurrencyHud`, `LobbyModals`.
   - Place 2 (`game`): `ServerStorage.Assets.Ships.StarterShip`, `ReplicatedStorage.Assets.OceanPatch`, `ServerStorage.LegacyPrototype`, `Workspace.AuthorityMode = Server`, Lighting tropis.
1. **Gameplay inti Main Game (prioritas utama, 3 tahap disetujui user):**
   - ~~Tahap 1 kapal berlayar + lautan ombak~~ selesai → uji 2 pemain di Place 2 (Test → Server & Clients) untuk memastikan prediksi kapal, `DeckCarry`, dan ombak sinkron antar pemain.
   - **Tahap 2: Map Generator hex** (`Map_and_Exploration`) — ganti pulau uji `Config.World.TestIslands` dengan grid hex pointy-top berlapis, 2 kabut, dan Beacon (kuota pulau sementara tandai `*(AI)*`, [[Inbox]] #2 masih terbuka).
   - **Tahap 3: Meriam bird's-eye** (`Ship_and_Fortress`) — klaim meriam, kamera bird's-eye + cone, timing bar minigame, feedback *crunchy*.
2. **Polish UI Lobby & 3D (bila user minta di sela kode):**
   - Lengkapi 3 ikon Figma (Logbook, Shop, Quest) + desain panel Play Menu & Staging di Figma (`LB-04`).
   - Ganti model 3D greybox prioritas (mis. `SH-02` `StarterShip` sesuai [[Ref_Ship_Beginner_Hull]] atau `LB-09` `HostMapTable`) lewat pipeline **Blender 5.3 lokal → `.glb` → Open Cloud**.
   - Terapkan Lighting tropis yang serasi ke Place 1 (`Lobby`).
3. **Uji teleport live + multi-pemain** (publish kedua place → Host → Start → Set Sail → Place 2).

## 4. Cara Kerja Praktis
- **Semua perintah kode dari folder `code/`:** sync Lobby `rojo serve lobby.project.json` (port `34872`); Main Game `rojo serve game.project.json --port 34873`. Format & lint: `stylua src` lalu `selene src` (butuh `BypassSandbox: true` karena shim Rokit di luar workspace).
- **Studio:** Lobby `98497258283953`, Main Game `119005176932345`, universe `9933626870`.
- **Pipeline 3D (Arahan User — WAJIB DIIKUTI):** Gunakan **Blender 5.3 lokal** (`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe --background --python ...`), ekspor `.blend` + `.glb` ke `code/assets/models/` (sudah di-approve di MCP Permissions Place 2), lalu upload via `open_cloud_invoke` + `insert_asset` mengikuti skill `rbx-import-asset` (verifikasi & perbaiki skala/warna/orientasi/anchoring). **JANGAN pakai Ropilot dan JANGAN buat model langsung dengan generator mesh Studio MCP.**
- **Figma & UI:** file `pJp7FXk2DIMR8mJ1wzcjwR`, halaman `Lobby HUD v2` (9:109), `RobloxExport` → PNG 2x → buang latar putih → localhost `upload_image` → objek nyata di `StarterGui`. Detail: [[Asset_Pipeline]] bagian B & D.
- **Istilah & Gaya Kerja:** pemain punya **Class** (gratis: `Deckhand`); **Role** hanya untuk Ship Crew AI. Ikuti [[01_LLM_Rules]] bagian 8 (bahasa Indonesia santai & singkat, pendapat dulu, konfirmasi sebelum desain besar, commit hanya saat diminta).

## 5. Jebakan & Keputusan Terbuka
- **Server Authority (Place 2):** di dalam `BindToSimulation`, hanya tulis Attribute pada instance terprediksi (JANGAN simpan state per-frame di tabel Lua lokal — tidak ikut rollback!); `Destroy`/reparent dilarang (catat niat di Attribute, eksekusi di `PostSimulation`). Wajib pakai `time()`, bukan `os.clock()`.
- **Lautan & Terrain Water (Place 2):** `WorldService` memanggil `Terrain:Clear()` lalu mengisi Terrain Water di `SeaLevel - 3.8` (`WaterTransparency = 1`) — **jangan naikkan `SwimWaterOffset` di atas palung ombak terdalam** atau kotak biru cyan Terrain akan menembus visual ombak Gerstner! Daratan baru wajib masuk `World.Landmasses` agar kapal bisa kandas.
- **Impor GLB Blender → Studio:** glTF selalu masuk pada skala `1 m = 1 stud` (kalikan `1 / 0.28`), rotasi Y acak, `Anchored = false`, dan warna polos tanpa tekstur di-reset abu-abu `(163, 162, 165)`. **`SurfaceAppearance.ColorMap` tidak bisa dibaca `LocalScript` saat runtime** (lacking capability Plugin) — simpan asset ID tekstur di `Config` bila dipakai ulang klien (`WaveConfig.Ocean.HorizonTextureId`).
- **UI StarterGui & Figma:** selalu `ZIndexBehavior = Sibling`; jangan taruh gambar latar di dalam TextLabel; pisahkan isi kontainer ber-`UIListLayout`; lupa save place = HUD/template hilang. Aset Model/Image Open Cloud bersifat permanen (hanya bisa diarsip di Creator Dashboard).
- **Rojo & Git:** ubah `*.project.json` butuh restart `rojo serve`; Rojo di Windows kadang mengirim file baru ganda (cek duplikat sebelum Play!). Pesan `rbxassetid://203785492` di console berasal dari file place. **Status git:** commit terakhir `79555bb`; seluruh perubahan sesi ini (`DeckCarry`, `LeaveHelm`, orbit Drone View, 2 mode `Anchored`/`Sailing`, `WaveConfig`/`WaveMath`/`OceanController`, `code/assets/models/`, dan update vault) **belum di-commit**. Jangan pernah ikutkan `vault/.obsidian/workspace.json`.
- **Keputusan terbuka di [[Inbox]]:** Level Requirement host, kuota pulau & Global Timer per mode, repair lubang vs HP hull, istilah NPC Fort.
