# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-31 — Kapal Kedua (Wavebreaker) Terpasang di Main Game
- **Tipe:** aset + kode + Config (baru: `generators/Wavebreaker.luau`, `Shared/Utils/CameraCollision`; diubah: `ShipService`, `HullService`, `CannonService`, `StorageService`, `CarryService`, `CrewAiService`, `ShipOrderService`, `CrewAi/Deck`, `DevService`, `CameraController`, `LobbyCameraController`, `ShipsConfig`, `Balancing/PlayerShip`, `AICrewConfig`).
- **Permintaan user:** model kapal kedua cocok, pasang.
- **Isi:** `F2` → `SHIP` → `Use Wavebreaker` / `Use Starter Ship` mengganti kapal kru (kapal baru di dermaga, HP penuh; pemain, kru AI, muatan, dan stok ikut pindah). Angka *(AI)*: HP 1600, 8 bagian × 150, 36 slot, belok 0,58.
- **Side sail berlaku:** stat layar kini terpisah dari kapal (`PlayerShip.Sails`); Wavebreaker 44 + 12 × 1,5 = 62 kn, kapal awal tetap 60 kn.
- **Ikut diperbaiki:** kamera Main Game menembus dinding kabin (Tag `CameraWall`); berjalan ke alas meriam membuat pemain tercebur lewat celah pagar (kedua kapal, Main Game); kru AI bisa naik ke geladak kemudi.
- **Revisi user (sama hari):** kru AI mengemudi dari dalam kabin. Sebabnya kemiringan tangga dihitung terhadap dunia, jadi atap terputus dari peta jalan bila kapal sedang menunduk kena ombak; kini terhadap kapal. Lolos 13 dari 13 percobaan (3 kru, `Combat`, kedua kapal).
- **Teruji di Play (PC, 1 pemain):** tangga, kabin, geladak kemudi, pagar, tangga tali, tembak meriam baru, kemudi, autopilot, kru AI menambal & mengemudi, ganti kapal bolak-balik. Lobby: kamera, 0 error.
- **Belum:** penilaian user, HP, 2+ pemain, ganti kapal sambil ada Treasure di dek, Lobby (belum ada pembelian / pilihan kapal, modelnya belum dipasang di sana).

## 2026-12-31 — Meriam Level 1 Lebih Besar + Model Kapal Kedua
- **Tipe:** aset + Config (baru: `source/player_ship_kit.py`, `ship_cannon.py`, `wavebreaker_ship.py`, `model_sheet.py`, `generators/ShipCannon.luau`; diubah: `starter_ship.py`, `generators/StarterShip.luau`, `ShipsConfig.Cannons`, `CombatConfig.Cannon.Build`, `ShopConfig`).
- **Permintaan user:** meriam level 1 terlalu kecil, perbesar semuanya dan buat lebih realistis; lanjut render kapal kedua dengan meriam itu.
- **Isi:** laras 4,75 → 6,65 stud (±1,4x), tebal 1,4 → 2 stud, bergelang & bermulut mengembang, kereta kayu bertangga 4 roda. Terpasang di kapal awal (kedua place), Fortress, meriam Pinewatch Fort, dan kapal sekutu (semuanya memakai `StarterCannon`). Damage & jarak tidak berubah. Meriam kapal musuh tidak ikut (model sendiri).
- **Kapal kedua:** `WavebreakerKit` (17.175 tris, 0 permukaan bertumpuk), render `sketches/Wavebreaker_1_Model.png`. Dipasang: lihat entri di atas.
- **Teruji:** Lobby di Play (meriam tepat di bukaan pagar, 0 error). Main Game dites bersama kapal kedua.
- **Belum:** penilaian user atas meriam & kapal kedua, HP, 2+ pemain.

## 2026-12-31 — Tangga Tali Jadi Tombol + Sketsa Kapal Kedua Rev 2
- **Tipe:** kode + Config + sketsa (baru: `World/ShipLadders`; diubah: `ShipService`, `ShipsConfig.Boarding`, `source/wavebreaker_cabin_*`).
- **Permintaan user:** semua tangga tali di kapal cukup ditekan tombolnya lalu langsung naik; kabin selebar lambung, side sail menyatu dengan haluan, kapal lebih lebar dan sedikit lebih panjang.
- **Isi:** `Climb Aboard` (`E`) muncul dari air atau pantai dalam 8 stud dari tangga, tidak muncul di dek; memanjat dimatikan. Lobby tidak ikut: pemain tidak bisa berada di air di sana dan kapalnya dipagari dinding tak terlihat.
- **Teruji di Play (PC, 1 pemain):** dari air saat kapal diam & melaju 12 stud/dtk (berdiri di dek < 0,3 dtk, tidak bergeser), kapal uji bilge, sambil membawa peti.
- **Belum:** penilaian user, HP & gamepad, 2+ pemain, dari pantai. Sketsa rev 2 menunggu persetujuan user.

## 2026-12-31 — Minimap Zoom Dekat Otomatis di Pulau
- **Tipe:** kode + Config (`MapController`, `Ui/MapView` (`PlayerScale`), `GameHudConfig.Minimap.Land`).
- **Permintaan user:** saat di pulau dan tidak di kapal, minimap zoom dekat sampai layout pulau jelas.
- **Isi:** radius 500 stud → 110 (Tipe 1), ±170 (Fortress), 180 (Tipe 2, 3, Havenbrook); pemain tetap di tengah, transisi ±0,5 dtk, panah pemain 1,6x saat zoom dekat. Di kapal (juga saat sandar & melompat di dek) atau > 40 stud dari pulau = zoom jauh. Pulau besar tidak utuh di minimap; utuhnya lewat `M`.
- **Teruji di Play (PC, 1 pemain):** Fortress, Misty Pines, Raider Outpost, Pinewatch Fort, tepi pantai, naik kapal & lompat di dek.
- **Belum:** penilaian user, HP (lingkarannya hanya ±67 piksel), 2+ pemain.

## 2026-12-31 — Peti Tidak Bisa Ditumpuk + Bayangan Titik Jatuh
- **Tipe:** kode + Config (baru: `GameShared/CarrySpot`, `CarryPreviewController`; pindah: `Placement` ke `GameShared`; diubah: `CarryService`, `TreasureItemService`, `ToolPickupService`, `TreasureController`, `Text`, `TreasureConfig.Carry`).
- **Permintaan user:** peti tidak bisa ditumpuk, dan pemain harus tahu titik jatuhnya: hijau = bisa, merah = terhalang treasure lain.
- **Isi:** server & klien memakai rumus letak yang sama. Peti di tangan tembus pandang hanya di layar pembawanya, titik taruh maju dari 3,5 ke 5 stud supaya bayangannya terlihat. Saat merah tombol `Place` meredup dan server menolak. Jatuh paksa bergeser ke tempat kosong. Barang quest ikut aturan yang sama.
- **Teruji di Play (PC, 1 pemain):** di dek (diam & melaju 14 stud/dtk, selisih bayangan dan peti < 0,02 stud), di darat, di atas laut (merah), duduk & tumbang di dekat peti lain, Beacon Gem. Kapal awal muat ±15 peti (hitungan, bukan ditata satu per satu).
- **Belum:** penilaian user, HP & gamepad, 2+ pemain, palka / bilge. Di tepi undakan buritan bayangan bisa meloncat antara dua tinggi lantai.

