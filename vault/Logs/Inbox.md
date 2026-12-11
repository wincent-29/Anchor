# Inbox — Ide, Ambiguitas Desain & Keputusan Terbuka

Tempat menampung ide cepat dan detail yang masih perlu diputuskan sebelum implementasi. Setelah diputuskan, **merge langsung** ke file `Design/` atau `Content_Lists/` terkait ([[01_LLM_Rules]]) lalu hapus dari sini. Kembali ke [[00_Start_Here]].

---

## Detail Kecil Tersisa (Untuk Diputuskan Saat Isi Config / Pra-Coding)
1. **Repair Lubang Air vs HP Bagian Hull ([[Ship_and_Fortress]]):** Apakah menambal lubang dengan Kayu hanya menutup lubang + menghentikan DOT, atau juga memulihkan HP bagian hull?
2. **Angka Balancing Mode ([[World_and_Enemies]]):** Kuota pulau `[I]` vs kosong `[~]` per layer dan durasi **Global Timer** untuk tiap mode (`Easy`/`Medium` 3 layer; `Hard`/`Extreme` 4 layer).
3. **Konfirmasi Poin Reroll Early–Mid ([[Core_Loop_and_Progression]]):** Saat ini dicatat bahwa setelah `UnlockedLateGame = true`, item/role Early–Mid **bisa ikut di-reroll juga** (semua upgradable kecuali Buff). Verifikasi ulang jika maksudnya berbeda.
4. **Level Requirement Host ([[Core_Loop_and_Progression]]):** Setting host menyebut *Level Requirement*, tapi sistem level/EXP pemain belum didefinisikan di profil. Perlu diputuskan: level dihitung dari apa (EXP akhir sesi?) dan disimpan di mana. Sampai itu, CrewService belum punya filter level. *(AI)*
5. **Keamanan Data Teleport ke Main Game *(AI)*:** `TeleportData` melewati klien sehingga bisa dimanipulasi. Main Game perlu sumber info sesi yang tepercaya (misal MemoryStore berkunci `ReservedServerId`) untuk Mode & daftar kru. Putuskan saat mulai mengerjakan Place 2.
6. **Post-MVP (Deferred):** Fitur **Paid Courier** ([[Systems_and_UX]]) ditunda sampai pasca-MVP (nama tematik & lokasi penyimpanan di Fort akan ditentukan saat fitur ini diaktifkan).

---

## Catatan Infrastruktur Workspace
- Di dalam `vault/` terdapat folder bawaan Obsidian `vault/robloxgame/` (berisi `.obsidian/` dan `Welcome.md`). Jika user membuka `Documents/RobloxGame/vault/` langsung sebagai Obsidian Vault root, folder `vault/robloxgame/` bisa dihapus setelah `.obsidian` dipindahkan/disesuaikan.
