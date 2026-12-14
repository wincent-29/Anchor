# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-14 — Kapal Musuh Kebal Melee & Damage Meriam ke Darat Dipisah (Main Game, greybox)
- **Tipe:** balancing (diubah: `CombatConfig`, `CombatService`, `CannonballService`, `CannonService`, `WeaponService`, `EnemyService`, `EnemyShipService`, `WeaponController`)
- **Keputusan user:** kapal musuh tidak bisa diserang jarak dekat; damage meriam ke musuh darat dipisah dari kapal dan diperkecil.
- **Cara mengatur:** `CombatConfig.Cannon.LandDamage` (20 *(AI)*; ke kapal tetap `Damage` 60) dan `CombatConfig.Melee.HitsShips` (`false`). Musuh baru wajib mengisi `Kind` (`Land` / `Ship`) saat `CombatService:Register`.
- **Teruji:** (Play di build lokal dengan kapal tiruan, 1 pemain) Shovel ke Skeleton 60 → 45, ke kapal musuh tetap 300; peluru meriam ke Skeleton −20, ke kapal −60. **Belum:** place asli lewat Rojo, HP, rasa & keseimbangan angka 20.

## 2026-12-14 — Loot & Ambang Wave Menurut Ukuran Kru (Main Game, greybox)
- **Tipe:** `Feature` greybox, **Multiplayer Scaling masih `Sebagian`** (baru: `CrewScalingConfig`, `Server/CrewScaling`; diubah: `IslandPlanner`, `LootRoller`, `IslandContentService`, `ContainerService`, `TreasureService`, `ReturnIntentService`, `AggressiveWaveService`, `GameSessionService`, semua simulasi)
- **Keputusan user:** makin banyak pemain, peluang tool naik linear, tier Treasure naik (jumlahnya tetap), resource naik sedikit, dan ambang wave ikut naik. Tool tier tinggi lebih sering di layer dalam. Aturan lama "jumlah tool tetap" tidak berlaku. Rumus: [[Dynamic_Algorithms]] 3.2 & 3.4.
- **Cara mengatur:** semua di `CrewScalingConfig`. Peti baru `Legendary Chest` (1200 Gold).
- **Panel:** `SIM` punya masukan `Players` di `Loot`, `Enemies`, dan `Return Score`; `DEV` > `WORLD` punya `Test Crew Size` & `Real Size` (membagi ulang isi pulau).
- **Teruji (Play, 1 pemain, PC, mode Easy):** isi pulau untuk kru 1 = 14–16 tool, kru 8 = 40–42; 6 galian sebagai kru 8 semuanya naik tier; simulasi 1, 2, 4, 8 pemain sesuai rumus; wave tetap muncul. **Belum:** kru sungguhan 2+ pemain, HP, rasa & keseimbangan angkanya.
- **Belum dibuat:** frekuensi & HP musuh menurut jumlah pemain; tool tier 2+ selain Iron Shovel.

## 2026-12-14 — Skor Pulang Aggressive Wave: Meter "Menuju Fortress" (Main Game, `GM-19` greybox)
- **Tipe:** revisi `Feature` (diubah: `Waves/ReturnScore`, `ReturnIntentService`, `AggressiveWaveService`, `CrewSupplies`, `Simulations/ReturnSim`, `AggressiveWaveConfig`, `SimConfig`)
- **Keputusan user:** haluan (25), jarak mengecil (15), dan stok kapal penuh (8) dilebur jadi satu meter berbobot 52 yang terisi dan turun pelan, supaya tidak bisa direset dengan membelok sedikit. Sinyal kapal rusak dihapus, bobotnya dibagi rata: harta 34, persediaan menipis 14. Ambang naik menjadi 55 (pertanda) dan 68 (wave).
- **Cara mengatur:** `AggressiveWaveConfig.Score` (`FillSeconds` 8, `DrainSeconds` 24, bobot, ambang). Rumus: [[Dynamic_Algorithms]] 2.3.
- **Panel:** `SIM` > `Return Score` punya masukan `Seconds on This Course` & `Then Seconds Turned Away` dan hasil `Time to Wave on This Course`; rincian di panel DEV kini `Loot`, `Low`, `Home`.
- **Teruji (Play, 1 pemain, PC, mode Easy):** tanpa harta, lurus pulang = berhenti di 52 tanpa pertanda & wave; membelok lewat 60° selama ±5 detik = 52 → 40; peti 700 Gold = wave terpicu ±7 detik sejak mulai berlayar dari diam, di Layer 2, lalu kapal musuh muncul; tenggelam = meter 0. **Belum:** 2+ pemain, mode lain, rasa saat dimainkan.

## 2026-12-14 — Invite Langsung Membuat Kru (Lobby, `LB-04`)
- **Tipe:** revisi `Feature` (diubah: `PlayMenu/SideView`, `CrewView`, `Text`; server tidak berubah)
- **Keputusan user:** tombol Invite tetap bisa dipakai sebelum punya kru, sekaligus menjadikan pemain host.
- **Isi:** slot kosong selalu membuka daftar pemain. Klik `Invite` pada satu pemain membuat kru dengan mode, visibilitas, dan ukuran yang sedang dipilih, lalu mengirim undangannya. Membuka daftar saja tidak membuat kru.
- **Teruji (2 pemain lokal, PC):** tanpa kru → Invite (klik ganda) → host mode Medium + satu undangan → diterima; daftar tertutup bila ukuran kru diturunkan ke 1. **Belum:** HP, gamepad, server live (belum di-publish).

## 2026-12-13 — Teleport Lobby → Main Game Aman Gagal & Bisa Dites di Studio
- **Tipe:** `Feature` + perbaikan (baru: `lobby/Server/Crew/Departure`; diubah: `CrewService`, `GameSessionService`, `SessionConfig.Departure`)
- **Keputusan user:** sambungkan Lobby langsung ke Place 2, lalu publish kedua place.
- **Isi:** teleport yang gagal dicoba lagi otomatis ke `SessionId` yang sama, jadi kru tidak terpecah. Yang tetap tertinggal kembali ke Staging dan bisa menekan Set Sail untuk menyusul; mode terkunci selama sebagian kru sudah di laut. `Cancel` atau keluarnya host di Staging menghapus sesi lama.
- **Cara mengatur:** jumlah percobaan, jeda, dan batas waktu di `SessionConfig.Departure`.
- **Studio:** Set Sail kini jalan di mode Play 1 pemain (tujuan = versi Main Game yang tersimpan). Place 2 yang dibuka langsung tetap memakai sesi uji; sesinya kini terikat saat pemain pertama masuk, sama seperti live.
- **Teruji:** Play 1 pemain: Set Sail mode Medium → sesi asli, peta Medium, kapal, pemain di dek; Main Game dibuka langsung tetap jalan. Teleport tiruan: gagal sekali, gagal terus, error, dan macet. 2 klien lokal: teleport ditolak Studio → kembali ke Staging; satu anggota keluar saat berangkat → pesan menyusul & mode terkunci. **Team Test:** user & 1 teman sampai di Main Game yang sama dengan sesi asli. **Published:** Main Game v397, Lobby v167. **Belum:** server live (aplikasi Roblox), menyusul kru sungguhan, penolakan non-anggota, HP.
- **Panel DEV & SIM di luar Studio (keputusan user):** server Team Test tidak dianggap Studio, jadi panelnya dulu mati. Sekarang akun di `DevConfig.AllowedUserIds` boleh memakainya di Team Test & live (Studio biasa: semua pemain). Izin dicek server di `Server/DevAccess`; klien menunggu Attribute Player `DevAccess` lewat `Client/DevGate`. Teruji di Play biasa + cek daftar akun; user menyatakan semuanya aman (2026-12-13).

---

# Daftar Judul di Arsip ([[Changelog_Archive]])
- 2026-12-13 — Tumbang, Revive, & Respawn (Main Game, `GM-20` greybox)
- 2026-12-13 — Panel Simulasi Balancing `SIM` (Main Game, hanya Studio)
- 2026-12-13 — Aggressive Wave & HP Fortress (Main Game, `GM-19` greybox)
- 2026-12-13 — Mode Aktivitas, 4 Tipe Kabut, & Musuh per Layer (Main Game)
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
