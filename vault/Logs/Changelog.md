# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2027-01-02 — Final Siege Wave (Armada Skeleton & Drowned + Pasukan Darat)
- **Tipe:** kode + Config (baru: `Balancing/FinalSiege`, `FinalSiegeConfig`, `FinalSiegeService`; diubah: `Config/init`, `FortressService`, `ShipBrain`, `EnemyShipService`, `LandBrain`, `EnemyService`, `WaveController`, `Text`, `DevService`, `DevPanelController`).
- **Permintaan user:** Final Boss nanti dulu; untuk sekarang buat gelombang Final Siege saja berisi armada kapal Skeleton & Drowned serta musuh darat.
- **Isi:** Global Timer otomatis dari `ModesConfig`, 3 gelombang bertahap per mode (`Easy`–`Extreme`) berisi kapal Skeleton & Drowned (Sloop → Brigantine → Galleon → Man-O'-War) + pendaratan musuh darat Skeleton & Drowned (melee, ranged, hingga miniboss `BoneWarden` & `TideWarden`) di pantai Fortress. Beacon Final Island melemahkan HP & damage armada + darat (×0,8). HP Fortress bisa turun ke 0 (kalah) hanya selama Final Siege; menumpas semua gelombang = menang. HUD peringatan, bar HP Fortress, highlight musuh siege (`SiegeEnemy`), dan tombol uji di panel DEV (`FORTRESS` → `Final Siege`).
- **Teruji:** `stylua` & `selene` 0 error / 0 warning.
- **Belum:** Final Boss, voting `Summon Siege` untuk pemain, uji Play di Studio, penilaian user, kembali ke Lobby & skor akhir sesi.

## 2027-01-01 — Set Tingkat III: Lantern Maiden & Ember Bull (Komponen, VFX, Aura, & Livery)
- **Tipe:** aset + kode + Config (baru: `ShipAuraController`, `ShipAuraConfig`, `source/ship_sets_emblem.py`, `ShipSet_`/`Livery_`/`LowerDeckSet_`/`Ship5-7Set_` `{lantern,bull}`; diubah: `ship_sets_*.py`, `ship_livery*.py`, generator `ShipSet`, `ShipLivery`, `LowerDeckSets`, `CannonVfxConfig`, `CannonballController`, `ShipPartsConfig`).
- **Permintaan user:** modelkan kedua set sekaligus; karena Tingkat III, efeknya harus keren.
- **Isi:** Sail, Cannon, Helm, Figurehead, bola meriam, & Livery untuk ketujuh kapal. Bagian menyala kini hidup: berdenyut, mengeluarkan bara / kunang cahaya, menerangi sekitarnya, dan memanas saat meriam menembak. Peluru menyala, berjejak inti bara, & meledak jadi bara saat kena.
- **Diperbaiki saat menilai sendiri:** nyala banteng terlalu merah, lentera kuning lemon, bola meriam memutih oleh lampunya sendiri, jejak peluru jadi pita tebal kaku.
- **Teruji di Play (PC, 1 pemain):** kedua set di ketujuh kapal (bagian menyala, lampu, & partikel lengkap); 12 meriam kapal ke-7 menembak lewat `CannonService`; efek kena air & lambung lewat event tiruan; kapal ke-7 Lantern Maiden malam hari; 0 error skrip.
- **Belum:** penilaian user, HP, 2+ pemain, tembakan pemain yang duduk di meriam, stat & harga.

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
