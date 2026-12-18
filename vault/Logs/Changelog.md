# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---


## 2026-12-18 — Prototype Ship Crew AI, Tahap 1 (greybox)
- **Tipe:** fitur (baru: `game/Server/CrewAi/`, `CrewAiService`, `CrewAiController`, `AICrewConfig`, `Enemies/Targets`, `CrewAiSim`, Remote `CrewAiAction`; diubah: `LandBrain`, `EnemyService`, `LifeService`, `HullService`, `ContainerService`, `CombatService`, `WeaponService`, panel DEV & `SIM`).
- **Isi:** AI bekerja sendiri di dek (menambal lubang, berkeliling), ikut turun ke pulau, melawan, melindungi lalu me-revive, mundur saat HP rendah, dan bisa ditolong pemain (`H`). Perintah lewat `T` di dekat AI atau kartu di kiri layar: `Follow Me`, `Guard Ship`, `Loot Here`, `Return to Ship`, + `All Aboard`. Ukuran kru untuk kesulitan tidak berubah.
- **Usulan *(AI)*:** sesudah `All Aboard`, AI kembali `Follow` sendiri begitu pemain naik.
- **Cara mencoba:** panel DEV bagian `CREW AI`. AI belum muncul sendiri (`AICrewConfig.StartingCrew` kosong).
- **Teruji (Play, 1 pemain, PC):** semua di atas, AI tetap di dek pada 30 kn, loot disetor ke kapal, Gold dari kill AI, tab `SIM`. **Belum:** 2+ pemain, HP & gamepad, angka balancing. **Belum dibuat:** daftar Tahap 2 di [[Dynamic_Algorithms]] 4.7.

## 2026-12-18 — Desain: Ship Crew AI Ikut ke Pulau & Perintah Kru (belum ada kode)
- **Tipe:** desain (diubah: [[Entities_and_AI]] 1 & 1.1 baru, [[Dynamic_Algorithms]] 4.7, [[Systems_and_UX]] 2, [[Classes_and_Buffs]] 2, [[Config_Design]]).
- **Keputusan user:** semua Crew AI boleh turun ke pulau (sebelumnya hanya di kapal); 1 Crew AI starter gratis; AI **tidak** dihitung dalam kesulitan dinamis (1 pemain + 4 AI = 1 pemain tanpa AI); AI tidak bisa mengambil tool dan memakai paket tool tetap per Role; ada perintah lewat Action Menu (mis. loot lalu bawa ke kapal); target utama intuitif dan gampang dikuasai.
- **Usulan *(AI)*, menunggu persetujuan:** 4 perintah (`Follow` bawaan, `Guard Ship`, `Loot`, `Return`) + tombol HUD `All Aboard`; otak skor prioritas (bertahan → lindungi yang tumbang → revive → lawan → perintah); AI otomatis naik kapal saat berlayar; `Follow` di kapal = AI kerja sendiri di dek sesuai Role dan berkeliling ke titik `CrewPost` (ide user); AI lebih lemah dari pemain (damage ±50%, tier paket = tier kru − 1); starter `Deckhand`.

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
