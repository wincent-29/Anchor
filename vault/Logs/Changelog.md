# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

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

## 2026-12-30 — Renang Bisa Dibelokkan Lagi Sesudah Melompat di Air
- **Tipe:** kode + Config (`SwimSimulation`, `WaveConfig.Swim.SteerRate`).
- **Laporan user:** berenang hanya bisa lurus dan cepat, arahnya tidak bisa diubah.
- **Akar:** sesudah lompat keluar air lalu masuk lagi (paling jelas sambil sprint), tenaga renang bawaan Humanoid sering mati, jadi kecepatan lama (sampai 26 stud/dtk) terbawa terus; mengapa mesinnya begitu belum diketahui. Humanoid juga sering kembali ke `GettingUp` di air.
- **Isi:** kecepatan mendatar kini diatur `SwimSimulation` dari arah gerak; larangan state darat ditegakkan tiap langkah.
- **Teruji di Play (PC, 1 pemain):** sprint + 3 lompatan, belok ke 4 arah, naik ke pantai & kembali berenang: arah langsung diikuti, 16 stud/dtk, tanpa `GettingUp` di air. Menyelam diuji dengan versi sebelum penegakan state.
- **Belum:** penilaian user, HP, 2+ pemain, danau Floodgate Valley.

## 2026-12-30 — Kepala Tidak Lagi Menggeleng Saat Menyerong / Menyamping
- **Tipe:** animasi + Config (baru: `source/sidle_neck.py`; diubah: 8 klip `Tool*` & `CaptainsGreatsword*` `Strafe*` / `Diag*`, `tool_clips.py`, `clip_ids.json`, `AimConfig.Legs`, `Moves/CaptainsGreatsword`).
- **Permintaan user:** kepala geleng-geleng saat jalan / sprint `W+A` / `W+D` sambil memegang tool.
- **Akar:** klip kaki mengganti pinggul & dada tetapi tidak leher, jadi leher klip jalan / sprint melawan ayunan dada yang sudah tidak ada. Leher kini ikut di kedelapan klip; sendi lain tidak berubah.
- **Terukur di Studio (rig R15, klip digabung seperti di game; sprint Cutlass, Pike, & Greatsword + jalan Pike):** putaran kepala Cutlass ±18° → ±2°, ayunan Pike 32° → 4°; dongak 10–18° → ≤ 2°.
- **Belum:** dilihat di Play (Studio sedang dipakai user), penilaian user.

