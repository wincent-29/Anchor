# Workspace Rules — Roblox Pirate Survival (T3 Code)

Aturan workspace untuk agen AI mana pun. **`AGENTS.md` adalah satu-satunya sumber aturan**; `CLAUDE.md` hanya mengimpor file ini (`@AGENTS.md`) plus Session Brief. Ubah aturan di sini saja.

## 1. Wajib Baca di Awal Sesi
Sebelum merancang, mengedit, atau menjawab teknis proyek, **wajib baca**:
1. `vault/Logs/Session_Brief.md` — **Mulai di sini.** Pengantar singkat untuk agen baru: posisi proyek saat ini, apa yang sebaiknya dikerjakan berikutnya, cara kerja, dan jebakan.
2. `vault/00_Start_Here.md` — Visi game, status implementasi seluruh sistem, dan urutan prioritas.
3. `vault/01_LLM_Rules.md` — Aturan permanen: game feel, improvisasi, coding Luau, keamanan, aset, dan update vault.
4. `vault/Logs/Changelog.md` — Riwayat implementasi aktual terbaru (cek sebelum berasumsi fitur sudah ada).

## 2. Batas Akses Folder
- `vault/` — **Otak eksternal & blueprint desain** (Obsidian Vault). Semua catatan desain, daftar konten, arsitektur, referensi, task, dan log ada di sini.
- `code/` — **Repositori kode Luau** (Rojo / Rokit / Selene / StyLua). Semua skrip game dikelola di `code/src/` (`shared`, `serverShared`, `lobby`, `game`).

## 3. Aturan Inti (Ringkasan Wajib)
- **Improvisasi Terarah:** Desain di vault adalah arahan, bukan aturan kaku. Lengkapi yang kurang dan improvisasi bila ada solusi lebih baik, dengan fokus: adiktif, intuitif (mekanik tidak membingungkan), dan ramah mobile (detail: `vault/01_LLM_Rules.md` bagian 1).
- **Anti-Asumsi (Desain ≠ Implementasi):** Isi `vault/Design/` dan `vault/Content_Lists/` adalah *blueprint* (`Planned`), BUKAN bukti fitur sudah ada. Sumber kebenaran implementasi HANYA isi aktual `code/src/` dan `vault/Logs/Changelog.md`.
- **Single Source of Truth:** Improvisasi atau detail baru dari AI **langsung digabungkan (merge)** ke file `vault/Design/` atau `vault/Content_Lists/` terkait — jangan buat file terpisah. Tandai poin baru dengan `*(AI)*` sampai user menyetujui, lalu catat di `vault/Logs/Changelog.md`.
- **Server Authority:** Jangan pernah percaya klien. Validasi jarak, cooldown, kepemilikan, state, batas angka, dan filter teks (`TextService:FilterStringAsync`) di server.
- **Bahasa In-Game = Inggris:** Semua teks yang dilihat pemain (UI, notifikasi, pesan error/kick, nama konten) wajib bahasa Inggris. Vault, komentar kode, dan komunikasi dengan user tetap bahasa Indonesia (detail: `vault/01_LLM_Rules.md` bagian 1.0).
- **Kode Dulu, Visual Greybox:** Utamakan pengerjaan kode/logika. Model 3D, UI, peta, dan VFX yang belum punya aset final cukup di-*greybox* (Part/Frame polos) dengan nama, Tag, dan Attribute final; polish visual menyusul tanpa mengubah kode (detail: `vault/01_LLM_Rules.md` bagian 1.1).
- **Design Backlog:** Setiap greybox atau kebutuhan model/UI/ikon/VFX/SFX/animasi wajib langsung dicatat di `vault/Logs/Design_Backlog.md` beserta kontraknya (nama/Tag/Attribute), agar nanti bisa dijadikan task.
- **Rapikan Tulisan User:** Setiap instruksi/ide user yang masuk vault wajib ditulis ulang dengan rapi (ejaan, struktur, istilah konsisten) tanpa mengubah maknanya; bagian ambigu dicatat di `vault/Logs/Inbox.md` (detail: `vault/01_LLM_Rules.md` bagian 5.1).
- **Coding Luau:** Modular, patuh StyLua & Selene, pisahkan angka balancing ke `Config` ModuleScript di `ReplicatedStorage`, gunakan `CollectionService` Tags (hindari skrip di dalam Workspace/Tool/GUI).

## 4. Protokol Sesi & Update Vault
- **Update Per-Milestone:** Setiap selesai 1 fitur, bugfix, atau keputusan desain, **langsung** perbarui `vault/00_Start_Here.md`, `vault/Logs/Changelog.md`, `vault/Logs/Bugs.md`, dan `vault/Logs/Design_Backlog.md` (jika ada greybox/kebutuhan aset baru).
- **Session Brief (Tour Guide untuk LLM Berikutnya):** Setiap selesai pekerjaan **besar** (sistem/fitur selesai, keputusan desain besar, atau sebelum sesi berakhir), selain update vault seperti biasa, **tulis ulang** `vault/Logs/Session_Brief.md`: pengantar singkat agar agen di chat baru langsung tahu kondisi proyek dan apa yang sebaiknya dikerjakan sekarang (detail: `vault/01_LLM_Rules.md` bagian 6).
- **Mode Git Worktree:** Fokus hanya pada `code/src/` dan laporkan ringkasan perubahan di akhir respons agar update `vault/` dilakukan dari workspace utama tanpa konflik.
- **"Sync vault":** Jika user mengetik `"Sync vault"`, segera sinkronkan semua perubahan sesi ke `vault/` dan perbarui Session Brief.
