# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---


## 2026-12-18 — Sprint di Lobby (`LB-20`)
- **Tipe:** fitur (baru: `lobby/Client/Controllers/SprintController`, `LobbyConfig.Sprint`, tombol `LobbyHud.SprintControl` dirakit `code/assets/ui/builders/SprintButton.luau`).
- **Keputusan user:** tombol HP buatan sendiri, bukan tombol aksi bawaan Roblox (itu hanya ada lewat Character Controller Library yang masih beta dan mengganti seluruh gerak karakter).
- **Isi:** PC tahan Shift kiri; gamepad tekan L3 (nyala/mati); HP tombol `SPRINT` medallion di kiri tombol Jump bawaan (nyala/mati, cincin emas saat aktif, hanya tampil saat `PreferredInput = Touch`). Kecepatan 16 → 26, FOV melebar 70 → 78 saat lari & bergerak. Shift Lock pindah ke Ctrl (`ShiftLockKeys`). Kecepatan hanya diubah di klien; server tidak memvalidasi (Lobby bukan Server Authority dan tidak ada untungnya curang).
- **Cara mengatur:** `LobbyConfig.Sprint` (`Speed`, `FieldOfView`, `SprintFieldOfView`, `FovTweenTime`, `ButtonGap`, `ShiftLockKeys`).
- **Teruji (Play, 1 pemain, PC):** Shift → 26 & FOV 78, lepas → 16 & 70, Shift Lock tidak ikut menyala; klik tombol HP (dipaksa tampil) nyala/mati; buka Shop saat lari lalu tutup → kamera & FOV normal. **Belum:** HP sungguhan & letak di samping tombol Jump, gamepad.

## 2026-12-18 — Desain: Inbox Dikosongkan (jawaban user, belum ada kode)
- **Tipe:** desain (diubah: [[World_and_Enemies]] 1, [[Core_Loop_and_Progression]] 3 & 6–7, [[Map_and_Exploration]] 4–5, [[Entities_and_AI]], [[Ship_and_Fortress]] 1 & 3.2, [[Systems_and_UX]] 1 & 3, [[Classes_and_Buffs]] 3, [[Dynamic_Algorithms]] 4.12–4.13).
- **Keputusan user:** kuota pulau tetap (Medium L3 dikoreksi ke `8/4` sesuai kode); Gacha Reroll hanya untuk high-tier; Crew AI bergilir 1 slot, ganti tiap 60 menit; layout HUD Main Game disetujui; Black Pearl Chest tidak diberikan ke yang masuk setelah chest digali; **Server Boost dibatalkan**; Cannon & Sail boleh campur jenis; portal kembali ke kapal tetap tutup (jalan keluar: dijemput atau Reset); Beacon Final cukup satu syarat; Beacon Final melemahkan boss **dan** armadanya (HP & damage), tanpa buff kru.
- **Diserahkan ke AI:** Global Timer 35/45/60/70 menit (Easy→Extreme), angka upgrade #17 tetap, NPC Fort disebut "jenis NPC", Black Pearl Chest 5% per sesi di salah satu tanda X Layer 2+, isi condong ke angka kecil.

## 2026-12-18 — Shop Lobby dengan Panggung 3D (`LB-07`, Ship tab jalan, pembelian belum)
- Tombol `Shop` di HUD membuka layar Shop: kamera pindah ke panggung di langit (`ShopConfig.Stage`, Y 420) berisi **model kapal asli** (`ServerStorage.Assets.Ships` disalin `ShipPreviewService` ke `ReplicatedStorage.ShipPreviews`, collider & part transparan dibuang). Putar 360° dengan drag/sentuh/stik kanan, zoom dengan scroll/pinch/trigger; berputar pelan saat diam. Tombol `VIEW ON SHIP` ↔ `VIEW PART`. Semua angka kamera di `ShopConfig.Camera`.
- UI Style C nyata di `StarterGui.ShopMenu` (dirakit sekali oleh `code/assets/ui/builders/ShopMenu.luau`; jalankan ulang = rakit ulang). Kartu item = `ViewportFrame` dengan model yang sama. Tab `Mystic`/`Premium` & kategori `Figurehead` masih "segera hadir". Barang starter tampil `OWNED`/`EQUIPPED`; tombol `+` Black Pearl & beli barang baru memunculkan info.
- Kode: `lobby/Client/Shop/` (`Stage`, `CardView`, `Catalog`, `Text`), `ShopController`, `ShopConfig.Catalog`. `HudMotion`: modal ber-Attribute `KeepWorldVisible` tanpa blur/tilt. `LobbyHudController.setMenuAction` + `showInfo(..., stack)`.
- Podium `ReplicatedStorage.Assets.ShopStage` masih greybox. Tombol X diletakkan di bawah topbar Roblox (Y 74) agar tidak menabrak tombol menu Roblox.

## 2026-12-15 — Desain: Tier & Upgrade Tool, Ship Component Sesi, Beacon Final (belum ada kode)
- **Tipe:** desain (diubah: [[Systems_and_UX]] 1.1, [[Ship_and_Fortress]] 5.1–5.2, [[Map_and_Exploration]] 4.2–4.3 & 5, [[Ship_Components_and_Tools]] 6.1 & 7, [[Dynamic_Algorithms]] 3.4 & 4.9, formulir di [[Content_Workflow]])
- **Keputusan user:**
  - Tool punya 3 tier, naik di Blacksmith (Fortress & beberapa pulau besar) dengan satu jenis Upgrade Material + Gold. Active Skill opsional, hanya di Tier 3.
  - Tier tool temuan mengikuti urutan pulau yang dikunjungi (40% / 40% / 20%), menggantikan aturan layer.
  - Ship Component dibawa seperti Treasure, efeknya sudah tertentu, slotnya terbatas, dan dipasang di Shipwright Fortress dengan Gold pemasang. Kapal hancur = component lepas, mengapung, dan bisa diambil lagi.
  - Beacon Final Island melemahkan boss Final Siege dan membuka voting `Summon Siege` untuk memanggil Final Siege lebih awal (revisi user 2026-12-18, menggantikan Skip Time). Syaratnya antara lain semua Beacon lain menyala.
- **Menunggu user:** [[Inbox]] 15–17.

## 2026-12-14 — Kapal Awal Terpasang di Kedua Place (`SH-02`) & Workflow Konten
- **Tipe:** aset 3D + perbaikan (baru: [[Content_Workflow]], aset `StarterShipKit`, `assets/generators/StarterShip.luau`, `World/CannonFactory`, kit sketsa; diubah: `CannonService`, `ShipSimulation`, `PlotService`, `ShipsConfig`, `CombatConfig`)
- **Keputusan user:** semua isi `Content_Lists/` dibuat lewat formulir → sketsa → model → pasang, dan formulirnya terus berkembang. Helm = buff kapal, Figurehead = buff pemain. Cannon & Sail punya jumlah. Kapal awal: 2 cannon sejajar, 1 layar putih, 1 barrel, figurehead kosong.
- **Isi:** greybox kapal pemain diganti model (8.427 tris). Mesh hanya tampilan, kolisi memakai `Collider_*`. Meriam diambil dari `ShipComponents.<CannonId>`. Tangga tali di sisi kanan bisa dipanjat dari air (berenang ke sana, lalu Space). Letak lubang, kursi meriam, dan titik muncul mengikuti bentuk baru. Batas dek sekarang dari lambung, bukan lebar layar.
- **Cara mengatur:** letak meriam & lubang di `ShipsConfig`, jarak kursi di `CombatConfig.Cannon.Build.SeatBack`. Bentuk kapal: ubah `source/starter_ship*.py`, lalu jalankan ulang generatornya di kedua place.
- **Teruji (Play, 1 pemain, PC):** kemudi, berlayar & belok, lompat di dek saat melaju, duduk & menembak, kena tembakan musuh, 6 lubang, tambal, naik dari air di kedua sisi, kapal di slip Lobby. **Belum:** tembakan kena musuh dengan meriam baru, 2+ pemain, HP, performa 16 kapal di Lobby.
