# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-13 — Aggressive Wave & HP Fortress (Main Game, `GM-19` greybox)
- **Tipe:** `Feature` greybox (baru: server `ReturnIntentService`, `AggressiveWaveService`, `FortressService`, folder `Server/Waves`; klien `WaveController`; `Config.AggressiveWave`, `Config.Fortress`; musuh `RaiderSloop`)
- **Keputusan user:** wave dipicu oleh peluang kru pulang ke Fortress, bukan acak atau waktu; kekuatannya mempertimbangkan persediaan kru, tetapi hampir tidak di Hard & Extreme; ada cooldown setelah wave selesai yang berakhir setelah beberapa menit atau saat berhenti di Fortress; **wave boleh menyerang kapal dan Fortress** sebagai hukuman kabur. Detail: [[Entities_and_AI]] 2.1.
- **Cara mengatur:** semua di `AggressiveWaveConfig` (bobot & ambang skor, tabel per mode, jarak muncul, cooldown); HP & perbaikan di `FortressConfig`. Panel DEV: skor pulang beserta rinciannya, `Force Wave`, `Reset Wave`, `Fort HP`.
- **Kontrak baru:** Attribute Workspace `WavePhase`, `WaveShips`, `WaveHitsFortress`, `FortressHealth`, `FortressMaxHealth`; `GameNotify` tipe `Wave`; ScreenGui `WaveHud`; Part `RepairPost`. Peluru hanya merusak sasaran tim lawan (peluru kru tidak merusak Fortress sendiri).
- **Keputusan *(AI)*, menunggu user:** semua angka; HP Fortress tidak turun di bawah 20% karena wave (layar kalah belum ada); wave mundur bila kapal pemain tenggelam atau setelah 5 menit; separuh wave menyerang Fortress; perbaikan Fortress memakai Wood.
- **Jebakan:** Attribute teks Roblox maksimal 50 huruf; lebih dari itu error dan loop service-nya mati.
- **Teruji (Play, 1 pemain, PC, mode Easy):** harta 700 Gold sambil diam = skor 31 tanpa wave; berlayar pulang = 65 setelah ±5 detik → peringatan → kapal muncul di depan → masuk Layer 1 → Fortress ditembak; wave kalah → cooldown → siap lagi setelah berlabuh; kapal tenggelam → wave mundur & hilang; 3 kapal sekaligus tidak menumpuk; batas 20% HP; perbaikan 5 Wood = +200 HP. Tabel kekuatan 4 mode dihitung langsung dan sesuai rancangan. **Belum:** cooldown habis karena waktu (5 menit), 2+ pemain, wave sungguhan di mode selain Easy, HP & gamepad, keseimbangan angka. Suara peringatan belum ada.

## 2026-12-13 — Mode Aktivitas, 4 Tipe Kabut, & Musuh per Layer (Main Game)
- **Tipe:** `Feature` + revisi greybox (baru, semua di klien: `Activity`, `ActivityController`, `Fog/FogPart`, `Fog/BoundaryFog`, `Fog/IslandFog`; `FogController` ditulis ulang)
- **Keputusan user:** meriam tidak bisa diduduki tanpa Cannonball; UI lain mati saat mengemudi, menembak, atau menambal; musuh baru dibuat saat layernya terbuka; 4 tipe kabut; kapal musuh tidak menumpuk. **Sinematik layer terbuka disetujui tetapi ditunda**, desainnya di [[Map_and_Exploration]] 3.1.
- **Cara mengatur:** kabut di `WorldConfig.Fog`; UI per kegiatan di `GameHudConfig.Activity` (kegiatan baru = 1 entri); jumlah & jarak kapal musuh di `EnemiesConfig` (`MaxPerLayer`, `ChaseLanes`, `Separation*`); jeda pemunculan di `LayerRelease`.
- **Kontrak baru:** Attribute model pulau `Center`, `Size`, `Lit`; `GameNotify` tipe `CannonDenied`; balasan `Busy` dari `InventoryAction`. `MaxPerMap` diganti `MaxPerLayer`; `Workspace.ClientBoundaryFog` diganti `ClientFog`.
- **Jebakan:** bahan `Neon` tampil jauh lebih terang daripada `Color`-nya (warna terang jadi putih silau), jadi warna kabut sengaja gelap. `ProximityPrompt` hanya muncul bila objeknya terlihat kamera.
- **Teruji (Play, 1 pemain, PC, mode Easy):** duduk tanpa peluru ditolak + pesan, peluru habis saat duduk, UI/tombol/prompt lain mati di meriam & saat menahan tambal lalu kembali, tampilan mode kemudi, `Busy` dari server; 0 musuh di Layer 1, musuh muncul di Layer 2 lalu 3, hilang saat mundur; pergantian kabut Layer 1 → 2 → 3; 6 kapal musuh berjarak 48–148 stud, dua kapal yang ditumpuk paksa berpisah sampai 109 stud. **Belum:** menyalakan Beacon langsung dari pulau (kubah hilang baru diuji lewat panel DEV), performa kabut di HP, gamepad, 2+ pemain, mode 4 layer; gumpalan kabut nyaris tidak terlihat.

## 2026-12-13 — Meriam, Senjata Genggam, Lubang & Tambal Kapal, Musuh Dasar (Main Game, `GM-14`–`GM-18` greybox)
- **Tipe:** `Feature` greybox (baru: server `CombatService`, `CombatActionService`, `HullService`, `CannonService`, `CannonballService`, `WeaponService`, `EnemyService`, `EnemyShipService`, `EnemyRewardService`, folder `Server/Enemies`; klien `CannonController`, `CannonballController`, `HullController`, `WeaponController`, `EnemyController`, `CombatFeedbackController`; `Config.Combat`, `Config.Hull`, `Config.Enemies`)
- **Keputusan user:** HP kapal pulih perlahan hanya setelah semua lubang tertutup; HP kapal harus lebih besar daripada jumlah HP bagiannya; menambal sebagian boleh dan harus jelas di UI; Flintlock ditemukan di pulau; Shovel = alat gali + senjata jarak dekat; panel DEV bisa memunculkan tool.
- **Cara mengatur:** meriam & senjata di `CombatConfig`, lubang & pemulihan di `HullConfig`, musuh di `EnemiesConfig`, HP & letak bagian hull di `ShipsConfig`, damage tool di `ToolsConfig`, jumlah musuh & peluang Flintlock di `IslandContentConfig`.
- **Kontrak baru:** Remote `CombatAction` & `CombatEvent`; Tag `ShipCannon`, `HullHole`, `Enemy`, `EnemyShip`; `ReplicatedStorage.ShipHull`. HP kapal pindah ke Attribute `Health`/`MaxHealth` di `ShipControls.<Kapal>`. Panel DEV: bagian `TOOLS` & `COMBAT`, tombol lubang, titik spawn `Enemy`.
- **Keputusan *(AI)*, menunggu user:** semua angka; tombol tambal `R`; peluru meriam diambil dari Backpack penembak (bukan stok kapal); Gold hasil membunuh dibagi rata; kandas tidak membuat lubang.
- **Jebakan:** raycast ikut aturan collision group, jadi peluru menembus kapal musuh selama grupnya tidak bertabrakan dengan `Default`. Roblox hanya menampilkan satu `ProximityPrompt` per tombol.
- **Teruji (Play, 1 pemain, PC, mode Easy):** lubang → bocor → tambal sebagian & penuh → HP pulih; kapal tenggelam lalu kembali utuh; meriam kena kapal musuh & 5/5 tembakan Miss jatuh ke air; kapal musuh mengejar, menembak, dan tenggelam jadi puing; Skeleton mengejar, memukul, dan mati oleh Shovel & Flintlock; permintaan tidak sah ditolak. **Belum:** 2+ pemain, HP & gamepad, menembak sambil berlayar, mengambil Flintlock langsung di pulau, jatuhan & kemunculan ulang Skeleton, mode 4 layer, keseimbangan angka, sudut tembak musuh yang baru (42°).

## 2026-12-13 — Isi Pulau dari Titik Spawn & Jumlah Berbobot (Main Game, `GM-13` greybox)
- **Tipe:** `Feature` greybox (baru: server `IslandContentService`, `ToolPickupService`, `World/IslandPlanner`, `World/SpotEditor`; `Config.IslandContent`, `Config.IslandLayouts`. `World/IslandSpots` ditulis ulang)
- **Keputusan user:** titik spawn ditentukan lebih dulu per prefab → jumlah container, tool, dan X diundi berbobot → dibagi acak ke titik. Treasure Map memakai titik yang sama dengan tool. Frekuensi & letak harus gampang diatur. Detail: [[Map_and_Exploration]] 4.1.
- **Cara mengatur:** jumlah & peluang di `IslandContentConfig`; letak di `IslandLayoutsConfig`. Panel DEV bagian `SPAWN POINTS`: tampilkan titik, tambah/hapus di tempat berdiri, `Reroll Islands`, `Print Layout to Output` untuk ditempel ke config. Ringkasan isi tiap pulau dicetak ke Output.
- **Kontrak baru:** Model `ToolPickup`, `GameNotify` tipe `ToolPickup`, `MapFound.Count`; aksi `DevAction` `SpawnPoint`, `ShowSpawnPoints`, `RerollIslands`. Batu penyembunyi peta dihapus.
- **Keputusan *(AI)*, menunggu user:** semua angka & letak awal; tetap 1 peta per pulau yang membuka 1–3 X; Iron Shovel (T2) sebagai isi sementara; tool baru menggantikan tool sejenis yang lebih rendah; 4 penggeser bobot (`Bias`).
- **Teruji:** Play 1 pemain, mode Easy: semua benda tepat di titiknya tanpa dobel, 10x acak ulang (96–107 container, 12–17 tool, 11–16 X), ambil tool & peta, tool setara ditolak, gali X dengan Iron Shovel (3 galian), tambah/hapus/cetak titik, permintaan tidak sah ditolak. Sekalian diperbaiki: X yang sudah dihapus tertinggal di minimap. **Belum:** mode 4 layer, 2+ pemain, HP, tampilan 3D (jendela Studio sedang diminimalkan).

## 2026-12-13 — Merchant & Gold per Pemain (Main Game, `GM-12` greybox)
- **Tipe:** `Feature` greybox (baru: server `MerchantService`, `GoldService`; klien `MerchantController`, `GoldController`, `Ui/MerchantPanel`, `Ui/Panels`; `GameShared/TradeMath`; `Config.Merchant`, `Config.Gold`)
- **Keputusan user:** Gold terpisah per pemain, hasil jual dibagi rata ke semua pemain, Gold bisa dikirim ke teman. Merchant juga muncul di beberapa pulau besar dengan stok lebih terbatas; sistemnya modular.
- **Isi:** panel terbuka otomatis saat mendekat; jual satu / semua peti (peti di dek ikut hilang); beli 4 resource dengan stok bersama yang terisi lagi tiap 5 menit; kirim 10/50/100 Gold lewat panel Backpack di dekat teman; Gold di bar atas. Panel dev: `+ Gold`, `Next Merchant`, `Restock Merchants`.
- **Kepemilikan peti (keputusan user):** peti milik kru bila ada di kapal **atau sedang dipegang**. Entri `CrewTreasures` mendapat Attribute `HolderId` (nil = di dek). Peti yang dipegang bisa dijual bila pembawanya dekat merchant, tanpa perlu kapal.
- **Cara mengatur:** semua di `MerchantConfig`. Barang baru = 1 entri `Goods`; merchant baru = 1 entri `Merchants`; jenis barang selain resource = 1 entri `GRANTERS` di `MerchantService`.
- **Kontrak baru:** aksi `SellTreasure`, `BuyGood`, `GiveGold` di Remote `InventoryAction`; `GameNotify` tipe `TreasureSold`, `GoodBought`, `GoldReceived`; Attribute Player `Gold`; Tag `Merchant`.
- **Keputusan *(AI)*, menunggu user:** merchant pulau hanya menjual barang dan tidak membeli Treasure; pulau besar = Tipe 3 (peluang 60%, 1–2 per peta); kapal harus ≤ 140 stud untuk menjual; pembagian dibulatkan ke atas per peti; hanya pemain yang sedang online mendapat bagian; semua harga & stok.
- **Teruji (Play, 1 pemain, PC & simulasi iPhone 17 Pro):** jual, beli, stok habis, restock lewat panel dev, kapal jauh/tenggelam, 6 permintaan jual serentak dibayar sekali, peti dipegang / ditaruh di darat / di dek, jual sambil memegang saat kapal jauh, kapal tenggelam atau pembawa mati saat memegang peti, permintaan tidak sah ditolak. **Belum:** pembagian & kirim Gold dengan 2+ pemain, restock otomatis setelah 5 menit, gamepad, HP asli.

---

# Daftar Judul di Arsip ([[Changelog_Archive]])
- 2026-12-13 — Panel Developer (Main Game, hanya Studio)
- 2026-12-13 — Revisi Prototipe: Panel Slot, Treasure Fisik, & HUD Kapal (Main Game)
- 2026-12-13 — Prototipe Resource, Hotbar, & Peta Harta (Main Game, `GM-08`–`GM-11`)
- 2026-12-13 — Post Plaza, Shipwright di Panggung, & Papan Hall of Fame (`LB-16`, `LB-17` model)
- 2026-12-13 — Suara Tombol HUD (Lobby)
- 2026-12-13 — Laut Baru & Fix Tekstur Bergeser (kedua place, menutup BUG-002 & BUG-005)
- 2026-12-13 — Tavern Dirombak Jadi Crew Hall (`LB-15`, `LB-09`)
- 2026-12-13 — Bangunan Tavern Lobby Terpasang (`LB-15` bangunan, `LB-09` meja peta)
- 2026-12-13 — Pulau Lobby & 2 Fishbone Dock Dibangun Ulang (`LB-01`, `LB-02`, `LB-03`)
- 2026-12-13 — Arah Gaya Baru: Tekstur Lembut, Pulau Teras Balok, 2 Dermaga
- 2026-12-13 — Fishbone Dock 16 Plot & Plot Showcase (`LB-02`, `LB-03`, menutup BUG-004)
- 2026-12-13 — Aturan Baku 3D Dunia & Terrain (`World_Art_Rules`)
- 2026-12-13 — Play Menu & Bar Staging Final (`LB-04`): `StarterGui.PlayMenu`, Quick Stats, Tooltip Kaya
- 2026-12-13 — Revisi CurrencyHud 2 Kapsul Style C (`LB-05`, `LB-06`), Caption Invite (`LB-13`) & Animasi `HudMotion`
- 2026-12-12 — Optimisasi Vault & Konsolidasi Aturan AI
- 2026-12-12 — Kit Vegetasi & Batu Pesisir PBR Pulau Lobby (Gaya *Arcane Odyssey*)
- 2026-12-12 — Uji Coba Pohon Standar Baru (PBR Realistis + Alpha Cutout Gaya *Arcane Odyssey*)
- 2026-12-12 — HUD Lobby Ringkas di HP
- 2026-12-12 — Referensi: Deskripsi Teks untuk AI, Gambar Hanya untuk User
- 2026-12-12 — Hemat Token: Arsip Changelog & Aturan Baca Sesuai Kebutuhan
- 2026-12-12 — Standar Modelling Baru: Blender → `.glb`, Realistis & Bertekstur, Gaya *Arcane Odyssey*
- 2026-12-12 — Langkah Desain 1 Lobby: Pulau 3-Tingkat, Laut Tropis & Kit Vegetasi Blender di Place 1
- 2026-12-12 — Desain Tata Ruang Baru Lobby: Tavern Hub, Outpost Plaza, Fishbone Dock 16 Pemain & Fitur Retensi
- 2026-12-12 — Penyempurnaan Gaya World Build: Resep Campuran *Arcane Odyssey* + *Deepwoken* + *World // Zero*
- 2026-12-12 — Keputusan Gaya World Build, Terrain Pulau & Bangunan (*Arcane Odyssey* Part/Wedge Modular)
- 2026-12-11 — Renang di Permukaan Ombak (Skinned Mesh)
- 2026-12-11 — Fix Kapal "Kandas" Saat Mendekati Pulau & Config Ukuran Grid
- 2026-12-11 — Main Game Tahap 2: Map Generator Hex, Beacon & 2 Kabut
- 2026-12-11 — Lautan Semi-Stylized Skinned Mesh + Ombak Gerstner & Apung 4-Titik Kapal
- 2026-12-11 — Lighting Tropis Place 2 & Uji Pipeline Blender Lokal (`PirateBarrel`)
- 2026-12-11 — Sistem Gerak Kapal 2 Mode (Anchored / Sailing) & Throttle W/S Bertahap
- 2026-12-11 — Momentum Lompat di Kapal (Deck Carry), Keluar Kemudi Mulus & Orbit Kamera Drone View
- 2026-12-11 — Main Game Tahap 1: Kapal Bisa Dilayarkan (Server Authority)
- 2026-12-11 — Animasi UI v2 dari Analisis Frame Video Referensi
- 2026-12-11 — HUD Lobby Dipindah ke StarterGui (Diatur Langsung di Studio)
- 2026-12-11 — Preferensi User Dicatat di Aturan Permanen
- 2026-12-11 — Aset Style C dari Figma terpasang di HUD Lobby
- 2026-12-11 — HUD Lobby v2 Style C + Sistem Animasi UI (HudMotion)
- 2026-12-11 — Mockup Figma HUD Lobby v2 (layout dari kebutuhan + material aus) *(AI)*
- 2026-12-11 — Mockup Figma HUD Lobby: Style B vs Style C *(AI)*
- 2026-12-11 — Preview UI Style B & Style C di Studio Lobby
- 2026-12-11 — Referensi Konsep Gaya UI Bajak Laut (Style B & Style C)
- 2026-12-11 — Mockup Figma Pertama: HUD Lobby *(AI)*
- 2026-12-11 — Aturan Agen Disatukan ke AGENTS.md
- 2026-12-11 — Spesifikasi Sistem & Animasi UI
- 2026-12-11 — Referensi UI Tematik, Layout Minimal & Preferensi UX Lobby
- 2026-12-11 — Referensi Beginner Ship Hull & Keputusan Universal Ship Barrel
- 2026-12-11 — Place 2 (Main Game): Bootstrap & Sesi Kru Tepercaya
- 2026-12-11 — Klarifikasi Istilah: Role → Class (Pemain) + Class Gratis Pemula
- 2026-12-11 — Fix Invite "Player not found" & Place 2 Terdaftar
- 2026-12-11 — Plot Showcase (Papan Statistik + Mannequin) & Statistik Profil v2
- 2026-12-11 — Pre-Departure Staging di Kapal Host + Greybox Dock
- 2026-12-11 — Hapus Protokol Antigravity, Session Brief & Penyelarasan Vault dengan GDD
- 2026-12-11 — Aturan Bahasa In-Game: Bahasa Inggris
- 2026-12-11 — Hosting / Crew Lobby & Greybox Play Menu
- 2026-12-11 — Player Data (Profile DataStore) & Greybox HUD Mata Uang
- 2026-12-11 — Design Backlog & Aturan Merapikan Tulisan User
- 2026-12-11 — Fondasi Rojo Multi-Place & Kerangka `shared`
- 2026-12-11 — Aturan "Kode Dulu, Visual Greybox" & Koneksi Tool MCP
- 2026-12-10 — Protokol Pembagian Kerja AI & Mode Fallback
- 2026-12-10 — Referensi UI: Gaya Ikon & Tombol
- 2026-12-09 — Keputusan Desain Pra-Produksi (Batch 1)
- 2026-12-09 — Inisialisasi Vault & Protokol T3 Code
