# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-13 — Post Plaza, Shipwright di Panggung, & Papan Hall of Fame (`LB-16`, `LB-17` model)
- **Tipe:** `Environment Art` (Place 1 Studio, `code/assets/models/LobbyPlaza.*`, `source/plaza_posts.py`, `plaza_tex.py`, `parts.py`, `textures_plaza/`; `code/src/` tidak berubah)
- **Keputusan user:** cukup **3 post** (bukan 4), berupa **post permanen sisi terbuka** yang agak besar, bukan tenda kain dan bukan bangunan. Shipwright di `HarbourPlatform`; dua post lain di petak dekat dermaga; dua petak dekat Crew Hall untuk papan leaderboard.
- **Dermaga:** `HarbourPlatform` kembali ke tengah (crane pindah ke sudut), `DockOffset` 75 → **90**. Haluan `StarterShip` berjarak ±20 stud dari tepi panggung.
- **Post:** Shipwright (atap biru, miniatur kapal, meriam), Mystic (segi delapan ungu, bola kristal, bulan sabit), Black Market (atap emas 2 tingkat, peti harta, meriam emas). Total kit 24,7 ribu tris, 25 mesh.
- **Hall of Fame:** 2 papan. Timur = `Easy` + `Medium`, barat = `Hard` + `Extreme`; tiap papan punya podium 1–3. Isi papan masih greybox (`No records yet`).
- **Skrip:** helper bersama dipindah dari `crew_hall.py` ke `parts.py` (hasil Crew Hall tetap 26.492 tris). 2 palem & 2 semak digeser.
- **Teruji (Play, 1 pemain):** tangga & lantai panggung, masuk ke tiga post, naik ke alas kedua papan, 16 slip tetap. **Belum:** performa HP, 2+ pemain, NPC, kode `LobbyStation`, data leaderboard, patung avatar.

## 2026-12-13 — Suara Tombol HUD (Lobby)
- **Tipe:** `Feature` (`shared/Ui/UiSound` baru, `shared/Ui/HudMotion`, `UiConfig.Sound`; sumber `code/assets/audio/ui/`)
- **Keputusan user:** klik mekanis kering & pendek; hover sangat pelan; tanpa bunyi kuningan nyaring. Pilihan: `Hover1`, `Open1` (dibuat di ElevenLabs); tutup memakai `Open2` dengan `Pitch` 1,15 karena `Close1` terlalu nge-bass.
- **Cara kerja:** `HudMotion` memanggil `UiSound` saat hover, klik, serta buka/tutup modal & popover, jadi semua tombol HUD dan Play Menu ikut. Satu klik = satu bunyi (prioritas `Open` > `Close` > `Click`). Memakai Audio API (`AudioPlayer`), nada acak ±4%. Hover hanya untuk mouse.
- **Teruji (Play, 1 pemain):** Logbook dan modal info (hover, buka, tutup) memicu suara yang benar. **Belum:** tombol di dalam Play Menu, HP, hasil moderasi audio Roblox.

## 2026-12-13 — Laut Baru & Fix Tekstur Bergeser (kedua place, menutup BUG-002 & BUG-005)
- **Tipe:** `Feature / Fix` (`shared/Ocean/OceanRenderer`, `shared/Ocean/WaveMath` (pindah dari `GameShared`), `OceanController`, `LobbyOceanController` baru, `WaveConfig`, `WorldService`; aset `OceanPatch` v2)
- **Keluhan user:** air terlihat kental & jelek di kedua place; tekstur tiba-tiba bergeser saat berpindah di Main Game.
- **Tampilan:** tekstur baru warna hampir rata + riak tajam, tanpa `MetalnessMap`, riak mengalir (`CurrentVelocity`). Lobby kini beranimasi dengan ombak tenang (`LobbyIntensity` 0.15 = ±0,45 stud) dan jernih (`LobbySurfaceTransparency` 0.12 + bidang `Deep`). Main Game solid, karena air tembus pandang memotong dinding kabut.
- **Fix geser:** ubin melompat kelipatan `TextureRepeat` (72 stud = 3 sel), peredaman tepi ombak mengikuti posisi pemain. Horizon 8 bidang rapat selebar 4096 stud.
- **Teruji (Play, 1 pemain):** Main Game: 6 lompatan ubin, selisih pola maks 0,08 stud; dinding kabut utuh; renang normal. Lobby: ombak ±0,45 stud, renang normal; kapal berlayar 104 stud, pola tetap menyambung. Warna Lobby (`LobbySurfaceColor`) dicek di mode Edit. **Belum:** gerak air dilihat langsung saat Play (jendela Studio diminimalkan), performa HP.

## 2026-12-13 — Tavern Dirombak Jadi Crew Hall (`LB-15`, `LB-09`)
- **Tipe:** `Environment Art` (Place 1 Studio, `code/assets/models/LobbyCrewHall.*`, `source/crew_hall.py`, `source/crew_hall_tex.py`, `textures_crew_hall/`; teks di `PlayMenu/Text.luau`)
- **Keputusan user:** semua unsur alkohol dihapus agar game ramah anak (aturan baru di `AGENTS.md`); nama jadi **Crew Hall**; aula diperbesar 48×32 → **64×40**; bar diganti **meja rekrutmen**; NPC berupa titik dulu, dibagi kru tetap dan kru stok bergilir.
- **Bangunan:** 26,5 ribu tris, 21 mesh (versi lama 30,6 ribu). Meja rekrutmen dengan dinding roda kemudi + poster kru, meja peta di tengah, papan quest dekat pintu, 3 meja kru tetap, 1 meja kru stok, perapian, sayap 2 lantai + balkon.
- **Kontrak:** `Workspace.Lobby.CrewHall` menggantikan `Lobby.Tavern`; `AmbientCrew1..8` diganti `Stations.CrewSeats` (Tag `CrewSeat`). `SpawnLocation` & `HubSpawn` ke Z 78.
- **Desain:** stok Crew AI high-tier bergilir dicatat di [[Entities_and_AI]] (Planned).
- **Teruji (Play, 1 pemain):** semua rute termasuk belakang meja, tangga, loteng, balkon; prompt meja peta terpasang; tampilan di simulasi iPhone 17 Pro. **Belum:** performa di HP asli, 2+ pemain, NPC, interaksi `LobbyStation`.

## 2026-12-13 — Bangunan Tavern Lobby Terpasang (`LB-15` bangunan, `LB-09` meja peta)
- **Tipe:** `Environment Art` (Place 1 Studio, `code/assets/models/LobbyTavern.*`, `source/tavern.py`, `source/tavern_tex.py`, `textures_tavern/`; `code/src/` tidak berubah)
- **Bangunan:** `Workspace.Lobby.Tavern`, ±30,6 ribu tris, 17 mesh: aula 48×32 (atap merah bata, pilihan user), sayap timur 2 lantai dengan loteng + balkon laut, teras berkanopi, papan nama `TAVERN`, bar + rak, 4 meja kru, perapian, gudang, meja kapten.
- **Kontrak:** Part `CrewRecruiter` & `DailyQuest` bertag `LobbyStation` (Attribute `StationId`), `RecruiterSpot`, `AmbientCrew1..8`, `ExclamationMarker`. Meja peta greybox diganti (`Tavern.HostMapTable.TableTop`, Tag sama). `SpawnLocation` digeser ke Z 82, tetap menghadap laut.
- **Kolisi & cahaya:** inti Part tipis `Collider_Wall/Roof/Floor/Gable` tersembunyi di dalam mesh (terlihat, supaya kamera tertahan) dan hanya inti ini yang membuat bayangan; `Collider_RoofGuard` mencegah lompat dari balkon ke atap.
- **Teruji (Play, 1 pemain):** spawn → teras → aula → belakang bar → sayap → tangga → loteng → balkon, kamera di tiap ruang, prompt meja peta membuka Play Menu. **Belum:** layar/performa HP, 2+ pemain, NPC, interaksi `LobbyStation`.

---

# Daftar Judul di Arsip ([[Changelog_Archive]])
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
