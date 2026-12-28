# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-28 — Quest Ketiga Pulau Tipe 3 (Timberfall Chute, Floodgate Valley, Pinewatch Fort)
- **Tipe:** kode + Config + UI greybox (baru: `Server/Quests/*`, `IslandQuestService`, `FortGuardService`, `World/CannonTower`, `QuestController`, `QuestShellController`, `Ui/Quest*`, `Config/IslandQuests/*`; diubah: `EnemyService`, `BeaconService`, `ShipBrain`, `EnemyShipService`, `CannonService`, `HullService`, `AggressiveWaveService`, `Floodgates`, `CargoLifts`).
- **Permintaan user:** script semua quest Tipe 3 sampai siap dimainkan, dengan agen paralel. Havenbrook tidak termasuk (bagian cerita [[Distress_Signal]]).
- **Isi:** 3 misi utama sampai Beacon + 6 quest guard + hadiah legendary. Ketiga pulau kini diundi di peta, menggantikan greybox Village, Temple, & Volcano. Kartu tujuan, penanda arah, hitung mundur, dan banner. Panel DEV: `ISLAND QUESTS` (pergi, lewati langkah, ulang).
- **Diperbaiki saat uji:** merchant pulau tidak muncul di pulau baru; Man o' War berputar-putar 60 detik saat datang; kapal kru bocor lalu tenggelam sendiri selama kru di benteng (kini ditahan, `HullService:HoldLeaks`); pos guard di luar tembok.
- **Teruji (Play 1 pemain, PC, tanpa error kode kita):** ketiga misi & keenam quest guard sampai selesai; Pinewatch & Timberfall juga di peta sungguhan; lift, kabel turun, penyelamat danau, meriam rebutan. HUD dilihat di simulator iPhone 7. **Musuh dikalahkan & pemain dipindah lewat panel DEV**, jadi tingkat kesulitan & rute jalan kaki belum diuji.
- **Belum:** penilaian user, 2+ pemain, HP sungguhan, suara quest. Guard baru berdiri di tembok Fortress, belum bertarung. Hadiah masih senjata T3 yang sudah ada. Tali & kabel, kristal kunci, dan sel tawanan masih greybox.

## 2026-12-28 — Animasi Skeleton (7 Musuh) & Mayat Larut Menjadi Kabut
- **Tipe:** animasi + kode + Config (baru: `Client/Enemies/{EnemyAnimator,CorpseFade}`, `EnemyAnimationsConfig`, `assets/animations/enemies/{clips,film,film_render,all}.py`; diubah: `EnemyController`, `EnemyFactory.prepareAnimation`, `EnemyService`, `EnemiesConfig.{LandDeath,DeathFog}`; `LandSpawn.DeathLinger` dihapus).
- **Permintaan & keputusan user:** pose kunci disetujui; sederhana tetapi mulus; Skeleton & Drowned larut perlahan jadi kabut yang ikut hilang; cara Raider menyusul.
- **Isi:** 72 klip diunggah, 63 terpakai (`Aim`/`Shoot`/`Reload` menunggu kode menembak). Musuh baru bangkit dari tanah (diam 1,35 dtk), pukulan bergantian, dan waktu kena mengikuti `AttackWindup`. Garis kuning ancang-ancang hilang untuk musuh yang punya animasi.
- **Teruji (Play 1 pemain, PC, galeri musuh):** ketujuh musuh memainkan bangkit/jalan/kejar/serang; `Hit` dengan Cutlass sungguhan, `Stagger` lewat Attribute; kabut habis & model terhapus. **Belum:** penilaian user, medan pulau, HP, 2+ pemain, suara.

## 2026-12-28 — UI Main Game & Lobby Tanpa Bingkai Emas, Ikon Tool 3D, & Aura Tier
- **Tipe:** UI + kode klien + Config + gambar (baru: `Ui/TierAura`, `renders/{frame_kit,tool_icons}.py`, `assets/ui/{frames,tool_icons}/`; diubah: `Icons`, `InventoryHudController`, `GameHudConfig.TierAura`, `builders/GameHud.luau`, StarterGui, Figma `Main Game HUD`).
- **Keputusan user:** border kuning terlalu sering dipakai → opsi A: kertas bertepi terbakar + kayu tua, tanpa bingkai. Slot Hotbar tetap kertas berbingkai cokelat, isinya render model 3D, dan auranya mengikuti tier (menggantikan garis tier). Ikon mata uang datar & bersegi seperti *Sea of Thieves*, bukan kartun.
- **Emas** kini hanya untuk Gold, Tier 4, dan zona bidik meriam. **Lobby (menyusul di hari yang sama, atas permintaan user):** 115 gambar di `StarterGui` diganti di tempat, tata letak tetap: panel, PLAY, medali, tombol, bar mata uang + koin baru, kartu mode & slot kru. Terpilih = bingkai merah. Figma `Lobby Panels` ikut diganti.
- **Revisi user:** ikon Lobby yang mirip emoticon (Logbook, Shop, Classes, Inventory, Quest, Invite, gembok, bintang) jadi siluet (`renders/lobby_icons.py`); Pearl & Black Pearl kembali ke gambar mutiara lama. **Kertas dinilai terlalu polos:** dari `wireframes/Paper_Compare.png` user memilih kertas bernoda yang **halus**; terpasang di Lobby, Main Game, & Figma sebagai lapisan `Stain` (menunggu penilaian user).
- **Uji di Studio:** kedua place, PC dan simulator iPhone 13. **Belum:** HP sungguhan. Shovel, Cutlass, & Flintlock baru punya ikon; model di tangan masih greybox.

## 2026-12-28 — Sea Chart Layar Penuh & Semua Ikon UI Jadi Siluet
- **Tipe:** UI + kode klien + Config + gambar (baru: `Ui/{ChartCamera,ChartInput,ChartGrid}`, `IslandChartsConfig`, `tools/island_chart.py`, `renders/{glyphs,chart_icons}.py`; ditulis ulang: `MapController`; diubah: `MapView`, `Icons`, `MapMarkerService`, `GameHudConfig.FullMap`, `builders/GameHud.luau`).
- **Peta:** memenuhi layar; legenda bisa dilipat di kiri bawah, kartu tanda di kanan bawah. Geser, zoom (roda, cubit, tombol, gamepad), dan 20 gambar pulau yang dirender dari model aslinya. Batas zoom ikut piksel.
- **Ikon:** versi bergaris tepi dan versi tinta ditolak user (terlihat gambar tangan). Sekarang siluet satu warna; Food menjadi paha daging.
- **Uji di Studio:** PC (roda, geser, tanda, tutup) dan simulator iPhone 14 (ketuk, zoom, legenda, tutup) tanpa error. **Belum:** cubit dua jari, gamepad, HP sungguhan.

## 2026-12-28 — Tabrakan Fisik Antar Semua Kapal, Lubang Lokal Berbasis Kecepatan, & Penghindar Prediktif
- **Tipe:** kode + Config (baru: `GameShared/ShipHullCollision`, `Server/World/ShipHullDamage`, `Server/Services/ShipCollisionService`; diubah: `ShipSimulation`, `HullService`, `ShipBrain`, `EnemyShipService`, `FleetService`, `ShipOrderService`, `CombatFeedbackController`, `ShipsConfig.Collision`, `HullConfig.AiVisual`, `EnemiesConfig.ShipSpawn`, `ShipOrdersConfig`).
- **Permintaan & keputusan user:** semua jenis kapal (pemain, sekutu, musuh) bertabrakan fisik dan berlubang/rusak di area kontak sesuai kecepatan benturan; kapal sekutu & musuh **tidak** memakai bocor DOT (cukup HP + lubang visual di lambung, sekutu hanya di-heal pakai Gold di dermaga Fort); rombak algoritma AI untuk menghindari tabrakan.
- **Isi:** poligon lambung 7-titik lancip 2D (SAT) di `ShipSimulation` (prediksi mulus pemain) & `ShipCollisionService` (server semua pasangan + cooldown + rasio massa + sudut bow/broadside + VFX serpihan/air/getar kamera). Lubang visual (`DamageMark`) di kapal sekutu & musuh menyusut/hilang saat sekutu diperbaiki di dermaga (`FleetService:Repair`). `ShipBrain` memakai simulasi kurva belok + CPA terhadap semua kapal (ukuran & kecepatan asli), aturan kanan (COLREGs), histeresis belok, rem darurat, 3 jalur orbit + jarak iring, dan `Sail to Mark` autopilot ikut menghindari kapal (`FleetService:AvoidShips`).
- **Teruji (Play 1 pemain, PC, 0 error):** senggolan pelan (`5 stud/dtk`) memantul tanpa damage/lubang; tabrakan kencang kapal pemain ↔ Brigantine (`46,7 stud/dtk`) melambatkan & memantulkan kapal tanpa terbang, membuka lubang haluan L5+L2 di pemain & lubang samping kanan di musuh (0 bocor DOT); tabrakan pemain ↔ sekutu (`45,3 stud/dtk`) melubangi keduanya dan `AllyHealth` 100% membersihkan lubang visual sekutu; uji stres 12 detik kapal aktif berpapasan = **0 tabrakan** (celah minimal `24,5 stud`).
- **Belum:** penilaian user di Play langsung (rasa pantulan & kecepatan), HP & 2+ pemain.
