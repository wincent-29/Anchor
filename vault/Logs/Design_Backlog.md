# Design Backlog — Aset yang Perlu Dimodelkan & Didesain

Daftar semua hal yang **perlu dibuat versi final** oleh desainer atau tool desain (Blender, Figma, ElevenLabs, dll.): model 3D, UI/HUD, ikon, VFX, SFX, dan animasi. Sesuai [[01_LLM_Rules]] bagian 1.1, semua item dibuat **greybox** lebih dulu; backlog ini memastikan tidak ada greybox yang terlupa saat fase polish. Kembali ke [[00_Start_Here]].

---

## Aturan Pengisian
- **Wajib dicatat:** Setiap kali agen membuat greybox, atau menemukan kebutuhan aset di desain/kode, tambahkan 1 baris di tabel area terkait. Item yang sudah ada cukup diperbarui statusnya, jangan dibuat baris ganda.
- **Kontrak:** Isi nama instance, `CollectionService` Tag, dan Attribute yang dipakai kode. Aset final **wajib** memakai kontrak yang sama agar bisa langsung menggantikan greybox tanpa mengubah kode.
- **Jadi Task:** Saat item siap dikerjakan versi final, buat catatan di `Tasks/` ([[_Task_Template]]), lalu tulis nama catatannya di kolom `Task`.
- **Status:**
  - `Planned` — sudah tercatat, greybox belum dibuat.
  - `Greybox` — greybox sudah ada di Studio & dipakai kode.
  - `Ready for Final` — mekanik sudah terbukti jalan; aset final boleh dikerjakan.
  - `In Production` — aset final sedang dibuat (lihat kolom `Task`).
  - `Final` — aset final sudah menggantikan greybox.
- **Kategori:** `Model 3D` | `UI` | `Ikon` | `VFX` | `SFX` | `Animasi` | `Environment`
- **Tool:** `Blender` | `Figma` | `Studio` (native: ParticleEmitter/Beam/Tween) | `ElevenLabs` | `Lainnya`

---

## Place 1: Lobby
| ID | Item | Kategori | Kontrak (Nama / Tag / Attribute) | Tool Final | Status | Referensi | Task |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| LB-01 | Pulau Lobby & jalur utama | Environment | *(ditentukan saat greybox)* | Blender / Studio | Planned | [[Core_Loop_and_Progression]] | - |
| LB-02 | Dock multi-lokasi + *finger pier* (boat slip per pemain) | Model 3D | `Workspace.Lobby.Docks` > Model `DockA/B/C` (`MainPath`, `FingerPier*`, `Water`); Part tak terlihat `BoatSlip1..15` bertag `BoatSlip` (Attribute `SlipIndex`, `DockName`; server mengisi `OwnerUserId`). Kapal pemain di-*clone* ke `Workspace.LobbyShips` > `Ship_<UserId>` | Blender | Greybox | [[Core_Loop_and_Progression]] | - |
| LB-03 | Plot Showcase: papan statistik & *mannequin* avatar | Model 3D + UI | `Workspace.Lobby.Showcases` > Model `Showcase1..15` bertag `PlotShowcase` (Attribute `SlipIndex`, `DockName`; server mengisi `OwnerUserId`), PrimaryPart `Pad`; Part `StatsBoard` (sisi Front menghadap jalur; server memasang SurfaceGui `StatsGui` > `Container` > `Title`, `ModeHeader`, `Mode_<Mode>`, `Damage_Enemies`, `Damage_Ships`, `EnemiesKilled`, `Repairs`, `Playtime`); Part `MannequinSpot` (kaki mannequin di atas sisi atas, menghadap LookVector; server menaruh Model `Mannequin`). Tiang `BoardPostL/R` dekorasi saja | Blender / Figma (papan) | Greybox | [[Core_Loop_and_Progression]], [[Systems_and_UX]] | - |
| LB-04 | Play Menu (Host, daftar host, Invite, Join/Ask to Join) | UI | ScreenGui `PlayMenu` > TextButton `PlayButton`; Frame `PlayPanel` > `LeftColumn` (`ModeButton`, `VisibilityButton`, `MaxPlayersButton`, `HostButton` / `Members`, `InviteList`, `LeaveButton`, `StartButton`; saat Staging: `ClassButton`, `ModeButton`, `CustomizeShipButton`, `RequestModeRow`, `RequestShipButton`, `OfferComponentsButton`, `CancelStagingButton`, `SetSailButton`) & `RightColumn` > ScrollingFrame `CrewList` (`JoinButton`/`AskButton`); Frame `Toast` (notifikasi + Terima/Tolak). Dibuat oleh `LobbyClient/Controllers/PlayMenuController` memakai `Shared.Ui.Greybox` | Figma | Greybox | [[Core_Loop_and_Progression]] | - |
| LB-09 | Meja peta hosting (buka Play Menu secara manual) | Model 3D | `Workspace.Lobby.HostMapTable` > Part `TableTop` bertag `HostMapTable` (klien menambah ProximityPrompt `HostPrompt` "Plan Voyage") | Blender | Greybox | [[Core_Loop_and_Progression]] | - |
| SH-02 | Kapal awal (template) | Model 3D | `ServerStorage.Assets.Ships.StarterShip` (Attribute `ShipId`; PrimaryPart `Hull`; Part `Deck` berisi Attachment `DeckSpawn1..4` sebagai posisi berdiri kru saat Staging) | Blender | Greybox | [[Ship_and_Fortress]] | - |
| LB-05 | HUD mata uang (Pearl / Black Pearl) | UI | ScreenGui `CurrencyHud` > Frame `Container` > TextLabel `PearlLabel`, `BlackPearlLabel`; data dari Remote `ProfileChanged` (dibuat oleh `LobbyClient/Controllers/CurrencyHudController`) | Figma | Greybox | [[Ref_UI_Pirate_Sailing_HUD]] | - |
| LB-06 | Ikon Pearl & Black Pearl | Ikon | - | Figma | Planned | [[Ref_UI_Pirate_Sailing_HUD]] | - |
| LB-07 | Shop UI (Ship Components, Transmog, Buffs, Crew AI) | UI | *(ditentukan saat greybox)* | Figma | Planned | [[Core_Loop_and_Progression]], [[Ship_and_Fortress]] | - |
| LB-08 | Daily Quest UI | UI | *(ditentukan saat greybox)* | Figma | Planned | [[Core_Loop_and_Progression]] | - |

## Place 2: Main Game
| ID | Item | Kategori | Kontrak (Nama / Tag / Attribute) | Tool Final | Status | Referensi | Task |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| GM-01 | HUD sesi (mode & jumlah kru di kapal) | UI | ScreenGui `SessionHud` > Frame `Container` > TextLabel `ModeLabel`, `CrewLabel`; data dari Attribute Workspace `SessionMode`, `SessionCrewSize`, `SessionIsTest` (dibuat `GameClient/Controllers/SessionHudController`) | Figma | Greybox | [[Systems_and_UX]] | - |

## Shared / Lintas Place
| ID | Item | Kategori | Kontrak (Nama / Tag / Attribute) | Tool Final | Status | Referensi | Task |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| SH-01 | Gaya dasar tombol & panel UI bajak laut (kayu/perkamen/emas) | UI | - | Figma | Planned | [[Ref_UI_Pirate_Sailing_HUD]] | - |
