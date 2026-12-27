# Architecture: Rojo Multi-Place & Roblox Studio MCP Workflow

> [!NOTE]
> **Status:** Implemented (2026-12-11) — struktur di bawah sudah aktif. `default.project.json` lama dihapus. Sync Lobby: `rojo serve lobby.project.json` (port `34872`); Main Game: `rojo serve game.project.json --port 34873` — **tiap Studio harus Connect ke port place-nya sendiri** (Place 2 pernah tersambung ke port Lobby sehingga `LobbyServer` ikut masuk).  
> Terkait: [[00_Start_Here]] | [[Config_Design]] | [[Asset_Pipeline]]

## 1. Rencana Struktur Multi-Place Rojo (`code/`)
Karena game memakai arsitektur **2-Place** (Lobby & Main Game), repo `code/` akan dimigrasikan menjadi **3 folder sumber** dengan 2 file proyek Rojo:

```text
code/
├── lobby.project.json       # Build/Sync untuk Place 1 (Lobby) -> mount shared + lobby
├── game.project.json        # Build/Sync untuk Place 2 (Main Game) -> mount shared + game
├── magiclab.project.json    # Showcase Arcane Staff, hanya untuk baseplate kosong
├── rokit.toml               # Toolchain: rojo@7.7.0, StyLua@2.6.0, selene@0.33.0
├── selene.toml              # Linter std = "roblox"
├── stylua.toml              # Formatter standar tim (tabs, 120 kolom)
└── src/
    ├── shared/              # Dipakai kedua Place -> ReplicatedStorage/Shared
    │   ├── Config/          # Semua ModuleScript balancing (lihat [[Config_Design]])
    │   ├── Types/           # Definisi tipe Luau (PlayerProfile, ShipLoadout, dll.)
    │   ├── Net/             # Definisi kontrak RemoteEvent / RemoteFunction
    │   └── Utils/           # Helper murni (HexMath, MathUtils, FilterText, dll.)
    ├── lobby/               # Khusus Place 1 (Lobby)
    │   ├── Server/          # ServerScriptService/LobbyServer (DataStore, Dock, Matchmaking, Shop, Gacha)
    │   ├── Client/          # StarterPlayerScripts/LobbyClient (Play UI, Plot Showcase, Shop UI)
    │   └── Replicated/      # ReplicatedStorage/LobbyShared
    └── game/                # Khusus Place 2 (Main Game)
        ├── Server/          # ServerScriptService/GameServer (MapGen, Ship, Cannon, Fort, AI, Siege, Scoring)
        ├── Client/          # StarterPlayerScripts/GameClient (Drone Cam, Cannon Minigame, Hex Map, HUD, Tutorial)
        └── Replicated/      # ReplicatedStorage/GameShared
```

## 1.1 Pola Bootstrap & Kontrak yang Sudah Diimplementasi *(AI)*
- **Satu Script per sisi:** `LobbyServer/Main.server.luau` & `LobbyClient/Main.client.luau` (sama untuk Game). Semua logika ada di ModuleScript `Server/Services/` dan `Client/Controllers/`, dimuat `Shared.Utils.Loader` dengan siklus `Init()` (sinkron) → `Start()` (boleh yield).
- **Kontrak Remote (`Shared.Net`):** Semua Remote didaftarkan HANYA di `shared/Net/Definitions.luau` (Kind, Direction, Places). Server memanggil `Net.initServer("Lobby"|"Game")` sekali → folder `ReplicatedStorage.Remotes`. Akses via `Net.event(name)` / `Net.unreliableEvent(name)` / `Net.func(name)`; nama tak terdaftar = error. `RemoteFunction` hanya arah klien → server.
- **Server bersama (`src/serverShared` → `ServerScriptService.ServerShared`):** Modul server yang dipakai kedua Place (tidak terlihat klien), misal `Services/PlayerDataService`. Bootstrap memuat `ServerShared/Services` + `Services/` Place lewat `Loader.loadFolders`.
- **Config (`Shared.Config`):** `init.luau` menggabungkan semua modul domain & membekukannya rekursif (`Utils.Freeze.deep`).
- **Utils server authority:** `Utils.Guard` (validasi number finite/rentang/integer, string UTF-8, enum, jarak) & `Utils.RateLimiter` (token bucket per pemain).

## 2. Pola `CollectionService` Tags (Anti-Script Tersebar)
- **Aturan Wajib:** Jangan menaruh `Script`/`LocalScript` langsung di dalam objek `Workspace`, `Tool`, atau `ScreenGui` (susah dilacak di Git, boros memori jika di-clone, rawan duplikasi).
- **Solusi:**
  1. Beri **Tag** (`CollectionService`) dan **Attributes** pada prefab di Studio (misal: `ShipHullSection`, `CannonSeat`, `PushShipPrompt`, `ResourceContainer`, `IslandBeacon`, `FortMerchant`, `ShipBarrel`).
  2. Satu Controller terpusat di `Server/` atau `Client/` mendengarkan `GetTagged`, `GetInstanceAddedSignal`, dan `GetInstanceRemovedSignal` untuk memasang perilaku secara otomatis dan membersihkannya saat objek dihapus (*cleanup/Maid/Trove*).

## 3. Pembagian Peran: Rojo + Git vs Roblox Studio MCP
| Alat | Tanggung Jawab Utama | Dilarang Dipakai Untuk |
| :--- | :--- | :--- |
| **Rojo + Git (`code/`)** | 100% kode `.luau`, `Config` ModuleScripts, definisi `Net`/Remote, formatting **StyLua**, linting **Selene**, version control & worktree | Menyimpan file binary besar (`.rbxm`/mesh/audio) |
| **Roblox Studio MCP** | Inspeksi hierarki `Workspace`/`ReplicatedStorage` (prefab pulau, kapal, Fort), pengecekan properti/Tag/Attribute, penataan posisi & layout UI/3D di Studio, verifikasi hasil sync | Menulis atau mengedit skrip logika langsung di dalam Studio tanpa masuk `code/src/` |

## 3.1 Koneksi Tool MCP Aktif *(AI)*
| Tool | Status (2026-12-11) | Peran dalam Proyek |
| :--- | :--- | :--- |
| **Roblox Studio MCP** | Terhubung — Place `Lobby` (placeId `98497258283953`) & Place `game` / Main Game (placeId `119005176932345`), universeId `9933626870` | Inspeksi hierarki, greybox 3D/UI, playtest & baca console |
| **Blender 5.3 Lokal** | `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` | Pembuatan semua model 3D + tekstur PBR → `.glb` ([[Asset_Pipeline]]) |
| **Figma MCP** | Terhubung ke akun student **wincent004's team** (keputusan user 2026-12-18: file baru dibuat di tim ini, bukan tim lain). File: `Lobby Panels` (`538ifnmSWwhhIdUK1WwvY6`); file lama `Lobby HUD v2` ada di akun lain | Desain potongan UI Style C & ikon → `StarterGui` |

## 4. Checklist Migrasi Tahap Awal (MVP Langsung Kedua Place)
1. Tambah `stylua` dan `selene` ke `code/rokit.toml` + buat `code/stylua.toml`.
2. Buat `lobby.project.json` & `game.project.json` serta folder `src/shared`, `src/lobby`, `src/game` (**target MVP mencakup Place 1 Lobby & Place 2 Main Game sekaligus**).
3. Validasi `rojo sourcemap` dan `selene src/` berjalan bersih tanpa error.

## 5. Menggeser Fortress & Pulau Langsung di Main Game (keputusan user 2026-12-24)
Place `design` yang lama **tidak dipakai lagi**. Layout yang boleh digeser user ada di `Workspace.Design` Main Game (mode Edit). **Saat Play geserannya langsung terpakai**, tanpa sync. Angka balancing tetap di `Config`.

| Bagian | Letak |
|---|---|
| Data bentuk & letak | `Shared/Config/Plans/<Nama>Plan`; Config lain membacanya |
| Yang digeser user | `Workspace.Design.<Nama>`: `Fortress` di pusat `(0, 0, 0)`, pulau tier 1 di Z -420 & -620, tier 2 di Z -930 & -1300, Corsair's Hollow (tier 3, referensi) di Z -1840, Timberfall Chute, Floodgate Valley, & Pinewatch Fort (tier 3) di Z -2560, -3280, & -4000, Chained Island di Z -4720 (Havenbrook) & -5180 (Signal Cove, Redtide Hold). Letak pastinya: `TARGETS` di `GameServer.Design` |
| Model jadi | Folder `Look` di dalamnya: terkunci, hanya untuk dilihat. Balok di bawahnya tembus pandang tapi bisa diklik (menampilkan: pilih isi `Blocks`, `Transparency` = 0) |
| Membaca geseran | `Shared/Design/PlanRead`; saat Play: `Shared/Design/LivePlans` (dipanggil `Config` sebelum Config lain) |
| Alat agen | `GameServer.Design` (`push` / `pull`) + `code/tools/design_plan.py` |

**Penanda Fortress:** kotak oranye = gerbang (ukurannya ikut), baji kuning = titik bangun (ujung rendah = depan), bola biru = pusat bagian HP, baji merah = retakan, bola hijau = spawn, kapal, Beacon, Merchant; baji cokelat = barrel stok. **Pulau:** merah = musuh, biru = tool, cokelat = container, kuning = X, hijau = Beacon & tempat datang.

**Yang bisa dilakukan user:** menggeser & memutar (mendatar) semuanya; menggandakan dan menghapus tanaman, balok, serta titik `Enemy`, `Tool`, `Container`, `Mark` (nama baru diberi otomatis). Penanda lain hanya bisa digeser.
- **Balok digeser = tampil polos:** model 3D-nya tidak cocok lagi, jadi tempat itu memakai layout polos (`plan.Edited`) sampai modelnya dibuat ulang ([[System_Notes]] "Model Fortress", [[Island_SOP]]). Penanda & tanaman tidak memicu ini. Pulau per potongan pernah dicoba dan **ditolak user demi performa** (2026-12-24, git `3b6efb8`); jangan diusulkan lagi tanpa alasan baru.
- `Workspace.Design` dibuang dari dunia saat server mulai, juga di server live. **Place yang di-publish membawa geserannya**, walau belum masuk repo.
- Data di repo berubah setelah `push` → layout diabaikan dengan peringatan `[Design]` di Output. Jadi agen yang mengubah Plan wajib `pull` dulu, lalu `push` lagi.

**Saat user bilang "sync"** (menulis geseran ke repo & git), di Main Game mode Edit:
1. `return require(game.ServerScriptService.GameServer.Design.Fresh)().pull("Fortress")` (atau `"ThreePalms"`). Tunjukkan daftar perubahannya ke user dulu, kecuali user sudah bilang langsung.
2. Baris JSON-nya → `python tools/design_plan.py Fortress < perubahan.json` (dari `code/`) → `stylua src` → cek `git diff`.
3. Setelah Rojo menyinkronkan: `require(game.ServerScriptService.GameServer.Design.Fresh)().push("Fortress", true)`, lalu simpan place.
4. Cek jalur jalan kaki, gerbang, dan meriam ([[Content_Workflow]] 2.4 langkah 3). Bila balok berubah, buat ulang modelnya.

**Pulau baru:** `Plans/<Nama>Plan` + 1 baris di `IslandPlansConfig` + 1 baris di `TARGETS` (`src/game/Server/Design`), lalu `push` (supaya user bisa melihatnya tanpa Play). Papan tier-nya otomatis; perlebar `SEA_*` bila tidak muat. Titik `Enemy` diisi urut nama (E01 dulu).
**Batasan:** hanya Part kotak, Wedge, dan CornerWedge; warna ikut Attribute `Tone`; jenis tanaman baru perlu masuk generator.

> **Magic Lab** (Arcane Staff) tidak ikut Main Game karena langsung memindahkan pemain ke arenanya. Kodenya tetap di `src/magiclab`; melihatnya: baseplate kosong + `rojo serve magiclab.project.json --port 34874`.
