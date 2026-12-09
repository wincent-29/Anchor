# 00 — Start Here: Roblox Pirate Survival

> [!IMPORTANT]
> **Anti-Asumsi (Desain ≠ Implementasi):** Seluruh isi `Design/` dan `Content_Lists/` berstatus **Planned (Blueprint)**. Dilarang berasumsi fitur/skrip sudah ada hanya karena tertulis di vault. Sumber kebenaran implementasi HANYA isi aktual `code/src/` dan [[Changelog]].

## Ringkasan Inti Game
**Roblox Pirate Survival** adalah game multiplayer *survival-adventure* bajak laut (terinspirasi *99 Nights in the Forest* & *Dead Rails*) dengan arsitektur **2-Place** (Lobby 15 pemain + Main Game private crew). Pemain berlayar menaklukkan peta *hexagonal* berlapis dari pusat **Fortress** sambil mengumpulkan resource, menyelamatkan/menyewa AI, dan bersiap menghadapi **Final Siege**. Early–Mid game dikunci pada tema **Pirate Murni**, lalu membuka **Ekspansi Fantasi** (Orc, Vampire, dll.) setelah memenangkan Mode Hard (`UnlockedLateGame = true`).

---

## Status Progres Sistem
Legenda: `[ ]` Planned | `[/]` In Progress | `[x]` Implemented

### Fondasi & Infrastruktur
- [ ] Planned — Migrasi Multi-Place Rojo (`code/src/shared`, `lobby`, `game`) & Config Framework ([[Rojo_and_MCP_Workflow]], [[Config_Design]])
- [ ] Planned — DataStore Profile, Currency (Pearl/Black Pearl), `UnlockedLateGame` & Stats ([[Core_Loop_and_Progression]], [[Systems_and_UX]])
- [ ] Planned — Asset Pipeline & Template VFX/UI/SFX ([[Asset_Pipeline]])

### Place 1: Lobby & Metagame
- [ ] Planned — Dock Multi-Lokasi, Plot Showcase & Mannequin Stats ([[Core_Loop_and_Progression]])
- [ ] Planned — Hosting, Play Menu, Invite/Ask-to-Join & Pre-Departure Staging ([[Core_Loop_and_Progression]])
- [ ] Planned — Lobby Shops: Ship Components + Transmog + Nameplate Filter, Buffs, Ship Crew AI, Daily Quest ([[Core_Loop_and_Progression]], [[Ship_and_Fortress]])
- [ ] Planned — Gacha Reroll Stats & Role Proficiency Gate ([[Core_Loop_and_Progression]])

### Place 2: Dunia, Peta & Eksplorasi
- [ ] Planned — Hexagonal Pointy-Top Map Generator & Smart Island Prefab Placement ([[Map_and_Exploration]])
- [ ] Planned — Sistem 2 Kabut (Exploration Fog & Boundary Fog) + Progresi Layer ([[Map_and_Exploration]])
- [ ] Planned — Klasifikasi Pulau (Tipe 1–3, Chained Island, Final Island), Beacon & Mission Panel ([[Map_and_Exploration]])
- [ ] Planned — Hex Map UI & Random Events Laut (Badai, Kabut Tebal, Monster Laut) ([[Map_and_Exploration]])

### Place 2: Kapal, Fortress & Pertempuran
- [ ] Planned — Pergerakan Kapal (Helm Drone View, Dynamic Turn, Grounding, `ProximityPrompt` Dorong Kapal) ([[Ship_and_Fortress]])
- [ ] Planned — Sistem Repair Kapal (Bagian Hull Dinamis, 5 Tingkat Lubang Air + DOT) ([[Ship_and_Fortress]])
- [ ] Planned — Meriam Bird's-Eye Minigame (Timing Bar, Crunchy Feedback) & Senjata Darat ([[Ship_and_Fortress]], [[Entities_and_AI]])
- [ ] Planned — Fortress Layer 1 (HP/Repair, Upgrade Gold, Merchant Reset 5 Menit, Fort Barrels) ([[Ship_and_Fortress]])

### Entitas & AI
- [ ] Planned — Ship Crew AI (Permanen di Kapal, Slot Player/AI, Incapacitate/Revive) ([[Entities_and_AI]])
- [ ] Planned — Fortress Garrison NPC (Per-Sesi di Fort, Rescue/Gold, Basic AI) ([[Entities_and_AI]])
- [ ] Planned — Musuh Roaming (Darat & Vessel) + Aggressive Wave (Random Event Penyerang Kapal) ([[Entities_and_AI]])
- [ ] Planned — Global Timer, Skip Time & Final Siege (Bossfight + Ultimate Attack ke Fort) ([[Entities_and_AI]], [[Systems_and_UX]])

### Sistem Pendukung, UX & Monetisasi
- [ ] Planned — Inventory Bag (Stack Cap & Role Capacity), Hotbar & Barrels *(Paid Courier: Deferred)* ([[Systems_and_UX]])
- [ ] Planned — Incapacitate/Revive (10 Robux), Death Respawn & Action Menu Kru (Give/Heal) ([[Systems_and_UX]])
- [ ] Planned — Tutorial On-the-Go Interaktif & Quickjoin / SOS Beacon / Anti-Exploit Leave ([[Systems_and_UX]])
- [ ] Planned — Scoring End-Game, Lobby Stats, Developer Analytics & Algoritma Scaling/DDA ([[Systems_and_UX]])
- [ ] Planned — Monetisasi (Starter Bundle, Premium Paywall Items, Premium Buffs) ([[Core_Loop_and_Progression]])

---

## Fokus Tugas Berikutnya (Target MVP: Place 1 Lobby + Place 2 Main Game)
1. Setup struktur Multi-Place Rojo (`shared`, `lobby`, `game`) + `stylua.toml` di `code/` sesuai [[Rojo_and_MCP_Workflow]].
2. Isi batch awal konten MVP (Mode Easy 3 Layer, Starter Hull/Tools, musuh Pirate awal, Fort Garrison dasar) di `Content_Lists/`.
3. Finalisasi detail minor tersisa di [[Inbox]] saat menyusun `Config` ModuleScripts.

---

## Peta Navigasi Vault
- **Aturan Wajib AI:** [[01_LLM_Rules]]
- **Design (Blueprint GDD):**
  - [[Core_Loop_and_Progression]]
  - [[Map_and_Exploration]]
  - [[Ship_and_Fortress]]
  - [[Entities_and_AI]]
  - [[Systems_and_UX]]
- **Content Lists (Template Daftar Konten):**
  - [[Roles_and_Buffs]]
  - [[Ship_Components_and_Tools]]
  - [[World_and_Enemies]]
- **Architecture:**
  - [[Rojo_and_MCP_Workflow]]
  - [[Config_Design]]
  - [[Asset_Pipeline]]
- **Workspace Pendukung:**
  - Referensi Visual/Mekanik: [[_Reference_Template]] (`References/`)
  - Koordinasi Thread Paralel: [[_Task_Template]] (`Tasks_Handoff/`)
  - Log & Pelacakan: [[Changelog]] | [[Bugs]] | [[Inbox]]

---

## Ringkasan Protokol Sesi (T3 Code)
1. **Mulai Sesi:** Baca file ini, [[01_LLM_Rules]], dan [[Changelog]]. Cek isi aktual `code/src/` sebelum menyentuh kode.
2. **Saat Bekerja:** Ikuti aturan `Single Source of Truth` (merge tambahan desain langsung ke file terkait + tag `*(AI)*`), patuhi scope jika thread paralel ([[_Task_Template]]), dan jangan edit vault dari Git Worktree.
3. **Selesai 1 Milestone:** Langsung update checklist di file ini, [[Changelog]], dan [[Bugs]] (jangan tunda sampai akhir sesi). Jika user ketik `"Sync vault"`, segera sinkronkan semua progres sesi.
