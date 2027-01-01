# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2027-01-01 — Kapal Berdek Bawah Direndahkan, Kamera Kemudi Jauh, & Getaran Saat Melompat Hilang
- **Tipe:** aset + kode + Config (baru: `Utils/JumpSteady`, `Client/SailFade`, `DeckPredictionController`; diubah: kelima `*Kit`, 36 set, `source/lowerdeck_*`, `ship_livery.py`, `ship_sets_figurehead.py`, `generators/LowerDeck{Ships,Sets}.luau`, `ShipsConfig`, `CameraConfig`, `CameraCollision`, `HoldController`, `ShipController`, `CannonController`).
- **Permintaan user:** kapal terlalu tinggi, samakan proporsinya dengan kapal musuh; dek bawah agak sempit & tidak melengkung, ikuti *Sea of Thieves* ([[Ref_Ship_SoT_Hull]] 5); kamera kemudi lebih jauh menurut ukuran kapal; kapal ke-5 sampai ke-7 sedikit lebih panjang; kamera & karakter tidak tersentak saat melompat di dek.
- **Isi:** geladak di atas air 7,5 / 8,8 / 9,8 / 11,2 / 12,8 stud; dek bawah setinggi ±10 stud, berdinding lurus & bergading tebal. Panjang kapal ke-5 sampai ke-7: 104 / 112 / 120. Kamera kemudi 100-205 stud per kapal, layar sendiri tembus pandang selama mengemudi.
- **Dua sebab getaran:** (1) kapal kadang tidak ikut diprediksi klien, jadi dek tertinggal 0,1 dtk dan server mengoreksi karakter ±27x per detik; (2) kepala yang melewati tepi atap / geladak menarik kamera sampai 10 stud dalam satu bingkai.
- **Ditemukan saat menilai sendiri:** beberapa papan haluan kapal ke-7 tidak ikut tercat di kesembilan Livery; lubang tangga kembali biru dari jarak kamera baru (`HatchDistance` 160 → 280).
- **Teruji di Play (PC, 1 pemain):** lompat berulang di kelima kapal saat melaju, termasuk sambil memutar kamera (kapal ke-3 & ke-4); koreksi server 27 → ±0 per detik; tangga dua arah di kelima kapal; 2 Deckhand menambal di kapal ke-6; kemudi kapal ke-5 & ke-7 di dekat dinding kabut; 0 error skrip.
- **Belum:** penilaian user, melompat saat kapal berbelok, semua kombinasi set dilihat di Play, HP, 2+ pemain.

## 2027-01-01 — Kapal Berdek Bawah Ditinggikan & Laut di Mulut Tangga Diperbaiki
- **Tipe:** aset + kode + Config (baru: `HoldGlass.glb`, `source/hold_glass.py`; diubah: kelima `*Kit`, 36 set, `source/lowerdeck_*`, `ship_export.py`, `ship_livery.py`, `ship_sets_figurehead.py`, `generators/LowerDeck{Ships,Sets}.luau`, `ShipsConfig` (`FloatOffset` per kapal), `WaveConfig`, `OceanRenderer`, `HoldController`, `OceanController`, `ShipSimulation`, `ShipPhysics`, `ShipLadders`, `ShipService`).
- **Permintaan user:** laut kadang masih muncul di lubang tangga; kapal berdek bawah terlihat seperti mau tenggelam, tingginya harus sesuai besar kapal; lantai dek bawah boleh tetap di bawah garis air.
- **Isi:** geladak di atas air kini ±9 / 11 / 13 / 14,5 / 16,5 stud (Tradewind sampai kapal ke-7). Dek bawah ikut setinggi 11,9-18,6 stud. Tangga kapal ke-5 sampai ke-7 kini lewat bordes dengan dua cabang. 9 set & Livery diekspor ulang.
- **Sebab laut muncul:** kaca `HoldGlass` hanya menghapus laut yang tembus pandang, padahal laut lepas solid. Kini ombak dibuat 2% tembus pandang selama lubang tangga terlihat.
- **Dibuang / diperbaiki saat menilai sendiri:** kaca berkilau putih dari arah matahari (diganti mesh bernormal ke bawah), tangga tali yang menggantung di atas air, lentera terlalu tinggi.
- **Teruji di Play (PC, 1 pemain):** naik turun tangga di kelima kapal; lubang tangga di laut lepas (kapal ke-6 & ke-7) dan di dermaga (Tradewind); di kapal ke-7: tangga tali, kru AI menambal & menembak kena kapal musuh; set Lionheart (kapal ke-4 & ke-6) dan Ironshell (Tradewind); 0 error skrip.
- **Belum:** penilaian user, set lain di Play, pemain membidik meriam sendiri dari dek tinggi, berlayar lama, HP, 2+ pemain.

## 2027-01-01 — Kapal Ke-6 & Ke-7 Terpasang di Main Game (Lengkap 9 Set & Livery)
- **Tipe:** aset + kode + Config (baru: `Ship{6,7}Kit`, `Ship{6,7}Set_*`, `source/ship_export.py` (menggantikan `ship5_export.py`); diubah: `source/lowerdeck_*`, `ship_livery.py`, `ship_sets_*.py`, `generators/LowerDeck{Ships,Sets}.luau`, `ShipsConfig`, `Balancing/PlayerShip`, `AICrewConfig`, `HoldController`, panel DEV).
- **Permintaan user:** modelkan kapal ke-6 (5 pemain + 3 AI) & ke-7 (6 + 4 AI, terakhir untuk sekarang) secara paralel; balkon kapal ke-7 bisa dimasuki dari kabin.
- **Isi:** kapal ke-6 = 3 tiang, 10 meriam, buritan dua undakan. Kapal ke-7 = 4 tiang, 12 meriam, kabin depan beranjang susun, kamar kapten berpintu dua ke balkon keliling, dek bawah bertangga dua.
- **Dibuang / diperbaiki saat menilai sendiri:** kabin silau, lentera kamar kapten yang menutupi kamera, tangga kedua terlalu curam, ornamen haluan yang melayang, irisan kolisi setebal 0.
- **Teruji di Play (PC, 1 pemain):** semua ruangan & tangga dijalani di kedua kapal, keliling balkon, 4 Deckhand berkeliling ke semua tingkat (kapal ke-7), berlayar 53 kn, menambal, tangga tali, & menembak (kapal ke-7), 9 set di kedua kapal tanpa `[ShipParts]`, 0 error skrip.
- **Belum:** penilaian user, nama & harga, batas pemain / kru AI, berlayar & menembak di kapal ke-6, HP, 2+ pemain.

## 2027-01-01 — Mulut Tangga Dek Bawah Menyatu & Kamera Halus
- **Tipe:** kode + Config + model (diubah: `HoldController`, `ShipsConfig` (`LowerDeckCamera`, `LowerDeckMood`), `generators/LowerDeckShips.luau`, `source/lowerdeck_{ship_luau,hold_check}.py`).
- **Permintaan user:** lantai hitam mirip baseplate di mulut tangga dihilangkan, kamera tidak bergerak sendiri saat turun.
- **Isi:** pelat `HoldGloom` diganti kaca `HoldGlass` (laut tembus pandang tidak digambar di belakang `Glass`), jadi ruang bawah langsung terlihat dari dek. Kamera & cahaya beralih menurut kedalaman kepala di tangga, tanpa lompatan. Tundukan kamera pemain tidak lagi berubah permanen.
- **Teruji di Play (PC, 1 pemain):** turun & naik di ketiga kapal dengan gerak kamera direkam per frame (Ship 5 juga dari samping, Sovereign dari depan), kaca di grafis level 1, 7, & 21, 0 error skrip.
- **Belum:** penilaian user, HP sungguhan, sudut pandang orang pertama, saat kapal berlayar.

## 2027-01-01 — Kapal Ke-5 (3 Tiang), Dek Bawah Sepanjang Lambung, & Lentera Haluan Kapal Awal
- **Tipe:** aset + kode + Config (baru: `Ship5Kit`, `Ship5Set_*`, `StarterLanternKit`, `source/{lowerdeck_hold,lowerdeck_hold_plan,lowerdeck_hold_check,lowerdeck_hold_preview,starter_lantern,ship5_export}.py`, `generators/StarterLantern.luau`; diubah: `LowerDeck{Ships,Sets}.luau`, `ShipsConfig`, `PlayerShip`, `ShipHolds`, `HoldController`, `CrewAi/Deck`, `CannonController`, panel DEV).
- **Permintaan user:** modelkan kapal ke-5; dek bawah memakai seluruh lambung di semua kapal berdek bawah; remang berpenerangan lentera; dekor secukupnya; lentera di ujung haluan kapal awal.
- **Isi:** kapal ke-5 (97 x 35, 8 meriam, geladak depan naik) beserta 9 set & Livery. Dek bawah Tradewind, Sovereign, & kapal ke-5 kini sampai kedua ujung: lantai utama + panggung bertangga di haluan & buritan, 6-7 lentera gantung berkelip halus, dekor menempel di dinding. Lentera haluan kapal awal di kedua place.
- **Dibuang / diperbaiki saat menilai sendiri:** ruangan terang merata (cahaya langit kini ikut dipadamkan selama kamera di dalam), kaca lentera kehijauan, celah setipis rambut di tepi langit-langit (`HoldSeal`), layar yang menutupi pandangan saat membidik meriam (kini tembus pandang selama membidik, semua kapal: `CombatConfig.Cannon.Camera.SailTransparency`), pagar palka yang menghalangi kru AI.
- **Teruji di Play (PC, 1 pemain):** jalan dari dek ke kedua ujung & kembali di ketiga kapal, geladak depan & buritan kapal ke-5, lubang & air menyucur, Deckhand menambal semua lubang di ketiga kapal, 9 set di kapal ke-5, berlayar 57 kn, tangga tali, menembak meriam, lentera di Lobby & Main Game, 0 error skrip.
- **Belum:** penilaian user, nama & harga, batas pemain / kru AI, HP, 2+ pemain.

