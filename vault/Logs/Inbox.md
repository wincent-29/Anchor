# Inbox — Ide, Ambiguitas Desain & Keputusan Terbuka

Tempat menampung ide cepat dan detail yang masih perlu diputuskan sebelum implementasi. Setelah diputuskan, **merge langsung** ke file `Design/` atau `Content_Lists/` terkait (`AGENTS.md`) lalu hapus dari sini. Kembali ke [[00_Start_Here]].

---

## Detail Kecil Tersisa (Untuk Diputuskan Saat Isi Config / Pra-Coding)
1. **Repair Lubang Air vs HP Kapal — SELESAI (user 2026-12-13):** HP pulih perlahan setelah semua lubang tertutup, dan menambal sebagian diperbolehkan ([[Ship_and_Fortress]] bagian 2).
2. **Angka Balancing Mode ([[World_and_Enemies]]):** Kuota pulau `[I]` vs kosong `[~]` per layer dan durasi **Global Timer** untuk tiap mode (`Easy`/`Medium` 3 layer; `Hard`/`Extreme` 4 layer). *(AI)* Kuota pulau sementara sudah dipakai Map Generator (`Config.Modes.IslandQuota`, lihat [[World_and_Enemies]]); tinggal dikonfirmasi user. Global Timer masih TBD.
3. **Konfirmasi Poin Reroll Early–Mid ([[Core_Loop_and_Progression]]):** Saat ini dicatat bahwa setelah `UnlockedLateGame = true`, item/class Early–Mid **bisa ikut di-reroll juga** (semua upgradable kecuali Buff). Verifikasi ulang jika maksudnya berbeda.
4. **Level Requirement Host — SELESAI (user 2026-12-14):** level dihitung dari total EXP akhir sesi ([[Core_Loop_and_Progression]] bagian 4). Filter level di CrewService dibuat setelah EXP ada.
5. **Istilah NPC Fort *(AI)*:** GDD menyebut `daftar role (untuk npc fortress)`. Setelah klarifikasi "Role hanya untuk AI Crew", apakah Fortress Garrison NPC juga memakai istilah Role, atau cukup "jenis NPC"? Sementara ditulis sebagai *Nama NPC Fort* di [[Classes_and_Buffs]].
6. **Badan Pulau Lobby — SELESAI (user 2026-12-13):** seluruh pulau sudah dibangun ulang jadi teras balok batu ([[World_Art_Rules]] bagian 2) bersama dua dermaga baru; letak dan ketinggian 3 tingkat dipertahankan.
7. **Layout HUD Survival *(AI)*:** gaya dunia dari referensi hutan berkabut sudah masuk [[World_Art_Rules]]. Tersisa: apakah susunan HUD-nya (HP kiri bawah, hotbar tengah bawah + kapasitas Bag, tombol buka Bag kanan bawah) mau dipakai untuk HUD Main Game dengan tema Style C?
8. **Tenda ke-4 Outpost Plaza — SELESAI (user 2026-12-13):** cukup 3 post ([[Core_Loop_and_Progression]]).
9. **Stok Crew AI bergilir ([[Entities_and_AI]]):** berapa lama satu stok bertahan dan berapa high-tier yang tampil? Titik yang tersedia 3. Stoknya sama untuk semua pemain, atau berbeda per pemain? *(AI: saran sama untuk semua, karena NPC-nya terlihat bersama.)*
10. **Post-MVP (Deferred):** Fitur **Paid Courier** ([[Systems_and_UX]]) ditunda sampai pasca-MVP (nama tematik & lokasi penyimpanan di Fort akan ditentukan saat fitur ini diaktifkan).
11. **Black Pearl Chest ([[Map_and_Exploration]] bagian 5):** Berapa peluang munculnya tanpa boost? Chest-nya digali lewat tanda X, terlihat di pulau, atau di laut? Apakah pemain yang baru masuk setelah chest ditemukan ikut mendapat? *(AI: saran tidak, supaya tidak ada yang keluar-masuk sesi demi Black Pearl.)*
12. **Server Boost ([[Core_Loop_and_Progression]] bagian 7):**
    - "Server" yang dimaksud server Lobby (16 pemain) atau sesi Main Game? *(AI: diasumsikan Lobby, karena jaminannya hangus kalau tidak segera bermain.)*
    - Chest tetap maks 1 per sesi walaupun beberapa pemain punya jaminan. Jaminan siapa yang terpakai? *(AI: saran satu saja, sisanya disimpan.)*
    - Harga Robux, tempat memajang nama kontributor, dan lama pajangannya belum ditentukan.
    - *(AI)* Isi 5–50 membuat pembeli bisa merasa rugi. Alternatif: chest dari boost berisi jumlah tetap yang ditulis sebelum beli, sehingga unsur acaknya hilang.
13. **Jumlah Cannon & Sail ([[Ship_and_Fortress]] bagian 1):**
    - ~~Jumlah layar kapal awal~~ SELESAI (user 2026-12-14): 1 layar, 1 barrel.
    - Bolehkah mencampur jenis, misalnya 1 Starter Cannon + 1 cannon baru? *(AI: saran boleh. Tiap cannon memakai stat-nya sendiri; stat Sail dirata-rata dari semua slot, supaya kapal berlayar banyak tidak otomatis lebih cepat.)*
14. **Semua kru tertinggal setelah portal tutup ([[Ship_and_Fortress]] 3.2):** pemain solo, atau kru yang semuanya gagal masuk portal, tidak punya teman yang bisa menjemput. *(AI: saran portal tidak tutup selama belum ada satu pun kru yang kembali ke kapal.)*
15. **Syarat Beacon Final Island ([[Map_and_Exploration]] bagian 5):** semua Beacon lain menyala baru salah satu syarat. Apa syarat lainnya? *(AI: saran mengalahkan kapal penjaga Final Island.)*
16. **Buff akhir Final Island:** apakah "buff akhir" di desain lama sama dengan boss yang melemah, atau tetap ada buff terpisah untuk kru? *(AI: saran digabung, cukup boss melemah, supaya hadiahnya mudah dipahami.)*
17. **Angka upgrade *(AI)* yang perlu dinilai:** biaya Blacksmith ([[Systems_and_UX]] 1.1), 4 slot dan 100 Gold di Shipwright ([[Ship_and_Fortress]] 5.2), peluang component per pulau ([[Map_and_Exploration]] 4.3), boss −20% HP. Juga aturan voting `Summon Siege` (lebih dari separuh kru, 20 detik, hitung mundur 10 detik; [[Systems_and_UX]] 3).

---
