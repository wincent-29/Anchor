# Code Repo Pointer — Roblox Pirate Survival (`code/`)

File ini berlaku jika thread T3 Code dibuka langsung di dalam `code/` atau dalam mode **Git Worktree**.

`AGENTS.md` adalah sumber aturan tunggal untuk folder ini; `code/CLAUDE.md` hanya mengimpornya.

## 1. Lokasi Vault Utama (Sumber Desain & Aturan)
Otak eksternal proyek berada di folder induk workspace utama:
- `../vault/` (lokasi absolut utama: `C:\Users\wince\Documents\RobloxGame\vault\`)
- **Wajib baca** `vault/Logs/Session_Brief.md` (mulai di sini) dan `vault/01_LLM_Rules.md` sebelum mulai bekerja (jika bisa diakses). File vault lain dibuka sesuai tugas: ikuti tabel dan aturan hemat konteks di `../AGENTS.md` bagian 1.
- **Aturan Git Worktree:** Jika sedang bekerja di worktree terpisah, **jangan edit `vault/`** dari worktree. Fokus hanya pada `code/src/` sesuai scope tugas, lalu tulis ringkasan perubahan (file, kontrak Remote/Config, status) di akhir respons agar update `vault/` dilakukan dari workspace utama tanpa konflik.

## 2. Aturan Inti Coding & Arsitektur Luau
- **Anti-Asumsi:** Jangan berasumsi modul, `RemoteEvent`, atau sistem sudah ada sebelum mengecek isi aktual `code/src/`.
- **Struktur Multi-Place Rojo:** Kode dipisah ke `code/src/shared`, `code/src/serverShared`, `code/src/lobby`, dan `code/src/game` (lihat `vault/Architecture/Rojo_and_MCP_Workflow.md`).
- **Terpusat & Modular:** Jangan taruh skrip langsung di Workspace/Tool/GUI; gunakan `CollectionService` Tags. Semua angka balancing wajib di `Config` ModuleScript di `ReplicatedStorage`.
- **Bahasa In-Game = Inggris:** Semua teks yang dilihat pemain (UI, notifikasi, pesan error/kick) wajib bahasa Inggris; komentar kode boleh bahasa Indonesia (`vault/01_LLM_Rules.md` bagian 1.0).
- **Kode Dulu, Visual Greybox:** Utamakan logika. Aset yang belum final (model, UI, VFX) cukup greybox dengan nama/Tag/Attribute final agar kode tidak bergantung pada visual (`vault/01_LLM_Rules.md` bagian 1.1).
- **Design Backlog:** Greybox baru atau kebutuhan aset dicatat di `vault/Logs/Design_Backlog.md` (dari worktree: laporkan di ringkasan akhir respons agar dicatat dari workspace utama).
- **Kualitas Kode:** Rapi, modular, sesuai format **StyLua**, dan lulus linting **Selene** (`selene.toml`).

## 3. Server Authority (Keamanan Wajib)
- **Jangan pernah percaya klien:** Validasi jarak, cooldown, kepemilikan, state, progres, dan batas numerik (cegah integer overflow / nilai negatif / manipulasi RemoteSpy/Dex/Infinite Yield) sepenuhnya di server.
- **Moderasi Teks:** Semua input teks pemain (misal nama kapal) wajib melewati `TextService:FilterStringAsync` sebelum disimpan atau ditampilkan.
- **Mobile & Performa:** Utamakan VFX native Roblox (`ParticleEmitter`, `Beam`, `Trail`, `TweenService`) dan kontrol/performa ramah mobile.
