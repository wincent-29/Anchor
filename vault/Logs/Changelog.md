# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **implementasi `code/src/`**. Wajib diperbarui per-milestone oleh agen di workspace utama ([[01_LLM_Rules]]). Kembali ke [[00_Start_Here]].

---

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
