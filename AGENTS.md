# Workspace Rules — Roblox Pirate Survival (T3 Code)

Workspace ini dipakai bersama oleh **Claude Code** (`CLAUDE.md`) dan **Google Antigravity** (`AGENTS.md`) melalui **T3 Code**. Kedua file ini dijaga **identik**.

## 1. Wajib Baca di Awal Sesi
Sebelum merancang, mengedit, atau menjawab teknis proyek, **wajib baca**:
1. `vault/00_Start_Here.md` — Ringkasan game, status implementasi seluruh sistem, dan fokus kerja aktif.
2. `vault/01_LLM_Rules.md` — Aturan permanen game feel, coding Luau, keamanan, aset, dan protokol multi-agent.
3. `vault/Logs/Changelog.md` — Riwayat implementasi aktual terbaru (cek sebelum berasumsi fitur sudah ada).

## 2. Batas Akses Folder
- `vault/` — **Otak eksternal & blueprint desain** (Obsidian Vault). Semua catatan desain, daftar konten, arsitektur, referensi, task handoff, dan log ada di sini.
- `code/` — **Repositori kode Luau** (Rojo / Rokit / Selene / StyLua). Semua skrip game dikelola di `code/src/` (`shared`, `lobby`, `game` setelah migrasi Multi-Place).

## 3. Aturan Inti (Ringkasan Wajib)
- **Anti-Asumsi (Desain ≠ Implementasi):** Isi `vault/Design/` dan `vault/Content_Lists/` adalah *blueprint* (`Planned`), BUKAN bukti fitur sudah ada. Sumber kebenaran implementasi HANYA isi aktual `code/src/` dan `vault/Logs/Changelog.md`.
- **Single Source of Truth:** Improvisasi atau detail baru dari AI **langsung digabungkan (merge)** ke file `vault/Design/` atau `vault/Content_Lists/` terkait — jangan buat file terpisah. Tandai poin baru dengan `*(AI)*` sampai user menyetujui, lalu catat di `vault/Logs/Changelog.md`.
- **Server Authority:** Jangan pernah percaya klien. Validasi jarak, cooldown, kepemilikan, state, batas angka, dan filter teks (`TextService:FilterStringAsync`) di server.
- **Coding Luau:** Modular, patuh StyLua & Selene, pisahkan angka balancing ke `Config` ModuleScript di `ReplicatedStorage`, gunakan `CollectionService` Tags (hindari skrip di dalam Workspace/Tool/GUI).

## 4. Protokol T3 Code & Update Vault
- **Switch Mid-Thread / Backup Limit:** Agen pengganti berwenang penuh melanjutkan desain, coding, dan update vault dengan membaca `vault/00_Start_Here.md` dan `vault/Logs/Changelog.md`.
- **Thread Paralel:** Cek `vault/Tasks_Handoff/` untuk scope & kontrak. Dilarang mengedit/refactor file di luar scope tugas.
- **Mode Git Worktree:** Fokus hanya pada `code/src/` dan laporkan ringkasan perubahan di akhir respons agar update `vault/` dilakukan dari workspace utama tanpa konflik.
- **Update Per-Milestone:** Setiap selesai 1 fitur, bugfix, atau keputusan desain di workspace utama, **langsung** perbarui `vault/00_Start_Here.md`, `vault/Logs/Changelog.md`, dan `vault/Logs/Bugs.md`. Jika user mengetik `"Sync vault"`, segera sinkronkan semua perubahan sesi ke `vault/`.
