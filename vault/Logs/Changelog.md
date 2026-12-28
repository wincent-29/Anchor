# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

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

## 2026-12-28 — Ketiga Pulau Chained Island Bermodel di Main Game (Rev 1)
- **Tipe:** model 3D + Config + kode kecil (baru: `Island{,Foot}{SignalCove,Havenbrook,RedtideHold}.{blend,glb}`, `IslandHavenbrook{Ruin,Rebuilt}`, `Plans/*{Bulge,Coast}`, `source/{island_extra_*,havenbrook_dress}.py`; diubah: `IslandLayout`, `IslandDress`, `IslandPlansConfig`, `SignalCovePlan` (20 pohon & 37 tanaman digeser), `generators/{Island,IslandFootHollow}.luau`, `source/{body_check,island_foot_hollow,common}.py`). ID aset: [[Asset_Pipeline]].
- **Permintaan user:** model ketiga pulau, satu agen per pulau.
- **Isi:** Signal Cove 34.797 segitiga; Havenbrook 192.026 + wujud hancur 29.808 / dibangun lagi 28.591 (`IslandDress` memakai modelnya, bukan balok lagi); Redtide Hold 191.125 dengan 39 lampu ruangan.
- **Bug diperbaiki:** penghalang tak terlihat (`NoStand`) akan memutus ketiga jembatan Redtide Hold & jalan ke Beacon (`IslandLayout.underDeck`).
- **Teruji (Blender):** 0 permukaan bertumpuk, pemeriksa lubang lolos. **Teruji (Play 1 pemain, PC):** 59 fps di tiap pulau; titik terjangkau 30/30, 78/78, dan 101/102 (yang gagal = titik di dalam badan Monolith; teras Beacon terjangkau); wujud Havenbrook berganti.
- **Belum:** penilaian user, Save Place, HP, 2+ pemain, semua script (`SC-20`–`SC-27`). Api unggun Signal Cove belum berpartikel; lantai menara Redtide luas & sedikit perabot; gerobak & lapak Havenbrook bisa ditembus (sengaja). `References/Images` tidak dibuka (izin).

## 2026-12-28 — UI Main Game Final Terpasang (Style C)
- **Tipe:** UI + kode klien + Config (baru: `Ui/Hud`, `PlayerHealthController`, `code/assets/ui/builders/GameHud.luau`; ditulis ulang: `Ui/{TopBar,Feed,SlotGrid,WheelDial,MapView,MerchantPanel,Icons}` dan 18 controller HUD; angka di `GameHudConfig` & `CombatConfig.Cannon.Hud`). ID gambar: [[Asset_Pipeline]] B.
- **Permintaan user:** desain Figma disetujui dan dipasang ke Studio.
- **Isi:** 22 ScreenGui nyata di `StarterGui` Main Game menggantikan semua HUD greybox. PC dan layar sentuh memakai objek yang sama dengan susunan berbeda (Attribute `Compact*`). HP pemain sendiri (bar bawaan & daftar pemain Roblox dimatikan), tombol Food `F`.
- **Diperbaiki saat uji:** minimap tertutup bingkainya, banner wave menutupi judul panel, tombol menabrak tombol lompat (HP & tablet), joystick menutupi tombol kemudi (kini hilang selama duduk, tetap ada saat tumbang).
- **Teruji (Play 1 pemain, tanpa error kode kita):** PC, dan simulator iPhone 7, Galaxy A16, iPad: tumpang tindih diukur. Dilihat: peta, tas, barrel, Merchant, kru, kemudi, meriam, wave, tumbang, skill.
- **Belum:** penilaian user, **Save Place**, HP sungguhan & gamepad, 2+ pemain, tombol gali di layar sentuh. Label billboard kru & penanda teman tumbang masih greybox.

## 2026-12-28 — Floodgate Valley Rev 2 (Danau Lebih Dalam, Tangga, & Lift Katrol) & Pohon di Dalam Pinewatch Fort
- **Tipe:** denah + model 3D + Config + kode kecil (baru: `World/CargoLifts`, `source/pine_stump.py`, `PineStump.{blend,glb}`; diubah: `World/Floodgates`, `FloodgatesConfig` (`GateLift`, `Lift`), `IslandPlansConfig`, `Plans/FloodgateValley{Plan,Bulge}`, `PinewatchFortPlan`, `source/{cliff_kit,town_kit,island_extra_FloodgateValley}.py`, `generators/Island.luau`). ID aset: [[Asset_Pipeline]].
- **Permintaan user:** danau lebih dalam tetapi pemain tetap bisa turun secara realistis; pinus dan tunggul di dalam Pinewatch Fort, tunggul lebih banyak, total di bawah 30.
- **Floodgate:** deret rumah 22 stud dan alun-alun 34 stud di bawah permukaan danau. Turun lewat 6 tangga batu tua atau 2 lift katrol berpemberat (`Cargo Lift`, tombol `E`, menunggu bila ada orang di bawah papan). Tambahan *(AI)*: terowongan pembuangan berjeruji, menara jam 12 stud lebih tinggi.
- **Pinewatch:** 8 pinus, 16 tunggul, dan 2 batang tumbang di dalam tembok.
- **Teruji (Play 1 pemain, PC, Floodgate):** kedua pintu besar & pintu kecil mengeringkan danau; kedua lift turun & naik tanpa pemain lepas dari papan; keenam tangga dan tanjakan pintu kecil barat naik-turun lancar.
- **Belum:** penilaian user, Save Place, HP, 2+ pemain, Pinewatch di Play, semua script misi.

