# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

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

## 2026-12-31 — Tenda Blacksmith & Shipwright di Pojok Miring Fortress
- **Tipe:** aset + Config (baru: `source/fort_stalls.py`, `generators/FortStalls.luau`; diubah: `FortressPlan`, `fortress.py`, `fortress_jungle.py`, `generators/Fortress.luau`; dihapus: `fortress_houses.py`).
- **Permintaan user:** ganti dua rumah pejal di halaman dengan tenda terbuka berisi barang sesuai tema, di pojok bertembok miring. Rev 1 (25.198 segitiga) dinilai kurang cocok; rev 2 low poly ala *Arcane Odyssey* (3.966) disetujui.
- **Isi:** versi terbengkalai (kain sobek) dan bersih (papan nama, pajangan, lentera, tungku menyala) mengikuti Beacon. Dua bak tanaman di pojok depan dibuang, enam tanaman pojok digeser ke samping tenda.
- **Teruji di Play (PC, 1 pemain):** kedua versi tampil, api & cahaya jalan, pemain tertahan di depan meja / landasan / perahu.
- **Belum:** NPC, panel, & suara (`GM-21`, `GM-22`); penilaian user di Play; HP; Beacon dinyalakan lewat Attribute, bukan lewat permainan biasa.

## 2026-12-30 — Greybox Uji: Kapal Berbilge (Lantai di Bawah Garis Air)
- **Tipe:** kode (baru: `GameShared/ShipHolds`, `HoldController`, `World/BilgeTestShip`; diubah: `SwimSimulation`, `ShipSimulation`, `OceanRenderer.setHidden`, `OceanController`, `ShipService:LaunchTestShip`, `DevService`, `DevPanelController`, `DevConfig.TestShipDistance`).
- **Permintaan user:** sebelum memodelkan kapal pemain kedua, uji dulu apakah bilge yang bisa dimasuki layak.
- **Isi:** `F2` → `SHIP` → `Bilge Test Ship` memunculkan kapal kedua (54 × 20) yang bisa dikemudikan; kapal kru tidak berubah. Di dalam palka: tidak berenang, tetap dihitung di kapal, kamera ditahan di dalam, laut & buih tidak digambar. Dari dek, penutup gelap menyembunyikan air.
- **Teruji di Play (PC, 1 pemain):** turun-naik tangga saat diam, melaju lurus 40, dan berbelok 30 stud/dtk: 0 bingkai berenang / tint bawah air; lompat & diam di bilge tidak bergeser; renang di samping lambung & kemudi kapal lama tetap jalan.
- **Belum:** penilaian user, HP, 2+ pemain, ombak badai (intensitas ≥ 2: air naik di atas penutup), buih saat melaju belum dilihat ulang sesudah disembunyikan. Lubang, air naik, tambal dari dalam, & kru AI di bilge belum dibuat.

