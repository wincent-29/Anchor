# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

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

## 2026-12-27 — Captain's Wheel: Autopilot, Mode Combat Armada, & Kapal Sekutu (Greybox)
- **Tipe:** kode + Config (baru: `ShipOrderService`, `FleetService`, `Server/Fleet/*`, `CrewAi/HelmDuty` & `Actions/Steer`, `Enemies/ShipTargets`, `World/ShipSink`, `ShipWheelController`, `Ui/WheelDial`, `ShipOrdersConfig`; diubah: `ShipSimulation`, `ShipService`, `ShipBrain`, `EnemyShipService`, `MapMarkerService`, peta, panel DEV). Desain: [[Ship_and_Fortress]] 7.
- **Permintaan user:** roda setengah lingkaran di atas kapal (dua pilihan: Combat atau berlayar ke tanda), armada mencari musuh sendiri, Combat butuh kru AI, kru kapal sekutu tidak bisa keluar dari kapalnya.
- **Isi:** tahan `C` / ikon roda, geser, lepas. Tanda dipasang dengan mengetuk map. Kapal lepas sandar lurus, memutari pulau & karang, lalu merapat ke pantai atau dermaga. Sampai 2 kapal sekutu mengawal dan membagi sasaran.
- **Bug lama diperbaiki:** pemain yang berdiri diam selip pelan di dek kapal yang melaju sampai tercebur (`ShipSimulation.holdFooting`).
- **Tambahan 2026-12-28 (keputusan user):** kapal sekutu tidak lagi pulih di laut; hanya diperbaiki di dermaga Fortress dengan Gold (`FleetRepairService`, `Server/GoldPour`). Kapten didapat dari cerita atau Class tertentu.
- **Teruji (Play 1 pemain, PC; sentuhan disimulasikan di iPhone 13):** 16 perjalanan ke pulau, dermaga, & laut lepas tiba; Combat, mundur di HP rendah, sekutu tenggelam, kru habis, dan ambil alih lewat kemudi.
- **Belum:** penilaian user, HP sungguhan & gamepad, 2+ pemain, unlock kapten di Lobby, UI final. Sekutu masih bisa lewat sangat dekat (18 stud, 1 detik) saat kapal utama berputar balik.

## 2026-12-27 — Floodgate Valley & Pinewatch Fort Bermodel di Main Game (Rev 1)
- **Tipe:** model 3D + Config + kode kecil (baru: `Island{,Foot}{FloodgateValley,PinewatchFort}.{blend,glb}`, `Plans/*{Bulge,Coast}`, `source/{town_kit,zfinish,bulge_trim,island_extra_*}.py`; diubah: `World/Floodgates`, `FloodgatesConfig`, `IslandPlansConfig`, kedua Plan & `tools/island_*.py`, `generators/{Island,IslandFootHollow}.luau`). ID aset: [[Asset_Pipeline]].
- **Permintaan user:** langsung dimodelkan tanpa menunggu persetujuan layout.
- **Isi:** Floodgate 251.996 segitiga / 168 mesh; Pinewatch 216.284 / 172. Pintu air & roda ikut bergerak, air terjun berpartikel. 50 nisan batu polos di Pinewatch. Petak ladang yang menggantung di atas tanjakan diperbaiki.
- **Teruji (Blender):** 0 permukaan bertumpuk, pemeriksa lubang lolos. **Teruji (Play 1 pemain, PC):** 60 fps; semua titik isi terjangkau musuh; pintu besar & kecil sisi barat mengeringkan desa lalu alun-alun; musuh mengejar.
- **Belum:** penilaian user, Save Place, HP, 2+ pemain, sisi timur sesudah bermodel, semua script misi; gerbang & meriam Pinewatch belum bisa dipakai. Gambar `References/Images` tidak bisa dibuka (izin), jadi hanya catatannya yang dipakai.
