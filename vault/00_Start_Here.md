# 00 — Start Here: Roblox Pirate Survival

> [!IMPORTANT]
> **Anti-Asumsi (Desain ≠ Implementasi):** Isi `Design/` dan `Content_Lists/` adalah **blueprint**. Dilarang berasumsi fitur/skrip sudah ada hanya karena tertulis di vault. Sumber kebenaran implementasi HANYA isi aktual `code/src/` dan [[Changelog]].

## Ringkasan Inti Game
**Roblox Pirate Survival** adalah game multiplayer *survival-adventure* bajak laut (terinspirasi *99 Nights in the Forest* & *Dead Rails*). Satu kru berlayar bersama dengan satu kapal untuk **menaklukkan lautan berlapis secara bertahap** sambil **mempertahankan markas tetap (Fortress)** sampai serangan terakhir (**Final Siege**). Game memakai arsitektur **2-Place**: **Lobby** (15 pemain, tempat persiapan & membentuk kru) lalu **Main Game** (private server khusus satu kru).

## Pilar Desain (Arah Game — dari GDD User)
1. **Adiktif & Memuaskan:** Setiap aksi harus terasa *rewarding* (hit meriam yang *crunchy*, progres yang terlihat, hadiah tiap akhir sesi).
2. **Intuitif, Bukan Rumit:** Mekanik langsung dipahami. Boleh kaya efek/animasi/UI, tapi aturan main harus sederhana dan tidak membuat pusing.
3. **Mobile-First:** Ringan dan nyaman dikontrol di layar sentuh.
4. **5 Menit Pertama Menentukan:** Pemain baru harus cepat merasakan keseruan agar tidak langsung *leave* (tutorial on-the-go, tidak mengunci main bareng teman).
5. **Mudah Di-*Balance*:** Semua angka di `Config` agar buff/nerf cepat tanpa menyentuh logika.
6. **Progres Permanen:** Kalah pun tetap dapat hadiah (Pearl & EXP) agar pemain selalu kembali.
7. **Tema Bertahap:** Early–Mid **Pirate Murni** (makin tinggi tier makin besar/kokoh/kuat secara visual). Late-Game membuka **Ekspansi Fantasi** (Kapal Orc, Class Vampire, dll.) setelah menang Mode Hard (`UnlockedLateGame = true`), seperti pola *Clash of Clans*.
8. **Improvisasi Diizinkan:** Desain di vault adalah arahan, bukan aturan kaku — lengkapi & perbaiki selama memenuhi pilar di atas ([[01_LLM_Rules]] bagian 1).

## Perjalanan Pemain (Player Journey)
1. **Lobby:** Cek Daily Quest, belanja (kapal & komponen, buff permanen, Ship Crew AI, item premium), pamer kapal di **plot Dock**.
2. **Bentuk Kru:** Host lewat Dock/Map atau tombol **Play** (Public / Friends / Invite Only, jumlah pemain, mode, syarat level) → teman Join, Invite, atau Ask to Join.
3. **Pre-Departure Staging:** Saat slot penuh atau host memaksa mulai, kru masuk ke kapal untuk kustomisasi terakhir (class, mode, komponen) → teleport ke Main Game.
4. **Main Game:** Siapkan Fort & nyalakan Beacon (Layer 1) → jelajahi pulau & nyalakan Beacon tiap pulau untuk membuka layer berikutnya → kumpulkan resource/treasure, repair, upgrade Fort, rekrut NPC → Final Island → **Final Siege** (Boss + Ultimate Attack) saat Global Timer habis atau kru voting Skip Time.
5. **Akhir Sesi:** Menang (kalahkan Boss) atau kalah (Fort hancur) → scoreboard + hadiah **Pearl & EXP** → kembali ke Lobby untuk upgrade permanen.

---

## Status Progres Sistem
Legenda: `[ ]` Planned | `[/]` In Progress | `[x]` Implemented

### Fondasi & Infrastruktur
- [x] Implemented — Migrasi Multi-Place Rojo (`lobby.project.json`, `game.project.json`, `code/src/shared|lobby|game`) + StyLua/Selene via Rokit ([[Rojo_and_MCP_Workflow]])
- [/] In Progress — Config Framework (`Shared.Config`: Balancing, Classes, Crew, Data, Economy, Lobby, Modes, Session, Ships, Ui, Waves, World — domain lain menyusul) & kontrak `Shared.Net` ([[Config_Design]])
- [x] Implemented — DataStore Profile, Currency (Pearl/Black Pearl), `UnlockedLateGame` & Stats: `ServerShared/Services/PlayerDataService` (session lock, autosave, RTBF key) + HUD mata uang; terverifikasi di Studio ([[Core_Loop_and_Progression]], [[Systems_and_UX]])
- [/] In Progress — Asset Pipeline & Template VFX/UI/SFX: alur UI Figma → `StarterGui` & 3D Blender 5.3 lokal → `.glb` → Open Cloud → Studio sudah berjalan & terverifikasi (`PirateBarrel`, `OceanPatch`); SFX/VFX tempur belum ([[Asset_Pipeline]])

### Place 1: Lobby & Metagame
- [x] Implemented — Dock Multi-Lokasi, Plot Showcase & Mannequin Stats: greybox 3 Dock (15 boat slip) + kapal per pemain (`PlotService`) + papan statistik & mannequin avatar per slip (`PlotShowcaseService`, statistik profil v2); pencapaian menunggu desain ([[Core_Loop_and_Progression]], [[Systems_and_UX]])
- [/] In Progress — Hosting, Play Menu, Invite/Ask-to-Join, Pre-Departure Staging: `CrewService` + greybox Play Menu + meja peta + Staging di kapal host selesai; Place 2 terdaftar (`MainGamePlaceId = 119005176932345`); **teleport Set Sail belum diuji di server live** ([[Core_Loop_and_Progression]])
- [/] In Progress — Player Class (bukan Role; Role khusus Ship Crew AI): kepemilikan di profil (`Classes.Owned/Equipped`), pilih class di Staging, 1 class gratis pemula **Deckhand**; class lain & pembelian belum ([[Classes_and_Buffs]])
- [ ] Planned — Lobby Shops: Ship Components + Transmog + Nameplate Filter, Buffs, Ship Crew AI, Daily Quest ([[Core_Loop_and_Progression]], [[Ship_and_Fortress]])
- [ ] Planned — Gacha Reroll Stats & Class Proficiency Gate ([[Core_Loop_and_Progression]])

### Place 2: Dunia, Peta & Eksplorasi
- [/] In Progress — HUD Lobby v2 Style C & Sistem Animasi UI: `LobbyHudController` (Logbook, Shop/Classes/Inventory, Quest Tracker, Invite), HUD mata uang & PLAY berupa objek aset Figma di `StarterGui` (diatur di Studio; kode hanya menyambung lewat nama) + `Shared/Ui/HudMotion` (retraction 4 arah, blur & dim, modal tilt-settle & swap, sub-panel `MotionEdge`, popover, stagger, hover/tooltip, scrollTo/crossFade, pop & count-up mata uang, transisi layar); terverifikasi di Studio. Sisa: ikon Logbook/Shop/Quest belum diekspor (glyph), panel Play Menu masih greybox, fitur Shop/Classes/Inventory/Quests/Logbook masih modal placeholder ([[Systems_and_UX]], [[Ref_UI_Animation_System]])
- [/] In Progress — Bootstrap Main Game & Sesi Kru Tepercaya: `GameSessionService` (sesi dari MemoryStore, hanya anggota kru boleh masuk, sesi uji di Studio) + greybox HUD sesi; prototipe lama Place 2 diarsipkan ke `code/legacy/` & dihapus dari place. Teleport live Lobby → Place 2 belum diuji ([[Core_Loop_and_Progression]])
- [ ] Planned — Hexagonal Pointy-Top Map Generator & Smart Island Prefab Placement ([[Map_and_Exploration]])
- [ ] Planned — Sistem 2 Kabut (Exploration Fog & Boundary Fog) + Progresi Layer ([[Map_and_Exploration]])
- [ ] Planned — Klasifikasi Pulau (Tipe 1–3, Chained Island, Final Island), Beacon & Mission Panel ([[Map_and_Exploration]])
- [ ] Planned — Hex Map UI & Random Events Laut (Badai, Kabut Tebal, Monster Laut) ([[Map_and_Exploration]])

### Place 2: Kapal, Fortress & Pertempuran
- [/] In Progress — Pergerakan Kapal, Lautan Ombak & Lighting Place 2: Tahap 1 selesai & terverifikasi 1 pemain di Studio — Server Authority + `GameShared/ShipSimulation` + `GameShared/WaveMath` (2 mode `Anchored`/`Sailing` throttle W/S ±1, Dynamic Turn, kandas, Push, apung 4-titik mengikuti ombak Gerstner, `DeckCarry` momentum lompat di dek), `ShipService` (kemudi + `LeaveHelm` mulus tanpa lompat, respawn dermaga), `OceanController` (2×2 ubin Skinned Mesh `OceanPatch` semi-stylized ala *Sea of Thieves* + horizon + busa haluan/buritan), `ShipController` (Drone View orbit 360° dengan zoom tetap + transisi masuk/keluar mulus, HUD & tombol sentuh greybox), `WorldService` (Terrain renang tersembunyi + Fort & pulau uji greybox), serta Lighting Warm Tropical Daylight. Sisa: uji multi-pemain & HP sungguhan ([[Ship_and_Fortress]])
- [ ] Planned — Sistem Repair Kapal (Bagian Hull Dinamis, 5 Tingkat Lubang Air + DOT) ([[Ship_and_Fortress]])
- [ ] Planned — Meriam Bird's-Eye Minigame (Timing Bar, Crunchy Feedback) & Senjata Darat ([[Ship_and_Fortress]], [[Entities_and_AI]])
- [ ] Planned — Fortress Layer 1 (HP/Repair, Upgrade Gold, Merchant Reset 5 Menit, Fort Barrels) ([[Ship_and_Fortress]])

### Entitas & AI
- [ ] Planned — Ship Crew AI (Permanen di Kapal, Slot Player/AI, Incapacitate/Revive) ([[Entities_and_AI]])
- [ ] Planned — Fortress Garrison NPC (Per-Sesi di Fort, Rescue/Gold, Basic AI) ([[Entities_and_AI]])
- [ ] Planned — Musuh Roaming (Darat & Vessel) + Aggressive Wave (Random Event Penyerang Kapal) ([[Entities_and_AI]])
- [ ] Planned — Global Timer, Skip Time & Final Siege (Bossfight + Ultimate Attack ke Fort) ([[Entities_and_AI]], [[Systems_and_UX]])

### Sistem Pendukung, UX & Monetisasi
- [ ] Planned — Inventory Bag (Stack Cap & Class Capacity), Hotbar & Barrels *(Paid Courier: Deferred)* ([[Systems_and_UX]])
- [ ] Planned — Incapacitate/Revive (10 Robux), Death Respawn & Action Menu Kru (Give/Heal) ([[Systems_and_UX]])
- [ ] Planned — Tutorial On-the-Go Interaktif & Quickjoin / SOS Beacon / Anti-Exploit Leave ([[Systems_and_UX]])
- [/] In Progress — Scoring End-Game, Lobby Stats, Developer Analytics & Algoritma Scaling/DDA: penyimpanan & tampilan **Lobby Stats** selesai (profil v2 + papan Plot Showcase); scoreboard, nametag longest winstreak, analytics, DDA belum ([[Systems_and_UX]])
- [ ] Planned — Monetisasi (Starter Bundle, Premium Paywall Items, Premium Buffs) ([[Core_Loop_and_Progression]])

---

## Fokus Tugas Berikutnya (Target MVP: Place 1 Lobby + Place 2 Main Game)
> Prinsip: **Kode dulu, visual greybox** ([[01_LLM_Rules]] bagian 1.1). Urutan prioritas ditetapkan 2026-12-11 *(AI)*:
1. ~~Fondasi Rojo Multi-Place~~ — selesai 2026-12-11.
2. ~~Kerangka `shared` (Config, Net, Types, Utils)~~ — selesai & terverifikasi di Studio 2026-12-11.
3. ~~Player Data Lobby~~ — selesai & terverifikasi 2026-12-11.
4. **Greybox Lobby:** ~~Hosting/Crew + Play Menu~~ selesai 2026-12-11. ~~Dock + kapal greybox & Pre-Departure Staging~~ selesai 2026-12-11. ~~Buat Place 2 & isi `MainGamePlaceId`~~ selesai 2026-12-11. Sisa: uji Set Sail di server live; uji multi-pemain. ~~Plot Showcase~~ selesai 2026-12-11.
5. Isi batch awal konten MVP di `Content_Lists/` & finalisasi [[Inbox]] saat menyusun `Config`.
6. **Gameplay inti Main Game (3 tahap, disetujui user 2026-12-11):** ~~Tahap 1 kapal bisa dilayarkan~~ selesai 2026-12-11 (sisa uji multi-pemain) → Tahap 2 Map Generator hex → Tahap 3 meriam bird's-eye.

---

## Peta Navigasi Vault
- **Mulai di Sini (Agen Baru):** [[Session_Brief]] — kondisi terkini & langkah berikutnya
- **Aturan Wajib AI:** [[01_LLM_Rules]]
- **Design (Blueprint GDD):**
  - [[Core_Loop_and_Progression]]
  - [[Map_and_Exploration]]
  - [[Ship_and_Fortress]]
  - [[Entities_and_AI]]
  - [[Systems_and_UX]]
- **Content Lists (Template Daftar Konten):**
  - [[Classes_and_Buffs]]
  - [[Ship_Components_and_Tools]]
  - [[World_and_Enemies]]
- **Architecture:**
  - [[Rojo_and_MCP_Workflow]]
  - [[Config_Design]]
  - [[Asset_Pipeline]]
- **Workspace Pendukung:**
  - Referensi Visual/Mekanik: [[_Reference_Template]] (`References/`)
    - [[Ref_UI_Pirate_Sailing_HUD]] — Gaya tematik ikon & tombol UI bajak laut
    - [[Ref_UI_Thematic_Layout_and_Lobby]] — Desain UI tematik, layout minimal & 3D Lobby atraktif
    - [[Ref_UI_Concept_Pirate_Styles]] — Konsep gaya UI bajak laut terpilih (Style B: Dark Timber/Brass & Style C: Nautical Parchment)
    - [[Ref_UI_Animation_System]] — Sistem, koreografi & parameter teknis animasi UI (`TweenService`)
    - [[Ref_Ship_Beginner_Hull]] — Referensi Beginner Ship Hull (Tier 1 Flat-Deck Modular Body)
  - Catatan Task: [[_Task_Template]] (`Tasks/`)
  - Log & Pelacakan: [[Changelog]] | [[Bugs]] | [[Inbox]] | [[Design_Backlog]] (aset yang perlu dimodelkan/didesain)

---

## Ringkasan Protokol Sesi
1. **Mulai Sesi:** Baca [[Session_Brief]], file ini, [[01_LLM_Rules]], dan [[Changelog]]. Cek isi aktual `code/src/` sebelum menyentuh kode.
2. **Saat Bekerja:** Ikuti `Single Source of Truth` (merge tambahan desain langsung ke file terkait + tag `*(AI)*`), kode dulu dengan visual greybox, catat greybox di [[Design_Backlog]], dan jangan edit vault dari Git Worktree.
3. **Selesai 1 Milestone:** Langsung update checklist di file ini, [[Changelog]], [[Bugs]], dan [[Design_Backlog]].
4. **Selesai Pekerjaan Besar:** Tulis ulang [[Session_Brief]] sebagai tour guide untuk agen di chat berikutnya ([[01_LLM_Rules]] bagian 6). Jika user ketik `"Sync vault"`, lakukan semua langkah di atas.
