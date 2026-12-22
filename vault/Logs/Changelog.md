# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-22 — Referensi Serangan Nightreign untuk Semua Tool
- **Tipe:** desain & aturan, tanpa perubahan kode (baru: [[Ref_Nightreign_Attacks]]; diubah: [[Combat_Feel_Rules]] 2.6, 3.1, 4.8, [[Animation_VFX_SFX_Workflow]] 2, [[Ship_Components_and_Tools]] 6.2, [[Entities_and_AI]] 3.1, [[Dynamic_Algorithms]] 4.23).
- **Permintaan user:** cari & pelajari video serangan Nightreign, jadikan referensi setiap kali membuat animasi & VFX tool. Algoritma AI berkelompok tetap seperti yang sudah disetujui; tambahan agen dari bedah video ksatria **dihapus** dari desain.
- **Isi:** 9 video ditonton per frame di browser (tidak diunduh): waktu 11 serangan senjata, urutan VFX ±25 jurus, reaksi korban, terang lantai terukur, dan tabel tool kita → serangan acuan *(AI)*.
- **Belum:** suara; Scholar; sebagian senjata & gerak bos hanya dilihat sekilas. Lembar frame hanya ada di PC user.

## 2026-12-22 — Referensi Wajib Dilihat Langsung + Bedah 3 Video (VFX 13 Lapisan, AI Ksatria)
- **Tipe:** desain & aturan, tanpa perubahan kode (baru: [[Ref_VFX_13_Layers]], [[Ref_AI_Knight_Combat]], `References/Videos/`, `.gitignore`; diubah: `AGENTS.md` 1, [[Combat_Feel_Rules]] 4.6, 4.7, 5, 8, [[Animation_VFX_SFX_Workflow]] 2, 9.1, 9.6, [[Entities_and_AI]] 3.1, [[Dynamic_Algorithms]] 4.23).
- **Keputusan user:** gambar referensi di vault boleh dipakai lagi; setiap desain (VFX, SFX, dan lainnya) wajib melihat referensinya langsung.
- ***(AI)*:** VFX L2 ke atas bervolume & berlapis, uji putar kamera, warna status, suara tangkisan beda dari pukulan masuk, pengganti masuk dari samping, balon berpasangan. Angka video diukur; resep Roblox-nya belum diuji.
- **Catatan:** `References/Videos/` tidak di-commit karena repo GitHub publik. Izin `.claude/settings.json` masih menolak `References/Images/`; hanya user yang bisa membukanya.

## 2026-12-22 — 5 Tool Baru Jadi & Terpasang (Batch 1)
- **Tipe:** fitur (baru: `Config/Moves/<Tool>`, `Client/Moves/<Tool>`, `Server/Moves/{BoardingAxe,BoardingPike}`, `generators/Tools.luau`, model + tekstur + ikon + 17 animasi + 40 suara; diubah: `MoveSimulation`, `MoveHitService`, `LightPool`, `VfxConfig`, `ToolsConfig`, `IslandContentConfig`, `Icons`).
- **Isi:** Boarding Axe, Boarding Pike, Dual Dagger, Captain's Greatsword, Blunderbuss: 4 tier, Active Skill, Mastery Tier 4, ada di undian pulau & panel DEV. Detail: [[System_Notes]] "Tool bergerak".
- **Keputusan user:** bentuk lebih realistis (sketsa pertama terlalu kartun), senjata dipanjangkan, Mastery Blunderbuss hanya 2 stack tanpa lompatan, langsung sampai jadi.
- ***(AI)*:** semua angka damage, jarak, waktu, dan bobot undian pulau (2 tiap tool); lampu efek diredupkan karena menyilaukan.
- **Bug ikut diperbaiki:** kill musuh tidak memberi Gold (BUG-007).
- **Teruji (Play 1 pemain):** gerak, damage, dorongan, Mastery Axe & Greatsword & Blunderbuss, tembus musuh Dagger, seret 3 musuh Pike, cahaya padam lagi, 40 suara termuat; 0 error skrip. **Belum:** tombol `R` & klik asli, malam hari, damage dinding Pike T4, HP, gamepad, 2+ pemain, rasa suara.

## 2026-12-22 — Desain AI Combat Berkelompok (Musuh, Crew AI, Guard)
- **Tipe:** desain, tanpa perubahan kode (diubah: [[Entities_and_AI]] 1.1, 1.2, 3.1; [[Dynamic_Algorithms]] 4.23 & 5; [[Config_Design]]).
- **Keputusan user:** AI bergiliran menyerang, mundur supaya temannya menggantikan, dan membagi sasaran; berlaku untuk kedua pihak dan semua jenis musuh; mundur dipicu tekanan tersembunyi (tanpa posture bar); batas penyerang per pemain 1 / 2 / 3 / 4 menurut mode; tanpa peran komandan.
- ***(AI)*:** lima peran, rumus tekanan & sasaran, jeda antar serangan, aturan keadilan, batas 2 penyerang untuk tim kita, balon teks.
- **Belum ada:** semua kodenya; angkanya baru hitungan, belum diuji.

## 2026-12-22 — Peluang Pulau 50/30/20, Chained Island Jadi Paket, Panel SIM Dihapus, 16 Pulau Terpilih
- **Tipe:** fitur + desain (diubah: `MapGenerator`, `WorldConfig`, `IslandLayoutsConfig`, `WorldService`, `IslandPlanner`, `FortMath`; dihapus: `SimService`, `SimPanelController`, `SimConfig`, folder `Simulations`; desain: [[World_and_Enemies]] 2 & 4, [[Map_and_Exploration]] 2, 4, 5, [[Entities_and_AI]] 1.2).
- **Keputusan user:** tipe pulau 50/30/20 di semua layer; maksimal 1 Chained Island yang ditentukan paling awal dan pulaunya tidak bisa berdiri sendiri; Tipe 3 tidak otomatis Chained Island; syarat Beacon harus masuk akal (Tipe 1 pertarungan saja); guard minimal dari Tipe 2; panel SIM dan aturan pembaruannya dihapus.
- **Revisi user (vault saja):** jenis musuh ditunda dan nanti disebar merata tanpa ikut tema; jumlah musuh 2× usulan; galian Tipe 2 lebih dari 1 dan Tipe 3 lebih dari 2; cerita rantai yang dipakai dulu `LostConvoy`. **Config game belum diubah.**
- ***(AI)*:** rantai urut dari layer dalam ke luar; rincian isi pulau; peluang galian; guard 1 di Tipe 2 dan 2 di Tipe 3.
- **Perbaikan catatan:** Medium = 12 pulau (sebelumnya tertulis 11).
- **Teruji:** 8.000 peta (2.000 per mode): 0 pelanggaran, hasil undian ±50/30/20, ketiga cerita muncul merata; Play 1 pemain di Easy tanpa error skrip. **Belum:** 2+ pemain, mode lain di Play. Pulau terpilih, misi, musuh baru, dan guard belum ada kodenya.
