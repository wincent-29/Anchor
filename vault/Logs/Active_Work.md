# Active Work — Papan Status Bersama Agen

Papan status *real-time* untuk pembagian kerja & takeover antar-agen (aturan lengkap: [[01_LLM_Rules]] bagian 6). **Wajib diperbarui di setiap checkpoint kecil.** Kembali ke [[00_Start_Here]].

---

## Status Saat Ini
- **Mode:** `Normal`  <!-- Normal | Fallback -->
- **Lead Saat Ini:** `Claude Code`  <!-- Claude Code | Gemini (Fallback) -->
- **Terakhir Diperbarui:** 2026-12-11 oleh `Claude Code`

## Tugas Aktif
| Tugas | Tier | Agen | Status | Catatan Handoff |
| :--- | :--- | :--- | :--- | :--- |
| Setup Rojo Multi-Place + kerangka `shared` | A | Claude Code | Done (terverifikasi di Studio) | `rojo serve lobby.project.json` |
| Player Data Lobby (Profile DataStore) | A | Claude Code | Done (terverifikasi) | - |
| Hosting / Crew Lobby + greybox Play Menu | A | Claude Code | Done (1 pemain); Start menunggu Place 2 | Kontrak Remote: CrewAction, CrewListChanged, CrewNotify |

## Checkpoint Terakhir (Untuk Takeover)
- **Sedang dikerjakan:** -
- **Langkah terakhir yang selesai:** CrewService + Play Menu greybox terverifikasi (1 pemain)
- **Langkah berikutnya:** User membuat Place 2 (Main Game) di universe `9933626870` → isi `CrewConfig.MainGamePlaceId`; uji multi-pemain (Server & Clients test) untuk Join/Invite/Ask/Kick; lalu greybox Dock & Plot Showcase
- **Catatan penting / jebakan:** Jalankan Rojo/StyLua/Selene dari `code/`. Mengubah `*.project.json` butuh restart `rojo serve` + Connect ulang plugin; edit file `.luau` biasa tersinkron otomatis. DataStore Studio = DataStore live (data uji ikut tersimpan; `GamesPlayed` akun dev = 1 dari uji). `execute_luau` MCP berjalan di VM terpisah: pakai `ServerStorage.DevPlayerData` untuk menguji PlayerDataService. Figma seat `View`.

## File Dikunci (Satu File = Satu Agen)
| File | Dikunci Oleh | Sejak |
| :--- | :--- | :--- |
| *(kosong)* | | |

## Antrian Review Fallback
> Perubahan Tier A yang dibuat Gemini saat Mode `Fallback`. Claude wajib mereview semua item di sini saat kembali, lalu menghapusnya dari daftar.
- *(kosong)*
