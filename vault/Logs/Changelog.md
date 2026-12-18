# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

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

## 2026-12-14 — Kamera Tidak Menembus Dunia & Batas Zoom (kedua place)
- **Tipe:** perbaikan (baru: `CameraConfig`, `Shared/Utils/CameraZoom`, `LobbyCameraController`, `CameraController` Main Game)
- **Keputusan user:** zoom out maksimal setengah dari sebelumnya (128 → 64 stud) di kedua place.
- **Penyebab tembus:** kamera bawaan Roblox hanya berhenti di part yang terlihat dan berkolisi, sedangkan dunia Lobby memisahkan mesh (tanpa kolisi) dan `Collider_*` (transparan). Kini kamera Lobby tertahan semua part berkolisi, kecuali tiang tipis.
- **Cara mengatur:** `CameraConfig` (`MaxZoomDistance`, `Collision`).
- **Teruji (Play, 1 pemain, PC):** 240 arah kamera di 5 tempat Lobby (Plaza, tangga, dermaga, dalam & depan Crew Hall) tanpa tembus; batas 64 aktif di kedua place. **Belum:** HP, gamepad, rasa saat dimainkan.

## 2026-12-14 — Kapal Musuh Kebal Melee & Damage Meriam ke Darat Dipisah (Main Game, greybox)
- **Tipe:** balancing (diubah: `CombatConfig`, `CombatService`, `CannonballService`, `CannonService`, `WeaponService`, `EnemyService`, `EnemyShipService`, `WeaponController`)
- **Keputusan user:** kapal musuh tidak bisa diserang jarak dekat; damage meriam ke musuh darat dipisah dari kapal dan diperkecil.
- **Cara mengatur:** `CombatConfig.Cannon.LandDamage` (20 *(AI)*; ke kapal tetap `Damage` 60) dan `CombatConfig.Melee.HitsShips` (`false`). Musuh baru wajib mengisi `Kind` (`Land` / `Ship`) saat `CombatService:Register`.
- **Teruji:** (Play di build lokal dengan kapal tiruan, 1 pemain) Shovel ke Skeleton 60 → 45, ke kapal musuh tetap 300; peluru meriam ke Skeleton −20, ke kapal −60. **Belum:** place asli lewat Rojo, HP, rasa & keseimbangan angka 20.
