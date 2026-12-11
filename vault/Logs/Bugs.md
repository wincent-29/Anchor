# Bugs Tracker

Catat bug implementasi, edge-case exploit, atau masalah performa mobile di sini. Perbarui status segera setelah diperbaiki dan catat fix-nya di [[Changelog]]. Kembali ke [[00_Start_Here]].

---

## Open Bugs
*(Belum ada bug — tahap implementasi `code/src/` belum dimulai.)*

<!-- Template Entri Bug:
### [BUG-001] Judul Singkat Bug
- **Severity:** `Critical` | `High` | `Medium` | `Low`
- **Area:** `Lobby` | `Game` | `Shared` | `UI` | `Physics` | `Security`
- **Reproduksi:** Langkah singkat memicu bug.
- **Dampak / Root Cause:** ...
- **Status:** `[ ] Open` | `[/] Fixing` | `[x] Fixed` (Tanggal & Commit/File)
-->

## Fixed Bugs
### [BUG-001] Invite ke pemain lain gagal "Player not found." saat uji Studio
- **Severity:** `Medium`
- **Area:** `Lobby`
- **Reproduksi:** Studio Test → Server & Clients (2 pemain) → Host kru → tekan Invite pada pemain lain.
- **Dampak / Root Cause:** Pemain uji Studio memakai **UserId negatif** (-1, -2, ...), sedangkan `CrewService.playerFromUserId` hanya menerima rentang `1..2^53`. Ikut memengaruhi `Kick`, `RespondJoinRequest`, dan `RespondStagingRequest`. Di server live UserId selalu positif, jadi bug hanya muncul saat uji multi-pemain di Studio.
- **Fix:** rentang diubah ke `-2^53..2^53` (kecuali 0); tetap aman karena `Players:GetPlayerByUserId` hanya mengembalikan pemain yang benar-benar ada di server.
- **Status:** `[x] Fixed` (2026-12-11, `code/src/lobby/Server/Services/CrewService.luau`) — perlu dikonfirmasi ulang lewat uji 2 pemain.
