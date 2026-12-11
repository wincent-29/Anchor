# Workspace Rules — Roblox Pirate Survival (T3 Code)

Workspace ini dipakai bersama oleh **Claude Code** (`CLAUDE.md`) dan **Google Antigravity** (`AGENTS.md`) melalui **T3 Code**. Kedua file ini dijaga **identik**.

## 1. Wajib Baca di Awal Sesi
Sebelum merancang, mengedit, atau menjawab teknis proyek, **wajib baca**:
1. `vault/00_Start_Here.md` — Ringkasan game, status implementasi seluruh sistem, dan fokus kerja aktif.
2. `vault/Logs/Active_Work.md` — Siapa Lead saat ini, Mode (`Normal`/`Fallback`), checkpoint terakhir, dan file yang dikunci.
3. `vault/01_LLM_Rules.md` — Aturan permanen game feel, coding Luau, keamanan, aset, dan protokol multi-agent.
4. `vault/Logs/Changelog.md` — Riwayat implementasi aktual terbaru (cek sebelum berasumsi fitur sudah ada).

## 2. Batas Akses Folder
- `vault/` — **Otak eksternal & blueprint desain** (Obsidian Vault). Semua catatan desain, daftar konten, arsitektur, referensi, task handoff, dan log ada di sini.
- `code/` — **Repositori kode Luau** (Rojo / Rokit / Selene / StyLua). Semua skrip game dikelola di `code/src/` (`shared`, `lobby`, `game` setelah migrasi Multi-Place).

## 3. Aturan Inti (Ringkasan Wajib)
- **Anti-Asumsi (Desain ≠ Implementasi):** Isi `vault/Design/` dan `vault/Content_Lists/` adalah *blueprint* (`Planned`), BUKAN bukti fitur sudah ada. Sumber kebenaran implementasi HANYA isi aktual `code/src/` dan `vault/Logs/Changelog.md`.
- **Single Source of Truth:** Improvisasi atau detail baru dari AI **langsung digabungkan (merge)** ke file `vault/Design/` atau `vault/Content_Lists/` terkait — jangan buat file terpisah. Tandai poin baru dengan `*(AI)*` sampai user menyetujui, lalu catat di `vault/Logs/Changelog.md`.
- **Server Authority:** Jangan pernah percaya klien. Validasi jarak, cooldown, kepemilikan, state, batas angka, dan filter teks (`TextService:FilterStringAsync`) di server.
- **Bahasa In-Game = Inggris:** Semua teks yang dilihat pemain (UI, notifikasi, pesan error/kick, nama konten) wajib bahasa Inggris. Vault, komentar kode, dan komunikasi dengan user tetap bahasa Indonesia (detail: `vault/01_LLM_Rules.md` bagian 1.0).
- **Kode Dulu, Visual Greybox:** Utamakan pengerjaan kode/logika. Model 3D, UI, peta, dan VFX yang belum punya aset final cukup di-*greybox* (Part/Frame polos) dengan nama, Tag, dan Attribute final; polish visual menyusul tanpa mengubah kode (detail: `vault/01_LLM_Rules.md` bagian 1.1).
- **Design Backlog:** Setiap greybox atau kebutuhan model/UI/ikon/VFX/SFX/animasi wajib langsung dicatat di `vault/Logs/Design_Backlog.md` beserta kontraknya (nama/Tag/Attribute), agar nanti bisa dijadikan task.
- **Rapikan Tulisan User:** Setiap instruksi/ide user yang masuk vault wajib ditulis ulang dengan rapi (ejaan, struktur, istilah konsisten) tanpa mengubah maknanya; bagian ambigu dicatat di `vault/Logs/Inbox.md` (detail: `vault/01_LLM_Rules.md` bagian 5.1).
- **Coding Luau:** Modular, patuh StyLua & Selene, pisahkan angka balancing ke `Config` ModuleScript di `ReplicatedStorage`, gunakan `CollectionService` Tags (hindari skrip di dalam Workspace/Tool/GUI).

## 4. Protokol T3 Code & Update Vault
- **Pembagian Kerja (detail: `vault/01_LLM_Rules.md` bagian 6):** **Claude Code = Lead** untuk tugas **Tier A** (kritis/cornerstone: arsitektur, kontrak Remote/Config, server authority, DataStore, monetisasi, sistem inti, bug fatal). **Antigravity (Gemini) = Executor** untuk tugas **Tier B** lewat catatan `vault/Tasks_Handoff/`. Jika ragu, anggap Tier A. Tier B yang perlu mengubah file/kontrak Tier A wajib dieskalasi ke Claude.
- **Papan Status:** Baca & perbarui `vault/Logs/Active_Work.md` (Lead, Mode, checkpoint, file dikunci) di **setiap checkpoint kecil**. Satu file hanya dikerjakan satu agen dalam satu waktu.
- **Mode Fallback (Limit Claude Habis):** Gemini mengambil alih sebagai Lead sementara (termasuk Tier A) dengan membaca `Active_Work.md`, `00_Start_Here.md`, dan `Changelog.md`. Perubahan Tier A ditandai `*(Fallback)*`; langkah yang tidak bisa dibatalkan (migrasi DataStore, publish Place, hapus data) wajib konfirmasi user. Saat Claude kembali, Claude mereview semua perubahan `*(Fallback)*` lalu menjadi Lead lagi.
- **Thread Paralel:** Cek `vault/Tasks_Handoff/` untuk scope & kontrak. Dilarang mengedit/refactor file di luar scope tugas.
- **Mode Git Worktree:** Fokus hanya pada `code/src/` dan laporkan ringkasan perubahan di akhir respons agar update `vault/` dilakukan dari workspace utama tanpa konflik.
- **Update Per-Milestone:** Setiap selesai 1 fitur, bugfix, atau keputusan desain di workspace utama, **langsung** perbarui `vault/00_Start_Here.md`, `vault/Logs/Changelog.md`, `vault/Logs/Bugs.md`, dan `vault/Logs/Design_Backlog.md` (jika ada greybox/kebutuhan aset baru). Jika user mengetik `"Sync vault"`, segera sinkronkan semua perubahan sesi ke `vault/`.
