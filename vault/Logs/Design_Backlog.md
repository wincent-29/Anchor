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
> **Catatan HUD Lobby (2026-12-11):** `LobbyHud`, `CurrencyHud`, dan `LobbyModals` adalah **objek nyata di `StarterGui`** (aset Figma, diatur di Studio, tersimpan di file place). Kode hanya menyambung lewat nama di kolom Kontrak — jangan ganti nama. `PlayButton` kini di `LobbyHud` > `BottomBar`; judul plakat = Frame `Title` > TextLabel `Label`. Asset ID: [[Asset_Pipeline]] bagian B.

| ID | Item | Kategori | Kontrak (Nama / Tag / Attribute) | Tool Final | Status | Referensi | Task |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| LB-01 | Pulau Lobby & jalur utama (atraktif, landmark & signage diegetik) | Environment | *(ditentukan saat greybox)* | Blender / Studio | Planned | [[Core_Loop_and_Progression]], [[Ref_UI_Thematic_Layout_and_Lobby]] | - |
| LB-02 | Dock multi-lokasi + *finger pier* (boat slip per pemain) | Model 3D | `Workspace.Lobby.Docks` > Model `DockA/B/C` (`MainPath`, `FingerPier*`, `Water`); Part tak terlihat `BoatSlip1..15` bertag `BoatSlip` (Attribute `SlipIndex`, `DockName`; server mengisi `OwnerUserId`). Kapal pemain di-*clone* ke `Workspace.LobbyShips` > `Ship_<UserId>` | Blender | Greybox | [[Core_Loop_and_Progression]] | - |
| LB-03 | Plot Showcase: papan statistik & *mannequin* avatar | Model 3D + UI | `Workspace.Lobby.Showcases` > Model `Showcase1..15` bertag `PlotShowcase` (Attribute `SlipIndex`, `DockName`; server mengisi `OwnerUserId`), PrimaryPart `Pad`; Part `StatsBoard` (sisi Front menghadap jalur; server memasang SurfaceGui `StatsGui` > `Container` > `Title`, `ModeHeader`, `Mode_<Mode>`, `Damage_Enemies`, `Damage_Ships`, `EnemiesKilled`, `Repairs`, `Playtime`); Part `MannequinSpot` (kaki mannequin di atas sisi atas, menghadap LookVector; server menaruh Model `Mannequin`). Tiang `BoardPostL/R` dekorasi saja | Blender / Figma (papan) | Greybox | [[Core_Loop_and_Progression]], [[Systems_and_UX]] | - |
| LB-04 | Play Menu (Host, daftar host, Invite, Join/Ask to Join) | UI | ScreenGui `PlayMenu` > Frame `BottomBar` > TextButton `PlayButton`; Frame `PlayPanel` > `LeftColumn` (`ModeButton`, `VisibilityButton`, `MaxPlayersButton`, `HostButton` / `Members`, `InviteList`, `LeaveButton`, `StartButton`; saat Staging: `ClassButton`, `ModeButton`, `CustomizeShipButton`, `RequestModeRow`, `RequestShipButton`, `OfferComponentsButton`, `CancelStagingButton`, `SetSailButton`) & `RightColumn` > ScrollingFrame `CrewList` (`JoinButton`/`AskButton`); Frame `Toast` (notifikasi + Terima/Tolak). Dibuat oleh `LobbyClient/Controllers/PlayMenuController` memakai `Shared.Ui.Greybox` | Figma | In Production | [[Core_Loop_and_Progression]], [[Ref_UI_Thematic_Layout_and_Lobby]], [[Ref_UI_Concept_Pirate_Styles]], [[Ref_UI_Animation_System]], Mockup Figma `LobbyHud` *(AI)*, Mockup Figma `Lobby HUD v2` (https://www.figma.com/design/pJp7FXk2DIMR8mJ1wzcjwR?node-id=9-109) *(AI)* | - |
| LB-09 | Meja peta hosting (buka Play Menu secara manual) | Model 3D | `Workspace.Lobby.HostMapTable` > Part `TableTop` bertag `HostMapTable` (klien menambah ProximityPrompt `HostPrompt` "Plan Voyage") | Blender | Greybox | [[Core_Loop_and_Progression]] | - |
| LB-10 | Tombol menu tepi HUD Lobby (medallion porthole kuningan aus: ikon + label + segel lilin notifikasi) *(AI)* | UI + Ikon | ScreenGui `LobbyHud` > Frame `LeftMenu` > ImageButton `ShopButton`, `ClassesButton`, `InventoryButton` (masing-masing: Frame `Medallion` > ImageLabel `Icon`; TextLabel `Label` + `UIStroke`; ImageLabel `NotificationDot`). Dibuat oleh `LobbyClient/Controllers/LobbyHudController` | Figma | In Production | [[Systems_and_UX]], [[Ref_UI_Concept_Pirate_Styles]], Mockup Figma `Lobby HUD v2` (https://www.figma.com/design/pJp7FXk2DIMR8mJ1wzcjwR?node-id=9-109) *(AI)* | - |
| LB-11 | Quest Tracker di HUD (quest yang dilacak: judul, progres, hadiah) *(AI)* | UI | ScreenGui `LobbyHud` > Frame `RightMenu` > ImageButton `QuestTracker` (TextLabel `Title`, ImageLabel `Icon`, TextLabel `QuestTitle`, Frame `ProgressBar` > `Fill`, TextLabel `ProgressLabel`). Sistem quest belum ada (isi placeholder) | Figma | In Production | [[Systems_and_UX]], Mockup Figma `Lobby HUD v2` (https://www.figma.com/design/pJp7FXk2DIMR8mJ1wzcjwR?node-id=9-109) *(AI)* | - |
| LB-12 | Logbook (tombol buku kiri atas + popover Captain's Log) *(AI)* | UI + Ikon | ScreenGui `LobbyHud` > Frame `TopLeftMenu` > ImageButton `LogbookButton`; Frame `LogbookMenu` > Frame `StaggerList` > ImageButton `ProfileRow`, `CodesRow`, `SettingsRow`, `UpdatesRow`, `HelpRow` (TextLabel `Content`); ImageButton `CloseButton`. Tiap baris masih membuka modal info placeholder | Figma | In Production | [[Systems_and_UX]], Mockup Figma `Lobby HUD v2` (https://www.figma.com/design/pJp7FXk2DIMR8mJ1wzcjwR?node-id=9-109) *(AI)* | - |
| LB-13 | Tombol Invite Friends (ringkas, di bawah Quest Tracker) *(AI)* | UI | ScreenGui `LobbyHud` > Frame `RightMenu` > ImageButton `InviteButton` (TextLabel `Label`; final: ImageLabel `Icon`). Memanggil `SocialService:PromptGameInvite` | Figma | In Production | [[Systems_and_UX]], Mockup Figma `Lobby HUD v2` (https://www.figma.com/design/pJp7FXk2DIMR8mJ1wzcjwR?node-id=9-109) *(AI)* | - |
| LB-14 | Modal info placeholder + overlay animasi (blur/dim/tooltip) *(AI)* | UI | ScreenGui `LobbyModals` > CanvasGroup `InfoModal` (TextLabel `Title`, `Body`; TextButton `CloseButton`, `OkButton`); ScreenGui `UiOverlay` > TextButton `Dim`; ScreenGui `UiTooltip` > TextLabel `Tooltip`. Animasi oleh `Shared/Ui/HudMotion` | Figma | In Production | [[Ref_UI_Animation_System]], Mockup Figma `Lobby HUD v2` (https://www.figma.com/design/pJp7FXk2DIMR8mJ1wzcjwR?node-id=9-109) *(AI)* | - |
| SH-02 | Kapal awal (template — Tier 1 Flat-Deck) | Model 3D | `ServerStorage.Assets.Ships.StarterShip` (Attribute `ShipId`; PrimaryPart `Hull`; Part `Deck` berisi Attachment `DeckSpawn1..4` untuk Staging). Ekstensi modular Main Game: Attachment `HelmSlot`, `SailSlot`, `FigureheadSlot` (haluan), `CannonSlot1..2` (bukaan pagar port/starboard), `BarrelSlot1..2` (universal), `Nameplate` (papan buritan), dan tangga sisi lambung | Blender | Greybox | [[Ship_and_Fortress]], [[Ref_Ship_Beginner_Hull]] | - |
| LB-05 | HUD mata uang (Pearl / Black Pearl) | UI | ScreenGui `CurrencyHud` > Frame `Container` > TextLabel `PearlLabel`, `BlackPearlLabel`; data dari Remote `ProfileChanged` (dibuat oleh `LobbyClient/Controllers/CurrencyHudController`) | Figma | In Production | [[Ref_UI_Pirate_Sailing_HUD]], [[Ref_UI_Thematic_Layout_and_Lobby]], [[Ref_UI_Concept_Pirate_Styles]], Mockup Figma `LobbyHud` *(AI)*, Mockup Figma `Lobby HUD v2` (https://www.figma.com/design/pJp7FXk2DIMR8mJ1wzcjwR?node-id=9-109) *(AI)* | - |
| LB-06 | Ikon Pearl & Black Pearl | Ikon | - | Figma | Planned | [[Ref_UI_Pirate_Sailing_HUD]] | - |
| LB-07 | Shop UI (Ship Components, Transmog, Buffs, Crew AI — pola 3D Stage Preview) | UI | *(ditentukan saat greybox)* | Figma | Planned | [[Core_Loop_and_Progression]], [[Ship_and_Fortress]], [[Ref_UI_Thematic_Layout_and_Lobby]] | - |
| LB-08 | Daily Quest & Daily Rewards UI (Master-Detail & Grid modal) | UI | *(ditentukan saat greybox)* | Figma | Planned | [[Core_Loop_and_Progression]], [[Ref_UI_Thematic_Layout_and_Lobby]] | - |

## Place 2: Main Game
| ID | Item | Kategori | Kontrak (Nama / Tag / Attribute) | Tool Final | Status | Referensi | Task |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| GM-01 | HUD sesi (mode & jumlah kru di kapal) | UI | ScreenGui `SessionHud` > Frame `Container` > TextLabel `ModeLabel`, `CrewLabel`; data dari Attribute Workspace `SessionMode`, `SessionCrewSize`, `SessionIsTest` (dibuat `GameClient/Controllers/SessionHudController`) | Figma | Greybox | [[Systems_and_UX]] | - |

## Shared / Lintas Place
| ID | Item | Kategori | Kontrak (Nama / Tag / Attribute) | Tool Final | Status | Referensi | Task |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| SH-01 | Gaya dasar tombol, panel & animasi UI bajak laut (kayu/perkamen/kuningan/pita + blur modal + motion system) | UI | - | Figma / Studio | Planned | [[Ref_UI_Pirate_Sailing_HUD]], [[Ref_UI_Thematic_Layout_and_Lobby]], [[Ref_UI_Concept_Pirate_Styles]], [[Ref_UI_Animation_System]], Mockup Figma `LobbyHud`, halaman `Lobby HUD - Style B vs C` (https://www.figma.com/design/pJp7FXk2DIMR8mJ1wzcjwR?node-id=4-109) *(AI)*, Mockup Figma `Lobby HUD v2` (https://www.figma.com/design/pJp7FXk2DIMR8mJ1wzcjwR?node-id=9-109) *(AI)* | - |
