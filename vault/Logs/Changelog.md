# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2027-01-01 — Kapal Ke-3 & Ke-4 (Tradewind, Sovereign) Berdek Bawah Terpasang di Main Game
- **Tipe:** aset + kode + Config (baru: `source/lowerdeck_ship{,_luau}.py`, `ship_sets_{lowerdeck,merge}.py`, `generators/LowerDeck{Ships,Sets}.luau`, `World/WaterLeak`; diubah: `HullService`, `ShipHolds`, `HoldController`, `ShipsConfig`, `HullConfig`, `PlayerShip`, `AICrewConfig`, `WorldConfig`, `CrewAi/Deck`; dihapus: `BilgeTestShip`).
- **Permintaan user:** dek bawah lega, back sail di kapal ke-4, 3 meriam per sisi, air menyucur dari tiap retakan, semua Livery cocok. **Rev 2 (user):** tanpa genangan, dek remang, ruang dek mengikuti lambung, lambung melengkung ala *Sea of Thieves* ([[Ref_Ship_SoT_Hull]]).
- **Isi:** dua kapal berlambung lengkung, ruang dek berdinding miring dengan rusuk, 9 set (layar, sulur, Livery) dibuat ulang mengikuti lambung baru. 0 permukaan bertumpuk.
- **Dibuang / diperbaiki saat menilai sendiri:** petak tak tercat di haluan, air yang melengkung naik, pemain bisa memanjat dinding miring (`Collider_Bilge`), kolisi tiang yang sempat selebar 26 stud, dasar laut Fortress yang menembus dek bawah.
- **Teruji di Play (PC, 1 pemain):** jalan menyusuri dinding & tangga di kedua kapal, tangga tali, menambal, 2 Deckhand turun menambal (Sovereign), 9 set di kedua kapal tanpa `[ShipParts]`, meriam & berlayar 61 kn dengan pemain di dek bawah (Tradewind), 0 error skrip.
- **Belum:** penilaian user, batas pemain / kru AI per kapal, harga & pembelian, suara air, HP, 2+ pemain.

## 2026-12-31 — Set Tingkat II Lengkap: Reefshark, Sea Eagle, & Lionheart (Model, VFX Meriam, Livery)
- **Tipe:** aset + Config (baru: `ShipSet_{shark,eagle,lion}`, `Livery_{shark,eagle,lion}_{StarterShip,Wavebreaker}`, tekstur `*_{shark,eagle,lion}_*`, `References/Ship_Sets/Livery_{Reefshark,SeaEagle,Lionheart}.jpg`; diubah: `source/ship_sets_*.py`, `source/ship_livery*.py`, `generators/ShipSet.luau`, `generators/ShipLivery.luau`, `CannonVfxConfig`, `ShipPartsConfig`).
- **Permintaan user:** lanjut modelling Tingkat II dengan agen paralel (satu agen per set), mengikuti referensi yang sudah disiapkan.
- **Reefshark** (`82854340224783`): gunmetal, sirip teal gelap, rahang bergigi, moncong meriam bergigi. VFX: letusan tajam, asap gelap, kabut air tipis. Livery abu, pita gading bergigi hiu, satu garis merah tua.
- **Sea Eagle** (`127807915576577`): hitam arang, gading, kuningan tua; sayap patung dibuat per kapal. VFX: kilat memanjang, asap cerah, garis angin putih. Livery hitam arang berhampar bulu.
- **Lionheart** (`76118555078509`): marun & emas tua, surai ukir, bola bersabuk emas bercelah bara kusam. VFX: letusan hangat, asap gelap, bara jatuh. Livery marun berukir surai mengalir.
- **Dibuang saat menilai sendiri:** kerah meriam Lionheart (terbaca artichoke), motif matahari (terbaca bunga / kepiting), wajah singa seperti boneka, motif sayap kecil Sea Eagle (terbaca daun), jejak Sea Eagle yang titik-titik.
- **Teruji di Play (PC, 1 pemain):** ketiga set di kedua kapal; tembakan sungguhan ketiga set dari kapal awal; set `Starter` mengembalikan kayu polos di Wavebreaker; 0 error & 0 peringatan `[ShipParts]`. 0 permukaan bertumpuk.
- **Belum:** penilaian user, menembak dari Wavebreaker, stat & harga, kode koleksi set, efek kena khas set, HP, 2+ pemain.

## 2026-12-31 — Set Tingkat I Lengkap: Ironshell & Ramhorn (Model, VFX Meriam, Livery)
- **Tipe:** aset + kode + Config (baru: `ShipSet_{turtle,ram}`, `Livery_{turtle,ram}_{StarterShip,Wavebreaker}`, tekstur `*_{turtle,ram}_*`, `References/Ship_Sets/Livery_{Ironshell,Ramhorn}.jpg`; diubah: `source/ship_sets_*.py`, `source/ship_livery*.py`, `generators/ShipSet.luau`, `generators/ShipLivery.luau`, `CannonVfxConfig`, `ShipPartsConfig`, `CannonballController`).
- **Permintaan user:** set Marlin selesai, kerjakan sisa Tingkat I dengan agen paralel (satu agen per set).
- **Ironshell** (`118230119782686`): perunggu matte bersisik segi enam, patung penyu, bola besi berpelat segi enam. VFX: letusan berat, asap gelap padat, bara perunggu.
- **Ramhorn** (`74661705001945`): laras besi & kuningan bertanduk gading, kemudi ganda, patung domba jantan, bola bergelang kuningan. VFX: letusan sempit, satu cincin udara, garis debu rapat, 3 cincin tipis di lintasan (`FlightRing`, lapisan baru).
- **Dibuang saat menilai sendiri:** Livery Ramhorn cokelat (terbaca kayu polos bawaan) menjadi oker kulit samak; jejak asap yang masih titik-titik dirapatkan (`Rate` 130–150).
- **Teruji di Play (PC, 1 pemain):** kedua set di kedua kapal, tembakan sungguhan memakai bola & efek set yang benar, set `Starter` mengembalikan kayu polos, tanpa peringatan `[ShipParts]` atau error skrip. 0 permukaan bertumpuk.
- **Belum:** penilaian user, stat & harga, kode koleksi set, efek kena khas set, HP, 2+ pemain.

## 2026-12-31 — Livery Marlin Terpasang di Kedua Kapal (Set Tematik Pertama yang Lengkap)
- **Tipe:** aset + Config (baru: `Livery_marlin_{StarterShip,Wavebreaker}`, `References/Ship_Sets/Livery_Marlin.jpg`; diubah: `source/ship_livery{,_tex,_sheet}.py`, `generators/ShipLivery.luau`, `ShipPartsConfig`).
- **Permintaan user:** set Marlin rev 4 + VFX **disetujui** ("cocok"), langsung lanjut Livery-nya.
- **Isi:** cat penuh seperti warna ikannya: lambung atas & kabin biru laut, pita gading, lambung bawah navy; ukiran puncak ombak di sepanjang pita, lis & paku baja, gelang linggi haluan, bingkai papan nama. Ornamen 3.014 / 3.186 tris, 0 permukaan bertumpuk.
- **Dibuang saat menilai sendiri:** puncak segitiga (terbaca gigi hiu = ciri Reefshark) dan navy yang di game tampil biru kobalt (tekstur ditulis hampir abu-abu + `TINTS`).
- **Teruji di Play (PC, 1 pemain):** pasang, lepas (kayu polos kembali), & ganti kapal; tanpa peringatan `[ShipParts]`.
- **Belum:** penilaian user atas Livery, kode koleksi set, HP, 2+ pemain.

## 2026-12-31 — Set Marlin Selesai: Rev 4 Semi-Realistis + VFX Meriam
- **Tipe:** aset + kode + Config (diubah: `source/ship_sets_{tex,flags,cannon,helm,figurehead,cannonball}.py`, `ShipSet_marlin`, tekstur `*_marlin_*`, `generators/ShipSet.luau`, `CannonVfxConfig`, `CannonballController`).
- **Permintaan user:** selesaikan set Marlin bersama VFX meriamnya sesuai vault ([[Ref_Cannon_VFX]]).
- **Model rev 4** (`128038640724216`, siluet & lambang tetap): cat biru laut kusam, laras baja biru matte & halus, gading tua, paku keling, ban besi roda, tulang sirip; gagang kemudi kayu + sirip ramping; mata kartun Figurehead jadi mata ukiran. 0 permukaan bertumpuk.
- **VFX Marlin:** kilat mesiu singkat + lampu L3, asap, kabut laut (`Mist`), tetes air (`Drops`), jejak asap + kabut (`FlightMist`) + tetes air, bola baja biru bersabuk perak (`r = 1.2`).
- **Ikut diperbaiki (semua meriam, termasuk bawaan, musuh, & Bridging):** asap memakai tekstur bawaan Roblox (kilau bintang), kini gumpalan asap; kilat memakai tekstur api; jejak dirapatkan (dulu titik-titik) & pita putihnya ditipiskan.
- **Teruji di Play (PC, 1 pemain):** tampil di kedua kapal, 3 tembakan sungguhan dari Wavebreaker memakai bola & efek Marlin, 0 error skrip.
- **Belum:** penilaian user, Livery Marlin (belum ada sketsa), stat & harga, efek kena khas set, Naval Brass & Gilded belum dilihat lagi setelah perbaikan jejak, HP, 2+ pemain.

