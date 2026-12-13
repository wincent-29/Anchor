# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-13 — Teleport Lobby → Main Game Aman Gagal & Bisa Dites di Studio
- **Tipe:** `Feature` + perbaikan (baru: `lobby/Server/Crew/Departure`; diubah: `CrewService`, `GameSessionService`, `SessionConfig.Departure`)
- **Keputusan user:** sambungkan Lobby langsung ke Place 2, lalu publish kedua place.
- **Isi:** teleport yang gagal dicoba lagi otomatis ke `SessionId` yang sama, jadi kru tidak terpecah. Yang tetap tertinggal kembali ke Staging dan bisa menekan Set Sail untuk menyusul; mode terkunci selama sebagian kru sudah di laut. `Cancel` atau keluarnya host di Staging menghapus sesi lama.
- **Cara mengatur:** jumlah percobaan, jeda, dan batas waktu di `SessionConfig.Departure`.
- **Studio:** Set Sail kini jalan di mode Play 1 pemain (tujuan = versi Main Game yang tersimpan). Place 2 yang dibuka langsung tetap memakai sesi uji; sesinya kini terikat saat pemain pertama masuk, sama seperti live.
- **Teruji:** Play 1 pemain: Set Sail mode Medium → sesi asli, peta Medium, kapal, pemain di dek; Main Game dibuka langsung tetap jalan. Teleport tiruan: gagal sekali, gagal terus, error, dan macet. 2 klien lokal: teleport ditolak Studio → kembali ke Staging; satu anggota keluar saat berangkat → pesan menyusul & mode terkunci. **Team Test:** user & 1 teman sampai di Main Game yang sama dengan sesi asli. **Published:** Main Game v397, Lobby v167. **Belum:** server live (aplikasi Roblox), menyusul kru sungguhan, penolakan non-anggota, HP.
- **Panel DEV & SIM di luar Studio (keputusan user):** server Team Test tidak dianggap Studio, jadi panelnya dulu mati. Sekarang akun di `DevConfig.AllowedUserIds` boleh memakainya di Team Test & live (Studio biasa: semua pemain). Izin dicek server di `Server/DevAccess`; klien menunggu Attribute Player `DevAccess` lewat `Client/DevGate`. Teruji di Play biasa + cek daftar akun; user menyatakan semuanya aman (2026-12-13).

## 2026-12-13 — Tumbang, Revive, & Respawn (Main Game, `GM-20` greybox)
- **Tipe:** `Feature` greybox (baru: server `LifeService`; klien `LifeController`; `Config.Life`)
- **Keputusan user:** kerjakan revive sebelum Final Siege; pemain yang tumbang lepas dari kemudi/meriam dan Treasure-nya jatuh di tempat; Instant Revive 10 Robux menyusul bersama monetisasi.
- **Isi:** HP habis → tumbang 30 detik → di-revive teman (tahan `H`) atau mati (`Give Up` / timer habis) → respawn di kapal setelah 40 detik. Detail: [[Systems_and_UX]] 2.
- **Cara mengatur:** semua di `LifeConfig` (durasi tumbang & respawn pindah dari `BalancingConfig`). Panel DEV: `Down Me`, `Revive Me`, `Respawn`.
- **Aturan kode:** damage ke pemain wajib lewat `LifeService:Damage`. `CharacterCheck.aliveRoot` mengembalikan `nil` untuk pemain tumbang, jadi semua aksi yang memakainya otomatis ditolak dan musuh mengabaikannya.
- **Kontrak baru:** Attribute Player `LifeState`, `LifeEndsAt`, `LifeHelper`; Remote `LifeAction`; `GameNotify` tipe `PlayerDowned`, `PlayerRevived`; prompt `RevivePrompt`; ScreenGui `LifeHud`; aktivitas `Revive` & `Downed`.
- **Keputusan *(AI)*, menunggu user:** merayap pelan saat tumbang; tahan 4 detik; bangkit dengan 50% HP; kebal 2 detik sesudahnya; timer habis saat teman masih menahan tombol tidak membunuh; `Give Up` ditekan dua kali.
- **Teruji (Play, PC, mode Easy):** 1 pemain: tumbang oleh Skeleton, musuh berhenti menyerang, peti jatuh, lepas dari kemudi, aksi ditolak, `Give Up`, timer habis, isi Backpack kembali ke kapal, respawn 40 detik di dek. 2 pemain lokal: pesan, penanda, revive dengan `H`, revive yang selesai setelah timernya habis. **Belum:** HP & gamepad, tumbang di laut atau di meriam, penolong keluar saat menahan tombol, semua kru tumbang bersamaan (belum ada aturan kalah), tool jatuh saat mati.

## 2026-12-13 — Panel Simulasi Balancing `SIM` (Main Game, hanya Studio)
- **Tipe:** `Feature` alat uji (baru: server `SimService`, folder `Server/Simulations`; klien `SimPanelController`, `Ui/StudioKit`; `Config.Sim`) + refactor rumus bersama
- **Keputusan user:** simulasi terpisah dari tombol `DEV` dan tidak memengaruhi game; angka & bobot bisa diubah langsung di panel; ada tombol reset; perilaku AI tidak disimulasikan; **setiap algoritma dinamis dibuat atau diubah, simulasinya ikut diperbarui** (`AGENTS.md` 3).
- **Isi (`F3` / `SIM`):** tab `Loot`, `Enemies`, `Return Score`, `Wave`; hasil Config sekarang berdampingan dengan hasil percobaan; `Show Changes` (daftar untuk disalin ke Config) dan `Reset to Default`. Cara pakai & menambah tab: [[Dynamic_Algorithms]] 8.
- **Refactor (perilaku game tetap):** rumus dipisah menjadi `Waves/ReturnScore`, `World/LootRoller`, `World/ShipPlanner`, `World/LayerValue`; `MapGenerator`, `IslandPlanner`, dan `WaveStrength` menerima angka percobaan opsional. Elemen panel `DEV` pindah ke `Ui/StudioKit`.
- **Kontrak baru:** Remote `SimAction` (tanpa penerima di luar Studio); input `ToggleSimPanel`.
- **Teruji (Play, 1 pemain, PC, mode Easy):** 4 tab dihitung (200 peta ±0,4 detik); isi peta asli (98 container, 11 tool, 15 X, 31 musuh) masuk rentang simulasi; ubah angka, daftar perubahan, reset, pindah ke `DEV`; angka mustahil ditolak dengan pesan; kapal & musuh muncul dengan HP per layer yang benar; skor pulang tetap jalan. **Belum:** mengetik angka dengan keyboard sungguhan (alat tes tidak bisa mengetik, nilainya diisi lewat skrip), tampilan layar kecil, Aggressive Wave dari awal sampai akhir setelah refactor.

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

---

# Daftar Judul di Arsip ([[Changelog_Archive]])
- 2026-12-13 — Meriam, Senjata Genggam, Lubang & Tambal Kapal, Musuh Dasar (Main Game, `GM-14`–`GM-18` greybox)
- 2026-12-13 — Merchant & Gold per Pemain (Main Game, `GM-12` greybox)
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
