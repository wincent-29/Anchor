# Changelog Archive

Entri lama dari [[Changelog]], dipindah utuh tanpa diringkas. **Jangan dibaca seluruhnya**: cari kata kunci atau judul, lalu baca entri terkait saja.

---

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

## 2026-12-31 — Livery (Cat, Motif, Ornamen Lambung) 3 Tingkat Bridging Terpasang di Main Game
- **Tipe:** aset + kode + Config + vault (baru: `generators/ShipLivery.luau`, 6 paket `Livery_<set>_<ShipId>`; diubah: `ShipPartsConfig`, `World/ShipParts`, `ShipService`; baru: `Ref_Ship_Livery.md`, `LiveryBridging_{1,2}_*.jpg`, `source/ship_livery{,_tex,_sheet}.py`; diubah: `Ship_and_Fortress.md` 1.4, `Ship_Components_and_Tools.md` 5.2).
- **Permintaan user:** lambung terlalu polos. Livery murni tampilan, didapat dengan mengoleksi satu set (Helm, Sail, Figurehead, Cannon; Hull tidak termasuk), mulai dari Bridging.
- **Rev 2:** rev 1 terlalu mewah menurut user; disederhanakan jadi sabuk besi / satu pita krem / navy di lambung atas, masing-masing maksimal satu lis.
- **Isi:** Ironbound, Naval Brass, Gilded di kapal awal & Wavebreaker, dirender di atas model kapal & komponen yang asli. 0 permukaan bertumpuk.
- **Aturan baru (user):** setiap Livery wajib ada untuk semua Hull, dan sebaliknya; Studio memberi peringatan bila ada yang kurang.
- **Teruji:** pasang, ganti, dan lepas Livery di kedua kapal (mode Edit); warna dicek & dikoreksi di Studio.
- **Lolos tes di Play (2026-12-31):** 3 Livery di kedua kapal, set tanpa Livery mengembalikan kayu polos, tanpa peringatan `[ShipParts]`.
- **Belum:** penilaian user di game, kode koleksi set, HP, 2+ pemain, berlayar & bocor dengan Livery terpasang.

## 2026-12-31 — Implementasi 3 Tingkat Tier Bridging + Pondasi VFX Meriam
- **Tipe:** aset + kode + Config (baru: `Config/CannonVfxConfig`, `source/ship_sets_cannonball.py`, `ShipSet_{ironbound,navalbrass,gilded}.{glb,json,blend}`, tekstur `textures_ship_sets/{Set,Flag,Jib}_{ironbound,navalbrass,gilded}_*`; diubah: `Config/init`, `ShipPartsConfig`, `CannonService`, `CannonballService`, `CannonballController`, `DevPanelController`, `generators/ShipSet.luau`, `source/ship_set.py`, `ship_sets_{tex,flags,sail,cannon,helm}.py`).
- **Permintaan user:** implementasikan tampilan & VFX 3 tingkat Tier Bridging (Ironbound, Naval Brass, Gilded) sesuai sketsa yang sudah disetujui, dengan logam meriam/peluru lebih matte (tidak glossy), tanpa Figurehead.
- **Isi:** 3 paket `.glb` (`98099644752073`, `97999593431269`, `138282767487366`, 13.668–16.588 tris, `0` z-fighting, `0` tembus kemudi) terpasang di Main Game (`ServerStorage.Assets.ShipComponents` + `ReplicatedStorage.Assets.Cannonballs`). Pondasi VFX meriam per-set (`Config.CannonVfx`) aktif: kilat + lampu L3 `LightPool` di moncong (termasuk meriam Starter bawaan), asap mesiu, percikan, cincin tekanan tipis (Naval Brass & Gilded), jejak terbang, dan `MeshPart` bola meriam `r = 1.2` berputar; kapal musuh/sekutu tetap memakai tembakan standar. Coba: `F2` → `SHIP` → `Ironbound (B1)` / `Naval Brass (B2)` / `Gilded (B3)`.
- **Teruji di Play (PC, 1 pemain):** ketiga set tampil bersih di dek & layar, tembakan Gilded memunculkan bola mesh + kilat + lampu L3 + cincin tekanan tanpa error skrip.
- **Belum:** penilaian user, stat bonus & harga Shop, HP, 2+ pemain, VFX untuk Marlin & 9 set tematik lainnya.

## 2026-12-31 — Aturan Gaya Semi-Realistis + Sketsa Tier Bridging & Revisi 2 VFX Meriam
- **Tipe:** vault + sketsa 3D (baru: `Ref_Ship_Bridging.md`, `ShipBridging_Overview.jpg`, `CannonVFX_0_Bridging.jpg`, `source/ship_bridging_{sketch,sheet}.py`, `source/cannon_vfx_rev2_{t1,t2,t3}.py`; diubah: `Combat_Feel_Rules.md` 4.9, `World_Art_Rules.md` 1.2, `Animation_VFX_SFX_Workflow.md` 7, `Ship_Components_and_Tools.md` 5.0–5.1, `Ref_Ship_Sets.md`, `Ref_Cannon_VFX.md`, `CannonVFX_{1,2,3}_*.jpg`).
- **Permintaan user:** VFX meriam rev 1 terlalu kartun/kekanak-kanakan (peluru binatang, ledakan & trail lebay); kunci gaya **semi-realistis** (*Sea of Thieves* → sedikit lebih realistis seperti *Arcane Odyssey*), peluru wajib tetap bola, 10 set tematik tidak di-sketch ulang tapi wajib di-tailor saat modelling, tambah **Tier Bridging** murah & aditif sebelum tematik (Sail, Cannon, Helm; tanpa Figurehead karena midgame), lalu buat revisi sketsa paralel.
- **Isi:** 3 tingkat Bridging (Ironbound → Naval Brass → Gilded Gold-Plated) + revisi VFX meriam rev 2 untuk Bridging & 10 set tematik dirender tanpa Freestyle outline dengan material PBR logam/asap. Semua 5 lembar diverifikasi visual langsung.
- **Belum:** penilaian user atas sketsa Bridging & VFX meriam rev 2; belum ada model atau VFX yang dipasang ke Studio.

## 2026-12-31 — Set Komponen Kapal Pertama (Marlin) Bermodel & Terpasang
- **Tipe:** aset + kode + Config (baru: `source/ship_set.py`, `ship_sets_{kit,tex,sail,cannon,helm,figurehead,compare}.py`, `ShipSet_marlin`, `generators/ShipSet.luau`, `World/ShipParts`, `ShipPartsConfig`; diubah: `ship_sets_flags.py`, `ShipService`, `CannonService`, `DevService`, `DevPanelController`).
- **Permintaan user:** abaikan stats, buat modelnya sampai terpasang di Studio; mulai dari set pertama, dikerjakan paralel.
- **Isi:** Marlin Sail (ukuran sendiri per kapal + side sail), Cannon (ukuran & titik mulut = `StarterCannon`), Wheel, Figurehead (sulur sendiri per lambung), mengikuti sketsa terkunci. 14.810 tris untuk semua varian. Coba: `F2` → `SHIP` → `Marlin Set` / `Starter Set`; set ikut pindah saat ganti kapal. Hanya tampilan, tanpa bonus stat.
- **Beda dari sketsa:** sirip punggung Figurehead ±0,5 stud lebih rendah (kalau tidak, menembus tiang haluan Wavebreaker); tali & ikatan layar ditambah; kemudi diberi penyangga poros. Warna tekstur dikoreksi untuk cahaya game (`GAME` di `ship_sets_tex.py`).
- **Teruji di Play (PC, 1 pemain):** kedua kapal, ganti kapal sambil memakai set, tembak meriam, ganti set saat duduk di meriam, kembali ke Starter.
- **Tambahan user (sama hari):** tiap meriam wajib punya VFX tembakan, jejak, & bentuk peluru. Sketsa 10 set dibuat ([[Ref_Cannon_VFX]]), belum dipasang.
- **Belum:** penilaian user, HP, 2+ pemain, Shop Lobby, 9 set lain, VFX meriam.

## 2026-12-31 — Kapal Musuh d2–d4 Lebih Besar & Jauh Lebih Lebar
- **Tipe:** aset + Config (diubah: `source/skeleton_ship_{shape,kit}`, `{skeleton,drowned,pirate}_ship`, `harbor_kit`, 9 model d2–d4, `EnemiesConfig`, `HullConfig.AiVisual`, `WorldConfig.Showcase.Ships`, `IslandQuests/PinewatchFort`).
- **Permintaan user:** Wavebreaker (tier 2) sudah selebar Brigantine; perbesar Brigantine ke atas dan buat jauh lebih lebar. Kapal pemain tertinggi nanti hanya sedikit lebih besar dari d4.
- **Isi:** d2 54 × 20 → 60 × 26, d3 73 × 26,4 → 80 × 35, d4 95 × 34 → 104 × 46 (tiang, layar, meriam, hiasan ikut). d1 tetap, tanpa tingkat baru. HP, damage peluru, & jumlah meriam tidak diubah.
- **Ikut disesuaikan:** jarak hindar & kedalaman tenggelam; kapal contoh Pinewatch Fort & Brigantine Havenbrook digeser ke laut (lunasnya menancap di pasir); lintasan armada baterai barat Pinewatch mundur 10 stud. Kapal besar Abandoned Harbor dikunci di ukuran lama.
- **Damage tabrakan** (dari rumus massa yang ada, 60 stud/dtk ke sisi musuh): Wavebreaker menabrak d2 218 → 262, d3 292 → 311, d4 tetap 311; kapal awal hampir tidak berubah (sudah di batas atas).
- **Teruji di Play (PC, 1 pemain):** quest Pinewatch (armada di baterai barat & selatan, lalu kapal kandas meluncur ke pantai), pertempuran 8 kapal ±60 dtk (0 tembus), tabrak d4 dengan 50 stud/dtk (tembus 0,6 stud), lubang peluru di lambung, d2 & d4 tenggelam sampai puncak tiang.
- **Belum:** penilaian user; baterai timur Pinewatch hanya diukur (lautnya paling dalam), tidak dimainkan; tenggelamnya d3 tidak dilihat; seberapa sering kapal lebar kena tembak belum dihitung; HP, 2+ pemain.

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

## 2026-12-30 — Hit Feedback Tahap 1: Cutlass, Tiga Jenis Musuh, & Tanda Terluka
- **Tipe:** kode + Config + VFX + SFX (baru: `HitFeedbackController`, `Vfx/{BodyFlash,HitDebris,PoseHold}`, `Ui/HurtEdge`, `Config/HitFeedbackConfig`, 5 tekstur `Hit*.png`, 15 suara `audio/impact/`; diubah: `EnemyAnimator` (`react`), `LegTwist` (`shift`), `Targets` (siaran `Hurt`), `MoveHitService`, `ToolSkillService`, `CombatService`, `LifeService:Damage` (mengembalikan boolean), `CombatFeedbackController`, `CrewAiController`, `Fx.sound`, `SpatialAudio`).
- **Permintaan user:** riset hit feedback game lain ([[Ref_Hit_Feedback]]), lalu pilihan pendekatan; user memilih **D (Campuran)**. Aturan baru: [[Combat_Feel_Rules]] 2.2.
- **Isi:** pukulan biasa = kilat badan, bintang, serpihan & suara sesuai jenis musuh; pukulan terakhir, skill, & kill + jeda dan getar. Pemain terluka = tepi layar merah dari arah serangan; kru AI & guard = kilat merah + bar berdenyut. Musuh d3–d4 tidak lagi memutar klip tersentak, hanya bergetar (semua senjata).
- **Teruji di Play (PC, 1 pemain, galeri):** combo ke Skeleton, Drowned, Pirate d2 & Bone Warden d4, kill, Slash Dash menembus 3 musuh; jeda pose terukur ±0,05 dtk, badan tidak bergeser; tepi merah benar di 4 arah; kru AI menyala merah; semua suara termuat. Serpihan dikecilkan & digelapkan setelah dilihat (awalnya seperti kertas).
- **Belum:** penilaian user (terutama **suara**, hanya diukur), guard, tembakan musuh, pukulan pemain lain, getar kamera (belum dinilai rasanya), HP, 2+ pemain, malam. Getar badan diperlambat ke 14 Hz sesudah uji, belum dilihat ulang. Senjata lain belum memakai `Feel`.

## 2026-12-30 — VFX Cutlass Disetarakan dengan Dual Dagger
- **Tipe:** VFX + kode + Config (baru: `Client/Vfx/{SlashArc,BladeFx,Warm}`, `Client/Skills/DashVfx`, `SlashArc.png`; diubah: `Moves/Cutlass` (klien & Config), `SkillRig`, `ToolSkillController`, `ToolSkillsConfig`, `VfxConfig`, `Shockwave` (memakai `Warm`)).
- **Permintaan user:** overhaul VFX Cutlass; versi pertama (sabit tiga lapis tebal) diganti: *"setarakan aja ama vfx daggernya"*. Animasi, suara, damage, & tempo tidak berubah.
- **Isi:** combo = jejak bertekstur `SlashArc` yang sama dengan pukulan biasa dagger. Slash Dash = lampu tumbuh & kilau kecil saat menahan, lalu satu sabit yang ikut badan, jejak tipis, garis angin, debu, cap cahaya, sayatan kecil di tiap musuh; angkanya sama dengan jurus dagger. `BladeArc` & teksturnya dihapus.
- **Teruji di Play (PC, 1 pemain, siang, galeri, kamera belakang):** combo & dash direkam lalu dibandingkan dengan rekaman Dual Dagger; skill dibatalkan di tengah tahanan tidak meninggalkan efek; tanpa error dari kode kita.
- **Belum:** penilaian user, malam, HP, 2+ pemain, di dek kapal, combo sambil kamera diputar. Shockwave Cleave Down belum dilihat ulang sesudah memakai `Warm`.
- **Saat branch Dual Dagger digabung:** `SlashArc.luau` bentrok; pakai versi `main` (ditambah parameter `follow`). `cut`, `wind`, `glint` di `Moves/DualDagger` bisa memakai `Vfx/BladeFx`.

## 2026-12-30 — Boarding Pike Rev 2: Model, Combo 3 Pukulan, Charge Forth Tegak, VFX Angin
- **Tipe:** aset + kode + Config (baru: `Client/Vfx/ThrustWind`, `stage/spear.py`, `source/pose_card.py`; diubah: `Moves/BoardingPike` (Config & klien), `GripTracks`, `Icons`, `VfxConfig`, `ToolsConfig` (`OwnCombo` Pike dihapus), `ArchetypesConfig` (Spear: pukulan 2 = `RightToLeft`)).
- **Disetujui user:** kartu gerak, model, & 10 pose kunci.
- **Isi:** `Thrust` → `Sweep` → `LongThrust`, tanpa dorongan / stagger, satu sasaran. Ke-7 klip LULUS `pose_check` di boneka & avatar. Model & ikon baru terpasang.
- **Teruji di Play:** combo menyambung, satu kena per pukulan, Charge Forth membawa & mendorong musuh, debu + gelombang kejutnya tampil.
- **Belum:** tekstur kerucut angin (`131852275551581`, saat ditulis masih ditinjau moderasi) belum dilihat di Play; sapuan & tusukan ke-3 belum dilihat dari dekat; jalan / sprint / kamera diputar, HP, 2+ pemain belum diuji; suara masih yang lama.

## 2026-12-30 — Panel DEV: Full Resource, dan Tiga Alat Uji Menyala Sejak Awal
- **Tipe:** kode + Config (baru: `GameShared/FreeResources`; diubah: `DevConfig` (`OnByDefault`, `Unlimited`), `DevService`, `DevPanelController`, `InventoryService` (`GetSpendable`), `GoldService`, `StorageService`, pemakai biaya resource & tampilannya).
- **Permintaan user:** mode resource tanpa batas supaya apa pun tidak memakai material; Full Resource, God Mode, & No Cooldown menyala dari awal.
- **Isi:** tombol `Full Resource` di samping `No Cooldown`. Amunisi, tambal, makan, belanja, bangunan Fortress, & perbaikan kapal sekutu gratis; isi Backpack & saldo Gold asli tidak berubah. Kru AI tetap memakai stok kapal.
- **Teruji di Play (PC, 1 pemain):** ketiganya menyala saat masuk; dengan tas & Gold 0: beli 4 barang, makan 2x beruntun, tambal lubang kapal, Flintlock, meriam 3x beruntun, bangunan Fortress level 1. Mode dimatikan: makan, Flintlock, & meriam kembali ditolak.
- **Belum:** perbaikan kapal sekutu, tambal tembok Fortress, HP, 2+ pemain.

## 2026-12-29 — Cleave Down Jadi Serangan Area + Shockwave, Greatsword Jadi Draft
- **Tipe:** kode + Config + VFX (baru: `Client/Vfx/Shockwave`, `Config.Vfx.Shockwave`, `ShockWall.png`, `ShockRing.png`; diubah: `MoveHitService`, `EnemyService`, `Knock`, `Fx` (`crack`, `onSurface`), `Moves/BoardingAxe` (Config, klien, server), `Balancing/{Weapons,LootAndEconomy}`, `ToolsConfig`, `FloodgateValley`).
- **Permintaan user:** Greatsword dihapus / jadi draft; skill Boarding Axe mementalkan d1–d3, radiusnya membesar per tier, plus VFX shockwave.
- **Cleave Down:** sasaran utama damage penuh, musuh lain di radius 6 / 7,5 / 9 / 11 stud (T1–T4) kena 50%. Terpental 9 / 7 / 5 stud (d1 / d2 / d3) keluar dari titik hantaman, sama untuk semua faksi; d4 tidak bergeming. Mastery T4 hanya terisi bila sasaran utama tumbang.
- **Greatsword:** `Draft = true` di `ToolsConfig`, keluar dari loot & panel DEV; berkasnya tetap ada. Hadiah Floodgate Valley sementara `BoardingAxeT3`.
- **Teruji di Play (PC, 1 pemain, musuh dibekukan):** T4 vs 10 musuh (3 faksi, d1–d4): geser ±9,3 / ±7 / ±4,5 / 0 stud; T2: 36 ke sasaran utama, 18 ke sampingnya; Mastery dua arah. Efek dilihat dari belakang, samping, & atas; terang layar 125 → 131.
- **Belum:** penilaian user, HP, 2+ pemain, malam, di dek kapal, hadiah baru Floodgate Valley di Play.

## 2026-12-29 — Boarding Axe & Cutlass Dipanjangkan, Ayunan Lebar Diperbolehkan
- **Tipe:** aset + animasi + Config (diubah: `boarding_axe.py`, `cutlass.py`, `no_wrist.py` (`WIDE`), `soft_hands.py`, `tool_clips.py`, 16 klip, `Moves/{BoardingAxe,Cutlass}`, `ToolSkillsConfig`, `GripTracks`, ikon Cutlass).
- **Permintaan user:** batalkan pemendekan senjata melee dan larangan ayunan lebar; serangan biasa tetap satu sasaran.
- **Isi:** Boarding Axe 3,8 → 4,9 stud (bentuk semula), Cutlass 3,6 → 4,3 (gagang tetap, bilah memanjang). Pike, Greatsword, Dual Dagger, & Blunderbuss tidak pernah dipendekkan; rencananya dibatalkan. Genggaman Axe 0,65 → 0,42. Busur Axe 146° / 103° / 104°, Cutlass 120° / 129° / 92°. Damage, jangkauan, & tempo tetap.
- **Teruji di Play (galeri, PC, 1 pemain, 2 musuh dibekukan berdempetan):** Axe 9 / 9 / 12,6 + Cleave Down 27, Cutlass 8 / 8 / 8, semuanya satu musuh; Slash Dash 24 ke keduanya. Axe dengan kamera berputar: pergelangan ≤ 0,4°, tangan kiri ≤ 0,02 stud dari garis gagang. Cutlass sekali terukur 3,3° saat baru dipegang.
- **Pemeriksa cacat:** di badan avatar semua klip lulus. Sisa di boneka (selisih kecil dari batas): Axe jalan, sprint, pukulan 1, Cleave Down; Cutlass pukulan 3 (bilah tertinggal dari dada). Slash Dash tidak diperiksa alat ini.
- **Belum:** penilaian user, HP, 2+ pemain, Cutlass (combo, jalan, sprint) sambil kamera berputar.

## 2026-12-29 — Semua Animasi Senjata Tanpa Pergelangan, Batas Gerak Torso Dihapus
- **Tipe:** animasi + kode + Config (baru: `source/no_wrist.py`; diubah: 56 klip, `soft_hands.py`, `pose_check.py`, `motion_check.py`, `grip_tracks.py`, `weapons.py`, `LimbIk.reach`, `ArmIk.carry`, `GripSimulation`, `Config/Moves/*`, `GripTracks`, `MovementConfig`, `ToolSkillsConfig`; dihapus: `soft_hands.json`).
- **Permintaan user:** jangan memakai pergelangan di animasi apa pun; hapus batas gerak torso; semua senjata sekaligus, langsung terpasang.
- **Isi:** Cutlass, Flintlock, Dual Dagger = senjata kaku di tangan dengan kemiringan tetap; Boarding Axe, Boarding Pike, Greatsword, Blunderbuss = `FreeWeapon`, tangan lurus menyusul gagang. Jalan & sprint tangan kosong ikut. Batas kepala (≤ 12°) tetap.
- **Teruji di Play (PC, 1 pemain, kamera berputar):** ketujuh senjata diam, jalan, sprint, lompat, combo, skill, bidik: pergelangan ≤ 0,5°, tangan kiri ≤ 0,07 stud dari gagang; semuanya mengenai musuh; console tanpa error dari kode kita. Sekali, saat klip baru pertama dimuat, terukur 6° sesaat (Axe) & 4,6° (Dagger), tidak terulang.
- **Sisa kecil dari `pose_check`:** bilah Cutlass pukulan 3 sedikit miring & pulangnya berputar jauh; lengan menyentuh badan / gagang sampai ±0,1 stud melewati batas di Axe, Pike, Blunderbuss, Greatsword; siku kiri terangkat 66–75° di jalan & sprint Pike dan sprint Blunderbuss.
- **Belum:** penilaian user, HP, 2+ pemain. Animasi 21 musuh & Arcane Staff belum diubah.

## 2026-12-29 — Angka Balancing Dikumpulkan di `Config/Balancing/`
- **Tipe:** Config (baru: 12 berkas `Config/Balancing/*`, `Utils/WithStats`; dihapus: `BalancingConfig`, `CrewScalingConfig`; diubah: berkas `Config` yang memuat angka kesulitan, `CannonTiming`, `AggressiveWaveService`, `MerchantService`).
- **Permintaan user:** semua yang membuat game lebih susah / gampang di satu folder; angkanya dipisah dari tampilan, bukan sekadar pindah berkas.
- **Isi:** musuh & kapal musuh satu baris per entri; `<Domain>Config` merujuk ke `Balancing`, jadi `Config.<Domain>` di kode tetap sama. `Config.Balancing` lama pindah: `Merchant.ResetInterval`, `Combat.Cannon.Zones`, `AggressiveWave.ProximityRadius`. Nilai tidak ada yang berubah.
- **Teruji:** 92.287 nilai Config lama & baru dibandingkan di Studio, semuanya sama; StyLua & Selene bersih.

## 2026-12-29 — Stutter Semua Senjata Diperbaiki (Badan Berebut Arah dengan Kamera)
- **Tipe:** kode + Config + animasi (baru: `GameShared/BodyTurn`; diubah: `MoveSimulation`, `DashSkillSimulation`, `AimController`, `CombatConfig.AttackWalk` (`SlowRate`, `ReturnTurn`), `FadeIn` di `Moves/{BoardingAxe,Cutlass,DualDagger,CaptainsGreatsword}`, `clip_io.py`, `soft_hands.py`, 4 klip serangan Axe).
- **Laporan user (video):** masih stuttering, di semua senjata.
- **Penyebab utama:** sesudah `LockAt`, `MoveSimulation` memaksa arah badan sementara PlayerModule memutarnya ke kamera: badan bergetar 3–8° tiap 3 bingkai selama kamera diputar.
- **Perbaikan bersama:** pukulan biasa membiarkan badan mengikuti kamera (arah damage tetap terkunci di `LockAt`); skill yang melesat mengunci badan dengan benar lalu berputar balik halus; dari lari ke langkah serangan melambat bertahap, bukan dalam satu bingkai; `FadeIn` 0,05–0,08 → 0,1.
- **Klip Axe:** goyangan ±0,5 stud selama kapak ditahan dihapus, putaran 86° per bingkai saat pulang dari pukulan 2 → maks 15°, klip serangan diekspor 60 gambar per detik (dulu 30 di awal & akhir).
- **Teruji di Play (galeri, PC, 1 pemain, kamera berputar 100°/dtk sambil berjalan):** ketujuh senjata, pukulan biasa 0 bingkai badan berbalik arah (sebelumnya terus-menerus); skill 0–4 bingkai di saat badan mulai terkunci. Axe 9 / 9 / 12,6 dan stagger hanya dari Cleave Down.
- **Belum:** penilaian user, HP, 2+ pemain, latensi internet sungguhan. Sesudah skill, badan masih menyusul kamera ±11° dalam satu bingkai bila kamera diputar secepat itu. Klip senjata selain Axe belum diekspor ulang.

## 2026-12-29 — Boarding Axe Rev 2: Tangan Mengikuti Gagang, Kapak Tenang, Stagger Hanya dari Skill
- **Tipe:** kode + Config + animasi (baru: `animations/source/{soft_hands,arm_solve}.py`; diubah: `ToolFactory`, `GripSimulation`, `ArmIk`, `Moves/init` (`FreeWeapon`), `Moves/BoardingAxe`, `GripTracks`, 8 klip, alat pemeriksa pose).
- **Permintaan user:** tangan cukup mengikuti gagang (terlihat memelintir), senjata bergetar saat jalan, pukulan biasa tanpa stagger.
- **Isi:** kapak punya sendi sendiri di klip, kedua tangan hanya menyusul titiknya di gagang. Puntiran pergelangan maks 96–167° → ≤ 18° di klip. Gerak kapak & waktu kena combo tetap. Anggukan kapak saat jalan ±9° → 1,7°, sprint ±11° → 0,7° (diukur di Play). `Push` ketiga pukulan biasa dihapus karena dorongan sekecil apa pun membatalkan serangan musuh.
- **Teruji di Play (galeri, PC, 1 pemain, Bone Warden bergerak bebas):** 8 pukulan biasa 9 / 9 / 12,6 tanpa stagger dan tidak ada serangan musuh yang batal; Cleave Down 27 + stagger, 2 dari 2; jalan, sprint, lompat; Pike & Cutlass tetap memakai sambungan lama; tanpa error dari kapak.
- **Pemeriksa cacat:** 13 dari 14 lulus. Sisa: pukulan 1 di badan boneka, lengan bawah bersilang 0,34 (batas 0,32); di badan avatar lulus.
- **Belum:** penilaian user, HP, 2+ pemain. Pukulan biasa Cutlass, Flintlock, Pike, Dagger, Greatsword, dan Blunderbuss masih mendorong / menyentak (tunggu keputusan user).

## 2026-12-29 — Boarding Axe Terpasang (Model 3,8 Stud, Combo Cepat, Cleave Down)
- **Tipe:** aset + Config + alat animasi (baru: `clips/Heavy/BoardingAxe{Idle,Swing1,Swing2,Swing3,CleaveDown}.py`, `stage/heavy.py`, `previews/BoardingAxe_play.mp4`, [[Ref_Axe_Two_Handed]]; diubah: `boarding_axe.py`, model, `Moves/BoardingAxe`, `ToolsConfig`, `GripTracks`, `tool_clips.py`, `weapons.py`, `led.py`, `build.py`).
- **Permintaan user:** revisi Axe sesudah Cutlass & Flintlock aman; The Forge jadi acuan animasi tambahan. Kartu gerak dan pose kunci disetujui.
- **Isi:** panjang 4,9 → 3,8 stud; genggaman 0,9 → 0,65. Pukulan 1 kanan atas → kiri bawah, 2 balik ke kanan dengan mata dibalik, 3 hantaman lurus. Jarak 0,55 / 0,55 / 0,70 dtk, tanpa maju. Cleave Down kena ±0,75 dtk, maju 1,5 stud (dulu 3). Damage tetap; `UseCooldown` (NPC) 0,8 → 0,55.
- **Teruji di Play (galeri, PC, 1 pemain, musuh dibekukan):** 9 / 9 / 12,6 berjarak ±0,6 dtk, satu sasaran walau dua musuh bertumpuk, skill 27, jalan, sprint, lompat, tanpa error dari kapak.
- **Pemeriksa cacat:** 13 dari 14 lulus. Sisa: pukulan 2 di badan boneka, lengan bawah bersilang 0,34 (batas 0,32) dan gagang ke lengan kiri 0,18 (batas 0,17); di badan avatar lulus.
- **Belum:** memukul sambil berjalan dengan klip baru, HP, 2+ pemain, musuh bergerak, suara dinilai user. Ikon tool masih render model lama.

## 2026-12-29 — Flintlock Rev 2: Ricochet Shot, Damage Turun, Jalan Bidik 20%
- **Tipe:** kode + Config + aset (baru: `Server/Moves/Flintlock`, klip `FlintlockRicochetShot_v1`, suara `FlintlockReady/Strong/Ping`; diubah: `AimSimulation`, `AttackStepSimulation`, `MoveSimulation`, `SprintSimulation`, `AimController`, `WeaponController`, `GunFx`, `GunBlast`, `MoveHitService`, `ShotCast`, `AimConfig`, `ToolsConfig`, `AICrewConfig`, `generators/Tools`).
- **Permintaan user:** mode tanpa shiftlock juga untuk senjata api, tutup lubang laras, jalan sambil membidik 20%, perbaiki animasi bidik yang nyangkut, skill Ricochet Shot, damage diturunkan ("4x hit buat t1 musuh").
- **Ricochet Shot:** angkat pistol, bidik ±0,5 dtk, satu tembakan 24 / 27 / 30 / 36 yang memantul ke 2 musuh terdekat (≤ 25 stud, 60% damage *(AI)*), cooldown 10 dtk *(AI)*, tanpa peluru. Mastery T4 belum ada.
- **Damage biasa:** 10 / 13 / 17 / 22 → **8 / 9 / 10 / 12** (d1 tumbang 8 / 7 / 6 / 5 tembakan). User waktu itu memegang Flintlock T4. Damage Crew AI tetap (`ToolDamageRatio.Ranged` 2,1875).
- **Jalan 20%** (`AimConfig.WalkScale`) selama membidik & menembak untuk semua senjata api, dengan langkah kecil dan stance utuh.
- **Bug:** klip bidik tool lama tidak pernah dihentikan saat berganti tool; kini semua klip bidik yang tidak diminta dihentikan. Dinding dalam laras tidak digambar; ditutup Part hitam `Bore`.
- **Teruji di Play (galeri, PC, 1 pemain, musuh dibekukan):** 24 + 14 + 14 ke 3 musuh, tembakan biasa 8, jalan 16 → 3,2, ganti ke Cutlass / Shovel / Blunderbuss sambil menahan bidik, kamera bebas (badan & arah tembak tidak ikut kamera), Blunderbuss membidik & berjalan.
- **Belum:** HP, 2+ pemain, musuh bergerak, pantulan tertahan dinding; suara belum dinilai user.

## 2026-12-29 — Flintlock Terpasang (Stance Duelis dari Gambar User)
- **Tipe:** aset + kode + Config (baru: `Config/Moves/Flintlock`, `Config/GunBlast`, `Client/Moves/Flintlock`, `Client/Vfx/GunFx`, `World/ShotCast`, `clips/Pistol/*`, `flintlock_mix.py`; diubah: `ToolsConfig`, `MoveHitService`, `AimSimulation`, `AttackStepSimulation`, `MoveSimulation`, `WeaponController`, `WeaponService`, `Fx`, `Moves/Blunderbuss`).
- **Permintaan user:** pose menembak seperti gambar (badan sangat menyamping, lengan lurus, tangan bebas santai), lalu "pasang ke game".
- **Isi:** model 2,3 stud + ikon; klip diam, jalan, sprint, udara, bidik (berdiri = seluruh badan, melangkah = badan atas), tembak + isi ulang. Kilat mesiu, api, asap, lampu L2, garis peluru, getar kecil, suara sendiri (letusan lebih tinggi & kering dari Blunderbuss). Tanpa skill (belum ada rancangannya).
- **Angka:** langsung kena, jarak 90, jeda 1,1 dtk, 10 damage T1; meleset ≤ 1,5 stud tetap kena; tertahan dinding.
- **Teruji di Play (galeri, PC, 1 pemain):** 10 damage & 1 peluru per tembakan, klik terlalu cepat ditolak, dinding menahan peluru, pesan peluru habis, bidik sambil berdiri & melangkah, Blunderbuss tetap normal.
- **Belum:** kapal musuh, HP, 2+ pemain, garis peluru Crew AI (kodenya ikut dipindah); suara belum dinilai user.

## 2026-12-29 — Menjatuhkan Tool dengan Menyeretnya Keluar Hotbar
- **Tipe:** kode + Config (baru: `Ui/DragOut`; diubah: `InventoryHudController`, `HotbarService`, `ToolPickupService`, `InventoryActionService`, `Text`, `GameHudConfig.DragOut`, `ToolsConfig.Drop`).
- **Permintaan user:** item bisa dibuang dengan menyeretnya dari Hotbar ke luar.
- **Isi:** tekan slot, seret keluar (ikon ikut kursor + tulisan `Drop`), lepas = tool jatuh 3 stud di depan pemain dan bisa diambil siapa saja; di dek dilas ke kapal. Dilepas di area Hotbar = batal. Slot kini memegang tool saat **dilepas**, bukan saat ditekan. *(AI)* Tool bawaan (Cutlass T1, Shovel T1) tidak bisa dibuang; membuang Cutlass tier tinggi mengembalikan Cutlass T1. *(AI)* Di laut ditolak supaya tool tidak hilang.
- **PC:** senjata jarak dekat mengunci kursor, jadi tahan `Left Alt` atau buka Backpack (`Q`) dulu.
- **Teruji (Play 1 pemain, PC, input mouse sungguhan):** jatuh, batal, ketuk biasa, tool bawaan ditolak, senjata yang sedang dipegang, pungut lagi, dek kapal, laut, dan nomor slot palsu.
- **Belum:** layar sentuh sungguhan, 2+ pemain; gamepad belum punya cara membuang tool.

## 2026-12-29 — Perombakan Senjata: Satu Sasaran & Damage Kecil, serta Cutlass Terpasang
- **Tipe:** Config + kode + aset (diubah: `ToolsConfig`, `ToolSkillsConfig`, `Moves/*`, `CombatConfig`, `EnemiesConfig`, `AICrewConfig`, `FortGuardsConfig`, `MoveSimulation`, `AttackStepSimulation`, `WeaponService`; baru: `models/source/cutlass.py`, `stage/one_hand.py`, `clips/Blade/Cutlass*.py`, `Config/Moves/Cutlass`, `Client/Moves/Cutlass`).
- **Permintaan user:** animasi lebih cepat & ayunan sempit, pukulan biasa satu sasaran supaya tidak bisa hit and run, d1 tumbang dalam 6–8 pukulan, jalan saat menyerang diperlambat lagi. Seluruh angka & kartu gerak disetujui user.
- **Isi:** semua pukulan biasa mengenai 1 musuh; laju menyerang 12% , mundur 0% (lalu diubah user: 24% ke semua arah, termasuk mundur); HP darat d2–d4 85 / 130 / 600; damage Crew AI & guard tidak berubah. Angka lengkap: [[Combat_Feel_Rules]] 2.14; riset: [[Ref_Roblox_Fast_Melee]].
- **Teruji:** hitungan dari Config di Studio (d1 tumbang 6–8 pukulan T1), lint bersih. Cutlass: 6 klip lolos `pose_check` di boneka & avatar, model tanpa permukaan bertumpuk, Config termuat di Studio.
- **Cutlass (pose disetujui user):** model 3,6 stud, combo kanan → kiri, kiri → kanan, naik (kena 0,20 dtk, tiap 0,42 dtk), klip diam/jalan/sprint, ikon baru; Slash Dash tetap. Suara pukulan sementara memakai rekaman Dual Dagger.
- **Revisi user (hari yang sama):** kepala & torso terlalu banyak bergerak. Combo, jalan, & sprint dibuat ulang: per pukulan kepala 52–70° → ≤ 8°, dada 69–91° → 26–35°, ayunan pedang tetap. Jadi aturan semua animasi ([[Combat_Feel_Rules]] 2.13b), diukur `motion_check.py`. Revisi berikutnya: ayunan sedikit dilebarkan (94–107°) & torso diberi gerak tipis (37–48°).
- **Panel DEV:** `MOVEMENT` → `Free Camera (no shift lock)`: tanpa shiftlock, kamera diputar biasa, serangan mengikuti arah badan (teruji di Play: badan tetap saat kamera 128° menyamping, shiftlock kembali saat dimatikan).
- **Teruji di Play (galeri, PC, 1 pemain):** combo 3 pukulan tiap 0,43 dtk, d1 (60 HP) 8 damage per pukulan, satu musuh per pukulan, jalan 16 → 2,4 saat menyerang, Slash Dash memotong ayunan & cooldown-nya tampil. Sekali saja, `CutlassSlash1` tidak tergambar pada Play pertama sesudah diunggah (BUG-014).
- **Belum:** melawan musuh yang bergerak di pulau sungguhan, HP, 2+ pemain, animasi baru enam senjata lain (klip lama masih bertempo lama).

## 2026-12-29 — Animasi Drowned & Pirate (14 Musuh, 145 Klip) & Bom Asap Raiders
- **Tipe:** animasi + kode + Config (diubah: `EnemyAnimationsConfig`, `EnemiesConfig` (`LandDeath`, `EscapeSmoke`), `EnemyAnimator`, `EnemyShots`, `CorpseFade`, `enemies/clips.py`; baru: `enemies/gen.sh`).
- **Permintaan user:** animasi dua faksi lainnya mengikuti catatan gaya Skeleton. Pose kunci disetujui user, termasuk cara Pirate menghilang (bom asap).
- **Isi:** jalan Drowned terhuyung & berat, Pirate tegap & ringan; combo 2–3 pukulan beda arah; harpun dilempar lalu diambil lagi dari balik bahu; pistol kembar menembak bergantian (`Shoot`, `Shoot2`). Drowned rebah lalu larut jadi kabut; Pirate berlutut, membanting bom asap cokelat, lalu hilang.
- **Teruji (galeri, 1 pemain, PC, Easy, 0 error kode kita):** 145 klip termuat; AI ke-14 musuh menyerang / menembak, bangkit, dan mati dengan klip yang benar. 72 klip Skeleton tidak berubah (beda 0).
- **Belum:** penilaian user, pulau sungguhan, HP, 2+ pemain, suara tembakan, warna akhir asap (digelapkan sesudah tes terakhir). Pada senjata dua tangan pangkal lengan lepas sekejap saat senjata berpindah sisi.

## 2026-12-29 — Floodgate Valley: Miniboss & Gate Cog, Pintu Turun, Terowongan, & Danau Pekat
- **Tipe:** kode + Config (baru: `World/WaterFlow`, `GameShared/WaterPools`, `Client/WaterScroll`; diubah: `World/Floodgates`, `Quests/{FloodgateValley,QuestCarry,QuestContext}`, `SwimSimulation`, `CameraController`, `OceanController`, `EnemyService` (`HealthScale`, `DisplayName`), `FloodgatesConfig`, `WaveConfig.Pool`, `IslandQuests/FloodgateValley`). Denah & model pulau tidak berubah.
- **Permintaan user:** miniboss d3 menjatuhkan benda untuk menurunkan pintu; jalur air harus jelas (alun-alun lebih dalam daripada pintu keluarnya); air pekat, tidak bisa diselami. **Pilihan user:** lantai tetap, sisa air keluar lewat terowongan (bukan membalik tinggi lantai).
- **Isi:** satu `Cogbearer` (Abyssal Drowned, 450 HP) per pintu → `Gate Cog` dibawa dua tangan ke roda mana saja → pintu turun ke lantai dan danau mengikuti bibirnya. Pintu kecil → deret rumah → pintu besar → sungai; sisa 12 stud lewat terowongan yang mulutnya di kaki kedua air terjun. Sesudah surut semuanya kering. Pemain mengapung dan ikut turun; teleport ke tepi dihapus.
- **Teruji (Play 1 pemain, PC, 0 error kode kita):** alur sampai Beacon; ambil & pasang cog dengan `E`, cog barat di pintu timur; cog tidak bisa ditaruh di danau; keenam tangga bisa dipakai keluar dari air; quest diulang saat pemain di dasar danau; renang & menyelam di laut tetap normal.
- **Belum:** penilaian user, bertarung sungguhan melawan `Cogbearer` (kalah lewat panel DEV), membuka kedua pintu dalam satu kunjungan, HP, 2+ pemain, suara air. Mulut terowongan, rantai, & cog masih greybox (`GM-31`).

## 2026-12-29 — Musuh Ranged Menembak & Skeleton Memegang Busur Silang
- **Tipe:** kode + Config + model + animasi (baru: `EnemyShotsConfig`, `Enemies/{Shooter,Projectiles}`, `Squad/{Duty,Shooters}`, `World/Sight`, `Client/Enemies/EnemyShots`, `source/skeleton_crossbow.py`; diubah: `Squad`, `LandBrain`, `EnemyService`, `EnemyAnimator`, `SquadConfig`, model `Skeleton_d1`–`d3`).
- **Permintaan user:** musuh ranged aktif menyerang dari luar jangkauan menurut jarak senjatanya; Skeleton d1–d2 busur silang, bukan musket; animasi untuk Skeleton dulu, faksi lain minimum.
- **Isi:** jatah penembak terpisah dari melee (2 / 3 / 3 / 4), tanpa giliran; bidik → kilat peringatan → tembak → pindah tempat sambil mengisi; mundur & memukul dengan popor bila didekati. Peluru sungguhan, bisa dihindari. Rincian: [[Dynamic_Algorithms]] 4.23 bagian 7. Nama baru: `Skeleton Crossbowman`, `Armored Crossbowman`.
- **Teruji (galeri, 1 pemain, PC, Easy, 0 error kode kita):** pemain diam kena 11 dari 11, menyamping kena 2 dari 9; penembak menjaga jarak 22–34 stud; didekati = mundur & popor; 3 Crew AI menang melawan 3 melee + 2 penembak. Pemain yang diam melawan 3 melee + 3 penembak tumbang 4,6 dtk. Pulau sungguhan: penembak Pinewatch Fort & Floodgate Valley menembak (12 dari 12 kena pemain diam, tidak ada yang tersangkut dinding) dan menjaga jarak 15–31 stud. Belum diuji: dinding / tebing di antara penembak dan pemain, Signal Cove, Havenbrook, Citadel.
- **Belum:** penilaian user, suara tembakan, animasi Drowned & Pirate, HP, 2+ pemain, mode Medium ke atas. Pulau berpenembak (Pinewatch Fort, Floodgate Valley, Citadel, Signal Cove, Havenbrook) kini lebih sulit.

## 2026-12-29 — AI Combat Berkelompok Berbasis Skor (Musuh, Crew AI, Guard Fortress)
- **Tipe:** kode + Config (baru: `Server/Squad/*`, `CrewAi/Duel`, `SquadController`, `SquadConfig`, `FortGuardsConfig`; ditulis ulang: `FortGuardService`, `Actions/Fight`; diubah: `LandBrain`, `EnemyService`, `CombatService`, `Vitals`, `Body`, `Perception`, `CrewAiService`, `EnemyAnimator`, panel DEV).
- **Permintaan user:** algoritma bertarung untuk NPC kita, musuh, dan guard; state dipilih dengan skor/bobot. Pendekatan disetujui ("kerjakan semua").
- **Isi:** tiap AI menghitung skor `Attack` / `Circle` / `Recover` / `Cover` dan menjalankan yang tertinggi. Tim kita: 2 per musuh, pemain ikut dihitung. Guard kini punya HP & Cutlass, berjaga di pos, melawan musuh darat di Fortress, bisa di-revive (pemain / Crew AI), atau kembali setelah 60 dtk. Rincian: [[Dynamic_Algorithms]] 4.23.
- **Panel DEV:** `COMBAT` → `Show AI States` (state + skor di atas kepala); `FORTRESS` → `Add / Clear Test Guards`, `Down All Guards`.
- **Revisi user (hari yang sama):** (1) mengepung 3 arah, tanpa giliran: tiap penyerang memakai cooldown sendiri yang diacak; (2) musuh lain menyergap dari blindspot saat pemain fokus ke satu musuh, yang dipukuli mundur; (3) yang menunggu terus berjalan, acak per individu; (4) `Enemy Gallery` + `+ Crew AI Beside You` (panel `ENEMIES`). Ikut diperbaiki: kaki meluncur (baru: `LegTwist`), pukulan yang mengenai senjata musuh di belakang pemain dihitung kena, label state tertinggal di mayat.
- **Teruji sesudah revisi (galeri, Easy):** 8 Skeleton = tepat 3 penyerang, 2–3 mengayun bersamaan, yang mengitari diam 3% & searah semua 5%; pinggul meleset 13° dari arah jalan (dulu 78°); 6 pulau acak; 3 Crew AI vs 6 Skeleton menang 9 dtk; 4 guard menang 20 dtk. Pemain yang diam tumbang ±6,6 dtk.
- **Teruji sebelum revisi (Play 1 pemain, PC, mode Easy, 0 error kode kita):** 6 musuh vs 1 pemain, yang tertekan mundur ±19 stud & ditutup temannya; pulau bertingkat (tidak ada yang jatuh); 3 Crew AI vs 4 Skeleton; 4 guard vs 8 Skeleton lalu kembali ke pos; tumbang & revive; misi jaga monolith (musuh misi tetap memukul monolith). Beban otak: 0,09 ms untuk 38 AI satu kelompok (simulasi).
- **Belum:** penilaian user (tempo, kesulitan quest), HP, 2+ pemain, mode Medium ke atas di Play. Musuh ranged belum menembak; guard belum menambal, memakai meriam, atau menolong teman; pendaratan musuh saat wave belum ada.

## 2026-12-28 — Quest Semua Pulau Tipe 1 & 2, dan Panel DEV `ISLAND QUESTS` Diperbaiki
- **Tipe:** kode + Config (baru: `CarryService`, `Quests/{Guarded,BeaconMission,MissingGem,BrokenMonolith,FlameCarrier,QuestCarry,FogSpawner,SideRecruit,Outpost*,SmugglerDoubleCross,HarborShip,Lighthouse*,SailorCaptains}`, `Config/IslandQuests/{Tier1,Missions,<6 pulau Tipe 2>}`; diubah: `DevService`, `IslandQuestService`, `IslandContentService.Refill`, `WorldService.SwapIsland`, `EnemyService`, `LandBrain`, `Targets`, `QuestContext`, `TreasureItemService`).
- **Permintaan user:** tombol panel tidak bekerja; tambah Tipe 1 & 2; alurnya dari berlayar sampai Beacon dan side quest selesai.
- **Panel:** pilih pulau mana pun → pulau itu menggantikan satu pulau di peta bila belum ada, layernya dibuka, pemain berdiri di kapal di laut menghadap pulaunya. `Finish Step` & `Restart Quest` jalan dari kapal, dan `Finish Step` lanjut ke Beacon lalu side quest. Isi & quest pulau lain tidak ikut diulang.
- **Tipe 1:** kalahkan semua penjaga Beacon → Beacon terbuka. Tanpa side quest. **Tipe 2:** Missing Gem, Broken Monolith (bertahan 90 detik), Flame Carrier + 7 side quest + 4 guard yang langsung ikut. Musuh pulau ber-quest tidak muncul lagi setelah kalah.
- **Teruji (Play 1 pemain, PC, 0 error kode kita):** 15 pulau dari kapal sampai semua side quest habis lewat `Finish Step`. Dengan tombol `E` asli (pemain dipindah & kebal): ketiga misi Beacon, kedua quest Lighthouse Point, dan membawa/menaruh Treasure.
- **Belum:** penilaian user, bertarung sungguhan (kesulitan & tempo), HP, 2+ pemain, suara. Semua angka misi *(AI)*; **hadiah kapal Abandoned Harbor sementara** (5 peti bahan ×3 + `CaptainChest`), belum diputuskan user.

## 2026-12-28 — Quest Ketiga Pulau Tipe 3 (Timberfall Chute, Floodgate Valley, Pinewatch Fort)
- **Tipe:** kode + Config + UI greybox (baru: `Server/Quests/*`, `IslandQuestService`, `FortGuardService`, `World/CannonTower`, `QuestController`, `QuestShellController`, `Ui/Quest*`, `Config/IslandQuests/*`; diubah: `EnemyService`, `BeaconService`, `ShipBrain`, `EnemyShipService`, `CannonService`, `HullService`, `AggressiveWaveService`, `Floodgates`, `CargoLifts`).
- **Permintaan user:** script semua quest Tipe 3 sampai siap dimainkan, dengan agen paralel. Havenbrook tidak termasuk (bagian cerita [[Distress_Signal]]).
- **Isi:** 3 misi utama sampai Beacon + 6 quest guard + hadiah legendary. Ketiga pulau kini diundi di peta, menggantikan greybox Village, Temple, & Volcano. Kartu tujuan, penanda arah, hitung mundur, dan banner. Panel DEV: `ISLAND QUESTS` (pergi, lewati langkah, ulang).
- **Diperbaiki saat uji:** merchant pulau tidak muncul di pulau baru; Man o' War berputar-putar 60 detik saat datang; kapal kru bocor lalu tenggelam sendiri selama kru di benteng (kini ditahan, `HullService:HoldLeaks`); pos guard di luar tembok.
- **Teruji (Play 1 pemain, PC, tanpa error kode kita):** ketiga misi & keenam quest guard sampai selesai; Pinewatch & Timberfall juga di peta sungguhan; lift, kabel turun, penyelamat danau, meriam rebutan. HUD dilihat di simulator iPhone 7. **Musuh dikalahkan & pemain dipindah lewat panel DEV**, jadi tingkat kesulitan & rute jalan kaki belum diuji.
- **Belum:** penilaian user, 2+ pemain, HP sungguhan, suara quest. Guard baru berdiri di tembok Fortress, belum bertarung. Hadiah masih senjata T3 yang sudah ada. Tali & kabel, kristal kunci, dan sel tawanan masih greybox.

## 2026-12-28 — Animasi Skeleton (7 Musuh) & Mayat Larut Menjadi Kabut
- **Tipe:** animasi + kode + Config (baru: `Client/Enemies/{EnemyAnimator,CorpseFade}`, `EnemyAnimationsConfig`, `assets/animations/enemies/{clips,film,film_render,all}.py`; diubah: `EnemyController`, `EnemyFactory.prepareAnimation`, `EnemyService`, `EnemiesConfig.{LandDeath,DeathFog}`; `LandSpawn.DeathLinger` dihapus).
- **Permintaan & keputusan user:** pose kunci disetujui; sederhana tetapi mulus; Skeleton & Drowned larut perlahan jadi kabut yang ikut hilang; cara Raider menyusul.
- **Isi:** 72 klip diunggah, 63 terpakai (`Aim`/`Shoot`/`Reload` menunggu kode menembak). Musuh baru bangkit dari tanah (diam 1,35 dtk), pukulan bergantian, dan waktu kena mengikuti `AttackWindup`. Garis kuning ancang-ancang hilang untuk musuh yang punya animasi.
- **Teruji (Play 1 pemain, PC, galeri musuh):** ketujuh musuh memainkan bangkit/jalan/kejar/serang; `Hit` dengan Cutlass sungguhan, `Stagger` lewat Attribute; kabut habis & model terhapus. **Belum:** penilaian user, medan pulau, HP, 2+ pemain, suara.

## 2026-12-28 — UI Main Game & Lobby Tanpa Bingkai Emas, Ikon Tool 3D, & Aura Tier
- **Tipe:** UI + kode klien + Config + gambar (baru: `Ui/TierAura`, `renders/{frame_kit,tool_icons}.py`, `assets/ui/{frames,tool_icons}/`; diubah: `Icons`, `InventoryHudController`, `GameHudConfig.TierAura`, `builders/GameHud.luau`, StarterGui, Figma `Main Game HUD`).
- **Keputusan user:** border kuning terlalu sering dipakai → opsi A: kertas bertepi terbakar + kayu tua, tanpa bingkai. Slot Hotbar tetap kertas berbingkai cokelat, isinya render model 3D, dan auranya mengikuti tier (menggantikan garis tier). Ikon mata uang datar & bersegi seperti *Sea of Thieves*, bukan kartun.
- **Emas** kini hanya untuk Gold, Tier 4, dan zona bidik meriam. **Lobby (menyusul di hari yang sama, atas permintaan user):** 115 gambar di `StarterGui` diganti di tempat, tata letak tetap: panel, PLAY, medali, tombol, bar mata uang + koin baru, kartu mode & slot kru. Terpilih = bingkai merah. Figma `Lobby Panels` ikut diganti.
- **Revisi user:** ikon Lobby yang mirip emoticon (Logbook, Shop, Classes, Inventory, Quest, Invite, gembok, bintang) jadi siluet (`renders/lobby_icons.py`); Pearl & Black Pearl kembali ke gambar mutiara lama. **Kertas dinilai terlalu polos:** dari `wireframes/Paper_Compare.png` user memilih kertas bernoda yang **halus**; terpasang di Lobby, Main Game, & Figma sebagai lapisan `Stain` (menunggu penilaian user).
- **Uji di Studio:** kedua place, PC dan simulator iPhone 13. **Belum:** HP sungguhan. Shovel, Cutlass, & Flintlock baru punya ikon; model di tangan masih greybox.

## 2026-12-28 — Sea Chart Layar Penuh & Semua Ikon UI Jadi Siluet
- **Tipe:** UI + kode klien + Config + gambar (baru: `Ui/{ChartCamera,ChartInput,ChartGrid}`, `IslandChartsConfig`, `tools/island_chart.py`, `renders/{glyphs,chart_icons}.py`; ditulis ulang: `MapController`; diubah: `MapView`, `Icons`, `MapMarkerService`, `GameHudConfig.FullMap`, `builders/GameHud.luau`).
- **Peta:** memenuhi layar; legenda bisa dilipat di kiri bawah, kartu tanda di kanan bawah. Geser, zoom (roda, cubit, tombol, gamepad), dan 20 gambar pulau yang dirender dari model aslinya. Batas zoom ikut piksel.
- **Ikon:** versi bergaris tepi dan versi tinta ditolak user (terlihat gambar tangan). Sekarang siluet satu warna; Food menjadi paha daging.
- **Uji di Studio:** PC (roda, geser, tanda, tutup) dan simulator iPhone 14 (ketuk, zoom, legenda, tutup) tanpa error. **Belum:** cubit dua jari, gamepad, HP sungguhan.

## 2026-12-28 — Tabrakan Fisik Antar Semua Kapal, Lubang Lokal Berbasis Kecepatan, & Penghindar Prediktif
- **Tipe:** kode + Config (baru: `GameShared/ShipHullCollision`, `Server/World/ShipHullDamage`, `Server/Services/ShipCollisionService`; diubah: `ShipSimulation`, `HullService`, `ShipBrain`, `EnemyShipService`, `FleetService`, `ShipOrderService`, `CombatFeedbackController`, `ShipsConfig.Collision`, `HullConfig.AiVisual`, `EnemiesConfig.ShipSpawn`, `ShipOrdersConfig`).
- **Permintaan & keputusan user:** semua jenis kapal (pemain, sekutu, musuh) bertabrakan fisik dan berlubang/rusak di area kontak sesuai kecepatan benturan; kapal sekutu & musuh **tidak** memakai bocor DOT (cukup HP + lubang visual di lambung, sekutu hanya di-heal pakai Gold di dermaga Fort); rombak algoritma AI untuk menghindari tabrakan.
- **Isi:** poligon lambung 7-titik lancip 2D (SAT) di `ShipSimulation` (prediksi mulus pemain) & `ShipCollisionService` (server semua pasangan + cooldown + rasio massa + sudut bow/broadside + VFX serpihan/air/getar kamera). Lubang visual (`DamageMark`) di kapal sekutu & musuh menyusut/hilang saat sekutu diperbaiki di dermaga (`FleetService:Repair`). `ShipBrain` memakai simulasi kurva belok + CPA terhadap semua kapal (ukuran & kecepatan asli), aturan kanan (COLREGs), histeresis belok, rem darurat, 3 jalur orbit + jarak iring, dan `Sail to Mark` autopilot ikut menghindari kapal (`FleetService:AvoidShips`).
- **Teruji (Play 1 pemain, PC, 0 error):** senggolan pelan (`5 stud/dtk`) memantul tanpa damage/lubang; tabrakan kencang kapal pemain ↔ Brigantine (`46,7 stud/dtk`) melambatkan & memantulkan kapal tanpa terbang, membuka lubang haluan L5+L2 di pemain & lubang samping kanan di musuh (0 bocor DOT); tabrakan pemain ↔ sekutu (`45,3 stud/dtk`) melubangi keduanya dan `AllyHealth` 100% membersihkan lubang visual sekutu; uji stres 12 detik kapal aktif berpapasan = **0 tabrakan** (celah minimal `24,5 stud`).
- **Belum:** penilaian user di Play langsung (rasa pantulan & kecepatan), HP & 2+ pemain.

## 2026-12-28 — Ketiga Pulau Chained Island Bermodel di Main Game (Rev 1)
- **Tipe:** model 3D + Config + kode kecil (baru: `Island{,Foot}{SignalCove,Havenbrook,RedtideHold}.{blend,glb}`, `IslandHavenbrook{Ruin,Rebuilt}`, `Plans/*{Bulge,Coast}`, `source/{island_extra_*,havenbrook_dress}.py`; diubah: `IslandLayout`, `IslandDress`, `IslandPlansConfig`, `SignalCovePlan` (20 pohon & 37 tanaman digeser), `generators/{Island,IslandFootHollow}.luau`, `source/{body_check,island_foot_hollow,common}.py`). ID aset: [[Asset_Pipeline]].
- **Permintaan user:** model ketiga pulau, satu agen per pulau.
- **Isi:** Signal Cove 34.797 segitiga; Havenbrook 192.026 + wujud hancur 29.808 / dibangun lagi 28.591 (`IslandDress` memakai modelnya, bukan balok lagi); Redtide Hold 191.125 dengan 39 lampu ruangan.
- **Bug diperbaiki:** penghalang tak terlihat (`NoStand`) akan memutus ketiga jembatan Redtide Hold & jalan ke Beacon (`IslandLayout.underDeck`).
- **Teruji (Blender):** 0 permukaan bertumpuk, pemeriksa lubang lolos. **Teruji (Play 1 pemain, PC):** 59 fps di tiap pulau; titik terjangkau 30/30, 78/78, dan 101/102 (yang gagal = titik di dalam badan Monolith; teras Beacon terjangkau); wujud Havenbrook berganti.
- **Belum:** penilaian user, Save Place, HP, 2+ pemain, semua script (`SC-20`–`SC-27`). Api unggun Signal Cove belum berpartikel; lantai menara Redtide luas & sedikit perabot; gerobak & lapak Havenbrook bisa ditembus (sengaja). `References/Images` tidak dibuka (izin).

## 2026-12-28 — UI Main Game Final Terpasang (Style C)
- **Tipe:** UI + kode klien + Config (baru: `Ui/Hud`, `PlayerHealthController`, `code/assets/ui/builders/GameHud.luau`; ditulis ulang: `Ui/{TopBar,Feed,SlotGrid,WheelDial,MapView,MerchantPanel,Icons}` dan 18 controller HUD; angka di `GameHudConfig` & `CombatConfig.Cannon.Hud`). ID gambar: [[Asset_Pipeline]] B.
- **Permintaan user:** desain Figma disetujui dan dipasang ke Studio.
- **Isi:** 22 ScreenGui nyata di `StarterGui` Main Game menggantikan semua HUD greybox. PC dan layar sentuh memakai objek yang sama dengan susunan berbeda (Attribute `Compact*`). HP pemain sendiri (bar bawaan & daftar pemain Roblox dimatikan), tombol Food `F`.
- **Diperbaiki saat uji:** minimap tertutup bingkainya, banner wave menutupi judul panel, tombol menabrak tombol lompat (HP & tablet), joystick menutupi tombol kemudi (kini hilang selama duduk, tetap ada saat tumbang).
- **Teruji (Play 1 pemain, tanpa error kode kita):** PC, dan simulator iPhone 7, Galaxy A16, iPad: tumpang tindih diukur. Dilihat: peta, tas, barrel, Merchant, kru, kemudi, meriam, wave, tumbang, skill.
- **Belum:** penilaian user, **Save Place**, HP sungguhan & gamepad, 2+ pemain, tombol gali di layar sentuh. Label billboard kru & penanda teman tumbang masih greybox.

## 2026-12-28 — Floodgate Valley Rev 2 (Danau Lebih Dalam, Tangga, & Lift Katrol) & Pohon di Dalam Pinewatch Fort
- **Tipe:** denah + model 3D + Config + kode kecil (baru: `World/CargoLifts`, `source/pine_stump.py`, `PineStump.{blend,glb}`; diubah: `World/Floodgates`, `FloodgatesConfig` (`GateLift`, `Lift`), `IslandPlansConfig`, `Plans/FloodgateValley{Plan,Bulge}`, `PinewatchFortPlan`, `source/{cliff_kit,town_kit,island_extra_FloodgateValley}.py`, `generators/Island.luau`). ID aset: [[Asset_Pipeline]].
- **Permintaan user:** danau lebih dalam tetapi pemain tetap bisa turun secara realistis; pinus dan tunggul di dalam Pinewatch Fort, tunggul lebih banyak, total di bawah 30.
- **Floodgate:** deret rumah 22 stud dan alun-alun 34 stud di bawah permukaan danau. Turun lewat 6 tangga batu tua atau 2 lift katrol berpemberat (`Cargo Lift`, tombol `E`, menunggu bila ada orang di bawah papan). Tambahan *(AI)*: terowongan pembuangan berjeruji, menara jam 12 stud lebih tinggi.
- **Pinewatch:** 8 pinus, 16 tunggul, dan 2 batang tumbang di dalam tembok.
- **Teruji (Play 1 pemain, PC, Floodgate):** kedua pintu besar & pintu kecil mengeringkan danau; kedua lift turun & naik tanpa pemain lepas dari papan; keenam tangga dan tanjakan pintu kecil barat naik-turun lancar.
- **Belum:** penilaian user, Save Place, HP, 2+ pemain, Pinewatch di Play, semua script misi.

## 2026-12-27 — Captain's Wheel: Autopilot, Mode Combat Armada, & Kapal Sekutu (Greybox)
- **Tipe:** kode + Config (baru: `ShipOrderService`, `FleetService`, `Server/Fleet/*`, `CrewAi/HelmDuty` & `Actions/Steer`, `Enemies/ShipTargets`, `World/ShipSink`, `ShipWheelController`, `Ui/WheelDial`, `ShipOrdersConfig`; diubah: `ShipSimulation`, `ShipService`, `ShipBrain`, `EnemyShipService`, `MapMarkerService`, peta, panel DEV). Desain: [[Ship_and_Fortress]] 7.
- **Permintaan user:** roda setengah lingkaran di atas kapal (dua pilihan: Combat atau berlayar ke tanda), armada mencari musuh sendiri, Combat butuh kru AI, kru kapal sekutu tidak bisa keluar dari kapalnya.
- **Isi:** tahan `C` / ikon roda, geser, lepas. Tanda dipasang dengan mengetuk map. Kapal lepas sandar lurus, memutari pulau & karang, lalu merapat ke pantai atau dermaga. Sampai 2 kapal sekutu mengawal dan membagi sasaran.
- **Bug lama diperbaiki:** pemain yang berdiri diam selip pelan di dek kapal yang melaju sampai tercebur (`ShipSimulation.holdFooting`).
- **Tambahan 2026-12-28 (keputusan user):** kapal sekutu tidak lagi pulih di laut; hanya diperbaiki di dermaga Fortress dengan Gold (`FleetRepairService`, `Server/GoldPour`). Kapten didapat dari cerita atau Class tertentu.
- **Teruji (Play 1 pemain, PC; sentuhan disimulasikan di iPhone 13):** 16 perjalanan ke pulau, dermaga, & laut lepas tiba; Combat, mundur di HP rendah, sekutu tenggelam, kru habis, dan ambil alih lewat kemudi.
- **Belum:** penilaian user, HP sungguhan & gamepad, 2+ pemain, unlock kapten di Lobby, UI final. Sekutu masih bisa lewat sangat dekat (18 stud, 1 detik) saat kapal utama berputar balik.

## 2026-12-27 — Floodgate Valley & Pinewatch Fort Bermodel di Main Game (Rev 1)
- **Tipe:** model 3D + Config + kode kecil (baru: `Island{,Foot}{FloodgateValley,PinewatchFort}.{blend,glb}`, `Plans/*{Bulge,Coast}`, `source/{town_kit,zfinish,bulge_trim,island_extra_*}.py`; diubah: `World/Floodgates`, `FloodgatesConfig`, `IslandPlansConfig`, kedua Plan & `tools/island_*.py`, `generators/{Island,IslandFootHollow}.luau`). ID aset: [[Asset_Pipeline]].
- **Permintaan user:** langsung dimodelkan tanpa menunggu persetujuan layout.
- **Isi:** Floodgate 251.996 segitiga / 168 mesh; Pinewatch 216.284 / 172. Pintu air & roda ikut bergerak, air terjun berpartikel. 50 nisan batu polos di Pinewatch. Petak ladang yang menggantung di atas tanjakan diperbaiki.
- **Teruji (Blender):** 0 permukaan bertumpuk, pemeriksa lubang lolos. **Teruji (Play 1 pemain, PC):** 60 fps; semua titik isi terjangkau musuh; pintu besar & kecil sisi barat mengeringkan desa lalu alun-alun; musuh mengejar.
- **Belum:** penilaian user, Save Place, HP, 2+ pemain, sisi timur sesudah bermodel, semua script misi; gerbang & meriam Pinewatch belum bisa dipakai. Gambar `References/Images` tidak bisa dibuka (izin), jadi hanya catatannya yang dipakai.

## 2026-12-27 — Chained Island Rev 2: Benteng Redtide, Pinus Signal Cove, & Dua Wujud Havenbrook
- **Tipe:** denah + Config + kode kecil, tanpa model & quest (baru: `World/IslandDress`, `Plans/Havenbrook{Ruin,Rebuilt}Plan`; diubah: `IslandLayout`, `PropFactory`, `DevService`, `DevPanelController`, `IslandPlansConfig`, ketiga `tools/island_*.py` & Plan-nya).
- **Keputusan user:** palem hanya di pulau 2; Vulkanik tidak dipakai; pulau 3 = satu benteng besar berdermaga dengan menara yang menembak terus dan hanya bisa dihancurkan meriam; pulau 2 punya wujud rusak & dibangun lagi beserta NPC warga.
- **Isi:** Redtide Hold jadi benteng 4 menara (halaman, aula, 2 sayap, teras). Signal Cove bertema Pine Forest. Havenbrook berganti wujud saat Beacon menyala; panel DEV `Ruined / Rebuilt`. Rincian: [[Distress_Signal]] 2.4, 3.5, 3.6.
- **Redtide Hold rev 3 (user: bertingkat, menara lebih tinggi):** tiga lantai (Y 4 / 18 / 34), menara naik dari ±45 ke ±66, 30 lentera menyala (`IslandPlansConfig.Lantern`, balok `Lantern`).
- **Redtide Hold rev 4 (sketsa tinggi dari user):** kastel enam lantai + teras (Y 122) + menara utama, panji ±Y 190; menara meriam ±Y 102; 33 musuh. AI darat: `CeilingHeight` 80 → 180 (musuh dulu mengabaikan pemain di lantai tinggi) & `IslandPlansConfig.SightHeight` (tidak melihat menembus lantai).
- **Redtide Hold rev 5 (user: rev 4 terlalu berulang; memilih konsep B dari 3):** dua menara beda tinggi, jurang, tiga jembatan bersilang, aula panjang beratap pelana, delapan menara kecil. Teras & Beacon di atap menara timur, hanya lewat `Sky Bridge`. Diuji di mode Edit: semua titik di dalam benteng terjangkau; gerbang tertutup = rapat. **Belum diuji di Play.**
- **Teruji (Play 1 pemain, PC):** 60 fps; semua titik Redtide Hold (100, semua lantai) & Signal Cove (30) terjangkau; musuh datang & memukul di tiap lantai 2–6 & teras; 22 warga = 5 NPC; kalah = tetap rusak walau Beacon menyala. Pemeriksa denah: pintu tertutup = benteng tidak bisa dimasuki.
- **Belum:** penilaian user, Save Place, HP, 2+ pemain, semua script (`SC-20`–`SC-27`); menara belum menembak.

## 2026-12-27 — Chained Island `DistressSignal`: Spesifikasi & Layout Polos Tiga Pulau
- **Tipe:** desain + denah + Config + pembuat peta, tanpa model & script quest (baru: [[Distress_Signal]], `Plans/{SignalCove,Havenbrook,RedtideHold}Plan`, `tools/island_{signal_cove,havenbrook,redtide_hold}.py`; diubah: `MapGenerator`, `WorldConfig`, `IslandPlansConfig`, `IslandContentConfig`, `IslandLayoutsConfig`, `IslandCatalog`, `Server/Design`, `island_big.py`).
- **Keputusan user:** satu cerita dulu, menggantikan `LostConvoy`; layer 2 / 3 / 4 (pulau ketiga hanya Hard ke atas); musuh Raiders; warga hanya angka dari darah 2 lapis tembok; balai desa hancur = kalah, tetapi Beacon tetap harus direbut.
- **Pembuat peta:** tiap pulau cerita punya `Layer` tetap. Tiga cerita lama & titik isinya dihapus dari Config.
- **Teruji:** 1.200 peta (4 mode × 300 seed) benar; semua titik terjangkau mesin jalur Roblox; tembok luar, tembok dalam, dan pagar markas rapat saat gerbang tertutup; layout sudah di-`push` ke `Workspace.Design`.
- **Teruji (Play 1 pemain, PC, mode Easy):** 60 fps di ketiga pulau showcase; Signal Cove & Havenbrook muncul di peta (layer 2 & 3) lengkap dengan isinya; Raiders di ketiga pulau mengejar.
- **Fix:** batang balok (`TreeTrunk`) disembunyikan di layout polos yang pohonnya sudah bermodel (`IslandLayout.trunksDrawn`); sebelumnya batang pohon terlihat dobel.
- **Belum:** penilaian user, Save Place, Redtide Hold di peta mode Hard (baru lewat pembuat peta), HP, 2+ pemain, semua script (`SC-20`–`SC-27`).

## 2026-12-27 — Layout Polos Pinewatch Fort (Tipe 3)
- **Tipe:** denah + Config, tanpa model & misi (baru: `Plans/PinewatchFortPlan`, `tools/island_pinewatch_fort.py`; diubah: `island_big.py`, `IslandPlansConfig`, `WorldConfig`, `IslandContentConfig`, `ShowcaseService`, `Server/Design`).
- **Isi:** benteng bertingkat 740 × 636, 4 menara meriam, 3 baterai, halaman Beacon bergerbang, pantai duel Bone Warden, 35 musuh Skeleton, 4 Man o' War diam untuk menilai jarak. Rincian: [[World_and_Enemies]] 2.
- **Teruji (Play 1 pemain, PC):** 60 fps; semua titik isi terjangkau musuh; musuh halaman selatan mengejar.
- **Belum:** penilaian user, Save Place, HP, 2+ pemain, semua script misi (menara & kapal menembak, meriam rebutan, hitung mundur, kapal kandas).

## 2026-12-27 — Layout Polos Floodgate Valley (Tipe 3) & Konsep Pinewatch Fort
- **Tipe:** denah + Config + script pintu air, tanpa model (baru: `Plans/FloodgateValleyPlan`, `FloodgatesConfig`, `Server/World/Floodgates`, `tools/{island_big,island_floodgate_valley}.py`; diubah: `IslandPlansConfig`, `WorldConfig`, `IslandContentConfig`, `ShowcaseService`, `Server/Design`).
- **Permintaan user:** Floodgate Valley langsung dibuat greybox berukuran 740 × 636; ide baterai meriam diubah jadi benteng Skeleton. Rincian keduanya: [[World_and_Enemies]] 2.
- **Isi:** desa terendam di tengah lembah, 2 pintu air besar, 2 pintu kecil, alun-alun Beacon, 35 musuh Drowned. Hanya di showcase.
- **Teruji (Play 1 pemain, PC):** 60 fps; pintu besar lalu pintu kecil mengeringkan air di sisi barat dan timur; pemain tercebur kembali ke bibir; semua titik isi terjangkau musuh.
- **Belum:** penilaian user, Save Place, HP, 2+ pemain, misi & UI, guard, Beacon terkunci.

## 2026-12-27 — Timberfall Chute Diperkecil & Bermodel di Main Game (Rev 1)
- **Tipe:** denah ulang + model 3D + Config (baru: `Island{,Foot}TimberfallChute.{blend,glb}`, `RedwoodForest.{blend,glb}`, `Plans/TimberfallChute{Bulge,Coast}`, `source/{island_extra_TimberfallChute,redwood_forest,redwood_forest_tex}.py`; diubah: `TimberfallChutePlan`, `IslandPlansConfig`, `WorldConfig`, `Server/Design`, `generators/{Island,ThemePlants,IslandFootHollow}.luau`, `source/{island_model,island_foot_hollow,body_check,see_through,zfight}.py`). ID aset: [[Asset_Pipeline]].
- **Permintaan user:** 1480 × 1272 kebesaran → **740 × 636** (4x luas Tipe 2), langsung dimodelkan tanpa menunggu persetujuan layout.
- **Isi:** 854 balok; 17 redwood raksasa, 28 tinggi, 34 muda; 3 menara derek, sangkar Beacon, 3 gerbang barikade, penggergajian & rumah Bram, menara Mira, lapak di tunggul raksasa, batang berongga, 4 kabel. 184.964 segitiga / 199 mesh. Muat di sel peta, `HexRadius` tetap 960.
- **Teruji (Blender):** 0 permukaan bertumpuk, pemeriksa lubang lolos. **Teruji (Play 1 pemain, PC):** 60 fps dari 4 sudut, 35 musuh, jalur musuh dari pantai utara sampai ke pedagang, papan peta, 8 titik X, pasak terakhir, dan peti legendary.
- **Sisa:** `body_check` 804 kelompok sentuhan & 473 kaki terbenam dari 630 ribu titik pijak (umumnya 1–2 stud, terdalam di celah tebing); Beacon terlihat dari 9 dari 12 arah laut; atap Bram & menara Mira tidak terjangkau musuh (disengaja). **Belum:** penilaian user, Save Place, HP, kapal bersandar, semua script quest (barikade & pasak masih bisa ditembus, jadi hanya di showcase).

## 2026-12-27 — Layout Polos Timberfall Chute (Tipe 3 Pertama)
- **Tipe:** denah + Config + kode kecil, tanpa model (baru: `Plans/TimberfallChutePlan`, `tools/island_timberfall_chute.py`, [[Ref_World_Redwood_Doghole]]; diubah: `IslandPlansConfig`, `WorldConfig`, `IslandContentConfig`, `ShowcaseService`, `Server/Design`, `Shared/Design/{PlanRead,PlanDiff}`, `PlanBlocks`, `IslandCatalog`, `tools/{island_kit,design_plan,plan_shot}.py`).
- **Keputusan user:** 1480 × 1272; tanpa kayu meluncur & tanpa tabrakan ke kapten; sangkar roboh lewat pasak terakhir; 35 musuh; redwood besar sekali. Rincian: [[World_and_Enemies]] 2.
- **Isi:** dataran bawah berhutan → 3 gerbang tebing → dataran tengah (26) dengan 3 menara derek → lapangan puncak (60). 1.402 balok, 152 redwood (terbesar 34 × 320 stud).
- **Hanya di showcase:** belum muat di sel peta (`HexRadius` 960 → ±1.250 sebelum diundi).
- **Alat:** balok Plan boleh miring lewat `Pitch` (hanya kabel); lebar laut showcase mengikuti ukuran pulau; Plan > 1.000 balok ditulis satu baris per balok karena batas skrip Studio 200 ribu huruf (sekarang 190 ribu).
- **Teruji (Play 1 pemain, PC, 60 fps):** 35 musuh muncul; semua titik isi & lantai yang disampel terjangkau tanpa lompat; musuh mengejar di puncak, gerbang utara, dan menara selatan. Pemeriksa denah: selama barikade tertutup, dataran tengah tidak bisa dicapai dari pantai. **Belum:** penilaian user, Save Place, HP, kapal bersandar, semua script quest (barikade & pasak masih bisa ditembus).

## 2026-12-27 — Pohon Semua Pulau & Fortress Beragam 1x–2,3x
- **Fortress (menyusul, permintaan user):** 24 pohon di luar tembok, 6 di antaranya > 2x, 9 digeser; batangnya sekarang berkolisi setinggi 9 stud (balok `TreeTrunk` / `SmallPalmTrunk` di `FortressPlan`, `Tones` & `Core.Hidden` di `FortressLayoutConfig`). Alatnya menjaga jalur gerbang, jalan di atas tembok, dan pandangan meriam. Teruji (Play 1 pemain, PC, 60 fps): 0 garis tembak dari 6 titik meriam tertahan batang; dari pantai ke ketiga gerbang luar bisa dijalani musuh. Laut dari menara meriam lebih terbuka daripada sebelumnya (tajuk naik di atas garis tembak). **Belum:** wave sungguhan, HP.
- **Tipe:** letak & ukuran tanaman + kolisi (baru: `tools/tree_sizes.py`; diubah: 13 `Plans/*Plan`). Mesh pulau tidak berubah.
- **Permintaan user:** pohon jauh lebih besar, maksimal 2,3x ukuran lama, sebagian tetap kecil, berlaku untuk semua pulau, tabrakannya dibereskan. Pohon contoh user di Sailor's Rest (1,53x) dipertahankan.
- **Isi:** ±20% pohon 1–1,25x, sisanya merata sampai ±30% di 2,05–2,3x. 75 pohon digeser (paling jauh 10 stud) supaya muat. Palem Abandoned Harbor & Corsair's Hollow sekarang berkolisi. Tidak diubah: versi lama (`*OldPlan`), dan 3 palem raksasa Three Palms (menyatu dengan mesh pulau, sudah ±45 stud).
- **Teruji (mesh asli):** 0 batang saling tembus; tajuk paling banyak 19% masuk ke tetangganya. **Teruji (Play 1 pemain, PC):** semua batang berkolisi, semua titik isi terjangkau musuh kecuali `G01` Raider Outpost & `T08` Abandoned Harbor (sudah begitu sebelumnya), 60 fps di Smuggler's Den. **Sisa:** Beacon terlihat dari lebih sedikit arah laut (dari 12): Raider Outpost 9 → 7, Lighthouse Point 7 → 5, Verdant Gorge jadi 8 (sebelumnya minimal 10). **Belum:** penilaian user, Save Place, HP.

## 2026-12-27 — Sailor's Rest & Smuggler's Den Bermodel & Terpasang di Main Game (Rev 1)
- **Tipe:** model 3D + Config + kode kecil, menunggu penilaian user (baru: `Island{SailorsRest,SmugglersDen}.{blend,glb}`, `Plans/{SailorsRest,SmugglersDen}Bulge`, `source/{island_extra_SailorsRest,island_extra_SmugglersDen,sailors_bow,mason_kit}.py`; diubah: `generators/Island.luau`, `IslandPlansConfig`, `IslandLayout`, `SailorsRestPlan`, `body_check.py`). ID aset: [[Asset_Pipeline]].
- **Isi:** 99.887 segitiga / 175 mesh dan 125.182 / 181. Tugu Sailor's Rest dibuat ulang jadi haluan kapal tegak.
- **Sailor's Rest rev 2 (revisi user):** makam 29 → 116, semua nisan jadi batu alam bergores garis (jangkar, kemudi, patung dihapus). 111.285 segitiga / 147 mesh. Makam disebar otomatis di `tools/island_sailors_rest.py`, menjauh dari jalan & titik isi, minimal 100. Teruji di Play: depan ke-116 makam & semua titik terjangkau musuh, 60 fps di PC.
- **Sailor's Rest rev 3 (revisi user):** haluan kapal raksasa dihapus; bekasnya jadi arena kapten yang dilingkari makam + satu nisan besar. 115 makam, 103.718 segitiga / 133 mesh.
- **Smuggler's Den rev 2 (revisi user: "lembah ditinggikan"):** tebing ngarai & kapal jembatan naik 7 stud, teras tengah 3,5; teras luar dilebarkan supaya tanjakannya muat; satu rak perahu hiasan dihapus. 141.074 segitiga / 183 mesh. Pemeriksa baru `perched()` (benda berdiri di lereng). Teruji di Play: 68 titik terjangkau, jembatan bisa diseberangi, 60 fps di PC. `body_check` 540 sentuhan & 322 kaki terbenam, lebih banyak dari rev 1 (400 & 206), terutama di lereng luar.
- **Perbaikan sesudah dipasang:** (1) penghalang tak terlihat menutup tepi selatan puncak Sailor's Rest, sekarang hanya setinggi bibir tebing (`NoStand.Flush`); (2) celah batu Smuggler's Den tempat badan masuk ke tebing ditutup.
- **Teruji (Blender):** 0 permukaan bertumpuk, pemeriksa lubang lolos. **Teruji (Play 1 pemain, PC, 60 fps):** semua titik terjangkau & pas dengan lantai (66 & 67), turun dari puncak ke selatan. **Sisa:** `body_check` Smuggler's Den 400 sentuhan & 206 kaki terbenam (umumnya 1–2 stud). **Belum:** Save Place, HP, kapal bersandar, 2+ pemain, misi & side quest.

## 2026-12-27 — Layout Polos Sailor's Rest & Smuggler's Den Terpasang di Main Game
- **Tipe:** denah + Config, tanpa model (baru: `Plans/{SailorsRest,SmugglersDen}Plan`, `tools/{island_sailors_rest,island_smugglers_den,plan_shot}.py`; diubah: `IslandPlansConfig`, `WorldConfig`, `IslandContentConfig`, `Server/Design`).
- **Keputusan user:** kedua ide disetujui & dikerjakan paralel; atmosfer gelap mencekam Sailor's Rest dicatat sebagai pilihan nanti. Rincian: [[World_and_Enemies]] 2.
- **Undian peta:** keduanya ikut diundi (jumlah musuh masih bawaan Tipe 2). Greybox lama `T2_Ruins` dikeluarkan; layoutnya tetap ada karena dipakai `C1_LastBearing`.
- **Teruji (Play 1 pemain, Easy):** semua titik terjangkau tanpa lompat (67 & 68); musuh mengejar & memukul di kedua pulau, termasuk naik dari dasar ngarai ke langkan; Smuggler's Den muncul di peta asli. **Belum:** Save Place, HP, kapal bersandar, Sailor's Rest di peta asli, 2+ pemain, misi & side quest (belum ada kodenya).

## 2026-12-27 — Showcase Studio Lengkap per Tier & Panel DEV Bisa Dilipat
- **Tipe:** alat Studio + panel DEV (baru: `game/Replicated/IslandCatalog`; diubah: `Server/Design`, `DevPanelController`, `ShowcaseService`, `WorldLabel`, `WorldConfig`, `Plans/AbandonedHarborPlan`, `tools/island_abandoned_harbor.py`).
- **Permintaan user:** semua pulau bisa dilihat tanpa Play; bagian panel DEV bisa ditutup; tier pulau terbaca & terpisah.
- **Showcase (`Workspace.Design`, mode Edit):** ditambah Raider Outpost, Abandoned Harbor, dan Corsair's Hollow. Papan nama besar bertuliskan tier. Versi lama Shipbreaker & Lighthouse hanya di panel DEV.
- **Panel DEV:** tiap bagian dibuka / ditutup lewat judulnya, awalnya tertutup, ada `Close All`. Island Showcase dibagi `TIER 1`, `TIER 2`, `TIER 3 (reference only)`, `OLD VERSIONS`; Enemies dibagi per spesies.
- **Perbaikan data:** 2 balok `ShipRail` Abandoned Harbor bertinggi negatif dihapus (lempengan 0,001 stud, terbaca sebagai geseran user sehingga modelnya akan diganti layout polos), generatornya ikut diperbaiki.
- **Teruji:** `pull` 12 layout = 0 selisih; Play 1 pemain: buka/tutup, `Close All`, dan datang ke 4 pulau showcase (tiap kelompok satu). **Belum:** Save Place oleh user, HP & gamepad.

## 2026-12-26 — Abandoned Harbor Bermodel, Dipangkas, & Terpasang di Main Game (Rev 1)
- **Tipe:** denah + model 3D + Config, menunggu penilaian user (baru: `IslandAbandonedHarbor.{blend,glb}`, `IslandFootAbandonedHarbor.{blend,glb}`, `Plans/AbandonedHarbor{Plan,Coast}`, `tools/island_abandoned_harbor.py`, `source/{harbor_ship_rooms,harbor_kit,harbor_flagship,harbor_docks,island_extra_AbandonedHarbor,znudge,bury}.py`; diubah: `source/{zfight,see_through,island_model,island_foot_hollow,drowned_ship_kit}.py`, `generators/{Island,IslandFootHollow}.luau`, `IslandPlansConfig`, `WorldConfig`, `IslandContentConfig`, `IslandLayoutsConfig`, `IslandSpots`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** langsung dimodelkan tanpa greybox; monolith tetap tujuan utama; 1 guard; side quest kapal d4 Drowned yang opsional; pangkas lalu pasang. Rincian: [[World_and_Enemies]] 2.
- **Pemangkasan dibatalkan (user, 2026-12-27: "kembalikan ke versi awal yang belum di pangkas"):** kembali ke **223 ribu segitiga** (129 mesh, batas unggah Roblox 200), kolisi terbaru dipertahankan & diukur ulang. Celah tipis lantai kabin ke dinding buritan ditutup lis. Teruji di Play: 77 dari 79 titik terjangkau. **Di atas target 100 ribu; belum diukur di HP.** Tanamannya hanya beberapa palem (pulau Tipe 2 lain 83–97 ribu + 144–424 ribu tanaman).
- **Perbaikan kolisi (temuan user: kaki tenggelam di palka, badan masuk kemudi):** lantai kapal sampai ke lambung, dinding dalam dua tingkat, baji tangga setinggi anak tangganya, pagar tangga & panggung, dan 139 balok `Prop` yang diukur dari mesh tiap benda (peti, meriam, kemudi, meja, tiang). Tiga puing yang menutupi tangga air digeser; 6 titik isi yang berada di dalam benda dipindah. Pemeriksa baru `body_check.py`: tempat badan menembus 273 → 68, tenggelam 186 → 7 (sebagian angka awal alarm palsu; sisanya tempat kecil). **Teruji di Play:** badan berdiri di lantai palka & tertahan kemudi; 77 dari 79 titik punya jalur untuk musuh (kotak tiang di depan pintu kabin dirampingkan karena menyumbat musuh).
- **Kolisi pulau lain diperiksa (permintaan user):** Tipe 1, Raider Outpost, Shipbreaker Yard, Lighthouse Point. Batu yang menonjol melewati kolisinya ditutup balok `Bulge` tak terlihat (Shipbreaker 51, Lighthouse 27 + 9 di kaki mercusuar, Mossy Hollow 11, Misty Pines 6, Three Palms 2, Verdant Gorge 2, Old Campsite 1). Amber Meadow & Raider Outpost tidak perlu diubah. Balok itu tidak menutup jalur musuh mana pun (dites dengan & tanpa). Sisa: tempat sedalam ±2 stud di beberapa tebing Shipbreaker & Lighthouse. Corsair's Hollow (referensi) diperiksa, tidak diperbaiki.
- **Aturan baru:** pohon buah tidak muncul di lantai buatan (`IslandContentConfig.BuiltFloors`). `C2_SalvageCamp` (masih greybox) tetap memakai titik lama. `zfight.py` mengabaikan tumpukan < 0,15 stud persegi pada dua muka yang berbagi titik (`SEAM`).
- **Teruji (Blender):** 0 permukaan bertumpuk, pemeriksa lubang lolos. **Teruji (Play 1 pemain, Easy):** showcase & peta sungguhan; semua titik musuh, kabin, loot kapal, guard, tool, & X terjangkau dari monolith (3 titik container tidak diberi jalur oleh alat uji; dugaan: tertutup container-nya sendiri); 2 Drowned mengejar dari alun-alun sampai ke dalam palka. **Belum:** HP, 2+ pemain, bersandar dengan kapal, script monolith/guard/side quest, 29 musuh. `drowned_ship_kit.py` berubah kecil; kapal Drowned yang terpasang belum diekspor ulang.

## 2026-12-26 — Kapal Pirate d1–d4 Bermodel & Terpasang di Main Game (Rev 3)
- **Tipe:** model 3D + Config + kode kecil (baru: `PirateShip_d1..d4.{blend,glb}`, `source/pirate_ship{,_kit,_tex}.py`, `source/enemy_ship_tex_kit.py`, `textures_pirate_ship/`; diubah: `EnemiesConfig`, `EnemyFactory`, `generators/EnemyShips.luau`, `source/{skeleton_ship_kit,drowned_ship_kit,drowned_ship_tex,enemy_ship_finish,enemy_ship_preview}.py`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** sketsa disetujui; gagah & seram tanpa kemewahan; **tanpa meriam di kepala haluan**. Rincian: [[World_and_Enemies]] 4.3.
- **Rev 2 (user: "hullnya biasa aja", tanpa besi atau bahan lain):** pelat besi & pancang d4 serta kulit berpaku & mata kapak d2 dilepas; d2 berhaluan kayu seperti d1. Cek ulang: 0 permukaan bertumpuk, d2 & d4 mengapung dan tampil benar di Play.
- **Rev 3 (user: "polos aja", jangan seperti habis perang, "cukup kayu merah", banteng di d3 juga):** lambung kayu merah; semua tambalan, jangkar, kait, papan penyeberangan, sobekan & jelaga layar, sayap, dan bendera rampasan dibuang; d3 berkepala banteng. Cek ulang: 0 permukaan bertumpuk, keempatnya tampil benar di Play. **Disetujui user.**
- **Isi *(AI)*:** 16,3 / 21,3 / 29,2 / 35,1 ribu segitiga; HP & meriam sama dengan faksi lain, tetapi paling cepat dan menembak dari jarak terjauh. Brigantine muncul mulai Layer 3, Galleon Layer 4, Man o' War hanya lewat panel DEV. `PirateSloop` & `RaiderSloop` greybox diganti model; `RaiderSloop` meminjam cetakan lewat bidang Config baru `Model`, damage 1 × 35 → 2 × 18.
- **Teruji (Blender):** 0 permukaan bertumpuk; pemeriksa lubang lolos; 8 kapal Skeleton & Drowned keluar identik byte demi byte. **Teruji (Play 1 pemain, Easy):** keempatnya mengapung, mengejar sesuai kecepatan Config, dan tenggelam bersih; salvo Brigantine + Galleon menurunkan HP kapal pemain 1.192 → 302 dalam ±40 detik; Raider Sloop muncul bermodel. **Belum:** wave penuh, Layer 4 di laut, pertempuran dengan meriam pemain, HP, 2+ pemain.

## 2026-12-26 — Kapal Drowned d1–d4 Bermodel & Terpasang di Main Game (Rev 1)
- **Tipe:** model 3D + Config (baru: `DrownedShip_d1..d4.{blend,glb}`, `source/drowned_ship{,_kit,_tex}.py`, `source/enemy_ship_finish.py`, `textures_drowned_ship/`; diubah: `EnemiesConfig`, `generators/EnemyShips.luau`, `source/{enemy_ship_luau,skeleton_ship,skeleton_ship_kit}.py`; ganti nama: `skeleton_ship_preview.py` → `enemy_ship_preview.py`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** sketsa & model rev 1 disetujui, dipasang. Rincian: [[World_and_Enemies]] 4.3.
- **Isi *(AI)*:** 19,6 / 29,0 / 35,1 / 45,7 ribu segitiga, ukuran, HP, & jumlah meriam sama dengan Skeleton; sedikit lebih cepat, menembak dari jarak menengah. Muncul di Layer 2–4 bersama Skeleton (d3 mulai Layer 4, d4 hanya lewat panel DEV).
- **Teruji (Blender):** 0 permukaan bertumpuk; pemeriksa lubang lolos; keempat kapal Skeleton keluar identik byte demi byte setelah kit dibagi. **Sisa:** celah sempit di pagar buritan d4, juga ada di Skeleton d4 ([[System_Notes]] 7.1). **Teruji (Play 1 pemain, Easy):** keempatnya mengapung, mengejar, dan tenggelam; 54 dari 56 peluru salvo mengenai kapal pemain; Layer 2–3 terisi d1 & d2. **Belum:** kemunculan di Layer 4 (Easy hanya 3 layer), pertempuran dengan meriam pemain, HP, 2+ pemain.

## 2026-12-26 — Kapal Skeleton d1–d4 Terpasang di Main Game
- **Tipe:** model 3D + kode (baru: `SkeletonShip_d1..d4.{blend,glb}`, `source/skeleton_ship{,_kit,_shape,_tex}.py`, `source/enemy_ship_luau.py`, `generators/EnemyShips.luau`; diubah: `EnemiesConfig`, `CombatConfig`, `EnemyFactory`, `ShipBrain`, `EnemyShipService`, `DevService`, `DevPanelController`, `CombatFeedbackController`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** tingkat = jumlah tiang; kepala haluan hanya d3–d4, separuh terbenam di haluan; satu jendela besar di buritan; inti kabut d3 redup, d4 besar; dipasang ke game untuk dicoba.
- **Rev 2 (user: "kurus banget, ga realistis"):** lambung ±45% lebih lebar (14 / 20 / 26 / 34 stud), haluan tumpul membulat, perut penuh, layar 28–42% lebih lebar, kepala haluan diperbesar dan tidak lagi menembus geladak; bar HP kapal tidak tertutup layarnya. Cek ulang: 0 permukaan bertumpuk, peluru keluar tepat dari moncong.
- **Rev 3 (user: "lebih panjang lagi"):** panjang 38 / 54 / 73 / 95 stud (±2,7 : 1), lebar tetap; d1 dapat layar samping belakang, d2 layar antar tiang; `ExtraClearance` dinaikkan. **Diterima user; ukuran ini jadi standar ketiga faksi** ([[World_and_Enemies]] 4.3).
- **Isi *(AI)*:** 300 / 600 / 1.000 / 1.600 HP, salvo 2 / 3 / 5 / 7 peluru per sisi dari moncong meriam di model. Muncul: Layer 2 Sloop (Skeleton & Pirate), Layer 3 + Brigantine, Layer 4 Brigantine & Galleon; Man o' War hanya lewat panel DEV. Kapal bertingkat tidak memakai `LayerHealth`. Panel DEV (`F2`) bagian `ENEMY SHIPS`: tombol per kelas.
- **Teruji (Play 1 pemain):** keempatnya muncul, mengapung, dan tenggelam; d1, d3, d4 mengejar & menembak salvo yang mengenai kapal pemain; badan bisa kena raycast peluru; Layer 2–3 terisi kelas yang benar; 60 fps di PC dengan 4 kapal. **Belum:** pertempuran sungguhan dengan meriam pemain, Layer 4 di laut, HP, 2+ pemain.

## 2026-12-25 — Drowned Rev 2 (Gaya Arcane Odyssey) + Fix Tekstur/TexturePack (Skeleton tetap Rev 1)
- **Tipe:** perombakan model 3D + perbaikan tekstur, **disetujui user 2026-12-26** (dirombak: `source/drowned_{tex,kit,d1,d2,d3,d4}.py`, `textures_drowned/`, `generators/EnemyRigs.luau`, `previews/Drowned_models.jpg`). ID aset: [[Asset_Pipeline]].
- **Keputusan user (2026-12-26):** **Drowned rev 2 & Pirate rev 5 disetujui** (gaya blocky *Arcane Odyssey*), sedangkan **Skeleton dikembalikan ke rev 1** (model awal lebih cocok).
- **Isi:** 7 musuh Drowned rev 2 jauh lebih ringan & serasi (**2.396 / 3.252 / 2.606 / 4.344** tris, sebelumnya 9,4–14,9 ribu; 0 z-fight), semua senjata & lampu `_Glow` tetap. 7 musuh Skeleton rev 1 dikembalikan utuh di repo dan `ServerStorage.Assets.Enemies`.
- **Fix tekstur ([[Bugs]] BUG-012):** `EnemyRigs.luau` memakai `ColorMap = nil` (klon `SurfaceAppearance` bawaan `.glb` tanpa mutasi) untuk **Pirate & Drowned** (termasuk menyegarkan 115 `SurfaceAppearance` Pirate) agar bebas baking `TexturePack` asinkron; Skeleton rev 1 tetap memakai atlas teruji `120434242548829` + N/R/M `Kit_d2`. Peringatan `203785492` dipastikan berasal dari plugin Roblox Studio pihak ketiga.
- **Teruji:** `zfight.py` 0 tumpukan; seluruh 21 prefab musuh terpasang di `ServerStorage.Assets.Enemies` Main Game dengan kaki rata (`minY` `0,000–0,016`) dan tekstur utuh. **Belum:** HP, 2+ pemain, animasi & serangan ranged (fase 2 & 3).

## 2026-12-25 — Pirate d1–d4 Bermodel (Rev 5: Gaya Arcane Odyssey)
- **Tipe:** model 3D + Config, menunggu penilaian user (baru/dirombak: `source/pirate_{tex,kit,d1,d2,d3,d4}.py`, `textures_pirate/`; diubah: `EnemiesConfig`, `generators/EnemyRigs.luau`, `source/{enemy_luau,skeleton_kit,drowned_kit}.py` (senjata tangan kiri)). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** senjata d4 = Broadside Lance (meriam putar + bilah tombak). Rev 1–4 ditolak (rev 4 dinilai terlalu prosedural/AI & tidak cocok di Studio: pauldron cincin berlapis, pipa trim di semua tepi, rambut sosis, wajah 3D kaku, tekstur flat polos). **Rev 5 (terpasang):** dirombak total di Blender mengikuti gaya NPC *Arcane Odyssey* — balok R15 Roblox tajam berbevel tipis (tanpa jempol & sepatu kotak besar), **Face Decal 2D** unik per tier di UV kepala, pakaian dasar di tekstur UV 2D, aksesori 3D tajam/faceted (bahu kulit tunggal d2, tanpa zirah bahu d3, epaulette kapten d4, topi miring, rambut & jenggot faceted). Rincian: [[World_and_Enemies]] 4.2.
- **Isi:** 7 musuh (4 melee, 3 ranged), badan jauh lebih ringan: **2.538 / 3.582 / 4.380 / 6.874 segitiga** (sebelumnya 10,7–19,8 ribu). ID `Pirate` & `Marauder` tetap, jadi pulau yang sudah memakainya otomatis memakai rev 5. Angka `Corsair` & `BroadsideCaptain` *(AI)*.
- **Teruji:** `zfight.py` 0 tumpukan di semua 4 tier; ketujuhnya terakit di `ServerStorage.Assets.Enemies` Main Game (kaki rata `minY` 0,007–0,012). **Belum:** penilaian user di Play (user sedang mengetes sendiri), HP, 2+ pemain, performa di pulau. Ranged belum menembak, semuanya diam posenya (fase 2 & 3).

## 2026-12-25 — Drowned d1–d4 Bermodel
- **Tipe:** model 3D + Config, menunggu penilaian user (baru: `source/drowned_{sketch,kit,tex,d1,d2,d3,d4}.py`, `textures_drowned/`; diubah: `EnemiesConfig`, `skeleton_{kit,tex}.py` (kini bisa dipakai spesies lain); ganti nama: `skeleton_luau.py` → `enemy_luau.py`, `generators/Skeletons.luau` → `EnemyRigs.luau`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** baju selam & zirah bulky d3 ditolak (jadi pemburu palung bertudung), senjata d4 = pedang moncong hiu gergaji, satu agen per tingkat secara paralel. Rincian: [[World_and_Enemies]] 4.2.
- **Isi:** 7 musuh (4 melee, 3 ranged): badan 9.398 / 11.960 / 10.966 / 14.872 segitiga. `Drowned` & `BarnacledDrowned` di pulau otomatis memakai model baru; angka `BarnacledDrowned` disesuaikan dengan palu dua tangan (jarak 5 → 7, ancang-ancang 0,65 → 0,75, jeda 1,7 → 1,9) *(AI)*.
- **Teruji (Play 1 pemain):** ketujuhnya muncul, mengejar, menyerang, dan bisa dimatikan; kaki pas di lantai; 0 permukaan bertumpuk. **Belum:** warna akhir (sudah diredam) dilihat di game, HP, 2+ pemain, performa di pulau. Ranged belum melempar, semuanya diam posenya (fase 2 & 3). Sisa kecil: lengan kiri d2 sedikit menembus papan dada saat memegang palu.
- **Ditemukan:** musuh naik ke kantong loot ([[Bugs]] BUG-013).

## 2026-12-25 — Skeleton d1–d4 Bermodel + Enemy Gallery
- **Tipe:** model 3D + kode, **model disetujui user 2026-12-25** (baru: `source/skeleton_{kit,tex,d1,d2,d3,d4,luau}.py`, `textures_skeleton/`, `generators/Skeletons.luau`, `EnemyGalleryService`; diubah: `EnemiesConfig`, `EnemyFactory`, `LandBrain`, `EnemyService`, `EnemyController`, `DevService`, `DevPanelController`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** d3 = Fog Captain dari gambar user (6,5 stud), d2 halberd, d4 claymore menyala dua tangan, rig R15, 3 fase (ini fase 1). Rincian: [[World_and_Enemies]] 4.2.
- **Isi:** 7 musuh (4 melee, 3 ranged), badan 5.734 / 5.976 / 7.492 / 9.972 segitiga. Panel DEV (`F2`) bagian `ENEMIES`: tombol spawn per tingkat dan `Enemy Gallery` (semua musuh jadi patung berlabel + pembanding setinggi pemain + lapangan uji).
- **Teruji (Play 1 pemain):** ketujuhnya muncul, berdiri pas di tanah, mengejar, memberi aba-aba, dan bisa dimatikan; 0 permukaan bertumpuk. **Belum:** HP, 2+ pemain, di pulau. Ranged belum menembak dan semuanya masih diam posenya (fase 2 & 3).

## 2026-12-25 — Shipbreaker Yard & Lighthouse Point Rev 3 (Teknik Denah Rumit)
- **Tipe:** revisi denah + model 3D, menunggu penilaian user (baru: `source/cliff_kit.py`, `tools/island_floors.py`, `Plans/{ShipbreakerYard,LighthousePoint}OldPlan`; diubah: kedua Plan, skrip denah & `island_extra_*`-nya, `IslandPlansConfig` (`CliffFrom`, `Core.Cliff`), `PlanCore`, `IslandLayout`, `WorldConfig`, `IslandContentConfig`, `island_kit.py`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** dua pulau Tipe 2 direvisi dengan teknik Corsair's Hollow, performa diutamakan; dikerjakan dua agen paralel.
- **Isi *(AI)*:** Shipbreaker Yard = tiga bukit batu (15,4–16,8 stud) menutupi galangan, musuh kabut keluar dari selanya. Lighthouse Point = puncak 12,6 → 24 stud, tebing, dan lorong berlentera di bawah bukit sebagai jalan kedua pembawa api (±315 stud, lewat puncak ±450). Titik yang berubah tinggi: [[Island_Quests]] 5.1.
- **Beban:** 83.379 → 83.090 dan 86.297 → 86.170 segitiga; total dengan tanaman Lighthouse Point 412 → 245 ribu setelah **pohon birch ringan dipasang (disetujui user 2026-12-25**, ±separuh segitiga, `previews/BirchTreesLight_compare.jpg`); Amber Meadow ikut memakainya.
- **Pembanding:** versi lama ada di showcase sebagai `... (old)`; gambar: `previews/Island*_compare.jpg`. Hapus Plan, entri `_Old`, dan modelnya setelah user memilih.
- **Bug fix:** peti C16 Shipbreaker Yard muncul di atas tumpukan kayu; garis inti pucat di bawah bibir rumput tebing (juga Corsair's Hollow).
- **Teruji (Play 1 pemain):** sapuan jalur AI per 5 stud di kedua pulau (sisa hanya atap, tiang Beacon, batang pohon, dan dua titik lereng curam); musuh mengejar menembus lorong, naik ke puncak, Lookout Hill, dan Gull Rock; 0 permukaan bertumpuk; 60 FPS di PC. **Belum:** HP, 2+ pemain, misi, kapal bersandar. Tekstur Birch yang putih diperbaiki ([[Bugs]] BUG-012).

## 2026-12-24 — Corsair's Hollow: Pulau Berlaguna Pertama
- **Tipe:** denah + model 3D + fondasi kode, menunggu penilaian user (baru: `Plans/CorsairsHollowPlan`, `Plans/CorsairsHollowCoast`, `tools/island_corsairs_hollow.py`, `source/island_extra_CorsairsHollow.py`, `source/island_foot_hollow.py`, `generators/IslandFootHollow.luau`; diubah: `IslandPlansConfig` (`Hollow`, `Coasts`), `WorldConfig`, `IslandContentConfig`, `IslandLayout`, `Seabed`, `WorldService`, `ShowcaseService`, `LandBrain`, `ShoreFoam`, `island_model.py`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** meniru rasa Thieves' Haven dengan gaya pulau kita, langsung dimodelkan. "Tanpa depan & belakang" = tidak boleh terasa ada sisi yang benar untuk didatangi; laguna boleh ([[Island_SOP]] 1 & 2.4).
- **Isi *(AI)*:** 540 × 520, tiga daratan melingkari laguna, 3 celah kapal (satu terbuka, dua di bawah lengkungan), pantai dalam beratap batu dengan kapal setengah jadi & derek, air terjun, ngarai, lorong, Beacon di puncak utara. 82.693 segitiga + dasar laut 18 ribu.
- **Rev 3 (user, hari yang sama):** pulau ini hanya referensi, jadi dikeluarkan dari undian (`WorldConfig.Map.References`, showcase saja). Tanjakannya membaur jadi bukit berundak: `flank()` & `shrub()` di `island_kit.py`, `mound()` & `settle()` di `natural_slope.py`, balok `Flank`; berlaku untuk pulau berikutnya ([[Island_SOP]] 2.2). Kini 104.248 segitiga.
- **Teruji (Play 1 pemain, peta asli):** kapal masuk laguna lewat ketiga celah tanpa kandas; 69 titik isi terjangkau musuh sampai Beacon; musuh mengejar lewat lorong dan tidak menyerang pemain di dek; 0 permukaan bertumpuk. **Belum:** HP, 2+ pemain, sapuan jalur seluruh permukaan, misi, jumlah musuh, kapal pemain yang lebih besar. Pasir landai sudah tampil krem. Rev 3: 281 dari 285 titik uji (termasuk lereng bukit) terjangkau musuh, sisanya titik di dalam dinding; karakter naik lewat sisi bukit tanpa macet.

## 2026-12-24 — Lighthouse Point (Pulau Tipe 2, Flame Carrier) + Spesifikasi Quest 3 Pulau
- **Tipe:** model 3D + denah, menunggu penilaian user (baru: `Plans/LighthousePointPlan`, `tools/island_lighthouse_point.py`, `IslandLighthousePoint`, `source/island_extra_LighthousePoint.py`, `source/camp_kit.py` (kit bangunan yang dipisah dari Raider Outpost); diubah: `IslandPlansConfig`, `IslandContentConfig`, `WorldConfig`, `Design`, `island_model.py` (`EXTRA_SCALE`), `generators/Island.luau` (`FIRES`)). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** pulau berikutnya = Lighthouse Point, langsung dimodelkan tanpa tahap layout polos.
- **Isi *(AI)*:** bukit tiga tingkat, mercusuar tua (lantai bawah bisa dimasuki), pondok penjaga, Fire Shrine berapi, Boathouse, lonceng kabut, Oil House, kebun labu, jalur batu & 6 tiang lentera. Kartu alur & kontrak: [[World_and_Enemies]] 2.
- **Rev 2 (user, hari yang sama):** 2 guard (keduanya lewat quest), monolith pindah ke ujung barat laut (Beacon Point) berseberangan dengan Fire Shrine, lonceng besar di tengah, mercusuar bisa dinaiki lewat tangga putar, Eternal Flame sewarna Beacon (baru: `World/BeaconTint`; diubah: `IslandLayout`, `island_kit.py` (`see`)). Kini 86.297 segitiga. Teruji ulang: 5.432 titik jalur AI, sisa hanya tiang Beacon; pemain naik ke balkon 9 detik tanpa macet; musuh ikut naik tapi pelan (±45 detik). Beacon hanya terlihat dari 7 dari 12 arah laut karena terhalang bukit. Quest "The Silent Bell" usulan agen.
- **Spesifikasi quest (permintaan user):** [[Island_Quests]] baru, sumber tunggal misi & quest Shipbreaker Yard, Raider Outpost, dan Lighthouse Point; rincian dobel di [[World_and_Enemies]] & [[Design_Backlog]] diganti tautan. Titik baru `Places.LighthouseLamp`. Belum ada kodenya.
- **Bug fix:** pohon buah bisa muncul di dalam bangunan (tajuknya menembus dinding pondok; berlaku juga di Raider Outpost). Titik di bawah atap kini hanya Barrel/Crate (`IslandSpots.containerKinds`, `CoveredContainerKinds`).
- **Teruji (Play 1 pemain):** 0 permukaan bertumpuk; sapuan jalur AI per 5 stud (5.442 titik), sisa hanya tiang Beacon; semua titik isi tepat di lantainya & terjangkau; musuh mengejar sampai ke dalam mercusuar & pondok; ±60 FPS di PC; ikut terundi di peta asli. 79.694 segitiga. Raider Outpost dengan kit bersama lolos pemeriksaan, modelnya tidak diunggah ulang. **Belum:** misi, 14 musuh, HP, 2+ pemain, kapal bersandar.

## 2026-12-24 — Pantai Lobby Jadi Pasir + Batu Alam di Fortress
- **Tipe:** revisi model 3D di kedua place, menunggu penilaian user (diubah: `source/island.py`, `source/fortress.py`, `generators/Fortress.luau`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** pantai Lobby masih terbaca marmer, disamakan dengan pantai pulau; enam batu kotak Fortress diganti batu alam.
- **Lobby:** 28 lempeng batu rendah di tepi laut jadi satu hamparan pasir bertingkat (3,2 / 2,7 / 2,0 / 1,0). **Hanya ada di Studio (perlu Save Place):** 28 `Collider_Rock` menjadi `Collider_Sand` dengan tinggi baru, 3 kolisi petak pasir lama dibuang. Dermaga batu, plaza, dan tangga tetap.
- **Susulan (user):** 27 batu kotak Lobby jadi batu alam bertudung rumput (`N()`/`rocks()`); kolisinya tetap kotak. Pipi tangga & plaza tetap, karena bangunan. Model Lobby 11 → 35 ribu segitiga, 60 FPS di PC.
- **Teruji (Play 1 pemain):** Lobby: 0 error skrip, berjalan di pantai timur & barat, tidak ada tanaman melayang. Fortress: 0 permukaan bertumpuk, batunya dilihat di dua sudut. **Belum:** HP, tumpukan lama di model Lobby selain pantai.

## 2026-12-24 — Pantai Fortress Disamakan dengan Pulau Lain
- **Tipe:** revisi denah + model 3D, menunggu penilaian user (baru: `tools/fortress_beach.py`, `source/shore_kit.py`; diubah: `FortressPlan`, `WorldConfig` (`FortressWidth` 172), `ShoreFoam`, `source/fortress.py`, `island_model.py`, `generators/Fortress.luau`). ID aset: [[Asset_Pipeline]].
- **Isi:** 8 balok `BeachSlope`/`BeachCorner` diganti 39 pelat pasir `Shore` (tingkat 0 / -1 / -2), tekstur pasir sama dengan pulau, tepi tanah hutan patah-patah, jalan pasir dari dermaga ke gerbang. Tembok, gerbang, titik bangun, dan penanda lain tetap.
- **Teruji (Play 1 pemain):** naik ke depan gerbang tanpa lompat dari 72 arah; kapal awal tetap di sandarnya, air di bawahnya ≥ 3 stud (batas kandas 1,5); 0 permukaan bertumpuk. **Belum:** kapal berlayar pergi & kembali bersandar, pendaratan musuh, HP.

## 2026-12-24 — Tangga Batu Jadi Undakan Alami di 8 Pulau
- **Tipe:** revisi model 3D, menunggu penilaian user (baru: `source/natural_slope.py`, `slope_fix.py`, `slope_seed.json`; diubah: `island_model.py`, `see_through.py`, `island_extra_{MistyPines,ShipbreakerYard,RaiderOutpost}.py`, 8 model pulau). ID aset: [[Asset_Pipeline]]. Denah & kolisi tidak berubah.
- **Keputusan user:** tangga batu terlihat buatan manusia; lereng halus ditolak karena merusak gaya; jadinya undakan kecil tak rata ([[Island_SOP]] 2.2).
- **Teruji (Play 1 pemain):** jalur AI naik 158 dari 158 tanjakan di 8 pulau; dilihat dekat di 4 pulau; 0 permukaan bertumpuk; 60 FPS di PC (Raider Outpost). **Segitiga naik:** pulau Tipe 1 17–32 ribu, Shipbreaker Yard 83 ribu, Raider Outpost 97 ribu, jadi HP makin wajib dites. **Belum:** HP, Fortress & Lobby (tangganya tidak diubah).

## 2026-12-24 — Raider Outpost Jadi Markas Bangkai Kapal + Titik Melayang Diperbaiki
- **Tipe:** revisi model 3D (menunggu penilaian user) + bug fix ([[Bugs]] BUG-010; diubah: `World/Surface`, `World/IslandSpots`, `IslandLayoutsConfig`, `IslandPlansConfig`, `RaiderOutpostPlan` & skrip denahnya, `island_kit.py`, `island_extra_RaiderOutpost.py`, `generators/Island.luau`).
- **Keputusan user:** tanpa panji/bendera merah & karpet, tanpa kemewahan apa pun di Tipe 2, kain boleh putih kotor. Riset: [[Ref_World_Pirate_Outpost]].
- **Isi *(AI)*:** balai beratap lambung kapal terbalik, pagar tambal sulam (pancang, papan lambung, lubang meriam), atap layar bekas, jangkar di gerbang, 5 meriam menembus pagar, hammock, jaring, roda kemudi, peti laut untuk Gem, bendera hitam polos yang robek. Letak musuh & misi tetap; nama mesh bendera kini `OutpostFlag_Black`.
- **Teruji (Play 1 pemain):** 389 titik isi di 8 pulau: 388 tepat di lantainya; 1 sisanya (`E28`, menempel tiang gubuk) digeser di denah sesudahnya dan lolos `check()`, **letak barunya belum dilihat di Play**. 0 lantai kosong di balai yang terbaca sebagai atap; musuh mengejar ke halaman, pelataran, balai, bengkel; 0 permukaan bertumpuk; 60 FPS di PC. **Belum:** HP, 2+ pemain.
- **Susulan hari yang sama:** atap balai tembus pandang diperbaiki ([[Bugs]] BUG-011; baru: `source/see_through.py`, balok `HallCore`), ujung gelondong jadi kayu, dan pagar geladak Shipbreaker Yard ditutup (78.254 segitiga). Raider Outpost kini 88.372 segitiga. Teruji di Play dari sudut rekaman user: 65 titik isi tepat di lantainya, musuh mengejar ke balai & pojok buritan.

## 2026-12-24 — Raider Outpost: Rancangan, Denah, & Model
- **Tipe:** model 3D + denah, menunggu penilaian user (baru: `Plans/RaiderOutpostPlan`, `tools/island_raider_outpost.py`, `IslandRaiderOutpost`, `source/island_extra_RaiderOutpost.py`, `source/wood_kit.py`; diubah: `IslandPlansConfig`, `IslandLayoutsConfig`, `WorldConfig`, `Design`, `generators/Island.luau` (kini bisa memasang lampu lewat `LIGHTS`), `island_extra_ShipbreakerYard.py` (kit kayunya dipindah ke `wood_kit.py`)). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** pulau Tipe 2 berikutnya = Raider Outpost, **2 guard** (Lookout tanpa quest, Blacksmith's Apprentice lewat quest "Tools of the Trade"), ukuran Tipe 2 yang sudah disetujui, langsung dibuat modelnya. Rancangan & kontrak script: [[World_and_Enemies]] 2; daftar kerja: [[Design_Backlog]] `SC-09`–`SC-15`. **Diralat user di hari yang sama:** pulau dengan lebih dari 1 guard = semuanya lewat quest, jadi Lookout juga perlu quest; **Shipbreaker Yard jadi 1 guard** tanpa quest (titik `G02` dihapus dari `ShipbreakerYardPlan`).
- **Isi *(AI)*:** markas berpagar pancang 98 × 184 (halaman, bengkel, armory, lonceng, barak, balai Kapten yang bisa dimasuki), 4 jalan masuk, menara berbendera dengan kurungan di kakinya, Beacon Hill, Timber Camp, Beach Post, Smokehouse, Supply Cove, Lookout Rise, Pine Grove. 28 titik Enemy (5 kelompok berjarak ≥ 60 stud), 9 Tool, 20 Container, 6 Mark, 2 Guard.
- **Teruji (Play 1 pemain):** 0 permukaan bertumpuk; sapuan jalur AI per 6 stud (3.734 titik), sisa hanya tempat terkunci, tiang Beacon, dan celah 0,3 stud; musuh mengejar sampai ke dalam balai & bengkel; 60 FPS di PC; ikut terundi di peta asli. Pantai → Beacon 9–20 detik (sisi timur memutari markas), Beacon terlihat dari 10 dari 12 arah. **82.563 segitiga**, jadi HP wajib dites. **Belum:** misi, quest, 28 musuh (masih angka tipenya), HP, 2+ pemain, kapal bersandar.

## 2026-12-24 — Model Shipbreaker Yard + Daftar Script Pulau
- **Tipe:** model 3D, menunggu penilaian user (baru: `IslandShipbreakerYard`, `source/island_extra_ShipbreakerYard.py`, `source/shipbreaker_hull.py`; diubah: `ShipbreakerYardPlan` & skrip denahnya, `island_model.py` (wilayah mesh 3 × 3 lewat `CELL`), `IslandPlansConfig`, `generators/Island.luau`). ID aset: [[Asset_Pipeline]]. Tanpa tekstur baru.
- **Keputusan user:** misi & musuh diprogram di sesi terpisah; daftarnya di [[Design_Backlog]] "Daftar Script Pulau" (`SC-01`–`SC-08`). Sesi desain fokus ke model.
- **Isi *(AI)*:** kapal terbelah (papan lambung, rusuk, palka terbuka, layar sobek, anjungan berjendela), bengkel, pos jaga berpancang + gudang senjata berjeruji, dua derek, tumpukan kayu, peluncur ke laut, 204 tanaman `MistForest`. Kolisi lambung kini mengikuti lengkung kapal; denah lain tetap.
- **Teruji (Play 1 pemain):** 0 permukaan bertumpuk; sapuan jalur AI per 4 stud (8.316 titik), sisa hanya tiang Beacon & bagian tinggi yang tidak bisa dicapai pemain; musuh mengejar sampai palka; 59 FPS di PC. **75.302 segitiga** (pulau Tipe 1: 16–29 ribu), jadi HP wajib dites. **Belum:** HP, 2+ pemain, kapal bersandar.

## 2026-12-24 — Layout Polos Shipbreaker Yard (Pulau Tipe 2 Pertama)
- **Tipe:** fitur greybox, **ukurannya disetujui user ("sudah pas", 2026-12-24)** (baru: `Plans/ShipbreakerYardPlan`, `tools/island_shipbreaker_yard.py`; diubah: `IslandPlansConfig`, `IslandContentConfig`, `IslandLayoutsConfig`, `WorldConfig`, `Design`, `PlanRead`, `IslandSpots`, `SpotEditor`, `ShowcaseService`, `island_kit.py`).
- **Keputusan user:** pulau Tipe 2 pertama = Shipbreaker Yard; luasnya ±3x pulau Tipe 1, lalu di hari yang sama diminta **1,5–1,8x lebih besar lagi** (dipakai 1,75x luas = ±5x Tipe 1); jumlah & jenis musuh ditentukan user setelah musuhnya selesai dibuat.
- **Bentuk *(AI)*:** 370 × 318 (semula 280 × 240). Galangan 114 × 98 (Y 5, kosong sampai jari-jari 48) dengan monolith di tengah, diapit kapal yang terbelah dua (haluan timur laut, buritan barat daya, palkanya terbuka). Sekelilingnya: Timber Yard, Lookout Hill, Slipway, Shipwright's Workshop, Watch Post, Salvage Heap, Cargo Flats.
- **Titik:** 25 Enemy (6 kelompok berjarak ≥ 60 stud), 8 Tool, 20 Container, 6 Mark. Jenis titik baru **`Guard`** (2) & **`FogSpawn`** (8, tempat musuh misi muncul): baru tiang di showcase, belum ada kodenya. Titik Enemy yang kosong tampil sebagai tiang oranye.
- **Teruji (Play 1 pemain):** sapuan jalur AI per 5 stud (5.302 titik), sisa hanya tiang Beacon & lengan derek; musuh mengejar sampai ke palka buritan; terundi di peta asli (versi 280 × 240). Pantai → Beacon 11–14 detik, Beacon terlihat dari 10 dari 12 arah. **Belum:** misi Broken Monolith, kapal bersandar, HP, 2+ pemain.

## 2026-12-24 — Set Tanaman Bog Rimbun, Terpasang di Mossy Hollow
- **Tipe:** model 3D, gambar disetujui user, **terpasang di Main Game** (baru: `source/bog_plants_tex.py`, `source/bog_plants.py`, `BogPlants`, `textures_bog/`; diubah: `Plans/MossyHollowPlan` & skrip denahnya, `ThemePlants.luau`, `Design` (`HOSTED`), `island_kit.py`). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** versi pertama (pohon kerdil & mati yang jarang) ditolak, "kurang lebat dan mossy"; acuannya bioma bog ARK ([[Ref_World_Bog_ARK]]). Model versi pertama dihapus.
- **Isi:** `BogUmbrella` & `BogTwin` (pohon payung rapat), `BogElder` (pohon tua, dahan berkelok berlumut, tirai lumut), `BogLog` (kayu melengkung berlumut), `BogFern`, `BogReed`, `BogLily` (teratai, untuk genangan), `BogPitcher` (kantong semar jingga), `BogMoss`. 17.497 tris (terberat `BogElder` 5.513), dua set tekstur `1024`, lolos `zfight.py`.
- **Mossy Hollow:** semua `Mist*` diganti; pohon 7 → 16 (3 tua, 8 payung, 5 kembar) + 224 tanaman bawah. Balok teras, musuh, dan titik isi tidak berubah. Skrip denahnya kini memeriksa tajuk yang menembus batu.
- **Teruji (Play 1 pemain, 0 error skrip):** sapuan jalur AI per 4 stud (1.743 titik), sisa hanya tiang Beacon; 60 FPS di PC. **Belum:** HP, kabut hijau kebiruan (kabut per pulau belum ada kodenya), `BogLog` belum dipakai (belum punya kolisi).
- **Genangan & lumut kayu (user setuju dicoba):** 3 genangan sedalam ±0,5 stud berisi teratai (balok `PondPad` + `Stream`), kayu raksasa memakai `WoodMoss` + tirai lumut (`source/island_extra_MossyHollow.py`). Play 1 pemain: 60 FPS di PC, jalur AI menembus ketiga genangan. **Belum:** sapuan jalur AI penuh sesudah genangan, HP, penilaian user.

## 2026-12-24 — Misi Beacon Tipe 2, Musuh Misi, & Legendary Keluar dari Undian
- **Tipe:** keputusan desain + perubahan kecil kode (`IslandContentConfig.ToolDrops`, `ToolRoller`), lolos lint, **belum dites di Play**.
- **Keputusan user:** syarat Beacon Tipe 2 = Broken Monolith, Missing Gem, Flame Carrier, 1 misi = 2 pulau, tema diambil dari Tipe 1; guard pertama Tipe 2 tanpa quest, Tipe 3 selalu lewat quest dengan bonus legendary; legendary (T3) dihapus dari undian pulau biasa (Final Island tetap 45/55 *(AI)*).
- **Musuh misi (draft, belum ada kodenya):** terus muncul dari kabut sampai batas waktu atau tujuan tercapai; berhenti saat lentera ditaruh. Missing Gem tidak memunculkan musuh, jadi penjaganya lebih banyak & berat.
- **Isi:** [[World_and_Enemies]] 2 (pembagian 6 pulau, jumlah musuh *(AI)*). Alur Tipe 2 versi lama dihapus.
- **Tanaman Bog:** dibuat baru, dipakai Sunken Ruins dan menggantikan `MistForest` di Mossy Hollow (belum dibuat).

## 2026-12-24 — Empat Pulau Lama Didenah Ulang Tanpa Depan/Belakang
- **Tipe:** revisi denah + model 3D, menunggu penilaian user (diubah: Plan, skrip denah, dan model Three Palms, Mossy Hollow, Old Campsite, Verdant Gorge; `source/island_extra_{OldCampsite,VerdantGorge}.py`; `generators/Island.luau`). ID aset: [[Asset_Pipeline]]. Dikerjakan 4 agen paralel.
- **Keputusan user:** empat pulau bermodel yang tadinya dibiarkan kini ikut aturan [[Island_SOP]] 2.3.
- **Sebelum → sesudah** (12 arah; tertutup dinding / Beacon terlihat): Three Palms 6 / 8 → 0 / 11; Mossy Hollow 10 / 5 → 0 / 10; Old Campsite 10 / 8 → 0 / 11; Verdant Gorge 8 / 5 → 0 / 10.
- **Three Palms:** bintang tiga lengan, satu palem raksasa di tiap ujung, tiga teluk pasir. **Mossy Hollow:** rendah & terbuka ke arah Bog, batang berongga dan tunggul berdampingan; tanamannya masih `MistForest`. **Old Campsite:** kemah di bukit tengah, tenda besar tembus dua ujung. **Verdant Gorge:** empat tebing lepas, sungai tapal kuda. Jumlah musuh, tool, container, dan X tetap.
- **Teruji (Play 1 pemain, 0 error skrip):** sapuan jalur AI per 3 stud termasuk di dalam batang berongga (3.073 / 3.149 / 3.336 / 3.457 titik), sisa hanya kaki Beacon dan pucuk palem; dikejar di 2–4 arah per pulau; badan tidak tenggelam di tebing ngarai; 60 FPS di PC. Strip aman 1 stud di belakang tenda Old Campsite ditemukan dan ditutup. Segitiga 23–29 ribu per pulau (semula 27–33 ribu). **Belum:** HP, 2+ pemain, kapal bersandar, naik dari laut.

## 2026-12-24 — Model Misty Pines & Amber Meadow Tanpa Depan/Belakang
- **Tipe:** revisi denah + model 3D, menunggu penilaian user (baru: `IslandMistyPines`, `IslandAmberMeadow`, `source/island_extra_{MistyPines,AmberMeadow}.py`, `AmberGrass_Color`; diubah: kedua Plan & skrip denahnya, `PineForest`, `island_kit.py`, `island_model.py`, `common.py`, `natural_rock.py`, `Design` (`HOSTED`), kedua generator). ID aset: [[Asset_Pipeline]].
- **Keputusan user:** pulau tidak boleh punya depan & belakang ([[Island_SOP]] 2.3), berlaku untuk kedua pulau ini dan semua pulau baru; empat pulau yang sudah dimodel dibiarkan; langsung model Blender tanpa greybox ulang.
- **Misty Pines:** puncak Beacon Y 9 di tengah, teras lingkar, 10 tanjakan, tiga pilar camar di dekat tengah. **Amber Meadow:** teras Beacon Y 7,8 di tengah, 9 tangga, batu kepiting pahatan. `PineWind` diganti `PineTwin` (bercabang dua), `PineTall` ±36 stud.
- **Teruji (Play 1 pemain, 0 error skrip):** `around()` 12 arah lolos (Beacon terlihat dari 11 & 12 arah); sapuan jalur AI per 3 stud (3.723 & 3.573 titik), sisa hanya di tiang Beacon; semua titik isi terjangkau; musuh mengejar di kedua pulau. Warna batu Misty Pines dinetralkan karena jadi biru tua di cahaya game. **Belum:** kapal bersandar, naik dari laut di Play, HP, kabut tema.
- **Pembuatan model dipercepat (user: terlalu lama):** satu putaran 8 arah 53 → 10 detik. Pahatan batu yang lolos disimpan (`crag_cache.json` di folder kerja, dulu dicari ulang tiap dijalankan) dan render memakai GPU.

## 2026-12-24 — Greybox Misty Pines & Amber Meadow
- **Tipe:** fitur greybox, menunggu penilaian user (baru: `Plans/MistyPinesPlan`, `Plans/AmberMeadowPlan`, `tools/island_misty_pines.py`, `tools/island_amber_meadow.py`; diubah: `IslandPlansConfig`, `IslandContentConfig`, `WorldConfig`, `Design`). `T1_Reef` keluar dari undian pulau; titiknya masih dipakai `C2_WreckShoals`.
- **Keputusan user:** nama pulau mengikuti tema (Gull's Perch → Misty Pines, Crab Rock → Amber Meadow; nama *(AI)*); set `PineForest` & `BirchMeadow` disetujui, kecuali `PineWind` (game tidak punya angin, varian kedua dibuat ulang) dan `PineTall` ditinggikan sedikit; render Blender boleh 2 sekaligus.
- **Misty Pines** 160 × 150: didaki dari dua sisi (Y 5–6 → 10–11) ke Beacon di puncak Y 15,5, Gull Pillar Y 64, 8 Pirate. **Amber Meadow** 164 × 146: padang landai (undakan ≤ 1), teluk pasir sampai kaki teras Beacon Y 2,7, bukit batu kepiting Y 9,5, 6 Drowned.
- **Teruji (Play 1 pemain, 0 error skrip):** sapuan jalur AI per 3 stud (±3.500 titik per pulau), sisa hanya di tiang Beacon dan titik mepet dinding yang ujung jalur AI-nya ±2 stud; kantong di balik batu ditutup sesudah sapuan pertama; semua titik isi terjangkau; dikejar di 4 tempat per pulau; keduanya terundi di peta. **Belum:** kapal bersandar, naik dari laut langsung di Play, HP, kabut tema.
- **Untuk model nanti:** batu kepiting perlu dipahat khusus sebagai satu kelompok (`crag()` otomatis menghilangkan bentuk kepitingnya); balok `Nest` belum dikenal `island_model.py`; jenis tiap pohon ada di `KIND` skrip denahnya.

## 2026-12-24 — Tema Pine Forest, Birch Meadow & Bog + 2 Set Tanaman
- **Tipe:** keputusan desain + model 3D, gambar menunggu persetujuan user, **belum diunggah atau dipasang** (baru: `PineForest`, `BirchMeadow`, `source/{pine_forest,birch_meadow}{,_tex}.py`, `textures_pine/`, `textures_birch/`).
- **Keputusan user:** Gull's Perch = Pine Forest (pinus biasa, kabut kebiruan); Crab Rock = Birch Meadow (musim gugur, kuning-oranye); Mossy Hollow = Bog, bukan swamp (modelnya belum diubah); Karang Kapur & Tebing Dingin dicoret; redwood disimpan untuk Tipe 2 atau 3.
- **Isi *(AI)*:** Pine 12.180 tris (`PineTall`, `PineWind`, `PineYoung`, `PineBerry`, `PineGrass`, `PineLog`); Birch 14.882 tris (`BirchTall`, `BirchClump`, `BirchOak`, `BirchGrass`, `BirchFlower`, `BirchShrub`). Semua lolos `zfight.py`.
- **Belum:** dilihat di Studio, HP, dan kabut temanya; kolisi `PineLog`; denah kedua pulau. Sisi balik daun masih gelap di Blender, cek ini dulu saat dipasang.

## 2026-12-24 — Riset Rancangan Arena & Aturan Pulau Tipe 2 ke Atas
- **Tipe:** riset + rancangan, tanpa perubahan game (baru: [[Ref_Island_Arena_Design]]; diubah: [[Island_SOP]] 6, [[World_and_Enemies]] 2 "Alur Tipe 2", [[Inbox]] #11).
- **Permintaan user:** riset cara desainer profesional merancang arena dan membuat pemain betah, lalu disesuaikan dengan pulau kita.
- **Hasil *(AI)*, menunggu penilaian user:** satu ide per pulau dalam 4 babak, 3–5 kelompok musuh berjarak ≥ 60 stud, ukuran arena, kartu alur, dan alur untuk 6 pulau Tipe 2. Angkanya dihitung dari Config, belum diuji di game.
- **Temuan:** di bangunan bertingkat semua lantai terpancing bersamaan (`LandBrain` hanya jarak mendatar); timer Hard & Extreme kemungkinan kurang; tema Raider Outpost & Salvage Camp bertentangan dengan larangan gurun.
- **Koreksi user:** tidak ada sistem menyelinap; semua yang menyiratkannya dihapus, lonceng Raider Outpost jadi pelari yang harus dihentikan saat bertarung *(AI)*.

## 2026-12-24 — Model Old Campsite & Verdant Gorge
- **Tipe:** model 3D, menunggu penilaian user (baru: `IslandOldCampsite`, `IslandVerdantGorge`, set tanaman `GorgeForest`, `source/island_extra_*.py`; diubah: `Plans/VerdantGorgePlan` (tanaman), `Design` (`HOSTED`), `generators/Island.luau`; `MistForest.luau` menjadi `ThemePlants.luau`). ID aset: [[Asset_Pipeline]].
- **Diperbaiki sesudah dilihat di Studio:** retakan tebing yang tampak seperti tambalan kotak diruncingkan; kaki tebing diratakan karena badan pemain tenggelam di dalamnya.
- **Teruji (Play 1 pemain, 0 error skrip):** sapuan jalur AI per 4 stud, Old Campsite 1.789 titik & Verdant Gorge 1.817 titik, tak terjangkau hanya 2 titik per pulau, di tiang Beacon; dikejar di 2 tempat per pulau (ngarai: pada rev 1); 60 FPS di PC; semua mesh lolos `zfight.py`. **Belum:** kapal merapat, musuh pulang ke pos, naik dari laut di Play, HP, 2+ pemain.
- **Batu alami (user: batu bertumpuk tampak buatan manusia):** semua batu berdiri di Old Campsite, Mossy Hollow, dan Verdant Gorge diganti pahatan alami (`source/natural_rock.py`: `crag()` + pemeriksa `rock_check()`); `strata()` kini hanya untuk teras; inti `Boulder/Peak/Corner/BendRock` disembunyikan (`IslandPlansConfig.Core.Hidden`). Aturan: [[World_Art_Rules]] 4. **Teruji (Play 1 pemain, 0 error skrip):** sapuan jalur 1.592 / 1.759 / 1.817 titik, tak terjangkau hanya 2 per pulau di tiang Beacon; 60 FPS di PC. Segitiga kini 27–33 ribu per pulau (semula 19–26 ribu); **HP belum dites**.
- **Three Palms juga diganti (keputusan user)**, termasuk batu pijakan rendah; pecahan batu yang melayang di bibir teras dihapus di keempat pulau. **Bug lama ditemukan & diperbaiki:** pantai belakang Three Palms setinggi 1,1 stud (sejak `ff25a2e`) tidak bisa dijalani musuh, jadi diturunkan ke 1,0; batas undakan di `island_kit.py` 1,15 → 1,05. **Teruji (Play 1 pemain):** 2.909 titik (jarak 3 stud), sisa hanya tiang Beacon, pucuk palem, dan celah selebar 2 stud di antara dua teras (33, 0, 10); dikejar di dua tempat di pantai belakang; 60 FPS di PC.

## 2026-12-24 — Layout Polos Old Campsite & Verdant Gorge
- **Tipe:** fitur greybox, menunggu penilaian user (baru: `Plans/OldCampsitePlan`, `Plans/VerdantGorgePlan`, `tools/island_old_campsite.py`, `tools/island_verdant_gorge.py`, draf tanaman `GorgeForest`; diubah: `IslandPlansConfig`, `IslandContentConfig`, `WorldConfig`, `Design`).
- **Keputusan user:** Powder Rock diganti nama & tema mengikuti foto ngarai berhutan; pulau tanpa vegetasi dihindari dulu; Old Campsite 10 Pirate, ngarai 10 Skeleton.
- **Old Campsite** 165 × 135: Beacon Y 3, dua langkan samping, kemah Y 15 dengan tenda besar yang bisa dimasuki. Tanaman set Mist. **Verdant Gorge** 160 × 150: sungai bercabang mengitari Beacon Y 4, teras hutan Y 5–12, dinding tebing Y 27–46, 5 tumpukan barrel mesiu (belum bisa meledak).
- **Teruji (Play 1 pemain, 0 error skrip):** sapuan jalur AI per 3 stud: tersisa hanya di dalam tiang Beacon & puncak tiang bendera (celah belakang kemah ditutup sesudahnya dan dicek berpenghalang); semua titik isi terjangkau; dikejar di 6 tempat per pulau; 60 FPS di PC; Verdant Gorge terundi di peta asli. **Belum:** kapal merapat, pulang ke pos, naik dari laut di Play (pemeriksa: 44% & 43% tepi mudah), HP, 2+ pemain. Pirate belum benar-benar bersembunyi (perlu kode).
- **Revisi user (2026-12-24):** barrel mesiu Verdant Gorge dihapus; Old Campsite 6 Pirate + 1 Marauder; Verdant Gorge 4 Drowned + 2 `BarnacledDrowned` (baru: 110 HP, 22 damage, angka *(AI)*). **Teruji (Play 1 pemain):** jumlah & jenis benar, semua jenis mengejar, sapuan jalur ngarai bersih.

## 2026-12-24 — Mossy Hollow: Layout + Model
- **Vegetasi Hutan Berkabut (gambar disetujui user):** semua tanaman daur ulang diganti set baru `MistForest` `140680684419679` (lolos `zfight.py`): 9 pohon (3 jenis) + 77 tanaman bawah (3 jenis), diputar & diskalakan berbeda; pohon buah tetap. Kolisi batang disesuaikan. **Teruji (Play 1 pemain, sudah dilihat di Studio):** 1.037 titik (jarak 5 stud), hanya 1 di dalam tiang Beacon tak terjangkau; 9 batang menahan pemain; 60 FPS di PC, 0 error. Sesudah tes itu helai daun & lumut yang sebidang digeser (kolisi tidak berubah; hasilnya sudah dilihat di Studio, belum diulang di Play). **Belum:** HP, 2+ pemain.
- **Model (layout disetujui user):** `IslandMossyHollow` `89544529803636`, batu & rumput gelap berlumut, batang berongga, tunggul patah, akar melilit, 9 pohon gelap; lolos `zfight.py`. **Teruji (Play 1 pemain):** 734 titik, hanya 1 di dalam tiang Beacon yang tak terjangkau AI; dikejar & dipukul di batang, puncak bukit, dan pantai. **Belum:** tampilan & tekstur di Studio belum dilihat (jendela diminimalkan), performa, HP, 2+ pemain.
- **Tipe:** fitur greybox, denah disetujui user (baru: `Plans/MossyHollowPlan`, `tools/island_mossy_hollow.py`; diubah: `IslandPlansConfig.IslandTones`, `IslandLayout.tones`, `IslandContentConfig`, `WorldConfig`, `Design`, `tools/island_reach.luau`).
- **Isi:** 150 × 140 stud; cekungan Beacon Y 3, punggung bukit tapal kuda Y 7 / 11 / 15, batang rebah berongga (lorong 13 × 12,5) ke belakang monolith, tunggul raksasa Y 56, 8 Skeleton melee. Menggantikan `T1_Cove` di undian pulau.
- **Warna per pulau:** `IslandTones`; pulau tanpa entri memakai warna bawaan.
- **Teruji (Play 1 pemain):** 2.873 titik pijak disapu, hanya 4 di dalam tiang Beacon yang tak terjangkau AI; dikejar & dipukul di 10 tempat termasuk dalam batang; kapal merapat di 4 sisi tanpa tersangkut. **Belum:** pulang diukur angka (hanya terlihat di gambar), naik dari laut langsung di Play (pemeriksa: 41% tepi mudah), ranged, bangkit dari akar, kabut, 2+ pemain, HP.

## 2026-12-24 — Layout Digeser Langsung di Main Game, Place Design Dipensiunkan
- **Tipe:** alat + sinkron otomatis, cara main tidak berubah (baru: `Shared/Design/{LivePlans,PlanRead}`; dipindah: `src/design` → `game/Server/Design`, `design.project.json` → `magiclab.project.json`; diubah: `Config/init`, `FortressLayout`, `IslandLayout`, `tools/design_plan.py`).
- **Keputusan user:** aset place design pindah ke Main Game supaya bisa digeser manual dan langsung terpakai saat bermain. Place design diperiksa dulu: 0 geseran yang belum masuk repo, asetnya versi lama.
- **Cara pakai & batasan:** [[Rojo_and_MCP_Workflow]] 5. Titik musuh, tool, container, dan X kini boleh digandakan & dihapus.
- **Teruji (Play 1 pemain, 0 error skrip):** geser musuh, spawn, Beacon, dan pohon; gandakan tool; hapus container; geser, tambah, dan hapus balok (pulau jadi polos, Fortress tetap); Lobby tetap normal. **Belum:** server live, 2+ pemain.
- **Pulau per potongan: dicoba, dibatalkan user demi performa.** Three Palms sempat dipecah 1 balok = 1 potongan (draw call 88 → 155, 60 FPS di PC, HP belum dites), lalu kembali ke model menyatu `126693942125669`. Kodenya ada di git `3b6efb8`, asetnya `102951644686600`. Yang dipertahankan: satu klik memilih satu benda, kolisi palem kecil ikut pohonnya.

## 2026-12-24 — Layout Polos Three Palms + Musuh Greybox 3 Spesies
- **Tipe:** fitur greybox, disetujui user (baru: `Plans/ThreePalmsPlan`, `IslandPlansConfig`, `World/IslandLayout`, `World/PlanBlocks`; diubah: `EnemiesConfig`, `IslandContentConfig.Islands`, `LandBrain`, `EnemyService`, `IslandSpots`, `src/design`).
- **Three Palms** 80 × 70 → 150 × 130 stud (+ batu tepi air). Denah pertama yang persegi & berdermaga **diganti** (lihat Revisi).
- **Musuh:** putih = Skeleton, merah = Pirate, hijau = Drowned (user). Drowned lambat & sulit dipentalkan, Pirate cepat *(AI)*. Tiap pulau memakai faksinya; jumlah baru hanya di Three Palms. Tanda menyerang jadi kuning, karena merah tidak terbaca di Pirate.
- **Medan bertingkat:** musuh di pulau ber-layout mengejar dan pulang lewat jalur. Diperbaiki saat uji: musuh berhenti di bibir tanjakan, dan menempel di dinding teras saat pulang.
- **Place design:** `push` / `pull` kini memakai nama (`push("ThreePalms")`).
- **Teruji:** Play Main Game 1 pemain, 0 error skrip: semua titik musuh, tool, X, dan Beacon terjangkau dari dermaga (terjauh 12 detik jalan), tanjakan ≤ 29°, kejar & pulang di 3 ketinggian, kapal bersandar tanpa kandas, serbuan pantai Fortress tetap jalan, geser + `pull` + kembali = 0 selisih. **Belum:** musuh ranged, 4 musuh yang baru muncul saat didekati, 2+ pemain, HP, gamepad.
- **Revisi user (2026-12-24):** pulau tidak wajib punya dermaga; semua pulau mengikuti gaya pulau Lobby; akses cepat dari panel DEV dengan contoh di bawah laut; aturan pulau dijadikan SOP → [[Island_SOP]].
  - **Denah baru:** pelat batu rendah patah-patah di tepi air, teras rumput bertingkat Y 6 / 9 / 12 / 17 yang naik ke belakang, puncak batu, tiga palem raksasa di punggung bukit, jalur memutar. Dermaga dihapus.
  - **Baru:** `ShowcaseService`, bagian `ISLAND SHOWCASE` di panel DEV, `tools/island_kit.py` + `island_three_palms.py`, `Waves.DryBelow`.
  - **Teruji (Play 1 pemain, 0 error skrip):** semua titik terjangkau, naik dari laut di 16 arah, kapal bersandar di 4 sisi tanpa kandas, musuh mengejar sampai Y 17 & batu tepi air lalu pulang, tidak berenang di showcase. **Belum:** klik tombolnya dengan mouse, 2+ pemain, HP, gamepad.
- **Revisi user ke-2 & model jadi (2026-12-24):**
  - **Jangkauan AI:** titik yang tidak terjangkau 566 → 0. Undakan ≤ 1,15 stud, batu hiasan rendah atau terlalu tinggi untuk dilompati, celah sempit ditutup. `Route` mencari titik di sekitar sasaran yang menempel dinding; di pulau bertingkat musuh tidak menyerah saat jalurnya memutar (`LayoutLeash` 130) dan mengejar sampai pelat terluar (`CoastMargin` 22).
  - **Nama area** hanya di showcase. **Musuh:** 5 Pirate + 2 `Marauder` (baru, 110 HP), susunan tetap lewat `EnemyOrder`.
  - **Model Blender** terpasang (`Island_T1_Palms`, 21 ribu tris, lolos `zfight.py`). Kode bersama Fortress & pulau: `World/PlanCore`.
  - **Teruji (Play 1 pemain, 0 error skrip):** sapuan jalur seluruh pulau, dikejar & dipukul di 8 tempat termasuk pelat terluar depan & belakang, musuh pulang, Fortress tetap utuh. **Belum:** 2+ pemain, HP, performa di HP, gamepad. Gambar `Ref_World` tidak bisa dibuka agen (izin), hanya deskripsinya.
- **Perbaikan sesudahnya (2026-12-24):** user bisa melompat ke puncak batu yang tidak terjangkau AI. Puncak 14 batu tinggi kini ditutup penghalang (`NoStand`): 84 lemparan pemain, 0 berhasil berdiri di atasnya; di atas peti & barrel tetap dipukul. Pohon wadah (`FruitTree`) memakai `AO_CanopyTree` yang dikecilkan + buah. Versi tanpa tebing dibuat lalu dibatalkan user, kembali ke model `126693942125669`. Sisa versi itu (3 skrip di Studio) disamakan lagi dengan repo dan modelnya dipasang ulang (2026-12-24, Play: 14 penghalang, 7 musuh, 0 error skrip).

- **Revisi user: pantai pasir (2026-12-24):** 36 lempengan rendah + lantai terendah Three Palms diganti dari batu (terlihat marmer) ke pasir, bentuk & kolisi tetap; batu diberi warna hangat seperti Lobby. Model baru `74745498578505`, dites di Play 1 pemain. Aturannya: [[Island_SOP]] 1 & 2, [[World_Art_Rules]] 2.
- **Revisi user: pasir menyatu seperti rumput (2026-12-24):** 29 pelat bertinggi beda-beda jadi 4 tingkat yang masing-masing satu hamparan tanpa sambungan; 6 pelat kecil di tengah pulau dihapus (tulisan `Hidden Cove` & `Beach` ikut hilang). Kolisi ikut berubah. Model `132201540252420`. **Teruji:** semua tempat terjangkau AI menurut pemeriksa denah, 41% tepi mudah dinaiki, 0 permukaan bertumpuk, Play 1 pemain 0 error skrip. **Belum:** berjalan & naik dari laut langsung di Play, 2+ pemain, HP.

## 2026-12-23 — Kesimpulan Semua Revisi Animasi Jadi Instruksi
- **Tipe:** aturan + alat, tanpa perubahan game (diubah: [[Animation_VFX_SFX_Workflow]] 0, 2, 3.2, 7, [[Combat_Feel_Rules]] 2.6, 2.10, 8, `AGENTS.md`, `source/pose_check.py`, `source/weapons.py`).
- **Permintaan user:** simpulkan semua revisi animasi supaya tidak terulang. Hasil: bagian 0 "Baca Ini Dulu" (6 akar masalah, daftar "pasti ditolak", syarat sebelum lapor).
- **Keputusan user:** semua serangan tegak termasuk skill & charge (aturan "charge jongkok lebar" dihapus); 3 titik cek: kartu gerak, gambar pose, hasil jadi; patokan = Cutlass Slash Dash & Captain's Greatsword terbaru.
- **Alat:** `pose_check.py` mengukur jongkok saat menyerang seperti yang terlihat di game, dan memberi tanda LIHAT untuk pergelangan > 100°.
- **Temuan, belum diperbaiki:** 10 serangan biasa terpasang lulus, **7 skill gagal** (Cleave Down, Charge Forth, Powder Kick, Lion Leap, Sweep, Crosscut Vault, Pounce), karena penegak kaki di game hanya untuk serangan biasa. **Belum:** hitungan tegaknya belum dicocokkan dengan Play.

## 2026-12-23 — Desain Musuh: Faksi, Spesies, Subspesies, Role
- **Tipe:** desain, tanpa perubahan game (diubah: [[World_and_Enemies]] 2 & 4, [[Entities_and_AI]] 2, [[Core_Loop_and_Progression]] 5, aturan tema di `AGENTS.md`).
- **Keputusan user:** cerita = memulihkan dunia dari kabut; musuh utama Skeleton + Drowned (satu faksi), Pirate hanya perampok; musuh laut 3 kelas kapal untuk semua faksi; monster menyusul setelah rilis.
- **Aturan yang berganti:** mayat hidup boleh sejak Mode Easy, satu faksi per pulau, pengali HP per layer dihapus (di kode nanti, bersama subspesies).
- **Isi pulau disesuaikan (2026-12-24, *(AI)*, belum dinilai user):** tiap pulau di [[World_and_Enemies]] 2 kini punya spesies dan jumlah melee/ranged sesuai faksinya; jumlah total tetap. Alasan kemunculan yang tidak cocok ditulis ulang (mis. Skeleton bangkit dari akar, bukan berkemah).

## 2026-12-23 — Satu Tombol `E` untuk Semua Aksi Benda
- **Keputusan user:** semua tombol aksi jadi `E`; pemain cukup mendekat, dan jaraknya dikecilkan supaya tidak salah aksi.
- **Diubah:** tombol `R` (tambal), `H` (revive), `C` (menuang Gold), `T` (perintah kru AI) dihapus. Baru: `PromptFocusController` (Main Game) mengaktifkan satu tombol saja, yaitu benda terdekat yang terlihat di layar; menolong teman menang atas benda lain, perintah kru AI mengalah *(AI)*. Gerbang: buka/tutup di tengah, tambal di sisi; gerbang hancur ditambal di tengah.
- **Jarak (stud):** gerbang 12 → 6, retakan tembok 11 → 6, lubang kapal 7 → 5, revive 8 → 5,5, tiang bangunan 8 → 5, kru AI 8 → 5, barrel stok 9 → 6, container 9 → 6, kemudi 10 → 5, dorong kapal 10 → 8, meriam 7 → 5,5, tool & peta 8 → 5, treasure 8 → 5,5, Beacon 14 → 12.
- **Teruji:** Play Main Game 1 pemain, 0 error: gerbang (hancur, rusak sebagian, buka), 3 retakan, lubang kapal di sebelah meriam, kemudi (naik & turun dengan `E`), barrel, Beacon, tiang meriam, revive & perintah kru AI; skill `R` keluar di depan gerbang hancur (BUG-009 selesai). **Belum:** revive antar pemain, dorong kapal, container, tool, treasure, gamepad, HP, 2+ pemain.

## 2026-12-23 — Archetype Senjata (8 Kelompok)
- **Tipe:** desain + perapihan kode, rasa senjata tidak berubah (baru: `Config/ArchetypesConfig`, `source/weapons.py`; diubah: `ToolsConfig`, `Config/Moves/*`, skrip `source/` & `stage/`; `.blend` dan rancangan klip dipindah ke folder per archetype).
- **Keputusan user:** serangan biasa mengikuti archetype, Active Skill unik per senjata, senjata yang tidak cocok tidak dipaksakan. Soul Lantern Flail jadi gada lentera tanpa rantai (`Soul Lantern Mace` *(AI)*); Throwing Knives = archetype baru `Thrown`; Siren Trident berdiri sendiri; combo Boarding Pike & Dual Dagger tetap seperti sekarang. Daftar: [[Ship_Components_and_Tools]] 6.3.
- ***(AI)*:** Venom Dagger jadi sepasang (`Venom Daggers`); urutan Spear & Twin Blades untuk senjata baru; Twin Pistols = Pistol yang dicerminkan.
- **Penjaga:** jenis senjata atau jumlah pukulan yang tidak cocok dengan archetype-nya = Config menolak dimuat.
- **Teruji:** pemeriksa klip sama persis sebelum & sesudah (76/76 lulus); 2 klip kapak dibuat ulang di Blender, selisih 0; Config dimuat di Studio Lobby; Play Main Game 1 pemain: combo & skill 5 tool batch 1 keluar sesuai urutan (termasuk Sweep & Pounce), 0 error. **Belum:** Cutlass & Flintlock di Play, 2+ pemain, HP, gamepad. **Temuan:** BUG-009 masih terjadi di gerbang rusak (skill `R` tertelan tombol tambal).

## 2026-12-23 — Workflow Animasi: Combo Berlanjut, Kartu Gerak, Kontrak Genggaman
- **Tipe:** aturan & cara kerja, tanpa perubahan game (diubah: [[Combat_Feel_Rules]] 2.12, [[Animation_VFX_SFX_Workflow]] 2, 3.1, 4, 4.1, [[Content_Workflow]] 4.5).
- **Keputusan user:** tujuan animasi = tidak monoton dan terbaca, tidak harus mulus/dramatis; kerangka combo dipakai ulang per kelompok senjata lalu disesuaikan; Gemini tidak dipakai lagi di alur animasi.
- **Riset Gemini disaring:** angka Cleave Down-nya diuji di rig kita dan tidak lolos (miring 24–41°, tangan kiri lepas dari gagang).
- **Temuan:** Boarding Pike hanya mengulang 1 tusukan; pergelangan di klip serangan belum diperiksa alat.

## 2026-12-23 — Captain's Greatsword: Pose Diam Santai (`v8`)
- **Hantaman lurus (`v9`):** pukulan ke-3 & Lion Leap kini jatuh tegak lurus di tengah badan (28° → ≤ 1°, puntiran dada 57° → 19°), Sweep disesuaikan karena berangkat dari pose itu. Waktu & damage tetap. Alat: panggung Blender bisa menggeser bahu, `pose_check.py` menolak hantaman miring. **Teruji:** pemeriksa di boneka & avatar, gambar 5 sudut, dan Play 1 pemain (bilah 0-1° saat menghantam, tangan tidak lepas). **Belum:** 2+ pemain, HP, gamepad. **Temuan:** dari kamera pemain bilah yang tertancap lurus di depan tertutup badan.
- **Kapak ikut lurus:** pukulan ke-3 (`v8`, 34° → 2°) dan Cleave Down (`v7`, 28° → 2°), dada 57–62° → 20°. Waktu & damage tetap. `pose_check.py` kini juga menjaga pukulan ke-3 kapak. **Teruji:** pemeriksa di boneka & avatar, gambar 5 sudut, dan Play 1 pemain (combo 3 + Cleave Down: 0-2° saat menancap, tangan tidak lepas). **Belum:** 2+ pemain, HP, gamepad.
- **Revisi 2 (bilah terlalu menyamping, kata user):** bilah kini lurus ke belakang (47° → -3..4°; sprint maks 13°), badan menyerong, bahu digeser sedikit dari torso (ide user), klip langkah samping khusus greatsword (`Legs` di Config, `AimSimulation`), `LimbIk` mempertahankan geseran bahu. 13 klip diunggah. Pencegahan: `pose_check.py` mengukur arah bilah, `pose_views.py` menggambar 5 sudut termasuk dari atas. **Teruji:** 42 klip semua senjata lolos; Play 1 pemain: diam, 4 arah, sprint, combo 3, Lion Leap + Sweep. **Sisa:** saat sprint tepi bilah menyentuh titik bidik.
- **Kata user:** pose diam tidak rileks; cukup satu pose santai; tetap dua tangan.
- **Diubah:** bilah rebah (38° → ±20°), siku turun, lutut hampir lurus, berat badan di kaki kanan; jalan, sprint, dan udara memakai pegangan yang sama; ujung lima serangan dibaurkan ke pose baru (`rejoin.py`, tebasannya tetap). 9 klip diunggah, `GripTracks` dibuat ulang. Alat baru: `aim_clear.py`; `carry_fit.py` bisa mencoba arah & batas siku lain.
- **Teruji:** 16/16 pemeriksaan `pose_check` (boneka & avatar). Play Main Game 1 pemain: diam, jalan, mundur, sprint, combo 3, Lion Leap + Sweep; tangan tidak pernah lepas dari gagang, titik bidik bersih saat diam. **Belum:** 2+ pemain, HP, gamepad.

## 2026-12-23 — Acuan Elden Ring & Nightreign Dicabut
- **Tipe:** desain & aturan, tanpa perubahan game (dihapus: `Ref_Nightreign_Attacks` + 33 lembar frame, ada di Recycle Bin PC user; diubah: [[Combat_Feel_Rules]], [[Animation_VFX_SFX_Workflow]], [[Content_Workflow]], [[Ship_Components_and_Tools]] 6.2, [[Ref_Greatsword_Carry]], [[Ref_Locomotion_and_Attack_Steps]], `AGENTS.md`, 3 komentar skrip animasi).
- **Keputusan user:** kedua game bukan acuan lagi, tetapi aturan & angka turunannya tetap dipakai sebagai patokan kita sendiri.
- **Tetap:** animasi & VFX yang terpasang, serta sebutan di riwayat dan kutipan Log Gaya.

## 2026-12-23 — Jalan & Sprint Dibuat Ulang + Pergelangan Tidak Lemas Lagi
- **Kata user:** cara jalan 2/10; pergelangan tiba-tiba lemas saat berjalan.
- **Sebab:** arah tangan ditulis terhadap dunia, terpisah dari lengan bawah, jadi pergelangan tertekuk 62–77° begitu klip jalan mulai. Pemeriksa tidak pernah mengukur pergelangan.
- **Diubah:** lengan tangan kosong & dagger dibuat dari sendi (`arm`, `SWING`); pantulan, miring, dan anggukan badan (`GAIT`); senjata berat turun setelah kaki mendarat (`SETTLE`); 18 klip diunggah ulang (jalan, sprint, langkah samping, `ToolStride`). Alat baru: `pro_clips.py`, `pose_curves.py`, batas pergelangan di `pose_check.py`.
- **Teruji:** semua klip jalan & sprint lulus di boneka dan avatar; di Studio, avatar asli user: pergelangan 62–76° → 1–8°. Play Main Game (1 pemain): laju 16 & 26, pergelangan tangan kosong ≤ 9°, dagger ≤ 31°, selip telapak ±0,2 stud per langkah, peralihan jalan–sprint–berhenti mulus. **Temuan:** ujung jari masuk lantai ±0,2 stud saat menolak. **Belum:** 2+ pemain, HP, gamepad.
- **Dagger (lanjutan, disetujui user):** pose diam & udara dibuat ulang (`hanging`), pergelangan 88° → 35°. Empat serangan jadi `_v7`: tebasannya sama, hanya ujungnya dibaurkan ke pose baru (`rejoin.py`). Teruji di Play: diam → jalan → SlashR/SlashL, Crosscut Vault, dan Pounce kembali ke pose diam tanpa lompatan.

## 2026-12-23 — Kuda-kuda Ditegakkan + Jalan Custom & Sprint Main Game
- **Tipe:** revisi user + fitur (baru: `SprintSimulation`, `SprintService`, `SprintController`, `MovementConfig`, `Vfx/Fov`, `ShiftLockKey`, 6 klip `Sprint`, `BareWalk`; dibuat ulang: 5 klip `Walk`, `ToolStride`, 5 klip langkah samping/serong; diubah: `AttackStepSimulation`, `MoveSimulation`, `World/WalkSpeed`, `CameraKick`, `ToolSkillController`, `CombatConfig.AttackWalk`, `pose_kit.py`, `pose_check.py`).
- **Kata user:** langkah serangan terlalu cepat, banyak, dan kurang lambat; kaki menekuk konyol; sekalian lanjut jalan custom & sprint.
- **Hasil:** serangan (diam maupun bergerak) berdiri tegak; laju saat menyerang 55% → 24% *(AI)*, 6 → 4 langkah/dtk. Jalan baru tegak (lutut terbesar 124° → 87°). Sprint 26 stud/dtk: `Shift` / `L3` / tombol HP, untuk 5 tool + tangan kosong. Damage, jarak, dan waktu combo tidak berubah.
- **Kenapa versi lama lolos:** dinilai dari boneka kotak kecil, dan yang diukur hanya sentakan lutut. Sekarang tekukan lutut & turunnya pinggul diperiksa `pose_check.py`.
- **Teruji (Play 1 pemain, avatar asli):** jalan, sprint, serang sambil maju di 5 tool; serong, menyerang di tengah sprint, menyerang ke samping & mundur dengan kapak, dengan lag ±120 ms: tanpa hentakan. **Belum:** 2+ pemain, kapal bergerak, HP, gamepad, avatar berbentuk lain.

## 2026-12-23 — Langkah Kecil Saat Menyerang Sambil Bergerak + Riset Jalan & Sprint
- **Tipe:** revisi user (baru: `AttackStepSimulation`, `LimbIk`, [[Ref_Locomotion_and_Attack_Steps]]; diubah: `ArmIk` (memakai `LimbIk`), `CombatConfig.AttackWalk`, `AimLockService`, `AimController`).
- **Kata user:** daripada kaki dikunci dan meluncur, buat langkah kecil yang mempertahankan kuda-kuda.
- **Hasil:** semua serangan ber-`Walk` di kelima tool: bergerak = kaki bergantian melangkah pendek di sekitar kuda-kudanya; diam = tetap terkunci. Laju saat menyerang 75% → 55% *(AI)*. Damage, jarak, dan waktu combo tidak berubah.
- **Cacat yang ditemukan sendiri:** kaki depan terentang melayang (langkah melebihi jangkauan kaki) dan lutut menyentak 64° per bingkai; kini maks 37° di kapak & greatsword (menyerang diam: 32°).
- **Teruji (Play 1 pemain, avatar asli):** versi akhir: kapak & greatsword maju. Versi sebelum penyetelan terakhir: kapak ke samping & mundur, dagger, tombak, Blunderbuss. **Belum:** 2+ pemain (kaki pemain lain), di kapal bergerak, lag, HP, gamepad.
- **Riset saja, belum dibuat:** klip jalan baru & sprint Main Game.

## 2026-12-23 — Captain's Greatsword Dipikul di Bahu (`v7`) + Riset Pose Jadi Langkah Wajib
- **Tipe:** revisi user (baru: [[Ref_Greatsword_Carry]], `source/carry_fit.py`, `carry.json`, 5 klip serangan `v7`; diubah: klip diam/jalan/udara greatsword, `ArmIk`, `GripSimulation`, `GripTracks`, `Config/Moves/CaptainsGreatsword`, `pose_check.py`, `rigs.py`, `grip_tracks.py`, `stage/build.py`).
- **Kata user:** pose diam greatsword masih cacat, jangan disamakan dengan kapak; riset game lain dulu, jangan menebak; tanyakan "apakah normal dilihat pemain?" berulang kali.
- **Hasil:** pedang bersandar di bahu kanan dengan dua tangan (seperti Nightreign, Elden Ring, Deepwoken). Serangan berangkat dari bahu dan pulang ke bahu. `Length` 4 serangan sedikit lebih panjang untuk jalan pulang; damage, jarak, waktu kena, dan `CancelAt` tidak berubah.
- **Cacat yang ditemukan sendiri saat uji Play:** pedang melayang 0,84 stud di avatar asli walau pas di boneka; kini tangan kanan ikut ditaruh kode (0,32). Lengan melompat ±20° saat kembali ke bahu dan saat combo bersambung; sudah hilang.
- **Teruji:** 7 klip lulus `pose_check` di boneka & avatar; Play 1 pemain: diam, jalan, samping, lompat, combo 3, Lion Leap → Sweep. **Belum:** kena musuh sungguhan, 2+ pemain (tangan pemain lain), HP, gamepad, avatar berbentuk lain.

## 2026-12-23 — Kaki Terkunci Saat Menyerang + Semua Serangan Tool Batch 1 Dibuat Ulang (`v6`/`v7`)
- **Tipe:** revisi user (baru: `stage/{stance,relegs,sketch,chain}.py`, 14 klip `v6` + 3 klip kapak `v7`, [[Ref_Locked_Leg_Attacks]]; diubah: `MoveSimulation`, `AimSimulation`, `GripSimulation`, `CombatConfig`, `GripTracks`, `Config/Moves/*`, `stage/{build,relax,rig}.py`, `tool_clips.py`, `grip_tracks.py`).
- **Kata user:** kaki dikunci di semua serangan, jalannya agak lambat, terapkan ke semua tool.
- **Hasil:** satu kuda-kuda lebar selama menyerang, badan melaju 75% (16 → ±12,6 stud/dtk), kaki bebas 0,15 dtk sesudah `CancelAt`. Kapak, dagger, tombak, greatsword, blunderbuss memakai klip baru; pose bidik Blunderbuss ikut dibuat ulang. Damage, jarak, dan waktu kena tidak berubah.
- **Cacat yang ditemukan saat uji Play:** tangan kiri tombak lepas dari batang karena letak genggaman dianggap tetap; kini geserannya ikut klip (`GripTracks.Keys` angka ketiga). Mundur sambil menyerang tidak lagi tersentak maju.
- **Teruji:** 17 klip lulus `pose_check` di boneka & avatar; Play 1 pemain, direkam: kelima tool, combo sambil jalan, semua skill + tekan lagi (Pounce, Sweep), bidik & isi ulang. Tangan kiri rata-rata 0,01–0,02 stud dari gagang (kapak, tombak, greatsword). **Belum:** kena musuh sungguhan, HP, gamepad, 2+ pemain, di atas kapal yang bergerak.
- **Diketahui:** ujung tombak kini sampai 9,4 stud, padahal jarak kenanya 12,5 (angka balancing, tunggu user). Skill `R` tertelan di dekat gerbang rusak: BUG-009. PC user sempat kehabisan RAM karena render paralel; batasnya di [[Animation_VFX_SFX_Workflow]] 2.2.

## 2026-12-23 — Boarding Axe `v6`: Semua Serangan Dibuat Ulang di Blender & Terpasang
- **Tipe:** revisi user (baru: `stage/clips/BoardingAxe{Swing2,Swing3,CleaveDown}_v6.py` + klip & `.blend`-nya; diubah: `stage/build.py`, `relax.py`, `run.sh`, `Config/Moves/BoardingAxe`, `Config/GripTracks`, `clip_ids.json`).
- **Kata user:** impor ke Studio, fokus perbaiki satu tool (Boarding Axe) dengan alur kerja baru.
- **Isi:** pukulan 1 miring turun → 2 berbalik naik ke bahu → 3 dihantam sampai menancap; Cleave Down kini melompat lebih tinggi. Tiap pukulan mulai dari pose akhir pukulan sebelumnya. Damage, jarak, dan waktu kena tidak berubah; jejak bilah menyala sedikit lebih lama mengikuti ayunan baru.
- **Alat diperbaiki:** putaran senjata bisa terbalik antar kunci (kapak berputar liar), siku melompat di antara dua kunci rapat, kamera preview tidak ikut maju.
- **Teruji:** 4 klip lulus `pose_check` di boneka & avatar; direkam di Play dari belakang, samping, depan: combo diam, combo sambil jalan, skill, klik telat; isi skrip Studio = repo. **Belum:** kena musuh sungguhan, HP, gamepad, 2+ pemain. Klik sangat telat (≥ 0,2 dtk sesudah boleh lanjut) masih membuat kapak terangkat dulu lalu turun lagi.

## 2026-12-23 — Panggung Animasi di Blender + Video Ekspektasi User
- **Tipe:** alat & alur kerja, **tanpa perubahan di game** (baru: `animations/stage/`, `source/clip_io.py`, [[Ref_Expectation_Slash]]; diubah: `pose_kit.py`, [[Animation_VFX_SFX_Workflow]] 2, 2.2, 4, 7, 8).
- **Kata user:** alur animasi jelek dan semuanya masih cacat; video TikTok = ekspektasi; ingin preview di Blender sebelum masuk Studio; tanpa mocap.
- **Hasil:** badan R15 dengan kendali yang bisa ditarik, senjata asli, 3 kamera, jejak tebasan, ekspor balik ke `.rbxmx`. Contoh: `BoardingAxeSwing1_v6`.
- **Teruji:** klip lama terbaca sama persis di Blender; ekspor ulang identik; `v6` lulus `pose_check` di boneka & avatar; keluaran `tool_clips.py` tidak berubah. **Belum:** diunggah atau dicoba di Studio, dinilai user, tool selain kapak. "Gerak saat ditahan" 7,1 (patokan sementara maks 6).

## 2026-12-23 — Senjata Berat Dua Tangan (`v5`), Shiftlock Melee, Bidik Senjata Api
- **Tipe:** revisi user + fitur (baru: `AimConfig`, `GripTracks`, `AimSimulation`, `GripSimulation`, `ArmIk`, `AimLockService`, `AimController`, `AimState`, `Ui/Cursor`, `rigs.py`, `grip_tracks.py`, `run.sh`; diubah: `tool_clips.py`, `pose_fix.py`, `pose_check.py`, `Config/Moves/*`, `MoveSimulation`, `WeaponController`, `GameInput`).
- **Kata user:** senjata berat dua tangan, pose lain masih awkward, tangan kapak "twirling" setelah memukul; kamera shiftlock untuk melee, tombol tahan untuk ranged.
- **Penyebab cacat:** klip diuji di boneka, bukan di badan avatar user; pemeriksa tidak mengukur putaran saat pulang (kapak 565–779°, padahal cukup ±170°).
- **Hasil:** 30 klip (kapak, greatsword, tombak dua tangan; dagger dirapikan; langkah samping & serong; pose bidik). Tangan kiri dikunci ke gagang di semua ukuran avatar. Kontrol: [[Combat_Feel_Rules]] 2.9. Ikut hilang: badan bergetar saat menyerang sambil jalan.
- ***(AI)*:** kamera bahu & maju saat membidik, tombol `Aim` ketuk nyala/mati, `L1`, `Left Alt` untuk kursor.
- **Batas pemeriksa dilonggarkan** (diketahui): putaran pulang +110°, lengan–lengan 0,32 stud, arah bilah pedang dua sisi 42°, ujung bilah di tanah untuk badan avatar −0,84 stud.
- **Teruji:** 54/54 pemeriksaan (27 klip × 2 badan); direkam di Play: diam, 3 pukulan, langkah 8 arah, skill, kemudi, renang, Alt/Map/tas; tombol `Aim` di simulator iPhone 13; 2 pemain (tangan teman ±0,02 stud dari gagang). **Belum:** HP asli, gamepad, ping tinggi.

## 2026-12-23 — Mode Unlimited Slots di Panel DEV
- **Tipe:** alat uji (diubah: `HotbarService`, `DevService`, `InventoryActionService`, `EquippedTool`, `MoveSimulation`, `DevPanelController`, `InventoryHudController`, `ToolSkillController`, `GameHudConfig`).
- **Permintaan user:** slot tanpa batas di panel DEV supaya bisa langsung mencoba tool tanpa `Reset Tools`.
- **Isi:** tombol `Unlimited Slots` (bagian `TOOLS`): slot bertambah sesuai kebutuhan, semua tier boleh bersamaan, tool yang sudah dimiliki langsung dipegang. Dimatikan = slot 5 ke atas dibuang. Pemain biasa tetap 4 slot.
- **Teruji (Play 1 pemain):** 32 tool sekaligus, pilih lagi, Reset, ON/OFF, slot tambahan, skill & cooldown slot 5, respawn; 0 error skrip. **Belum:** klik mouse asli, HP, gamepad, 2+ pemain.

## 2026-12-22 — Animasi Tool v3: Bebas Tembus, Mata Bilah Ikut Ayunan, Combo Greatsword
- **Tipe:** revisi user (baru: `pose_fix.py`, `pose_check.py`, `fix_clips.py`; diubah: `pose_kit.py`, `tool_clips.py`, `Config/Moves/*`, `Client/Moves/CaptainsGreatsword`, `AGENTS.md` 2, [[Combat_Feel_Rules]] 2.8 & 8, [[Animation_VFX_SFX_Workflow]] 2.1, 4, 7, [[Content_Workflow]] 2.5).
- **Kata user:** ayunan kedua kapak salah arah bilah, banyak yang menembus, greatsword tanpa ayunan lanjutan.
- **Penyebab:** diukur, 23 dari 25 klip gagal pemeriksaan pertama, kebanyakan menembus badan (sampai 0,5 stud) dan ayunan kedua kapak memukul dengan punggungnya (177°).
- **Hasil:** 29 klip baru, 27/27 klip yang diperiksa lulus. Greatsword 3 pukulan; Lion Leap & Sweep ditulis ulang. ***(AI)*:** damage hantaman ketiga 1,5×; sudut kena pukulan ketiga kapak 70° → 45° karena gerakannya hantaman lurus.
- **Teruji:** `pose_check.py` semua klip; Play 1 pemain dengan tombol asli: combo & jurus kelima tool, menyerang sambil jalan, ketiga pukulan greatsword mengenai musuh (38, 38, 57). **Belum:** HP, gamepad, 2+ pemain, rasa suara.
- **Susulan `v4` (user: "yang ini kenapa masih belum ke fix???"):** pose diam kapak masih cacat: gagang terpuntir 180° sehingga siku naik 115°. Pose diam & jalan kapak, greatsword (85°), dan blunderbuss (76°) dibuat ulang (kini maks 41° saat diam, 52° saat jalan), serangan kapak & greatsword mengikuti. `pose_check.py` kini mengukur siku & goyah; 27/27 lulus. Dilihat di Play: diam, jalan, combo kapak; diam greatsword; diam, jalan, tembak blunderbuss. Combo greatsword `v4` baru dicek lewat gambar pose.

## 2026-12-22 — Animasi 5 Tool Gaya Nightreign, Klip Jalan per Tool, Cahaya Diredupkan
- **Tipe:** revisi user + bug (baru: `pose_kit.py`, `tool_clips.py`, `pose_sheet.py`; diubah: `MoveSimulation`, `MoveEffectController`, `LightPool`, `Fx`, `VfxConfig`, `Config/Moves/*`, `AGENTS.md` 2, [[Combat_Feel_Rules]] 2.7, 3, 8, [[Animation_VFX_SFX_Workflow]] 2.1, 7, [[Content_Workflow]] 2.5).
- **Kata user:** idle canggung, jalan jelek, cahaya terlalu terang, nilai sendiri dulu setiap tes.
- **Hasil:** 24 klip baru (berdiri santai, jalan seirama langkah, lengan saat melompat, kaki saat menyerang sambil jalan, 8 serangan). Lampu L1–L4, cap cahaya, percikan, dan jejak diredupkan. BUG-008 (cahaya tertinggal) diperbaiki.
- **Teruji (Play 1 pemain):** diam, maju, mundur, lompat, serang diam & sambil jalan, ganti tool, siang & malam, jurus ke 4 musuh; terang siang 77 → 94 lalu kembali. **Belum:** HP, gamepad, 2+ pemain, di atas kapal bergerak, rasa suara.

## 2026-12-22 — Referensi Serangan Nightreign untuk Semua Tool
- **Tipe:** desain & aturan, tanpa perubahan kode (baru: `Ref_Nightreign_Attacks`, dihapus 2026-12-23; diubah: [[Combat_Feel_Rules]] 2.6, 3.1, 4.8, [[Animation_VFX_SFX_Workflow]] 2, [[Ship_Components_and_Tools]] 6.2, [[Entities_and_AI]] 3.1, [[Dynamic_Algorithms]] 4.23).
- **Permintaan user:** cari & pelajari video serangan Nightreign, jadikan referensi setiap kali membuat animasi & VFX tool. Algoritma AI berkelompok tetap seperti yang sudah disetujui; tambahan agen dari bedah video ksatria **dihapus** dari desain.
- **Isi:** 9 video ditonton per frame di browser (tidak diunduh): waktu 11 serangan senjata, urutan VFX ±25 jurus, reaksi korban, terang lantai terukur, dan tabel tool kita → serangan acuan *(AI)*.
- **Belum:** suara; Scholar; sebagian senjata & gerak bos hanya dilihat sekilas. Lembar frame hanya ada di PC user.

## 2026-12-22 — Referensi Wajib Dilihat Langsung + Bedah 3 Video (VFX 13 Lapisan, AI Ksatria)
- **Tipe:** desain & aturan, tanpa perubahan kode (baru: [[Ref_VFX_13_Layers]], [[Ref_AI_Knight_Combat]], `References/Videos/`, `.gitignore`; diubah: `AGENTS.md` 1, [[Combat_Feel_Rules]] 4.6, 4.7, 5, 8, [[Animation_VFX_SFX_Workflow]] 2, 9.1, 9.6, [[Entities_and_AI]] 3.1, [[Dynamic_Algorithms]] 4.23).
- **Keputusan user:** gambar referensi di vault boleh dipakai lagi; setiap desain (VFX, SFX, dan lainnya) wajib melihat referensinya langsung.
- ***(AI)*:** VFX L2 ke atas bervolume & berlapis, uji putar kamera, warna status, suara tangkisan beda dari pukulan masuk, pengganti masuk dari samping, balon berpasangan. Angka video diukur; resep Roblox-nya belum diuji.
- **Catatan:** `References/Videos/` tidak di-commit karena repo GitHub publik. Izin `.claude/settings.json` masih menolak `References/Images/`; hanya user yang bisa membukanya.

## 2026-12-22 — 5 Tool Baru Jadi & Terpasang (Batch 1)
- **Tipe:** fitur (baru: `Config/Moves/<Tool>`, `Client/Moves/<Tool>`, `Server/Moves/{BoardingAxe,BoardingPike}`, `generators/Tools.luau`, model + tekstur + ikon + 17 animasi + 40 suara; diubah: `MoveSimulation`, `MoveHitService`, `LightPool`, `VfxConfig`, `ToolsConfig`, `IslandContentConfig`, `Icons`).
- **Isi:** Boarding Axe, Boarding Pike, Dual Dagger, Captain's Greatsword, Blunderbuss: 4 tier, Active Skill, Mastery Tier 4, ada di undian pulau & panel DEV. Detail: [[System_Notes]] "Tool bergerak".
- **Keputusan user:** bentuk lebih realistis (sketsa pertama terlalu kartun), senjata dipanjangkan, Mastery Blunderbuss hanya 2 stack tanpa lompatan, langsung sampai jadi.
- ***(AI)*:** semua angka damage, jarak, waktu, dan bobot undian pulau (2 tiap tool); lampu efek diredupkan karena menyilaukan.
- **Bug ikut diperbaiki:** kill musuh tidak memberi Gold (BUG-007).
- **Teruji (Play 1 pemain):** gerak, damage, dorongan, Mastery Axe & Greatsword & Blunderbuss, tembus musuh Dagger, seret 3 musuh Pike, cahaya padam lagi, 40 suara termuat; 0 error skrip. **Belum:** tombol `R` & klik asli, malam hari, damage dinding Pike T4, HP, gamepad, 2+ pemain, rasa suara.

## 2026-12-22 — Desain AI Combat Berkelompok (Musuh, Crew AI, Guard)
- **Tipe:** desain, tanpa perubahan kode (diubah: [[Entities_and_AI]] 1.1, 1.2, 3.1; [[Dynamic_Algorithms]] 4.23 & 5; [[Config_Design]]).
- **Keputusan user:** AI bergiliran menyerang, mundur supaya temannya menggantikan, dan membagi sasaran; berlaku untuk kedua pihak dan semua jenis musuh; mundur dipicu tekanan tersembunyi (tanpa posture bar); batas penyerang per pemain 1 / 2 / 3 / 4 menurut mode; tanpa peran komandan.
- ***(AI)*:** lima peran, rumus tekanan & sasaran, jeda antar serangan, aturan keadilan, batas 2 penyerang untuk tim kita, balon teks.
- **Belum ada:** semua kodenya; angkanya baru hitungan, belum diuji.

## 2026-12-22 — Peluang Pulau 50/30/20, Chained Island Jadi Paket, Panel SIM Dihapus, 16 Pulau Terpilih
- **Tipe:** fitur + desain (diubah: `MapGenerator`, `WorldConfig`, `IslandLayoutsConfig`, `WorldService`, `IslandPlanner`, `FortMath`; dihapus: `SimService`, `SimPanelController`, `SimConfig`, folder `Simulations`; desain: [[World_and_Enemies]] 2 & 4, [[Map_and_Exploration]] 2, 4, 5, [[Entities_and_AI]] 1.2).
- **Keputusan user:** tipe pulau 50/30/20 di semua layer; maksimal 1 Chained Island yang ditentukan paling awal dan pulaunya tidak bisa berdiri sendiri; Tipe 3 tidak otomatis Chained Island; syarat Beacon harus masuk akal (Tipe 1 pertarungan saja); guard minimal dari Tipe 2; panel SIM dan aturan pembaruannya dihapus.
- **Revisi user (vault saja):** jenis musuh ditunda dan nanti disebar merata tanpa ikut tema; jumlah musuh 2× usulan; galian Tipe 2 lebih dari 1 dan Tipe 3 lebih dari 2; cerita rantai yang dipakai dulu `LostConvoy`. **Config game belum diubah.**
- ***(AI)*:** rantai urut dari layer dalam ke luar; rincian isi pulau; peluang galian; guard 1 di Tipe 2 dan 2 di Tipe 3.
- **Perbaikan catatan:** Medium = 12 pulau (sebelumnya tertulis 11).
- **Teruji:** 8.000 peta (2.000 per mode): 0 pelanggaran, hasil undian ±50/30/20, ketiga cerita muncul merata; Play 1 pemain di Easy tanpa error skrip. **Belum:** 2+ pemain, mode lain di Play. Pulau terpilih, misi, musuh baru, dan guard belum ada kodenya.

## 2026-12-22 — Cutlass Jadi Senjata Bawaan, Shovel Hanya Menggali
- **Tipe:** fitur + desain (diubah: `ToolsConfig`, `AICrewConfig`, `CrewAiSim`; desain: [[Systems_and_UX]] 1, [[Ship_Components_and_Tools]] 6, [[Entities_and_AI]]).
- **Keputusan user:** semua pemain mulai dengan Cutlass T1; Shovel masuk utility dan tidak bisa menyerang; Mastery Siren Trident = durasi skill lebih lama; formulir tool berbentuk tabel ([[Content_Workflow]] 4.5), kolomnya sama dengan daftar 6.2 (Tier, jenis & jumlah peluru, Inspirasi).
- ***(AI)*:** Cutlass di slot 1, Shovel di slot 2; Cutlass di pulau mulai T2; kru AI ikut memakai Cutlass (damage per detik jarak dekat 12,5 → 18); Siren Trident 5 dtk.
- **Teruji (Play 1 pemain):** isi Hotbar awal, Shovel ditolak menyerang & tetap bisa menggali, Cutlass 18 damage, T1 kedua ditolak, T2 menggantikan T1, reset tool; 0 error skrip. **Belum:** kru AI bertarung dengan Cutlass, HP, 2+ pemain.

## 2026-12-22 — 25 Ide Tool Baru Disetujui (Melee, Ranged, Utility)
- **Tipe:** desain, tanpa perubahan kode (diubah: [[Ship_Components_and_Tools]] 6 & 6.2, [[Systems_and_UX]] 1 & 1.1, [[Content_Workflow]] 4.5).
- **Keputusan user:** 11 melee, 11 ranged, 3 utility beserta skill & Mastery-nya; resource baru `Arrow` dan `Iron Jaw Trap` (stack 10, sekali pakai, semua daratan); skill bisa punya 2 stack dan tidak memakan peluru (kecuali Volley Gun); utility langsung memakai skill. 10 ide lain dibuang.
- ***(AI)*:** nama Venom Dagger, Hunter's Bow, Siren Trident, Endless Volley, Tempest Chorus, Healing Tide; angka cooldown; isi stack Arrow.
- **Belum ada:** angka damage per tier, formulir & sketsa, semua kodenya.

## 2026-12-22 — Laut Tanpa Air Bawaan Roblox
- **Tipe:** perbaikan bug BUG-006 (baru: `Fog/UnderwaterFog`; diubah: `WorldService`, `LobbyBorderService`, `SwimSimulation`, `FogController`, `Seabed`, `WaveConfig`, `WorldConfig`, `source/island_foot.py`, aset `IslandFoot` rev 3).
- **Laporan user:** tekstur laut tiba-tiba tertimpa air buatan Roblox, di Lobby dan Main Game ([[Ref_Bug_Air_Roblox]]).
- **Isi:** Terrain Water dihapus di kedua place. Karena air itu dulu juga menopang renang & kabut, keduanya kini dibuat sendiri: menyelam menahan kedalaman, berhenti saat tombol dilepas, kabut bawah air menutup kejauhan. Tepi kaki pulau di dasar laut tidak lagi terlihat sebagai garis dari atas.
- ***(AI)*:** kecepatan menyelam 16, hambatan air 3,5, warna & jarak kabut bawah air.
- **Teruji (Play 1 pemain):** rekaman 11 detik laut Lobby tanpa petak; jatuh ke air Lobby tetap dikembalikan ke spawn; renang, menyelam, naik, dan keluar lewat pantai di Main Game; 0 error skrip. **Belum:** HP, 2+ pemain, dinilai user.

## 2026-12-22 — Dasar Laut, Kaki Pulau, & Air Dangkal yang Terlihat
- **Tipe:** fitur (baru: `World/Seabed`, `ShoreController`, `Shore/ShoreFoam`, `source/island_foot.py`, `generators/IslandFoot.luau`; diubah: `WorldConfig`, `WaveConfig`, `ShipsConfig`, `WorldService`, `ShipService`, `ShipSimulation`, `SwimSimulation`, `CannonballService`, `OceanRenderer`, `FogController`, `IslandFog`).
- **Keputusan user:** pulau tidak boleh terlihat mengapung; siluet dasar laut dekat pesisir harus terlihat dari atas air ([[Ref_Shallow_Water_Coast]]).
- **Isi:** lantai laut di kedalaman 40, lereng pasir + batu + karang di Fortress & semua pulau, paparan dangkal, air jernih hanya di sekitar pemain saat dekat daratan, buih di garis air, kabut saat menyelam. Pemain berjalan keluar-masuk air lewat pantai; kapal berhenti saat haluan menyentuh pasir.
- ***(AI)*:** semua angka kejernihan, lebar buih, dan kedalaman; air tetap solid selama kubah kabut pulau masih terlihat.
- **Teruji (Play 1 pemain):** renang keluar-masuk pantai, kapal keluar dermaga & kandas di pantai, kubah kabut, 60 FPS di PC, 0 error skrip. **Belum:** tembakan meriam ke pantai, kapal musuh di dekat pulau, HP, 2+ pemain, dinilai user.

## 2026-12-22 — Tools Bebas dari Kunci Tema
- **Tipe:** desain, tanpa perubahan kode (diubah: `AGENTS.md`, [[00_Start_Here]], [[Core_Loop_and_Progression]] 5, [[Systems_and_UX]] 1.1, [[Ship_Components_and_Tools]] 6, [[Content_Workflow]] 4.5).
- **Keputusan user:** tools boleh bertema fantasi sejak Mode Easy supaya pemain langsung merasakan serunya; kapal, komponen, musuh, class, dan Crew AI tetap terkunci sampai `UnlockedLateGame`.
- **Isi (usul AI, disetujui user):** bentuk tool tetap cocok di dunia bajak laut, kekuatannya ikut tier yang sama, dan tool pirate biasa tetap ada.
- **Belum ada:** tool fantasi apa pun di Main Game.

## 2026-12-22 — Border Lobby & Kapal (pemain tidak bisa masuk ke air)
- **Tipe:** fitur (baru: `LobbyBorderService`, `lobby/Server/Border/{Outline,ShipRing}`; diubah: `LobbyConfig`, `CrewService`, `PlotService`, `LobbyCameraController`).
- **Keputusan user:** border pulau cukup persegi sederhana (pojok daratan boleh tidak terjangkau); dermaga wajib mulus; tiap kapal punya border sendiri saat berkumpul sebelum berlayar.
- **Isi:** dinding tak terlihat; dermaga dibaca dari lantainya sendiri; pintu di papan titian tertutup saat Staging. Yang tetap jatuh ke air, atau respawn saat Staging, dikembalikan otomatis.
- **Tambalan:** celah di bukit timur (pemain jatuh menembus pulau) ditutup collider + 3 batu karang; pindaian per 1 stud di area pulau tidak menemukan lubang lagi. Tampilannya belum dilihat.
- ***(AI)*:** kapal tetap bisa dinaiki dari dermaga di luar Staging; orang luar di kapal yang ditutup dipindah ke dermaga; tepi pantai barat & timur di luar X ±130 tidak terjangkau.
- **Teruji (Play 1 pemain):** penelusuran 79 ribu titik dari dermaga tidak menemukan celah keluar; lompat ke 12 arah di kapal tetap di dek; respawn saat Staging kembali ke dek; 0 error skrip. **Belum:** 2+ pemain, HP, dinilai user.

## 2026-12-22 — Aturan Baku Animasi, VFX, Cahaya, & SFX (acuan Elden Ring + Nightreign)
- **Tipe:** desain, belum ada kode (baru: [[Combat_Feel_Rules]]; diubah: [[Animation_VFX_SFX_Workflow]], `AGENTS.md`, [[00_Start_Here]]).
- **Keputusan user:** animasi, VFX, dan SFX mengikuti Elden Ring & Nightreign secara baku; setiap efek harus terasa dan menerangi sekitarnya. Menggantikan aturan lama "tanpa `PointLight`" dan "VFX hanya pendukung".
- **Isi:** waktu serangan & jeda kena dari data game, tingkat cahaya L0–L4, lapisan & fase efek, palet, sistem suara per bahan, tabel serempak, batas kilat, daftar periksa, dan efek lama yang belum patuh.
- ***(AI)*:** semua angka lampu, anggaran partikel, pengali siang, dan palet; nilai lampu asli Elden Ring tidak dipublikasikan.
- **Diperiksa:** wawancara tim efek FromSoftware dibaca langsung; jeda kena & waktu serangan dihitung ulang dari datanya; batas `Range` 120 diukur di Studio. **Belum:** angka lampu dicoba di game, siang/malam, dan HP.

## 2026-12-22 — Tool 4 Tier (+N), Skill Sejak Awal, & Jumlah Tool per Pemain
- **Tipe:** fitur + desain (baru: `ToolDropService`, `World/ToolRoller`; ditulis ulang: `ToolsConfig`; diubah: `ToolSkillsConfig`, `IslandContentConfig`, `CrewScalingConfig`, `CrewScaling`, `IslandContentService`, `IslandPlanner`, `HotbarService`, `ToolFactory`, `ToolPickupService`, `ToolSkillService`, `PropFactory`, `InventoryHudController`, `LootSim`, `MapSampler`).
- **Keputusan user:** 4 tier (putih, biru, ungu, emas) dengan tier dasar per senjata dan +N per upgrade; skill sejak senjata didapat; Mastery di T4; T4 hanya dari upgrade; biaya T1 → T4 10 material + 575 Gold; jumlah tool = rata-rata pulau × (1 + 0,5 × (pemain − 1)).
- **Isi:** Cutlass kini ditemukan di pulau; tier tool diundi menurut urutan pulau yang dikunjungi; Hotbar berbingkai warna tier dan +N.
- ***(AI)*:** damage Cutlass 18 / 24 / 31 / 40, Slash Dash 40 / 54 / 70 / 90, Flintlock 35 / 46 / 60 / 78, Shovel 15 / 22 / 29 / 37; 2 tool per titik; jarak kunjungan 60 stud; senjata di tier dasarnya 3x lebih sering.
- **Belum ada:** Blacksmith (jadi emas hanya dari panel DEV), Mastery, skill Flintlock.
- **Teruji (Play 1 pemain):** `SIM` Easy: 13 / 19 / 33 / 59 tool untuk 1 / 2 / 4 / 8 pemain; 9 pulau dikunjungi berurutan dan tier-nya mengikuti tahap; kru 8 (lewat panel DEV) memunculkan semua 51 tool; ambil Flintlock +1 dari tanah; tier lebih rendah ditolak; Slash Dash Cutlass T1 = 40 damage; 0 error skrip. **Belum:** HP & gamepad, 2+ pemain sungguhan, dinilai user.

## 2026-12-22 — Audit Kode: Ketahanan, Bug Kecil, & Perapihan
- **Tipe:** perbaikan + refactor, tanpa mengubah angka balancing atau tampilan (baru: `ServerBoot`, `ActionServer`, `Interaction`, `Utils/Safe`, `World/{Placement,WalkSpeed}`, `InteractionConfig`; pindah: `AssetStore` ke `Shared/Utils`; dihapus: `code/legacy`).
- **Keputusan user:** pemain yang terputus menjatuhkan tool temuannya supaya bisa diambil kru. *(AI)*: di laut jatuh di dek kapal; tool bawaan tidak ikut jatuh; tool jatuhan tidak memberi amunisi bonus lagi.
- **Data & sesi:** server menunggu simpan yang masih berjalan sebelum tutup; profil yang diambil server lain = pemain dikeluarkan; server live menolak pemain bila sistem wajibnya gagal dimuat; teleport balik ke Lobby yang gagal = kick.
- **Ketahanan:** satu musuh, kapal, atau kru AI yang error tidak lagi mematikan loop semuanya.
- **Bug:** Beacon tetap menyala bertahap selama masih ada yang menahan; statistik damage tidak menghitung kelebihan damage; timer isi ulang container lama tidak berlaku lagi; kapal wave boleh mundur lewat layer terkunci; kecepatan jalan (bawa peti, tumbang, panel DEV) tidak saling menimpa.
- **Teruji (Play 1 pemain, Lobby & Main Game, 0 error skrip):** kemudi, meriam, tambal, ambil tool, container, Beacon, tumbang & bangkit, kapal tenggelam, wave, kru AI, tool jatuh di dek (ikut bergerak) dan saat pemain di laut. **Belum:** data & teleport di server live, 2+ pemain, kapal wave mundur di tepi layer, damage kandas, statistik damage, place design.

## 2026-12-20 — Showcase Sihir "Arcane Staff" di Place Design
- **Tipe:** showcase, **bukan** fitur game (baru: `src/magiclab/`, `assets/vfx/`, `assets/audio/magic/`, `assets/audio/mixkit.py`, `assets/animations/Magic*`, `source/{animate,magic_moves}.py`; diubah: `design.project.json`, `cutlass_lunge.py`, `cutlass_mix.py`, `to_rbxmx.py`).
- **Keputusan user:** tiru efek & SFX dua video selebay mungkin; 1 tongkat 5 jurus, suara gelap & berat, kilat layar persis video, di place design saja. Animasi, VFX, SFX, dan musuh organik masih tahap coba-coba; selera wajib dicatat di vault.
- **Isi:** tombol `1`–`5`, arena + 8 boneka yang hanya dibuat saat Play, 19 tekstur, 5 animasi, 5 suara. Resep & jebakannya: [[Animation_VFX_SFX_Workflow]] 9.
- **Teruji (Play 1 pemain, lewat rekaman):** 5 jurus tampil & melukai boneka, 60 FPS di PC, 0 error skrip, frame dibandingkan dengan video. Hasil animasi & suara Cutlass tetap sama persis. **Belum:** didengar langsung, HP, 2+ pemain, dinilai user.

## 2026-12-20 — Cutlass T1–T3 & Slash Dash di Main Game
- **Tipe:** fitur (baru: `ToolSkillsConfig`, `DashSkillSimulation`, `EquippedTool`, `ToolSkillService`, `ToolSkillController`, `Skills/SkillRig`, `SpatialAudio`, `source/to_rbxmx.py`; diubah: `ToolsConfig`, `ToolFactory`, `WeaponService`, `WeaponController`, `BeaconEffect`, `TreasureController`, `Icons`, `ShipSimulation.deckVelocity`).
- **Keputusan user:** gaya `v2` disetujui ("oke sudah cocok") dan dipasang.
- **Isi:** tahan `R` / `L2` / tombol layar → lepas → melesat 28 stud menembus semua musuh. 1 animasi + 7 suara diunggah; jejak bilah, debu, percikan, getar & FOV ringan; tombol dengan cooldown.
- ***(AI)*:** 70 damage, cooldown 8 dtk, damage Cutlass 18 / 24 / 31; dilepas terlalu cepat = tetap menebas begitu penuh; pedang baru bisa didapat dari panel DEV.
- **Teruji (Play 1 pemain):** menempuh 27,9 stud, 3 Skeleton kena dalam satu dash dengan 3 suara, cooldown menolak, ganti tool membatalkan, jalan di kapal diam & melaju. **Belum:** didengar langsung, HP & gamepad, 2+ pemain.

## 2026-12-20 — Workflow Animasi, VFX, & SFX + Pratinjau Cutlass Lunge
- **Tipe:** desain + aset, belum ada kode game (baru: [[Animation_VFX_SFX_Workflow]], [[Ref_Combat_VFX_and_SFX_Videos]], `assets/animations/`, `assets/audio/weapon/`).
- **Keputusan user:** animasi & SFX diutamakan, VFX ringan; Active Skill Cutlass Tier 3 = slash dash gaya Sea of Thieves yang menembus semua musuh di jalurnya (`v1` berupa tusukan ditolak), baja + debu + percikan tanpa air, suara tajam & cepat; ElevenLabs paket gratis hanya untuk mencari gaya; setiap revisi dicatat di Log Gaya.
- **Isi:** animasi R15 dari pose + IK, suara dirakit dari rekaman ElevenLabs lalu diukur, video pratinjau `CutlassLunge_v2.mp4` (3 boneka, 28 stud, dua sudut kamera).
- **Teruji:** 22 pemeriksaan suara lulus, lembar frame dilihat. **Belum:** `v2` dinilai user, dipasang di Roblox.

## 2026-12-20 — Fortress Terbengkalai Sebelum Beacon Menyala
- **Tipe:** fitur + model (baru: `World/FortRestore`, `source/fortress_ruin.py`; diubah: `FortressService`, `FortGateService`, `FortBuildService`, `MerchantService`, `DevService`, `Compartments`, `FortMath`, `FortressSim`, `FortressConfig`, `FortGatesConfig`, `source/fortress*.py`, `generators/Fortress.luau`).
- **Keputusan user:** Fortress dimulai terbengkalai (lumut tebal, bendera jatuh, debris, gerbang hancur, tembok retak). Beacon menyala = langsung berganti ke versi bersih **tanpa transisi** (user akan menambah cinematic). HP tembok & gerbang tidak ikut pulih.
- **Isi:** HP awal 1200 / 3000 (`StartLevel` per bagian), 4 gerbang 0 HP; Merchant Fortress & tiang bangunan baru muncul setelah Beacon menyala. Tombol DEV `Reset to Abandoned`, 3 baris baru di SIM Fortress.
- **Perbaikan:** bagian yang hancur tidak lagi pulih gratis saat Workshop dibeli.
- **Terpasang di Main Game** (`FortressKit` `91822365178312`), sekaligus tekstur hutan yang dulu belum terunggah (`assets/models/textures_fortress/`).
- **Teruji (Play 1 pemain):** tahan `E` di Beacon → versi bersih, Layer 2 terbuka, HP tetap 1200; gerbang depan dibangun lagi dengan 10 Wood; 60 FPS di PC; 0 permukaan bertumpuk. **Belum:** HP, 2+ pemain, place design.

## 2026-12-20 — Monolith Beacon & Kabut Terdorong Keluar
- **Tipe:** model + fitur + refactor (baru: `BeaconConfig`, `World/Monolith`, `Client/Beacons/{BeaconEffect,BeaconWave}`, `BeaconController`, `source/monolith.py`, `generators/Monolith.luau`, `assets/audio/world/`; diubah: `BeaconService`, `WorldService`, `IslandFog`, `WorldConfig`, `FortressPlan`).
- **Keputusan user:** Beacon = menara suar batu polos tanpa ukiran, jangkar, atau kuningan; magis hanya saat menyala supaya terasa benar-benar mengusir kabut; Beacon Fortress pindah dari atap ke halaman bawah.
- **Isi:** celah antar balok menyala bertahap selama tombol ditahan → hening 0,35 dtk → api, pilar cahaya, dan cincin yang melebar; kubah kabut kini terdorong keluar, bukan menyusut. Tampilan sepenuhnya di klien.
- ***(AI)*:** Final Island 1,3× dan ungu; letak di Fortress `(-20, -32)`, kiri tangga besar; suara dibuat dari rumus.
- **Teruji (Play 1 pemain):** tahan 3 dtk di Fortress sampai Layer 2 terbuka; nyala di pulau dilihat dari dalam dan dari laut; naik ke undakannya; 0 tumpukan. **Belum:** suara didengar langsung, tampilan Final Island, HP, 2+ pemain.

## 2026-12-19 — Retakan Universal Tingkat 1–5
- **Tipe:** model + refactor (baru: `World/DamageMark`, `World/GateMarks`, `source/damage_mark{,_sheet}.py`, `generators/DamageMarks.luau`; dihapus: `World/HoleDisc`; diubah: `HullService`, `FortressService`, `FortGateService`, `HullConfig`, `FortressConfig`, `FortGatesConfig`).
- **Keputusan user:** lubang bulat diganti satu desain retakan yang cocok di semua bahan dan dipakai di semua yang bisa di-repair; ukurannya mengikuti komponen (kapal kecil, tembok besar).
- ***(AI)*:** gerbang Fortress ikut retak di kedua sisi daunnya; arah tiap retakan diputar supaya tidak kembar.
- **Teruji (Play 1 pemain):** tingkat 1–5 di tembok, tingkat 1 & 5 di kapal (dek & lambung), tambal sebagian lalu sampai hilang, retakan gerbang ikut berayun. **Belum:** gerbang rusak karena serangan musuh sungguhan, HP, 2+ pemain.

## 2026-12-19 — Fortress Hutan Tropis, Barrel Stok, & Area Barracks / Workshop
- **Tipe:** fitur + model (baru: `World/BuildArea`, `Fort/CrewTraining`, `source/fortress_{jungle,jungle_tex,yards}.py`; diubah: `FortressPlan`, `FortBuildsConfig`, `FortressConfig.Barrels`, `FortBuildService`, `FortStorageService`, `WeaponService`, `CrewAi/Fight`, `FortressSim`, `fortress*.py`, `generators/Fortress.luau`).
- **Keputusan user:** Storehouse diganti barrel di 4 titik tiap lantai yang beda dari barrel pulau; Barracks & Workshop menjadi area terbuka yang dibeli (awalnya kosong); tangga teras 3 ke pinggir kiri sejajar tembok; batu lebih gelap & suasana hutan tropis, bukan gurun; silau di depan benteng utama dikurangi.
- ***(AI)*:** sampai guard ada, Barracks menaikkan damage senjata kru 10 / 20 / 30%.
- **Teruji (Play 1 pemain):** jalur ke 12 barrel, atap, belakang area, dan dari pantai tembus; membeli Barracks level 1–2 dengan Gold; area level 3 tampil; 60 FPS di PC; 0 permukaan bertumpuk. **Belum:** HP, 2+ pemain, berjalan & kamera langsung oleh pemain.

## 2026-12-19 — Permukaan Bertumpuk di Model Fortress Diperbaiki + Aturan Ketat
- **Tipe:** perbaikan model + aturan (baru: `source/zfight.py`; diubah: `source/fortress*.py`, `common.py`, `parts.py`, `FortressLayout`, `FortressLayoutConfig.Core`, `generators/Fortress.luau`).
- **Keputusan user:** bagian yang bertumpuk harus digeser jelas atau beda ukuran, dan dijaga aturan ketat ([[World_Art_Rules]] 1.1).
- **Sebab:** muka atas pagar tembok tepat sebidang dengan balok abu-abu yang hanya ada di game, jadi tidak terlihat di Blender. Pemeriksa juga menemukan tumpukan tipis lain (pita batu, strap, lantai, bendera).
- **Isi:** balok layout kini tak terlihat, intinya lebih kecil 0,2 stud per sisi (`Fortress.Core`); semua tumpukan di mesh dipisah `≥ 0,1` stud. Pemeriksa membatalkan ekspor bila ada pelanggaran.
- **Teruji:** 0 tumpukan (gerbang utuh & jebol); Play 1 pemain dilihat dari 7 sudut (dekat & jauh). **Belum:** model Lobby & kapal belum diperiksa, jalan kaki & kamera pemain sesudah perubahan.

## 2026-12-19 — Place Design: Fortress Bisa Diedit di Studio
- **Tipe:** alat + refactor, cara main tidak berubah (baru: `Config/Plans/FortressPlan`, `src/design/`, `design.project.json`, `tools/design_plan.py`; diubah: `FortressLayout`, 6 Config yang kini membaca letak dari Plan, `luau_config.py`, `generators/Fortress.luau`).
- **Keputusan user:** place ketiga untuk desain pulau & Fortress yang bisa diedit langsung; mulai dari Fortress.
- **Isi:** 234 balok, 32 penanda, dan 14 tanaman bisa digeser; contoh jadinya di sebelahnya. Cara sinkron: [[Rojo_and_MCP_Workflow]] 5.
- **Teruji:** data lama = data baru (selisih < 0,001 stud). Geser, putar, ubah ukuran, gandakan, hapus, penanda, dan tanaman terbaca lalu tampil di Main Game saat Play (1 pemain); editan uji sudah dikembalikan. **Belum:** pulau, dan menjalankan ulang skrip Blender dari Plan.

## 2026-12-19 — Model 3D Fortress & Gerbang Berayun
- **Tipe:** aset + fitur (baru: model `Fortress` & `FortGates`, skrip Blender `source/fortress*.py` + `luau_config.py`, `generators/Fortress.luau`, `World/{AssetStore,GateLeaves}`, `FortGateController`; diubah: `FortressLayout`, `FortGateService`, `FortGatesConfig.Swing`, `FortressLayoutConfig.Core`, `FortressConfig.Crack.Lift`).
- **Keputusan user:** pendekatan disetujui (tembok batu krem, atap merah bata, gerbang 3 keadaan; balok layout tetap menjadi kolisi; meriam & Merchant masih greybox). Hasil akhirnya **belum dinilai user**.
- **Isi:** 86 mesh, 41.396 tris (target awal ±30.000), ukuran & jalur tidak berubah. Ditambahkan palem, semak, dan 27 lentera.
- **Teruji (Play, 1 pemain, PC, Easy):** 28 jalur ke semua tempat, pemain berjalan ke atap 14 dtk, kru AI menyusul ke atap, gerbang buka/tutup/jebol/utuh lagi, `Beach Raid` menjebol Front lalu menyerang Inner Gate, `Raid the Fort` merusak tembok, retakan terlihat, kamera di dalam keep. **Belum:** menembak meriam Fortress setelah model terpasang, FPS di HP, 2+ pemain.

## 2026-12-19 — Kastil Dirampingkan, Pantai Keliling, & Gerbang (greybox)
- **Tipe:** fitur + perbaikan (baru: `FortGatesConfig`, `FortGateService`, `Enemies/{Barriers,Route}`, `World/Surface`; diubah: `FortressLayoutConfig`, `LandBrain`, `EnemyService`, `CrewAi/{Body,Places}`, `FortBuildsConfig.MaxPerFort`, panel DEV, tab `SIM` `Fortress`).
- **Keputusan user:** pantai di semua sisi; kastil lebih kecil dan teras 2 & 3 di tengah; tanpa rongga; Barracks & Workshop maksimal 1 per Fortress; gerbang bisa dibuka-tutup pemain dan harus dihancurkan musuh darat; sisanya disetujui, lanjut ke model 3D.
- **Isi:** kastil 160 × 172 → 128 × 132, teras 2 118 × 112 → 82 × 70, 4 gerbang ([[Ship_and_Fortress]] 5.4). Jalan reruntuhan ke atas tembok dihapus supaya gerbang tidak bisa dilewati.
- **Diperbaiki:** kru AI yang macet dipindah ke dalam balok teras; kru AI tidak bisa menaiki tanjakan; musuh bisa memukul pemain di lantai lain.
- **Teruji (Play, 1 pemain, PC, Easy):** 0 rongga tertutup (pindai 2 stud), semua tempat tercapai jalan kaki (dermaga → atap 206 stud, → meriam belakang 256 stud), 4 Skeleton menjebol East lalu Inner Gate, buka/tutup/tambal gerbang, kru AI mengikuti ke 7 tempat berbeda lantai, jalur peluru 6 meriam bersih pada 180–340 stud, Raider merusak tembok, tab `SIM`. **Belum:** 2+ pemain, HP & gamepad, mode lain, balancing HP gerbang.

## 2026-12-19 — Fortress Menjadi Kastil 3 Teras + Pantai, HP per Bagian (greybox)
- **Tipe:** rombak (baru: `World/{Compartments,HoleDisc}`; ditulis ulang: `FortressLayoutConfig`, `FortressConfig`, `FortBuildsConfig`, `FortressService`, `FortBuildService`, `FortStorageService`, `FortressSim`; diubah: `CannonService`, `HullService`, `CannonAim`, `ShipBrain`, `WoodRepair`; dihapus: `Fort/{BuildModels,Defenses,SiteTypes}`, panel pilihan bangunan, Remote `FortAction`).
- **Keputusan user:** bentuk kastil sungguhan dengan pantai untuk musuh darat; pertahanan hanya Cannon dulu dan harus diduduki; titik gerbang dihapus; Storehouse selalu ada & tanpa batas slot; Workshop menaikkan HP maksimum tiap bagian; HP Fortress terbagi dan ditambal seperti kapal; guard = NPC yang diselamatkan, dibagi tugasnya oleh hive mind ([[Entities_and_AI]] 1.2, belum dibuat).
- **Isi:** [[Ship_and_Fortress]] 5 & 5.3. Lubang kapal dan retakan Fortress kini memakai hitungan yang sama.
- **Teruji (Play, 1 pemain, PC, Easy):** semua tempat tercapai dengan jalan kaki (uji jalur), bangun meriam dengan Gold, duduk & menembak, jalur peluru 6 meriam, tambal retakan, Raider mengitari & merusak 6 bagian, Workshop 3000 → 5400 HP, Storehouse 400 Wood, lubang kapal masih normal, tab `SIM`. **Belum:** 2+ pemain, HP & gamepad, mode lain, balancing.

## 2026-12-19 — Fortress Baru, 8 Titik Bangun, Peta 3× & Kapal 2× (greybox)
- **Tipe:** fitur (baru: `FortBuildService`, `FortStorageService`, `Server/Fort/`, `World/{FortressLayout,CrewStock,WoodRepair,WorldLabel}`, `FortBuildController`, `FortressLayoutConfig`, `FortBuildsConfig`, Remote `FortAction`; diubah: `StorageService`, `FortressService`, `TransferService`, `EnemyShipService`, `ShipBrain`, panel DEV).
- **Keputusan user:** Fortress dikerjakan sebelum Final Siege; jarak hex 320 → 960; kecepatan kapal 30 → 60; kru memilih isi 8 titik dengan Gold; layout polos harus disetujui sebelum model dibuat ([[Content_Workflow]] 2.4); Blueprint setelah MVP.
- **Isi:** Fortress ±160 × 140 dengan tembok yang bisa dijalani, dan 8 jenis bangunan × 3 level ([[Ship_and_Fortress]] 5.3). Kapal musuh ikut dipercepat dan membidik tepi Fortress, bukan tengahnya.
- **Teruji (Play, 1 pemain, PC, Easy):** pilih, tuang, ganti & kembali 50%, rusak, perbaiki dengan Wood, Storehouse, Cannon + Chain Net menenggelamkan Raider, Skeleton mati di gerbang, Workshop, pesan Gold kurang, tab `SIM` `Fortress`, kapal 60 kn di 60 FPS, air laut 74 MB. **Belum:** 2+ pemain (patungan), HP & gamepad, efek Thick Wall saat diserang, peta 4 layer, balancing.

## 2026-12-19 — Perapihan Kode & Catatan (hemat token)
- **Tipe:** refactor, cara main tidak berubah (baru: `Utils/{Prompts,Flat,RisingRoll}`, `Greybox.screen`, `GameShared/WorldProgress`, `Client/{ActionClient,LocalCharacter}`, `Simulations/SimInput`; dihapus: `Waves/WaveChance` dan 7 fungsi yang tidak dipakai).
- **Isi:** 14 tombol interaksi dan semua layar UI greybox memakai pembuat yang sama; undian Aggressive Wave menjadi modul umum untuk event acak lain. Semua `ScreenGui` greybox kini `ZIndexBehavior = Sibling`.
- **Vault:** [[Session_Brief]] diringkas dari 23 KB ke ±4 KB; isinya dipindah utuh ke [[System_Notes]]. [[Code_Map]] baru: daftar modul siap pakai.
- **Teruji (Play, 1 pemain, PC):** properti 17 jenis tombol interaksi sama sebelum & sesudah; Main Game: wave, tab `SIM`, kamera meriam, HUD; Lobby: Play Menu dari Map Table. **Belum:** HP & gamepad, 2+ pemain.
- **Ditunda:** memecah `CrewService`, `CannonController`, `DevService`, `HudMotion` sampai filenya perlu diubah.

## 2026-12-19 — Aggressive Wave Diundi Acak, Menggantikan Skor Pulang (greybox)
- **Tipe:** rombak (baru: `Waves/WaveChance`, `WaveTimingSim`; diubah: `AggressiveWaveService`, `AggressiveWaveConfig.Trigger`, `BeaconService.Lit`, panel DEV & `SIM`; dihapus: `ReturnIntentService`, `ReturnScore`, `ReturnSim`, `CrewScaling.waveScore`).
- **Keputusan user:** waktu aman 7/7/5/5 menit (Easy→Extreme) sejak awal sesi dan setiap wave selesai; setelah itu diundi tiap 12 detik mulai 10%, +5% tiap gagal, +7% tiap Beacon (tidak dihitung selama waktu aman); undian ditahan selama ada pemain yang jauh dari kapal atau kapal di Fortress. Detail: [[Dynamic_Algorithms]] 2.3.
- **Diganti:** berlabuh di Fortress tidak lagi mengakhiri cooldown; kru tanpa harta kini bisa diserang. Kekuatan wave tidak berubah.
- **Alat:** tombol DEV `Skip Wave Safe Time` + sisa waktu & peluang di info panel; tab `SIM` `Wave Timing` (pengganti `Return Score`).
- **Teruji (Play, 1 pemain, PC, Easy):** waktu aman dari awal & setelah wave, undian naik 5%, ditahan di Layer 1 & saat jauh, langsung diundi saat kembali, Beacon +7%, wave datang & selesai, tab `SIM`. **Belum:** 2+ pemain, mode lain, menunggu 7 menit penuh (dilompati lewat tombol DEV).

## 2026-12-18 — Skala Kru untuk Musuh, Global Timer di Config, & Tes 2 Pemain
- **Tipe:** fitur + tes (diubah: `CrewScaling`, `CrewScalingConfig`, `EnemyFactory`, `EnemyService`, `EnemyShipService`, `IslandPlanner`, `EnemiesSim`, `ModesConfig`, `MapSampler`).
- **Isi:** jumlah & HP musuh darat dan kapal Roaming naik 5% per pemain tambahan ([[Dynamic_Algorithms]] 3.2). `Test Crew Size` di panel DEV kini membagi ulang kapal Roaming juga. `ModesConfig.GlobalTimerMinutes` 35/45/60/70 *(AI)*, belum dibaca kode (menunggu Final Siege).
- **Teruji (2 klien lokal, PC, Easy):** HP musuh sesuai rumus untuk kru 1/2/4; kirim Gold & item (jauh, angka tidak sah, saldo kurang, tas penuh ditolak); jual peti yang dipegang teman (ditolak bila jauh, hasil dibagi rata, dijual bersamaan hanya terjual sekali); meriam terisi tidak bisa direbut dan bebas lagi saat pemakainya keluar game. Tidak ada bug.
- **Belum:** 3+ pemain, HP & gamepad, jaringan lambat, tampilan panel (dites lewat Remote), penilaian angka oleh user.

## 2026-12-18 — Revisi Ship Crew AI (Role = kelebihan, tas, regen) & Kamera Anti-Intip Kabut (greybox)
- **Tipe:** fitur (baru: `CrewAi/{Strength,Bag,Supply,Weapons}`, `Actions/{Repair,Gunnery}`, `Client/Fog/FogCamera`; diubah: `AICrewConfig`, `CrewAiService`, `CannonService`, `TransferService`, `FoodService`, menu kru, tab `SIM` > `Crew AI`).
- **Keputusan user:** Role tidak membatasi tugas, hanya memberi kelebihan; pemain bisa membuka tas AI; AI memakai resource sungguhan; AI tidak makan sendiri, HP pulih pelan (0–100% = 5 menit, semua AI sama) dan bisa diberi makan pemain; kamera tidak boleh menembus kabut.
- **Usulan *(AI)*:** Deckhand +2 slot tas, Boarder 20% serangan 2×, Cannoneer 25% hemat Cannonball, Repairman 2× lebih cepat; AI menyisakan stok di Barrel untuk pemain; barang pemberian pemain tidak disetor; isi tas AI tetap dihitung sebagai stok kru.
- **Teruji (Play, 1 pemain, PC):** semua di atas, meriam pemain tetap normal dan tidak direbut AI, kamera jalan/kemudi berhenti 10 studs sebelum dinding layer, kamera jalan 4 studs di luar kubah pulau. **Belum:** kamera meriam di tepi kabut, 2+ pemain, HP & gamepad, balancing, tampilan 3D (jendela Studio diminimalkan).

## 2026-12-18 — Prototype Ship Crew AI, Tahap 1 (greybox)
- **Tipe:** fitur (baru: `game/Server/CrewAi/`, `CrewAiService`, `CrewAiController`, `AICrewConfig`, `Enemies/Targets`, `CrewAiSim`, Remote `CrewAiAction`; diubah: `LandBrain`, `EnemyService`, `LifeService`, `HullService`, `ContainerService`, `CombatService`, `WeaponService`, panel DEV & `SIM`).
- **Isi:** AI bekerja sendiri di dek (menambal lubang, berkeliling), ikut turun ke pulau, melawan, melindungi lalu me-revive, mundur saat HP rendah, dan bisa ditolong pemain (`H`). Perintah lewat `T` di dekat AI atau kartu di kiri layar: `Follow Me`, `Guard Ship`, `Loot Here`, `Return to Ship`, + `All Aboard`. Ukuran kru untuk kesulitan tidak berubah.
- **Usulan *(AI)*:** sesudah `All Aboard`, AI kembali `Follow` sendiri begitu pemain naik.
- **Cara mencoba:** panel DEV bagian `CREW AI`. AI belum muncul sendiri (`AICrewConfig.StartingCrew` kosong).
- **Teruji (Play, 1 pemain, PC):** semua di atas, AI tetap di dek pada 30 kn, loot disetor ke kapal, Gold dari kill AI, tab `SIM`. **Belum:** 2+ pemain, HP & gamepad, angka balancing. **Belum dibuat:** daftar Tahap 2 di [[Dynamic_Algorithms]] 4.7.

## 2026-12-18 — Desain: Ship Crew AI Ikut ke Pulau & Perintah Kru (belum ada kode)
- **Tipe:** desain (diubah: [[Entities_and_AI]] 1 & 1.1 baru, [[Dynamic_Algorithms]] 4.7, [[Systems_and_UX]] 2, [[Classes_and_Buffs]] 2, [[Config_Design]]).
- **Keputusan user:** semua Crew AI boleh turun ke pulau (sebelumnya hanya di kapal); 1 Crew AI starter gratis; AI **tidak** dihitung dalam kesulitan dinamis (1 pemain + 4 AI = 1 pemain tanpa AI); AI tidak bisa mengambil tool dan memakai paket tool tetap per Role; ada perintah lewat Action Menu (mis. loot lalu bawa ke kapal); target utama intuitif dan gampang dikuasai.
- **Usulan *(AI)*, menunggu persetujuan:** 4 perintah (`Follow` bawaan, `Guard Ship`, `Loot`, `Return`) + tombol HUD `All Aboard`; otak skor prioritas (bertahan → lindungi yang tumbang → revive → lawan → perintah); AI otomatis naik kapal saat berlayar; `Follow` di kapal = AI kerja sendiri di dek sesuai Role dan berkeliling ke titik `CrewPost` (ide user); AI lebih lemah dari pemain (damage ±50%, tier paket = tier kru − 1); starter `Deckhand`.

## 2026-12-18 — Sprint di Lobby (`LB-20`)
- **Tipe:** fitur (baru: `lobby/Client/Controllers/SprintController`, `LobbyConfig.Sprint`, tombol `LobbyHud.SprintControl` dirakit `code/assets/ui/builders/SprintButton.luau`).
- **Keputusan user:** tombol HP buatan sendiri, bukan tombol aksi bawaan Roblox (itu hanya ada lewat Character Controller Library yang masih beta dan mengganti seluruh gerak karakter).
- **Isi:** PC tahan Shift kiri; gamepad tekan L3 (nyala/mati); HP tombol `SPRINT` medallion di kiri tombol Jump bawaan (nyala/mati, cincin emas saat aktif, hanya tampil saat `PreferredInput = Touch`). Kecepatan 16 → 26, FOV melebar 70 → 78 saat lari & bergerak. Shift Lock pindah ke Ctrl (`ShiftLockKeys`). Kecepatan hanya diubah di klien; server tidak memvalidasi (Lobby bukan Server Authority dan tidak ada untungnya curang).
- **Cara mengatur:** `LobbyConfig.Sprint` (`Speed`, `FieldOfView`, `SprintFieldOfView`, `FovTweenTime`, `ButtonGap`, `ShiftLockKeys`).
- **Teruji (Play, 1 pemain, PC):** Shift → 26 & FOV 78, lepas → 16 & 70, Shift Lock tidak ikut menyala; klik tombol HP (dipaksa tampil) nyala/mati; buka Shop saat lari lalu tutup → kamera & FOV normal. **Belum:** HP sungguhan & letak di samping tombol Jump, gamepad.

## 2026-12-18 — Desain: Inbox Dikosongkan (jawaban user, belum ada kode)
- **Tipe:** desain (diubah: [[World_and_Enemies]] 1, [[Core_Loop_and_Progression]] 3 & 6–7, [[Map_and_Exploration]] 4–5, [[Entities_and_AI]], [[Ship_and_Fortress]] 1 & 3.2, [[Systems_and_UX]] 1 & 3, [[Classes_and_Buffs]] 3, [[Dynamic_Algorithms]] 4.12–4.13).
- **Keputusan user:** kuota pulau tetap (Medium L3 dikoreksi ke `8/4` sesuai kode); Gacha Reroll hanya untuk high-tier; Crew AI bergilir 1 slot, ganti tiap 60 menit; layout HUD Main Game disetujui; Black Pearl Chest tidak diberikan ke yang masuk setelah chest digali; **Server Boost dibatalkan**; Cannon & Sail boleh campur jenis; portal kembali ke kapal tetap tutup (jalan keluar: dijemput atau Reset); Beacon Final cukup satu syarat; Beacon Final melemahkan boss **dan** armadanya (HP & damage), tanpa buff kru.
- **Diserahkan ke AI:** Global Timer 35/45/60/70 menit (Easy→Extreme), angka upgrade #17 tetap, NPC Fort disebut "jenis NPC", Black Pearl Chest 5% per sesi di salah satu tanda X Layer 2+, isi condong ke angka kecil.

## 2026-12-18 — Shop Lobby dengan Panggung 3D (`LB-07`, Ship tab jalan, pembelian belum)
- Tombol `Shop` di HUD membuka layar Shop: kamera pindah ke panggung di langit (`ShopConfig.Stage`, Y 420) berisi **model kapal asli** (`ServerStorage.Assets.Ships` disalin `ShipPreviewService` ke `ReplicatedStorage.ShipPreviews`, collider & part transparan dibuang). Putar 360° dengan drag/sentuh/stik kanan, zoom dengan scroll/pinch/trigger; berputar pelan saat diam. Tombol `VIEW ON SHIP` ↔ `VIEW PART`. Semua angka kamera di `ShopConfig.Camera`.
- UI Style C nyata di `StarterGui.ShopMenu` (dirakit sekali oleh `code/assets/ui/builders/ShopMenu.luau`; jalankan ulang = rakit ulang). Kartu item = `ViewportFrame` dengan model yang sama. Tab `Mystic`/`Premium` & kategori `Figurehead` masih "segera hadir". Barang starter tampil `OWNED`/`EQUIPPED`; tombol `+` Black Pearl & beli barang baru memunculkan info.
- Kode: `lobby/Client/Shop/` (`Stage`, `CardView`, `Catalog`, `Text`), `ShopController`, `ShopConfig.Catalog`. `HudMotion`: modal ber-Attribute `KeepWorldVisible` tanpa blur/tilt. `LobbyHudController.setMenuAction` + `showInfo(..., stack)`.
- Podium `ReplicatedStorage.Assets.ShopStage` masih greybox. Tombol X diletakkan di bawah topbar Roblox (Y 74) agar tidak menabrak tombol menu Roblox.

## 2026-12-15 — Desain: Tier & Upgrade Tool, Ship Component Sesi, Beacon Final (belum ada kode)
- **Tipe:** desain (diubah: [[Systems_and_UX]] 1.1, [[Ship_and_Fortress]] 5.1–5.2, [[Map_and_Exploration]] 4.2–4.3 & 5, [[Ship_Components_and_Tools]] 6.1 & 7, [[Dynamic_Algorithms]] 3.4 & 4.9, formulir di [[Content_Workflow]])
- **Keputusan user:**
  - Tool punya 3 tier, naik di Blacksmith (Fortress & beberapa pulau besar) dengan satu jenis Upgrade Material + Gold. Active Skill opsional, hanya di Tier 3.
  - Tier tool temuan mengikuti urutan pulau yang dikunjungi (40% / 40% / 20%), menggantikan aturan layer.
  - Ship Component dibawa seperti Treasure, efeknya sudah tertentu, slotnya terbatas, dan dipasang di Shipwright Fortress dengan Gold pemasang. Kapal hancur = component lepas, mengapung, dan bisa diambil lagi.
  - Beacon Final Island melemahkan boss Final Siege dan membuka voting `Summon Siege` untuk memanggil Final Siege lebih awal (revisi user 2026-12-18, menggantikan Skip Time). Syaratnya antara lain semua Beacon lain menyala.
- **Menunggu user:** [[Inbox]] 15–17.

## 2026-12-14 — Kapal Awal Terpasang di Kedua Place (`SH-02`) & Workflow Konten
- **Tipe:** aset 3D + perbaikan (baru: [[Content_Workflow]], aset `StarterShipKit`, `assets/generators/StarterShip.luau`, `World/CannonFactory`, kit sketsa; diubah: `CannonService`, `ShipSimulation`, `PlotService`, `ShipsConfig`, `CombatConfig`)
- **Keputusan user:** semua isi `Content_Lists/` dibuat lewat formulir → sketsa → model → pasang, dan formulirnya terus berkembang. Helm = buff kapal, Figurehead = buff pemain. Cannon & Sail punya jumlah. Kapal awal: 2 cannon sejajar, 1 layar putih, 1 barrel, figurehead kosong.
- **Isi:** greybox kapal pemain diganti model (8.427 tris). Mesh hanya tampilan, kolisi memakai `Collider_*`. Meriam diambil dari `ShipComponents.<CannonId>`. Tangga tali di sisi kanan bisa dipanjat dari air (berenang ke sana, lalu Space). Letak lubang, kursi meriam, dan titik muncul mengikuti bentuk baru. Batas dek sekarang dari lambung, bukan lebar layar.
- **Cara mengatur:** letak meriam & lubang di `ShipsConfig`, jarak kursi di `CombatConfig.Cannon.Build.SeatBack`. Bentuk kapal: ubah `source/starter_ship*.py`, lalu jalankan ulang generatornya di kedua place.
- **Teruji (Play, 1 pemain, PC):** kemudi, berlayar & belok, lompat di dek saat melaju, duduk & menembak, kena tembakan musuh, 6 lubang, tambal, naik dari air di kedua sisi, kapal di slip Lobby. **Belum:** tembakan kena musuh dengan meriam baru, 2+ pemain, HP, performa 16 kapal di Lobby.

## 2026-12-14 — Kamera Tidak Menembus Dunia & Batas Zoom (kedua place)
- **Tipe:** perbaikan (baru: `CameraConfig`, `Shared/Utils/CameraZoom`, `LobbyCameraController`, `CameraController` Main Game)
- **Keputusan user:** zoom out maksimal setengah dari sebelumnya (128 → 64 stud) di kedua place.
- **Penyebab tembus:** kamera bawaan Roblox hanya berhenti di part yang terlihat dan berkolisi, sedangkan dunia Lobby memisahkan mesh (tanpa kolisi) dan `Collider_*` (transparan). Kini kamera Lobby tertahan semua part berkolisi, kecuali tiang tipis.
- **Cara mengatur:** `CameraConfig` (`MaxZoomDistance`, `Collision`).
- **Teruji (Play, 1 pemain, PC):** 240 arah kamera di 5 tempat Lobby (Plaza, tangga, dermaga, dalam & depan Crew Hall) tanpa tembus; batas 64 aktif di kedua place. **Belum:** HP, gamepad, rasa saat dimainkan.

## 2026-12-14 — Kapal Musuh Kebal Melee & Damage Meriam ke Darat Dipisah (Main Game, greybox)
- **Tipe:** balancing (diubah: `CombatConfig`, `CombatService`, `CannonballService`, `CannonService`, `WeaponService`, `EnemyService`, `EnemyShipService`, `WeaponController`)
- **Keputusan user:** kapal musuh tidak bisa diserang jarak dekat; damage meriam ke musuh darat dipisah dari kapal dan diperkecil.
- **Cara mengatur:** `CombatConfig.Cannon.LandDamage` (20 *(AI)*; ke kapal tetap `Damage` 60) dan `CombatConfig.Melee.HitsShips` (`false`). Musuh baru wajib mengisi `Kind` (`Land` / `Ship`) saat `CombatService:Register`.
- **Teruji:** (Play di build lokal dengan kapal tiruan, 1 pemain) Shovel ke Skeleton 60 → 45, ke kapal musuh tetap 300; peluru meriam ke Skeleton −20, ke kapal −60. **Belum:** place asli lewat Rojo, HP, rasa & keseimbangan angka 20.

## 2026-12-14 — Loot, Musuh, & Ambang Wave Menurut Ukuran Kru (Main Game, greybox)
- **Tipe:** `Feature` greybox, **Multiplayer Scaling masih `Sebagian`** (baru: `CrewScalingConfig`, `Server/CrewScaling`; diubah: `IslandPlanner`, `LootRoller`, `IslandContentService`, `ContainerService`, `TreasureService`, `ReturnIntentService`, `AggressiveWaveService`, `GameSessionService`, `EnemyFactory`, `EnemyService`, `EnemyShipService`, semua simulasi)
- **Keputusan user:** makin banyak pemain, peluang tool naik linear, tier Treasure naik (jumlahnya tetap), resource naik sedikit, dan ambang wave ikut naik. Tool tier tinggi lebih sering di layer dalam. Aturan lama "jumlah tool tetap" tidak berlaku. Rumus: [[Dynamic_Algorithms]] 3.2 & 3.4.
- **Musuh:** jumlah dan HP masing-masing +5% per pemain tambahan *(AI)*; kapal wave tidak ikut.
- **Cara mengatur:** semua di `CrewScalingConfig`. Peti baru `Legendary Chest` (1200 Gold).
- **Panel:** `SIM` punya masukan `Players` di `Loot`, `Enemies`, dan `Return Score`; `DEV` > `WORLD` punya `Test Crew Size` & `Real Size` (membagi ulang isi pulau & kapal Roaming).
- **Teruji (Play, 1 pemain, PC, mode Easy):** isi pulau untuk kru 1 = 14–16 tool, kru 8 = 40–42; 6 galian sebagai kru 8 semuanya naik tier; simulasi 1, 2, 4, 8 pemain sesuai rumus; wave tetap muncul, HP-nya tidak ikut naik, dan tidak terhapus saat kapal Roaming dibagi ulang; jumlah & HP musuh untuk kru 1, 4, 8 sesuai rumus. **Belum:** kru sungguhan 2+ pemain, HP, rasa & keseimbangan angkanya.
- **Belum dibuat:** tool tier 2+ selain Iron Shovel; pemain AFK masih ikut dihitung.

---

# Daftar Judul di Arsip ([[Changelog_Archive]])
- 2026-12-14 — Kamera Tidak Menembus Dunia & Batas Zoom (kedua place)
- 2026-12-14 — Skor Pulang Aggressive Wave: Meter "Menuju Fortress" (Main Game, `GM-19` greybox)
- 2026-12-14 — Invite Langsung Membuat Kru (Lobby, `LB-04`)
- 2026-12-13 — Teleport Lobby → Main Game Aman Gagal & Bisa Dites di Studio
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

## 2026-12-13 — Panel Developer (Main Game, hanya Studio)
- **Tipe:** `Feature` alat uji (baru: server `DevService`, `World/SeaFinder`; klien `DevPanelController`; `GameShared/FlySimulation`; `Config.Dev`)
- **Isi (tombol `F2` atau `DEV`):** terbang + kecepatan, kecepatan jalan, kebal, pulihkan HP; lompat ke Layer 1..n / Final (maju & mundur, bisa ikut membawa kapal); teleport Fortress, kapal, pulau berikutnya, X terdekat; isi/kosongkan Backpack & stok kapal, Treasure langsung di tangan; panggil kapal ke laut terdekat, ke dermaga, atur HP, tenggelamkan; munculkan semua X, isi ulang container.
- **Kontrak baru:** Remote `DevAction` (tanpa penerima di luar Studio); Attribute `ShipControls.<Kapal>.MoveCount`/`MoveCFrame` (pindah kapal tanpa efek tenggelam); Player `DevFlySpeed`, `DevGodMode`.
- **Keputusan user:** greybox berikutnya cukup bentuk dasar + warna / tulisan, tanpa animasi (aturan di `AGENTS.md` 3). Greybox yang sudah ada tidak diubah.
- **Teruji (Play, 1 pemain, mode Easy):** semua perintah, permintaan tidak sah ditolak, terbang di udara & bawah air, posisi klien = server, pindah saat duduk di kemudi. **Belum:** 2+ pemain, mode 4 layer, layar HP.

## 2026-12-13 — Revisi Prototipe: Panel Slot, Treasure Fisik, & HUD Kapal (Main Game)
- **Tipe:** `Feature` greybox (baru: server `TransferService`, `TreasureItemService`; klien `InventoryPanelController`, `ShipHealthController`, `Ui/SlotGrid`, `Ui/Icons`, `Ui/TopBar`; `shared/Utils/Stacks`. Dihapus: `StorageController`)
- **Keputusan user:** satu bentuk panel slot untuk Backpack, container, barrel kapal, dan teman; jenis resource tidak dibocorkan; stack meluber ke slot kosong di barrel; Hotbar di tengah bawah; kru + kecepatan di bar kecil atas; `Voyage: Easy` dihapus; HP kapal jadi cincin per 300 HP; Treasure = benda fisik tanpa kolisi bernilai Gold tetap yang otomatis masuk daftar kru saat di kapal. Panel jual Merchant dicatat di [[Ship_and_Fortress]] (Planned).
- **Kontrak:** aksi `Transfer` (`Target`, `Take`, `Resource`) & `PlaceTreasure` menggantikan `Store`/`Take`; `Config.Resources` memakai `BagStack`/`BarrelStack`; `StorageSlots` menggantikan `StorageCapacity`.
- **Keputusan *(AI)*, menunggu user:** Backpack maks 1 stack per jenis; stok awal kapal Wood 10 + Food 5; nilai Gold tiap peti; jalan 30% lebih pelan saat membawa; duduk di kemudi menaruh peti; peti yang lepas di laut kembali ke letak aman terakhir.
- **Jebakan:** `WeldConstraint` yang dibuat sesaat setelah `PivotTo` mengunci letak **lama** (peti melayang atau terlas 60 stud dari kapal). Pakai `Weld` dengan `C0` sendiri.
- **Teruji (Play, 1 pemain, PC & simulasi iPhone 17 Pro):** ambil dari crate, Take All/Store All di kapal, peta → gali → angkat → letakkan di dek, peti menempel saat berlayar 30 kn, mati di laut, kapal tenggelam, permintaan tidak sah ditolak. **Belum:** memberi item ke pemain lain (butuh 2 pemain), tumpukan 10 peti, barrel sampai meluber (baru hitungannya), gamepad, HP asli.

## 2026-12-13 — Prototipe Resource, Hotbar, & Peta Harta (Main Game, `GM-08`–`GM-11`)
- **Tipe:** `Feature` greybox (`game/Server/Services/`: `Inventory`, `Storage`, `Container`, `Food`, `Hotbar`, `MapMarker`, `Treasure`, `InventoryAction`; `game/Server/World/`; `game/Client/`; Config `Resources`, `Tools`, `Treasure`, `GameHud`)
- **Keputusan user:** 4 resource (Wood, Food, Cannonball, Bullet); Bag & kapal tanpa slot, hanya batas jumlah; Bullet terpisah dan terbatas; semua pemain punya Shovel Tier 1; setiap pulau menyembunyikan 1 peta yang memunculkan X di map & minimap.
- **Alur:** ambil isi barrel/crate/pohon buah → Bag → simpan ke barrel kapal (stok bersama). Peta di balik batu → X → 5 galian → peti. Mati: isi Bag kembali ke kapal. Kapal tenggelam: stok 0.
- **Keputusan *(AI)*, menunggu user:** X dibagi ke seluruh kru; regen HP alami mati (makan = heal); Shovel tidak hilang saat mati; peti sementara berisi resource; Bag & Hotbar disembunyikan di HP selama memegang kemudi; semua angka awal.
- **Jebakan:** `InputContext` khusus klien jangan di bawah `Player`; server mencetak `Unknown action nil` terus-menerus. Taruh di `ReplicatedStorage.Inputs` (`GameInput`).
- **Teruji (Play, 1 pemain):** seluruh alur di atas, 11 permintaan tidak sah/salah ke Remote, spam dibatasi, tata letak di simulasi iPhone 17 Pro. **Belum:** 2+ pemain, sentuhan & performa di HP asli, gamepad, isi ulang container (180 detik), keseimbangan angka.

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

## 2026-12-13 — Pulau Lobby & 2 Fishbone Dock Dibangun Ulang (`LB-01`, `LB-02`, `LB-03`)
- **Tipe:** `Environment Art` (Place 1 Studio, `code/assets/models/LobbyIsland.*`, `FishboneDockKit.*`, `code/assets/generators/FishboneDock.luau`)
- **Pulau:** teras balok batu + slab rumput + kantong pasir, 13 mesh, kolisi Part tak terlihat; letak & tinggi 3 tingkat tetap, quay melebar jadi 212 stud, undakan rendah di tepi air. 65 `AO_*` ditata ulang dengan variasi ukuran.
- **Dermaga:** `ProceduralModel` `FishboneDock` (2 dermaga, panjang 215, 16 slip) dengan Attribute ukuran; `HarbourPlatform` setinggi 9 stud di tengah (crane, tangga 12 stud).
- **Cahaya:** siang cerah (`ClockTime` 13.6, langit biru, `Clouds`); `ColorShift` oranye dihapus.
- **Dihapus:** pulau `Part`/`WedgePart`, dermaga v1, `DockKit` lama, langit senja.
- **Teruji (Play, 1 pemain):** spawn → Plaza → quay → panggung → cabang → dek kapal, papan & mannequin, Staging, naik dari air di undakan dan tangga cabang (maju + lompat), ganti ukuran plot. **Belum:** 2+ pemain, performa HP.

## 2026-12-13 — Arah Gaya Baru: Tekstur Lembut, Pulau Teras Balok, 2 Dermaga
- **Tipe:** `Docs / Art Direction` (keputusan user; hanya `AGENTS.md` & `vault/`, Studio belum diubah)
- **Keputusan user:** tekstur dermaga pertama terlalu realistis; dermaga jadi **2 × 4 plot × 2 sisi**; seluruh pulau dibangun ulang jadi teras balok batu; cahaya **siang cerah**; satu panggung tinggi di antara dermaga; ukuran plot bisa diatur user tanpa merusak model.
- **Aturan:** [[World_Art_Rules]] bagian 1, 2, 5.1, dan 6 ditulis ulang; layout di [[Core_Loop_and_Progression]]; referensi [[Ref_Lobby_Dock_and_BlockIsland]].
- **Contoh gaya** (render Blender) dibuat untuk disetujui sebelum pembangunan.

## 2026-12-13 — Fishbone Dock 16 Plot & Plot Showcase (`LB-02`, `LB-03`, menutup BUG-004)
- **Tipe:** `Feature / Environment Art` (Place 1 Studio, `code/assets/models/FishboneDockKit.*`, `LobbyConfig.MaxPlayers` 15 → 16)
- **Aset:** satu kit Blender PBR `FishboneDockKit` (`108896352170907`, 13 modul / 22 mesh, 2 tekstur bersama `DockWood` & `DockTrim`); master di `ServerStorage.Assets.DockKit`.
- **Dunia:** `Workspace.Lobby.Docks.FishboneDock` (`MainPier` 26 × 400 stud + `Terrace` ujung dengan menara cahaya & crane, `FingerPier1..16` dengan papan naik, tangga air, bollard, lentera) dan `Lobby.Showcases.Showcase1..16`. Lantai Y 4, jarak antar-cabang 50 (bersih 42). Kolisi = Part `Collider_*` tak terlihat.
- **Teruji (Play, 1 pemain):** slip 1 + kapal, papan statistik, mannequin, jalan quay → cabang → dek, naik dari air (maju + lompat), `Host` → `Start` → Staging di dek kapal. **Belum:** 2+ pemain dan performa di HP.
- **Keputusan user:** jarak dermaga yang jauh diatasi dengan **tombol Sprint** (`LB-20`).

## 2026-12-13 — Aturan Baku 3D Dunia & Terrain (`World_Art_Rules`)
- **Tipe:** `Docs / Art Direction` (keputusan user; hanya `AGENTS.md` & `vault/`)
- **Perubahan:**
  - Semua preferensi dunia dari referensi *Arcane Odyssey*, *Deepwoken*, *World // Zero*, dan hutan berkabut disatukan di [[World_Art_Rules]]; [[Asset_Pipeline]] D.1 dan standar visual di `Design/` kini hanya menunjuk ke sana.
  - Keputusan user: bentuk faset sederhana + PBR kasar yang padat; suasana berbeda per pulau (tidak semuanya tropis); daun memakai cara kit `AO_*`, bentuk pohon mengikuti tema pulau.
  - Bagian 5 memuat cara membangun bangunan: grid & ukuran *(AI)*, kit modular dengan bahan per tema, jenis bangunan, interior, kolisi, dan urutan kerja. Keputusan user: kit bentuk sama dengan bahan beda per tema; semua bangunan bisa dimasuki (lengkap hanya yang berfungsi); naik ke atas hanya lewat jalur yang dibuat.
  - AI dilarang membuka `vault/References/` kecuali filenya diberikan user. Ukuran Fishbone Dock dipindah ke [[Core_Loop_and_Progression]], bentuk `StarterShip` ke [[Ship_and_Fortress]].

## 2026-12-13 — Play Menu & Bar Staging Final (`LB-04`): `StarterGui.PlayMenu`, Quick Stats, Tooltip Kaya
- **Tipe:** `Feature / UI` (`StarterGui` Place 1, `code/src/lobby/Client/PlayMenu/`, `PlayMenuController`, `CrewService`, `HudMotion`, `UiConfig`, `CrewConfig`, `Types`)
- **UI:** greybox diganti `PlayMenu` (objek nyata, 29 potongan baru terunggah — ID di [[Asset_Pipeline]] B): 4 kartu mode, segmen Public/Friends/Invite Only, Crew Size, Current Crew, AI Berths, Active Crews + Join Requests, Quick Stats, Fill This Berth, bar `ALL ABOARD`, `Toast`. Layout HP lewat Attribute `CompactPosition`/`CompactSize`/`CompactTab`/`CompactHidden`/`CompactOnly` dengan tab Voyage/Crew/Crews.
- **Animasi & hover:** stagger kartu/slot/baris, cross-fade sisi kanan, penanda segmen bergeser, pop pilihan, hitung naik statistik, bar Staging meluncur dari bawah (HUD ditahan tersembunyi). Hover menampilkan rekor per mode, isi kru, alasan terkunci, dan fungsi tombol.
- **`HudMotion`:** tooltip bertajuk multi-baris (teks atau fungsi, Attribute `TooltipSide`), `tip`, `hideTooltip`, `slideIn`/`slideOut`, `slideTo`, `holdHud`, `setLayoutScale`. Semua skala per objek kini dikalikan dalam satu `UIScale` (Roblox hanya memakai satu, jadi hover + AutoScale + popover sebelumnya saling menimpa). `offscreenDelta` dihitung dari posisi rumah (HUD dulu gagal tersingkir bila disembunyikan saat masih di luar layar).
- **Kontrak:** `CrewMemberInfo.Stats: MemberStats?` (ringkasan `Utils/StatsSummary`), hanya dikirim ke sesama kru dan ke host untuk pemohon join. Tidak ada Remote baru. `CrewConfig.BonusAiSlots = 1` *(AI)* sementara.
- **Belum:** Ship Crew AI belum ada di kode (`State.AiCrew` kosong; tampilannya sudah diuji dengan data contoh). Staging baru diuji dengan data tiruan (BUG-004). Uji 2 pemain sungguhan belum.

## 2026-12-13 — Revisi CurrencyHud 2 Kapsul Style C (`LB-05`, `LB-06`), Caption Invite (`LB-13`) & Animasi `HudMotion`
- **Tipe:** `UI / Polish` (`StarterGui` Place 1, `code/assets/ui/`, `UiConfig`, `HudMotion`, `CurrencyHudController`, `LobbyHudController`, Figma `dAdEUOtngKXnFN67doLH2E`)
- **Perubahan:**
  - `CurrencyHud` dipecah menjadi 2 kapsul Style C terpisah: `PearlCard` (perkamen terang + `Medallion` + `IconPearl` `86573359882748`) dan `BlackPearlCard` (perkamen walnut gelap `BlackPearlFrame` `83214087647471` + `Medallion` + `IconBlackPearl` `128581324134393` + `BuyButton` `+`), dengan pemisah ribuan (`1,250`).
  - `LobbyHud.RightMenu` membungkus `InviteButton` (`"INVITE FRIENDS"`) dan badge kecil `InviteBenefit` (`"Sail with friends for +Crew Buffs!"`) di dalam `InviteGroup`.
  - Animasi diselaraskan penuh dengan `HudMotion` & langsung di-sync ke Studio: `HudMotion.bindHover` (`CardHoverScale = 1.03`) + tooltip adaptif anti-terpotong (muncul di bawah bar atas / flip ke kiri di tepi kanan), `pop` simultan pada angka & `Badge` saat saldo naik, `AnchorPoint = (0.5, 0.5)` untuk `Badge`/`BuyButton`, serta `bindButton` & 4-Way HUD Retraction aktif tanpa warning.

## 2026-12-12 — Optimisasi Vault & Konsolidasi Aturan AI
- **Tipe:** `Docs / Workflow` (disetujui user; hanya `AGENTS.md` & `vault/`)
- **Perubahan:**
  - Aturan proyek disatukan ke `AGENTS.md` (~5 KB) tanpa aturan duplikat/default; `vault/01_LLM_Rules.md` dihapus sehingga bacaan awal sesi cukup [[Session_Brief]].
  - 6 referensi yang sudah di-merge/diimplementasi dipindah utuh ke `vault/References/Archive/` (tetap bisa dilihat user di Obsidian, tidak dibaca AI); opsi *Style B* yang ditolak dibersihkan.
  - [[00_Start_Here]] dijadikan indeks GDD statis; protokol update per-milestone dipangkas ke maks 2 file rutin (`Changelog` maks 5 entri + `Session_Brief`); [[Design_Backlog]], [[Asset_Pipeline]], dan file `Design/` dibersihkan dari sejarah keputusan lama yang sudah batal (*zombie history*).

## 2026-12-12 — Kit Vegetasi & Batu Pesisir PBR Pulau Lobby (Gaya *Arcane Odyssey*)
- **Tipe:** `Feature` / `Environment Art` (Place 1 Studio & `code/assets/models/`; tidak ada perubahan `code/src/`)
- **Aset Blender 5.3 (`1 unit = 1 stud`, PBR `1024×1024`):** `AO_PalmTall` (`107444829385642`, 2.758 tris), `AO_PalmTwin` (`104812967692905`, 4.403 tris, berbagi tekstur palem), `AO_TropicalBush` (`74420958144966`, 1.520 tris, berbagi `FoliageCore`), `AO_CoastalRock` (`108321397360859`, 1.178 tris), ditambah promosi `AO_CanopyTree` (`87959916042294`).
- **Place 1 (`Lobby`):** 5 master prefab dipasang di `ReplicatedStorage.Assets.Nature` (tanpa `PackageLink`, daun/pelepah `AlphaMode = Transparency` + `DoubleSided = true`); 54 instance & file `Lobby*` lama dihapus; **65 instance** ditata via *raycast* di 3 tingkat `Workspace.Lobby.Island` dengan menjaga sightline tengah, Tavern, pad Plaza, pantai Training Dummy, dan pangkal Dock tetap bersih.

## 2026-12-12 — Uji Coba Pohon Standar Baru (PBR Realistis + Alpha Cutout Gaya *Arcane Odyssey*)
- **Tipe:** `Asset Pipeline` + `Prototype Visual` (Place 1 Studio)
- **Hasil:** Pohon kanopi `AO_CoastalTree_Test` (`87959916042294`, 4.921 tris, 3 mesh, `28.2×26.5×25.6` studs, full PBR + daun `AlphaMode = Transparency` dua sisi) dibuat di Blender 5.3, diimpor via Open Cloud, dan di-ACC user sebagai standar kit vegetasi baru.

## 2026-12-12 — HUD Lobby Ringkas di HP
- **Tipe:** `Bugfix` (`HudMotion.autoScale` + `StarterGui` Place 1)
- **Perubahan:** Skala mengikuti sisi terpendek layar (min `0.5`); pada sisi < `UiConfig.CompactMaxSide` (`500`) container memakai Attribute `CompactPosition` / `CompactAnchorPoint` (`LeftMenu` naik, `Logbook` pindah ke kanan `Shop`). Preview Edit memakai `StyleSheet` `ReplicatedStorage.HudPreviewStyle` + `StyleQuery` `HudPhone`.

## 2026-12-12 — Referensi: Deskripsi Teks untuk AI, Gambar Hanya untuk User
- **Tipe:** `Docs / Workflow`
- **Perubahan:** Blok **Deskripsi gambar** ditambahkan pada 29 gambar referensi; pembacaan `vault/References/Images/` diblokir untuk AI; aturan **Pendekatan Dulu** ditambahkan ke `AGENTS.md`.

## 2026-12-12 — Hemat Token: Arsip Changelog & Aturan Baca Sesuai Kebutuhan
- **Tipe:** `Docs / Workflow` (disetujui user; hanya vault & `AGENTS.md`)
- **Perubahan:**
  - Entri Changelog lama dipindah **utuh** ke [[Changelog_Archive]]; `Changelog.md` hanya memuat entri terbaru + daftar judul arsip.
  - Bacaan wajib awal sesi kini hanya [[Session_Brief]] dan `AGENTS.md`; file lain dibuka sesuai tugas.
  - Aturan hemat konteks ditambahkan di `AGENTS.md` bagian 1.

## 2026-12-12 — Standar Modelling Baru: Blender → `.glb`, Realistis & Bertekstur, Gaya *Arcane Odyssey*
- **Tipe:** `Design Decision` (arahan user; hanya vault, tidak ada perubahan `code/src/` atau Studio)
- **Keputusan:**
  - Semua model dibuat di Blender dulu, lalu diekspor `.glb`, baru masuk Studio — termasuk bangunan, benteng, dermaga, dan tebing.
  - Model tidak boleh terlalu low-poly dengan tekstur simpel/minimalis; wajib realistis dan bertekstur.
  - Gaya bangunan mengikuti *Arcane Odyssey*: *trim framing*, bahan 70/20/10, dermaga kayu rustik, integrasi tebing & upgrade visual.
- **Dibatalkan:** "stylized low-poly", palet gradasi `256×256`, "hindari PBR", dan bangunan/pulau dari rakitan `Part`/`WedgePart`.
- **Di-merge ke:** [[Asset_Pipeline]] bagian D & D.1 (spesifikasi utama), `AGENTS.md`, [[Map_and_Exploration]], [[Ship_and_Fortress]], [[Design_Backlog]], dan semua referensi 3D terkait. Angka ukuran tekstur & jumlah segitiga adalah usulan *(AI)*.
- **Terbuka:** kapan pulau & vegetasi Lobby yang sudah ada dibuat ulang ([[Inbox]]).

## 2026-12-12 — Langkah Desain 1 Lobby: Pulau 3-Tingkat, Laut Tropis & Kit Vegetasi Blender di Place 1
- **Tipe:** `Feature` (world build Studio; tidak ada perubahan `code/src/`). Dibuat Antigravity (model, upload, rakit, tata vegetasi), lalu dilanjutkan Claude dari tahap QA karena usage Antigravity habis.
- **Aset Blender 5.3** (`code/assets/models/Lobby*.glb`, palet bersama `LobbyNature_Palette.png`): `LobbyPalmTall`, `LobbyPalmTwin`, `LobbyCanopyTree`, `LobbyFluffyBush`, `LobbyCoastalRock` — kelimanya ter-upload & `Approved` (ID di [[Asset_Pipeline]]); template di `ReplicatedStorage.Assets.Nature`, 54 instance di `Workspace.Lobby.Nature`.
- **Studio Place 1:** pulau `Workspace.Lobby.Island` (Tavern Y 18 → Plaza Y 9 → quay Y 4 + pantai timur/barat), Lighting Warm Tropical Daylight, 16 ubin laut statis + horizon, anchor `HubSpawn`, `SpawnLocation` di teras Tavern menghadap laut.
- **Perbaikan QA:**
  - Lereng pantai & pipi tangga/seawall (`WedgePart`) terbalik → pantai dibangun ulang sebagai lereng menyambung + sudut `CornerWedgePart`, wedge batu diputar 180°.
  - Tebing belakang & teras tengah melayang, parit kosong antara Plaza dan Tavern → alas tebing diturunkan, `PlazaCenter` diperpanjang.
  - Celah 96 stud antara ubin laut dan horizon (batas Part 2048 stud) → 8 Part horizon rapat.
  - Pemain tembus laut ke void → Terrain Water tak terlihat (bisa berenang & naik ke pantai).
  - `HostMapTable` tertanam di lantai; rumput/jalan sejajar berkedip (z-fighting); sisa rig importer ubin laut dibuang (14.632 → 64 instance, template `OceanPatch` utuh).
- **Verifikasi (Play):** spawn di teras Tavern, turun ke quay & naik lagi lewat tangga, ramp pantai timur, berenang lalu naik ke pantai — semua lolos. Belum diuji di HP.
- **Konsekuensi:** greybox 3 Dock + 15 slip + showcase lama sudah dihapus sesuai rencana Langkah 1, jadi **kapal pemain & Pre-Departure Staging di Lobby belum berfungsi** sampai Fishbone Dock dibuat ([[Bugs]] BUG-004).

## 2026-12-12 — Desain Tata Ruang Baru Lobby: Tavern Hub, Outpost Plaza, Fishbone Dock 16 Pemain & Fitur Retensi
- **Tipe:** `Reference` + `Design Decision` (arahan user; fokus pengerjaan bergeser ke implementasi Lobby; belum ada perubahan pada `code/src/`)
- **Referensi Visual Baru:**
  - Menyimpan foto referensi dermaga tulang ikan kiriman user ke `References/Images/Ref_Lobby_Fishbone_Dock_Pier_2026-12-12.jpg` dan membuat catatan [[Ref_Lobby_Hub_and_Fishbone_Dock]] (ditautkan ke peta navigasi [[00_Start_Here]]).
- **Keputusan Desain Lobby (Di-merge ke [[Core_Loop_and_Progression]], [[Systems_and_UX]], [[Design_Backlog]]):**
  - **Kapasitas & Dermaga Tulang Ikan (16 Pemain):** Naik dari 15 pemain (3 dock terpisah) menjadi **16 pemain** dalam **1 Dermaga Tulang Ikan (*Double-Sided Pier*)** — 1 jalur kayu utama lebar menjorok ke laut dengan cabang *finger pier* **8 plot kiri** dan **8 plot kanan** (`BoatSlip1..16`, `Showcase1..16`). *(AI)* `SlipIndex` diurutkan berpasangan dari pangkal Plaza ke ujung laut agar server kecil tetap terlihat ramai di dekat Plaza.
  - **Sightline 3-Tingkat (5 Detik Pertama):** Elevasi menurun dari **Tavern (atas)** → **Outpost Plaza (tengah)** → **Fishbone Dock & Lautan (bawah)**.
  - **Tavern (Spawn Point & Hub Karakter/Kru/Misi):** Spawn di dalam/depan Tavern; berisi **Bar Utama** (Bartender/Recruiter NPC → Recruit & Manage Ship Crew AI + NPC Crew AI duduk meramaikan meja, `ui: shop`), **Papan Pengumuman** di jalur pintu keluar (Daily Quest + tanda seru kuning mencolok, membuka modal `Quests` yang sama dengan `QuestTracker`), dan **Meja Peta** di tengah (`HostMapTable` → Form Up Crew / Room Code / Quickjoin, `ui: play`).
  - **Outpost Plaza (3 Tenda Tematik, Hall of Fame & Training Dummy):** 3 tenda berkanopi kontras — **Tenda Shipwright** di pangkal Dock (beli kapal, upgrade komponen, Transmog, ganti nama kapal, `ui: shop`), **Tenda Mystic / Fortune Teller** (kanopi ungu/biru + bola kristal → Permanent Buff & Gacha Reroll Stats pakai Black Pearl), dan **Tenda Black Market / Emporium** (aksen emas → Premium Shop Robux); ditambah monumen **Hall of Fame** (Top Longest Winstreak per mode + 3 patung avatar) dan **Training Dummy** (1–2 boneka target di pantai untuk tes Active Skill Class High-Tier).
  - **Navigasi & Shortcut UI:** Tombol UI cepat **`Teleport to Ship`** & **`Teleport to Hub`** (Tavern/Plaza) + ikon navigasi diegetik (`LB-15`..`LB-19`).

## 2026-12-12 — Penyempurnaan Gaya World Build: Resep Campuran *Arcane Odyssey* + *Deepwoken* + *World // Zero*
- **Tipe:** `Reference` + `Design Decision` (disetujui user; poin ke-3 terkait layout vertikal Lobby & bioma Late-Game Fantasy *Vesteria*/*Fantastic Frontier* ditunda dulu)
- **Referensi Visual Baru:**
  - Menyimpan 4 screenshot asli in-game ke `References/Images/`: 2 *Deepwoken* (`Ref_World_DW_IsleOfVigils_2026-12-12.webp`, `Ref_World_DW_LowerErisia_2026-12-12.webp`) dan 2 *World // Zero* (`Ref_World_WZ_CrescentCove_2026-12-12.webp`, `Ref_World_WZ_TownProps_2026-12-12.webp`).
  - Membuat catatan [[Ref_World_Deepwoken_and_WorldZero_Polish]] serta menautkannya ke [[Ref_World_Arcane_Odyssey_Terrain_and_Buildings]] dan peta navigasi [[00_Start_Here]].
- **Keputusan Desain (Di-merge ke Single Source of Truth):**
  - **Struktur Pulau & Benteng = *Arcane Odyssey* + *Deepwoken*:** tetap memakai pulau `Part`/`WedgePart` 3-lapis + *Grass-Cap* tipis (*overhang* tipis) ala *Arcane Odyssey*, ditambah **2–3 variasi warna tipis pada balok batu tebing** serta **kedalaman fisik dinding (*greebling*)** ala *Deepwoken* (bingkai kayu gelap/pilaster batu timbul `+0.25–0.5` stud, jendela/relung menjorok `−0.5` stud) agar benteng/bangunan tidak terlihat rata seperti kardus.
  - **Pohon, Prop & Dekorasi = *World // Zero* (via Blender 5.3 Lokal):** mengganti pohon kotak polos dengan kit mesh Blender 5.3 bertekstur palet gradasi bersih (`256×256`, *non-hardcore*) — pohon palem/kanopi *fluffy* (*spherical vertex-normal transfer*), modul jalan papan kayu, dan lentera hangat. Di-merge ke `AGENTS.md`, [[Asset_Pipeline]], [[Map_and_Exploration]], [[Ship_and_Fortress]], dan [[Design_Backlog]].

## 2026-12-12 — Keputusan Gaya World Build, Terrain Pulau & Bangunan (*Arcane Odyssey* Part/Wedge Modular)
- **Tipe:** `Reference` + `Design Decision` (disetujui user; belum ada perubahan pada `code/src/`)
- **Referensi Visual:**
  - Menyimpan 10 screenshot asli in-game *Arcane Odyssey* (5 terrain pulau: *Shining Plains*, *Limestone Key*, *Elm Island*, *Ravenna Cliffs*, *Wind-Row Ravine*; 5 arsitektur benteng/dermaga/kota: *Fort Castrum*, *Fort Talos*, *Silverhold*, *Palo Town*, *Sailor's Lodge*) ke `References/Images/Ref_World_AO_*_2026-12-12.webp`.
  - Membuat catatan [[Ref_World_Arcane_Odyssey_Terrain_and_Buildings]] dan menautkannya ke peta navigasi [[00_Start_Here]].
- **Keputusan Desain (Di-merge ke Single Source of Truth):**
  - **Tanpa Voxel Smooth Terrain & tanpa tekstur PBR hiper-realistis/hardcore:** seluruh terrain pulau (`GM-05`, `LB-01`) menggunakan rakitan geometris `Part` + `WedgePart` bertingkat dengan 3 lapis material bawaan yang bersih (`Shoreline` `Sand` turun ke bawah palung ombak + `CliffTerrain` `Slate`/`Limestone` + `TopSurface` pelat `Grass`/`LeafyGrass` terpisah agar garis batas rumput-batu tajam dari Drone View) dan 1 landmark siluet utama per pulau.
  - **Arsitektur Modular Berbingkai (*Trim-Framed*):** Fortress, dermaga, dan bangunan Lobby (`GM-02`, `LB-01`, `LB-02`) dirakit dari `Part`/`WedgePart` bermaterial bawaan bersih (`Brick`, `Cobblestone`, `Concrete`, `WoodPlanks`, `Wood`) dengan fondasi miring (*wedge batter*), pilaster sudut, gerigi benteng (*crenellations*), serta tiang pancang & *cross-bracing* dermaga.
  - **Pembagian Peran Blender 5.3 Lokal:** difokuskan untuk aset hero & properti detail (kapal, meriam, Beacon, pohon/vegetasi, barrel, peti, crane, lentera). Di-merge ke `01_LLM_Rules`, [[Asset_Pipeline]], [[Map_and_Exploration]], [[Ship_and_Fortress]], dan [[Design_Backlog]].

## 2026-12-11 — Renang di Permukaan Ombak (Skinned Mesh)
- **Tipe:** `Feature` (permintaan user: renang harus mengikuti mesh ombak, bukan Part/Terrain di bawahnya)
- **Masalah:** Terrain Water renang ada di `SeaLevel - 3.8` (sengaja di bawah palung agar tidak menembus visual), jadi karakter berenang ±4 stud di bawah permukaan ombak yang terlihat.
- **Kenapa tidak menaikkan Terrain Water:** permukaan Terrain akan menembus palung ombak, dan saat kapal turun di palung dek ikut terendam (karakter di dek bisa masuk state Swimming).
- **Kode:**
  - `game/Replicated/SwimSimulation.luau` (baru, `BindToSimulation` server + klien): root di bawah permukaan `WaveMath.getHeight` → `SurfaceSwim = true`, state darat (`Running`, `Freefall`, `GettingUp`, dll.) dimatikan, state dipaksa `Swimming`, AlignPosition Y `SwimFloat` menahan root di `ombak - FloatDepth`. Menyelam melepas tarikan; Jump dekat permukaan → keluar air dengan dorongan naik + grace 0.5 dtk. Constraint `SwimFloat` dibuat server saat `CharacterAdded`.
  - `shared/Config/WaveConfig.luau`: blok `Swim` (`FloatDepth 1.1`, `EnterDepth`, `ExitHeight`, `CaptureDepth 6`, `DiveThreshold`, `JumpOutSpeed 42`, dll.) *(AI)*.
  - `WorldService:Start` & `OceanController:Start` memanggil `SwimSimulation.initialize()`.
- **Verifikasi (Studio Place 2, Play):** uji awal: paksa `Swimming` tanpa mematikan state darat → berkedip ke `GettingUp` tiap frame; dengan state darat dimatikan → stabil & bisa digerakkan input (~17 stud/dtk). Hasil akhir: karakter dijatuhkan dari Y 12 → masuk `Swimming`, stabil `1.0–1.1` stud di bawah permukaan ombak dan ikut naik-turun; tahan W 2 dtk berenang 35 stud ke Fort, Space → naik ke daratan Fort (`Running`, floor `Sand`). Console bersih, `stylua` & `selene` 0 error/warning. Visual (animasi renang di permukaan) belum dicek mata.

## 2026-12-11 — Fix Kapal "Kandas" Saat Mendekati Pulau & Config Ukuran Grid
- **Tipe:** `Bugfix` + `Config` (permintaan user)
- **Masalah:** kapal dianggap kandas hanya karena mendekati pulau — cincin beting (`Shoal`) dihitung dangkal dan probe melihat 6–9 stud di depan haluan. Setelah berhenti flag `Grounded` tidak pernah lepas dan kemudi dikunci, jadi kapal tidak bisa berhenti di pulau tanpa terjebak (BUG-003).
- **Fix (`game/Replicated/ShipSimulation.luau`, `shared/Config/ShipsConfig.luau`):**
  - `isShallow` → `isLand`: hanya Part `Ground` yang membuat kandas; `Shoal` diabaikan kecuali `Grounding.ShoalGrounds = true`.
  - Probe = ujung haluan + `ContactDistance` (2 stud) + `speed × ProbeAheadTime` (0.06 dtk).
  - `Grounded` hanya `true` bila menempel daratan **dan** masih didorong maju (`TargetSpeed > 0` atau masih bergerak); merapat lalu `Anchored` = tidak kandas.
  - Kemudi tetap aktif saat kandas (`GroundedTurnMultiplier = 0.6`), `Deceleration` saat menabrak 80.
- **Config ukuran grid:** `Config.World.Map.HexRadius` diberi blok penjelasan "UKURAN GRID" (lebar sel & lebar peta per layer); `MapGenerator` memberi warning bila prefab pulau terbesar tidak muat di sel beserta nilai minimum yang disarankan. Semua sistem (generator, Boundary Fog, dinding kabut, laut renang) membaca angka yang sama.
- **Verifikasi (Studio Place 2, Play):** kapal 12 kn menuju Fort melewati beting tanpa melambat dan berhenti dengan haluan 1.7 stud dari daratan; `Anchored` → `Grounded = false`; `Sailing` lagi sambil menempel → `Grounded = true` + damage; dibelokkan sejajar pantai → langsung bisa melaju lagi. `stylua` & `selene` 0 error/warning.

## 2026-12-11 — Main Game Tahap 2: Map Generator Hex, Beacon & 2 Kabut
- **Tipe:** `Feature` + `Design Decision` (pendekatan algoritma disetujui user; angka kuota & bobot masih *(AI)*)
- **Kode baru:**
  - `game/Replicated/HexGrid.luau`: matematika hex pointy-top axial bersama server/klien (`ring`, `neighbors`, `toWorld`, `fromWorld`, `layerAt`, `mapExtent`).
  - `game/Server/Map/MapGenerator.luau`: generator **data murni** deterministik per `(mode, seed)` — Fortress di pusat, Final Island di layer terluar (+2 tetangga cincin dikosongkan), penempatan pulau berbobot penalti tetangga, tipe pulau berbobot per layer, 1 Chained Island (2–3 pulau, dijamin ada Tipe 3), Smart Prefab (tidak sama dengan tetangga, paling jarang dipakai), geser & rotasi acak di dalam sel.
  - `game/Server/Services/BeaconService.luau`: Beacon (Tag `Beacon`) dengan `ProximityPrompt` placeholder 3 detik (validasi server: status, layer terbuka, jarak). Fort Beacon membuka Layer 2; semua Beacon Layer N membuka Layer N + 1 (`Workspace.UnlockedLayer`); Final Beacon terkunci sampai semua Beacon lain menyala (`Workspace.FinalUnlocked`).
  - `game/Client/Controllers/FogController.luau`: dinding Boundary Fog greybox di sisi sel terbuka yang berbatasan sel terkunci, Exploration Fog lewat `Lighting.Atmosphere` (bening di Fort & sekitar Beacon menyala), toast progres & peringatan batas.
- **Kode diubah:**
  - `shared/Config/WorldConfig.luau`: hapus `TestIslands`/`OceanSize`; tambah `Map` (HexRadius 320, bobot tipe, Chain, pool prefab greybox), `Beacon`, `Fog`, `OceanMargin`.
  - `shared/Config/ModesConfig.luau`: `IslandQuota` per layer per mode *(AI)*.
  - `game/Server/Services/WorldService.luau`: Fortress + Beacon dibangun saat Init; peta hex dibangun saat `SessionReady` (Attribute `MapSeed`, `MapLayerCount`, `HexRadius`); Terrain Water renang diisi sekali seluas peta mode terbesar (per blok 1024).
  - `game/Replicated/ShipSimulation.luau`: Boundary Fog di simulasi (buang komponen kecepatan keluar saat haluan menuju sel terkunci, dorong ke pusat bila lambung di dalamnya; `Speed` ikut gerak maju nyata) + Attribute `AtBoundary`.
- **Verifikasi:** generator 4 mode × 200 seed → kuota per layer tepat, Final selalu di layer terluar, rantai selalu memuat Tipe 3, deterministik, offset selalu di dalam sel. Play Studio (Easy): 10 daratan + 10 Beacon, hanya Fort Beacon aktif; tahan E → `UnlockedLayer = 2`, dinding kabut pindah 6 → 18 sisi; kapal 30 kn tertahan di batas (Layer 1 di 274 stud, Layer 2 di 791 stud) dengan `Speed = 0`. `stylua` & `selene` 0 error/warning. Visual belum diverifikasi lewat screenshot (tangkapan layar Play beku) — cek manual di Studio.
- **Bug ditemukan:** [[Bugs]] BUG-002 (horizon laut terpotong 2048 stud).

## 2026-12-11 — Lautan Semi-Stylized Skinned Mesh + Ombak Gerstner & Apung 4-Titik Kapal
- **Tipe:** `Feature` + `Asset Pipeline` (keputusan user: Opsi 1 + Gaya A semi-stylized ala *Sea of Thieves*; ada perubahan pada `code/src/` dan Place 2)
- **Aset Blender lokal (`code/assets/models/OceanPatch.blend` & `.glb`):**
  - Grid 15×15 (392 tris, 225 bone rata di bawah batas 256) dengan 3 peta PBR seamless 512×512 (`Ocean_Color.png`, `Ocean_Normal.png`, `Ocean_Roughness.png`).
  - Di-upload via Open Cloud: Model `104191155213467` (**Approved**), peta PBR otomatis (`ColorMap 88191008461045`, `NormalMap 137112689860852`, `RoughnessMap 75366556833955`, `MetalnessMap 122115137675760`). Diperbaiki skala (`280 × 280` stud, jarak bone `20` stud), orientasi identitas, `DoubleSided = true`, non-collidable, lalu disimpan sebagai template di Place 2 `ReplicatedStorage.Assets.OceanPatch`. **Place 2 perlu disimpan.**
- **Kode:**
  - `shared/Config/WaveConfig.luau` (`Config.Waves`, baru): 3 komponen ombak Gerstner berlapis, parameter `Ocean` (ubin 2×2 = 560×560 stud, horizon 4200 stud, `SwimWaterOffset = -3.8`), `Buoyancy` 4-titik (batas pitch `6.5°`, roll `5.5°`, redaman saat kandas), dan `DefaultIntensity` (siap dinaikkan lewat Attribute Workspace `WaveIntensity` saat Random Event Badai).
  - `game/Replicated/WaveMath.luau` (baru): rumus Gerstner deterministik memakai `time()` (sinkron Server Authority, nol alokasi Vector3 di hot loop) dengan koreksi horizontal 1-langkah untuk `getHeight`.
  - `game/Replicated/ShipSimulation.luau`: kapal mengapung & mengangguk/bergoyang halus mengikuti 4 titik sampel ombak (haluan, buritan, kiri, kanan) lewat `ShipFloat` & `ShipOrientation`. `ShipsConfig.Physics.FloatOffset` dinaikkan sedikit ke `1.8`.
  - `game/Server/Services/WorldService.luau`: menginisialisasi `Workspace.WaveIntensity`; Terrain Water diisi di `SeaLevel - 3.8` (`WaterTransparency = 1`, `WaterReflectance = 0`) sebagai lapisan fisika renang native tanpa menembus palung ombak.
  - `game/Client/Controllers/OceanController.luau` (baru): meng-clone `2 × 2` ubin `OceanPatch` (snap per 20 stud mengikuti pemain) dengan peredaman tepi persegi halus menuju 4 bidang horizon tanpa tumpang tindih; VFX busa haluan & jejak buritan (`ParticleEmitter` native ringan); tint bawah air otomatis saat kamera menyelam.
- **Verifikasi (Studio Place 2, Play):** 4 ubin + 4 horizon aktif (`773` bone bergerak, `BoneDeltaY = [-2.84 .. +2.92]` stud), kapal mengapung & bergoyang halus (`MaxPitch = 0.92°`, `MaxRoll = 3.45°`), lompat di dek saat 25 kn di atas ombak tetap stabil (`driftXZ = 0.183` stud), visual deck & Drone View terverifikasi lewat `screen_capture` (nol artefak Terrain Water di palung ombak, busa buritan aktif, nol error console). `stylua` & `selene` 0 error/warning.

## 2026-12-11 — Lighting Tropis Place 2 & Uji Pipeline Blender Lokal (`PirateBarrel`)
- **Tipe:** `Environment / Visual` + `Asset Pipeline` (perubahan di file place **Place 2**, bukan `code/src/`)
- **Pipeline Blender lokal → Studio:** Model 3D *stylized low-poly* `PirateBarrel` (1.696 tris, 4 mesh) dibuat di Blender 5.3 lokal (`code/assets/models/PirateBarrel.blend` & `.glb`), di-upload via Open Cloud (Asset ID `139578843051711`), di-insert ke `Workspace.PirateBarrel`, lalu diverifikasi & diperbaiki warna sRGB, skala (3.50 studs), anchoring, dan penempatan.
- **Lighting Place 2 (Warm Tropical Pirate Daylight, selaras Style C & mobile-first):**
  - `Lighting`: `ClockTime = 15.6`, `GeographicLatitude = 24`, `Brightness = 2.6`, `Ambient = (58,68,84)`, `OutdoorAmbient = (108,124,146)`, `ColorShift_Top = (255,232,196)`, `ColorShift_Bottom = (48,86,112)`, `ShadowSoftness = 0.28`, `ExposureCompensation = 0.08`.
  - Efek ringan: `Atmosphere` (haze horizon tropis), `ColorCorrection` (hangat & vibrant), `Bloom` tipis, `SunRays` tipis, `Terrain.Clouds`, dan `DepthOfField` dimatikan agar ramah mobile & Drone View tetap tajam.
  - `Terrain`: air laut diubah ke biru toska tropis `(22, 138, 168)` dengan transparansi `0.35` agar beting dangkal sedikit terlihat. **Place 2 perlu disimpan.**

## 2026-12-11 — Sistem Gerak Kapal 2 Mode (Anchored / Sailing) & Throttle W/S Bertahap
- **Tipe:** `Design Decision` + `Feature` (keputusan user; ada perubahan pada `code/src/game/` dan `code/src/shared/Config/`)
- **Keputusan user:** Menghapus 3 tingkat layar (`Anchored`/`Half Sail`/`Full Sail`). Kapal kini hanya memiliki **2 mode**: `Anchored` (kecepatan target `0`) dan `Sailing` (kecepatan target `> 0`). Kecepatan diatur dengan `W` (+1 speed) dan `S` (-1 speed), bertahan tetap saat tombol dilepas, dan kembali ke mode `Anchored` ketika diturunkan sampai `0`.
- **Kode:**
  - `shared/Config/ShipsConfig.luau`: mengganti `SailLevels`/`SailNames` dengan `ModeNames` (`Anchored`/`Sailing`) dan `Throttle` (`Step = 1`, `RepeatDelay = 0.22`, `RepeatInterval = 0.08` agar tekan sekali = ±1 dan tahan = naik/turun mulus) *(AI)*.
  - `game/Replicated/ShipSimulation.luau`: mengganti Attribute `Sail`/`PrevSail*` dengan `TargetSpeed` (`0..MaxSpeed`), `Anchored` (`boolean`), `ThrottleHoldDir`, dan `ThrottleTimer` (semua predicted Attribute, aman dari rollback). Saat `Push` atau `Respawn`, `TargetSpeed` kembali ke `0` (`Anchored`).
  - `game/Server/Services/ShipService.luau`: inisialisasi awal `TargetSpeed = 0`, `Anchored = true`.
  - `game/Client/Controllers/ShipController.luau`: menampilkan mode `Anchored`/`Sailing`, kecepatan aktual → target (`Speed: 8 -> 12 kn` saat akselerasi/deselerasi), label tombol sentuh `Speed +`/`Speed -`, hint desktop, dan peringatan kandas terbaru.
- **Verifikasi (Studio Place 2, Play):** awal `0 kn` / `Anchored`; tekan `Speed +` menaikkan `TargetSpeed` dan berubah ke `Sailing` lalu bertahan setelah tombol dilepas; tahan `Speed -` sampai `0` kembali ke `Anchored` (`0 kn`); 0 error console; `stylua` & `selene` 0 error/warning.

## 2026-12-11 — Momentum Lompat di Kapal (Deck Carry), Keluar Kemudi Mulus & Orbit Kamera Drone View
- **Tipe:** `Feature` + `Bugfix` (ada perubahan pada `code/src/game/` dan `code/src/shared/Config/`)
- **Masalah:** (1) Saat melompat di kapal yang melaju/berbelok, hambatan udara `Humanoid` (`Freefall`) mengerem kecepatan horizontal ke 0 sehingga pemain terpental ke belakang (drift >13 stud di 30 kn). (2) Keluar dari `HelmSeat` hanya lewat tombol Jump sehingga karakter ikut melompat & kamera langsung patah kembali ke `Custom`, plus `HelmSeat` bisa auto-sit saat tersentuh. (3) Kamera Drone View terkunci mati di belakang kapal sehingga juru mudi tidak bisa menoleh ke samping/belakang.
- **Kode:**
  - `shared/Config/ShipsConfig.luau`: menambah `DeckCarry` (`AirControlAcceleration`, `MaxForce`, `EdgeMargin`, `MinLocalY`, `MaxLocalY`, `MaxRelativeSpeed`) serta parameter orbit & transisi kamera (`EnterDuration`, `ExitDuration`/`ExitDistance`/`ExitHeight`, `MinPitchDegrees`/`MaxPitchDegrees`, `OrbitSensitivity`, `TouchOrbitSensitivity`, `GamepadOrbitSpeed`, `GamepadDeadzone`) *(AI)*.
  - `game/Replicated/ShipSimulation.luau`: menambah aksi `LeaveHelm` (debounce `PrevHelmUserId` agar tekan `E` saat mengambil kemudi tidak langsung keluar, mencatat niat keluar di Attribute `LeaveCount`) dan `stepCharacterDeckCarry` di `BindToSimulation` — saat melompat di kapal yang bergerak/berbelok, `LinearVelocity` bidang XZ (`DeckCarry`) mempertahankan kecepatan linear + tangensial kapal + kendali udara relatif terhadap dek (state disimpan di Attribute `HumanoidRootPart`: `DeckShip`, `DeckAir`, `DeckRelX`, `DeckRelZ`, `DeckPrevYaw`, `DeckRespawn`), dan otomatis lepas saat mendarat, berenang, atau keluar dari margin kapal.
  - `game/Server/Services/ShipService.luau`: memasang `DeckCarry` (`LinearVelocity` bidang XZ) di `HumanoidRootPart` tiap anggota; binding `LeaveHelm` (`Space`, `E`, `ButtonB`) di `ShipControls` (`Sink = true` agar `Space` tidak memicu `JumpAction`); mematikan `HelmSeat.CanTouch` & `CanCollide`; menonaktifkan state `Jumping` selama memegang kemudi (aktif lagi setelah jeda 0.15 dtk); `dismountHelm` di `PostSimulation` melepas `SeatWeld`, `Sit = false`, dan menyamakan kecepatan XZ karakter dengan kapal (`Y = 0`).
  - `game/Client/Controllers/ShipController.luau`: menambah tombol sentuh `LeaveHelmButton` (`"Leave Helm"`, terikat `InputBinding.UIButton` ke `LeaveHelm`) + memperbarui hint desktop (`Right-drag: look`, `E / Space: leave helm`); menonaktifkan `Jumping` lokal selama di kemudi; orbit kamera Drone View 360° & pitch `18°..72°` dalam koordinat bola beradius tetap (jarak zoom tetap terkunci, tidak berubah saat diputar/scroll) lewat klik kanan mouse (`GetMouseDelta`), seret layar sentuh (multi-touch aman dari tombol UI), dan stik kanan gamepad; transisi masuk & keluar Drone View *ease-out* kubik.
- **Verifikasi (Studio Place 2, Play):**
  - Lompat lurus 30 kn: drift horizontal maks **0.015 stud** (sebelumnya 13.42 stud), puncak lompat tetap normal; `DeckCarry` mati otomatis saat mendarat.
  - Lompat di haluan (`Z = -10`) saat kapal berbelok keras: drift akhir **0.01 stud**.
  - Lompat keluar sisi kapal: `DeckCarry` & `DeckShip` langsung lepas bersih.
  - Keluar kemudi di 30 kn lewat `LeaveHelmButton`: `sawJumpOrAir = false` (tetap `Running` di `WoodPlanks`, nol lompatan), kamera meluncur mulus dari Y=56.5 → Y=13.5 lalu mulus ke `Custom` tanpa patah, `Jumping` aktif kembali setelah keluar.
  - Orbit Drone View: klik kanan mengunci `MouseBehavior.LockCurrentPosition` & melepas ke `Default` saat dilepas; scroll wheel tetap menjaga jarak zoom `89.02` stud. `stylua` & `selene` 0 error/warning.

## 2026-12-11 — Main Game Tahap 1: Kapal Bisa Dilayarkan (Server Authority)
- **Tipe:** `Feature` + `Design Decision` (ada perubahan pada `code/src/`; rencana 3 tahap disetujui user: 1 kapal berlayar → 2 Map Generator hex → 3 meriam)
- **Keputusan:** Place 2 memakai **Server Authority** Roblox (`Workspace.AuthorityMode = Server`, diset user di Studio): server sumber kebenaran, juru mudi merasakan kemudi instan lewat prediksi klien. Input memakai **Input Action System** (`InputContext`/`InputAction`).
- **Kode:**
  - `shared/Config/ShipsConfig.luau` (`Config.Ships`, baru): 3 tingkat layar (`Anchored`/`Half Sail`/`Full Sail`), statistik `StarterShip` (kecepatan, akselerasi, belok, `MinTurnMultiplier`, HP 900, `Draft`), Grounding, Push, fisika apung, kamera Drone View. Angka awal *(AI)*.
  - `shared/Config/WorldConfig.luau` (`Config.World`, baru): permukaan laut, ukuran laut, Fort, pulau uji, lebar/kedalaman beting.
  - `game/Replicated/ShipSimulation.luau` (→ `ReplicatedStorage.GameShared`, baru): simulasi bersama via `RunService:BindToSimulation` — layar naik/turun per tekan, Dynamic Turning, kandas (raycast di depan haluan ke `Landmasses`/terrain lebih dangkal dari `Draft`), damage saat memaksa layar terbuka ketika kandas, Push mundur terukur, respawn di dermaga. Kapal digerakkan `LinearVelocity` (bidang XZ) + `AlignOrientation` + `AlignPosition` sumbu Y (mengapung).
  - `game/Server/Services/WorldService.luau` (baru): greybox laut terrain (sisa terrain lama di place dibersihkan), pulau Fortress + pulau uji dengan cincin beting, `SpawnLocation` dipindah ke Fort.
  - `game/Server/Services/ShipService.luau` (baru): clone kapal sesi di dermaga Fort, `InputContext` "ShipControls" per pemain (aktif hanya untuk juru mudi), prompt **Take the Helm** (hanya anggota kru), lepas kemudi = Jump, prompt **Push Ship** (hanya saat kandas, cooldown), kru diletakkan di `DeckSpawn`, kapal HP 0 → respawn di dermaga.
  - `game/Client/Controllers/ShipController.luau` (baru): kamera Drone View saat memegang kemudi, HUD kapal greybox (kecepatan, layar, HP, peringatan kandas) untuk pemain di atas kapal, tombol sentuh diikat ke `InputAction` lewat `InputBinding.UIButton`.
- **Studio Place 2:** objek prototipe lama di Workspace dipindah ke `ServerStorage.LegacyPrototype` (tidak dihapus); template greybox baru `ServerStorage.Assets.Ships.StarterShip` (haluan −Z, part unanchored + WeldConstraint ke `Hull`). **Place 2 harus disimpan.**
- **Uji Studio (Play, 1 pemain):** spawn di dek, ambil kemudi, W/S tingkat layar, belok D (haluan berputar ±60°, kapal tetap tegak), kandas di beting pulau uji (berhenti + damage 15/dtk saat layar terbuka, 0 saat layar turun, prompt Push muncul), Push melepaskan kapal, tombol sentuh `Sail +` sampai ke server, lepas kemudi (kamera & kontrol kembali), kru tetap berdiri di dek saat kapal melaju, respawn dermaga — semua lolos tanpa error.
- **Belum:** uji multi-pemain (prediksi kapal di klien non-juru-mudi), uji di HP sungguhan, kapal tenggelam karena lubang (sistem repair), muatan hilang saat tenggelam (sistem barrel).

## 2026-12-11 — Animasi UI v2 dari Analisis Frame Video Referensi
- **Tipe:** `Feature` + `Design Decision` (ada perubahan pada `code/src/`; arahan user: atur sesuai filosofi game)
- **Analisis:** video `showcase animasi.mp4` dibedah frame demi frame; hasil, koreksi, dan frame kunci digabung ke [[Ref_UI_Animation_System]] (bagian 10–11, 5 gambar `Ref_UI_Animation_Frames_*`). Koreksi: timing asli lebih cepat; Profile/Settings memakai modal swap; HUD samping justru menyingkir saat party.
- **Kode:**
  - `shared/Config/UiConfig.luau`: timing lebih snappy (HUD 0.18 dtk, modal 0.2/0.1 dtk, tanpa `ModalDelay`) + angka baru (`ModalTilt`, `Swap*`, `EdgePanel*`, `ScrollTo`, `CrossFade*`, `Pop*`, `CountUp`, `Screen*`), layer `Transition = 30`.
  - `shared/Ui/HudMotion.luau`: modal **tilt-settle**; **modal swap** otomatis (modal tidak bertumpuk; `openModal(modal, true)` untuk dialog di atas modal); sub-panel Attribute **`MotionEdge`** meluncur dari tepinya; API baru `scrollTo`, `crossFade`, `pop`, `countTo`, `screenTransition(onCovered)` (layar kayu gelap hangat + slot glow).
  - `CurrencyHudController`: Pearl/Black Pearl yang bertambah dihitung naik + pop.
- **Uji Studio (Play):** buka modal dari tombol HUD (mulai miring -2.5°, skala 0.9 → settle dengan overshoot tipis; HUD keluar serentak), tutup (HUD & blur kembali), swap, `scrollTo`, `crossFade`, `countTo` + `pop`, dan `screenTransition` (menolak transisi ganda) — semua lolos, tanpa error.
- **Belum:** pola party/Staging menunggu desain panel Play Menu di Figma (kontrak di [[Design_Backlog]] `LB-04`); tekstur glow transisi `SH-03`.

## 2026-12-11 — HUD Lobby Dipindah ke StarterGui (Diatur Langsung di Studio)
- **Tipe:** `Design Decision` + `Refactor` (arahan user)
- **Keputusan user:** tampilan HUD harus bisa diotak-atik langsung di Roblox Studio tanpa Play. UI hasil Figma kini objek nyata di `StarterGui` (`LobbyHud`, `CurrencyHud`, `LobbyModals`; tersimpan di file place). Dicatat di `01_LLM_Rules` bagian 1.1 dan alurnya di [[Asset_Pipeline]] bagian B (+ tabel asset ID).
- **Kode:** `LobbyHudController`, `CurrencyHudController`, dan bagian PLAY di `PlayMenuController` menjadi **penyambung** (cari elemen lewat nama → klik, animasi `HudMotion`, data). `Shared/Ui/Skin.luau` dan `Config.Ui.Images` dihapus (tidak dipakai lagi). Panel Play Menu tetap dibangun kode (greybox, belum didesain di Figma).
- **Studio:** `UIPreview_StyleB/C` sudah tidak ada di StarterGui. **Place Lobby harus disimpan** agar HUD tidak hilang.

## 2026-12-11 — Preferensi User Dicatat di Aturan Permanen
- **Tipe:** `Design Decision` (disetujui user)
- **Isi:** `01_LLM_Rules` bagian 1 (gaya visual: Style C, autentik/tidak terlalu rapi, referensi hanya untuk gaya, isi HUD dari kebutuhan vault, menu sekunder di Logbook, nama sesuai fungsi, animasi dari [[Ref_UI_Animation_System]]), bagian 1.1 (Figma dulu; elemen yang sudah ada di Figma tidak di-greybox), dan bagian 8 baru "Preferensi Cara Kerja dengan User". [[Ref_UI_Concept_Pirate_Styles]]: keputusan murni Style C.

## 2026-12-11 — Aset Style C dari Figma terpasang di HUD Lobby
- **Tipe:** `Feature` (ada perubahan pada `code/src/`)
- **Ekspor:** section `RobloxExport` di Figma `Lobby HUD v2` berisi potongan tanpa teks (Medallion, WaxSeal, Panel, HeaderPlaque, Ribbon, PlayScroll, CurrencyFrame, WoodButton, Row) + ikon Classes, Inventory, Invite. Diekspor PNG 2x ke `code/assets/ui/`; ekspor Figma MCP datang di atas latar putih, latar dibuang lokal (asli di `code/assets/ui/raw/`), lalu di-upload ke Roblox. ID aset di `Config.Ui.Images` (+ SliceCenter 9-slice).
- **Kode:** `shared/Ui/Skin.luau` (baru) adalah pembangun UI Style C: `Skin.art` (latar gambar di anak `Art`, 9-slice), `Skin.button`, `Skin.text`, `Skin.icon`, palet `Skin.Colors`. HUD Lobby, HUD mata uang, dan tombol PLAY **dibangun langsung dari aset Figma** (arahan user: elemen yang sudah ada di Figma tidak di-greybox lagi); `Greybox.Theme` dihapus. Panel Play Menu tetap greybox karena belum didesain di Figma. Semua ScreenGui HUD memakai `ZIndexBehavior.Sibling`. `CurrencyHud` > `Container` > `Items` (baru) agar latar tidak ikut UIListLayout. Plakat judul (`Title`) kini Frame > TextLabel `Label`.
- **Aset lama:** 12 upload pertama (latar putih) tidak bisa dihapus/di-archive lewat API (tipe Image tidak bisa di-archive); tidak dipakai.
- **Belum:** ikon Logbook, Shop, dan Quest belum diekspor (batas panggilan Figma MCP paket Starter tercapai) — masih glyph cadangan; slot ID kosong di `Config.Ui.Images.Icons`.

## 2026-12-11 — HUD Lobby v2 Style C + Sistem Animasi UI (HudMotion)
- **Tipe:** `Feature` + `Design Decision` (ada perubahan pada `code/src/`)
- **Revisi desain (arahan user):** tema diganti ke **Style C** (Style B terlalu gothic); tombol Ship → **Inventory** (cek komponen kapal + Ship Crew AI yang dimiliki); tombol Profile dihapus; kartu Daily → **Quest Tracker**; Invite diperkecil & dipindah ke bawah Quest Tracker; tombol **Logbook** (buku) baru berisi Profile & Stats, Redeem Codes, Settings, Updates, How to Play. Mockup Figma `Lobby HUD v2` diperbarui (https://www.figma.com/design/pJp7FXk2DIMR8mJ1wzcjwR?node-id=9-109), termasuk frame `Logbook open`. Detail di [[Systems_and_UX]] bagian 0.
- **Kode:**
  - `shared/Config/UiConfig.luau` (baru, `Config.Ui`): lapisan `DisplayOrder` dan semua angka animasi dari [[Ref_UI_Animation_System]] bagian 8.
  - `shared/Ui/HudMotion.luau` (baru): 4-Way HUD Retraction (container per tepi), modal dengan blur kamera + overlay dim (tap dim = tutup), scale-in bingkai + staggered content, popover, hover/press, tooltip (hanya `PreferredInput` keyboard & mouse), skala HUD otomatis untuk layar HP, pembatalan tween per slot.
  - `lobby/Client/Controllers/LobbyHudController.luau` (baru): greybox HUD v2 dengan nama final ([[Design_Backlog]] `LB-10`–`LB-14`); Invite memanggil `SocialService:PromptGameInvite`; fitur yang belum ada membuka modal info.
  - `CurrencyHudController`: pindah ke kanan atas + `BuyButton`, ikut animasi (tepi atas). `PlayMenuController`: `PlayButton` di `BottomBar` (tepi bawah); panel Play Menu kini modal beranimasi (termasuk dari meja peta dan saat Staging).
  - `shared/Ui/Greybox.luau`: palet `Greybox.Theme` bernuansa Style C.
- **Catatan:** kredit Figma AI habis di tengah sesi (reset 2026-12-12 00:00 UTC); ikon Logbook digambar manual, Quest Tracker memakai ikon gulungan.

## 2026-12-11 — Mockup Figma HUD Lobby v2 (layout dari kebutuhan + material aus) *(AI)*
- **Tipe:** `Design` + `Design Decision` (Belum ada perubahan pada `code/src/`)
- **Ringkasan:**
  - Halaman Figma baru **Lobby HUD v2** (https://www.figma.com/design/pJp7FXk2DIMR8mJ1wzcjwR?node-id=9-109): layar 1280x720 + section `Components v2` + `Assets (textures & icons)`.
  - **Layout baru** (arahan user: tidak meniru *Crimson Nights*), disusun dari fitur yang ada/direncanakan di vault + zona aman mobile (thumbstick kiri bawah, tombol lompat kanan bawah, top bar Roblox kiri atas — ditandai di layer `_MobileSafeZones`). Detail di [[Systems_and_UX]] bagian 0.
  - **Material:** bingkai bertepi tidak rata/aus berisi tekstur lukisan tangan (kain merah, kayu gelap, kuningan) hasil Figma AI; 6 ikon baru bergaya ilustrasi tangan (`Icon2/Shop|Classes|Ship|DailyQuest|Settings|Invite`).
  - Komponen: `MenuButton`, `RibbonButton`, `PlayButton`, `CurrencyHud`, `DailyQuestCard`, `ProfileButton`, `SettingsButton`, `InviteButton`. Item backlog baru `LB-11`–`LB-13`; `LB-10` diperbarui.
  - Belum diimpor ke Studio; menunggu persetujuan user.

## 2026-12-11 — Mockup Figma HUD Lobby: Style B vs Style C *(AI)*
- **Tipe:** `Design` (Belum ada perubahan pada `code/src/`)
- **Ringkasan:**
  - Halaman Figma baru **Lobby HUD - Style B vs C** (https://www.figma.com/design/pJp7FXk2DIMR8mJ1wzcjwR?node-id=4-109) berisi dua frame 1280x720 berdampingan, dibangun dari [[Ref_UI_Concept_Pirate_Styles]], agar user bisa membandingkan gaya sebelum diimpor ke Studio.
  - Potongan yang dibuat: `LeftMenu` (`ClassesButton`/`ShopButton`/`ShipButton`), `TopRightUtils` 2x2 (`ProfileButton`, `BuffsButton`, `CodesButton`, `SettingsButton`), `CurrencyHud` (`PearlLabel`, `BlackPearlLabel`, `BuyButton`), `PlayButton`, `InviteButton` — nama layer = kontrak [[Design_Backlog]] (`LB-04`, `LB-05`, `LB-10`, `SH-01`).
  - Komponen lokal per gaya: `SideButton/B|C` (properti `Label`, `Badge`, `Icon`), `UtilButton/B|C`, `PlayButton/B|C`, `CurrencyHud/B|C`. Bingkai berupa vektor (siap diekspor jadi gambar 9-slice); semua teks tetap layer teks (jadi `TextLabel` + `UIStroke` di Roblox). Font Merriweather (ada di Roblox). Ikon memakai ulang `Icon/Classes|Shop|Ship`.
  - Belum diimpor ke Studio; menunggu keputusan user: Style B, Style C, atau hibrida.

## 2026-12-11 — Preview UI Style B & Style C di Studio Lobby
- **Tipe:** `Prototype Visual` (Belum ada perubahan pada `code/src/`)
- **Ringkasan:**
  - Membangun potongan kecil HUD Lobby dari [[Ref_UI_Concept_Pirate_Styles]] langsung di Studio (place Lobby) sebagai ScreenGui `StarterGui.UIPreview_StyleB` dan `UIPreview_StyleC`: `LeftMenu` (`ClassesButton`/`ShopButton`/`ShipButton` sesuai kontrak LB-10), `TopRightUtils` 2x2, `PlayButton`, dan `CurrencyHud` (Pearl / Black Pearl).
  - 100% native (Frame + `UIGradient` + `UIStroke` + `UICorner`, font Merriweather), tanpa gambar; ikon sementara emoji. Hanya preview visual: tidak tersambung ke kode, belum diputuskan gaya final (B, C, atau hibrida) — keputusan menunggu user.
  - Preview tersimpan hanya jika place Lobby disimpan; **hapus atau nonaktifkan sebelum publish** (ikut tampil saat Play).

## 2026-12-11 — Referensi Konsep Gaya UI Bajak Laut (Style B & Style C)
- **Tipe:** `Reference` (Belum ada perubahan pada `code/src/`)
- **Ringkasan:**
  - Menyimpan hasil generate konsep UI terpilih ke `References/Images/Ref_UI_Concept_Pirate_StyleB_2026-12-11.jpg` (*Ornate Antique Brass, Dark Timber & Crimson Sail*) dan `Ref_UI_Concept_Pirate_StyleC_2026-12-11.jpg` (*Nautical Parchment & Antique Cartography*).
  - Membuat catatan [[Ref_UI_Concept_Pirate_Styles]] dan menautkannya ke [[Design_Backlog]] (`SH-01`, `LB-04`, `LB-05`, `LB-10`) serta peta navigasi [[00_Start_Here]].

## 2026-12-11 — Mockup Figma Pertama: HUD Lobby *(AI)*
- **Tipe:** `Design` (Belum ada perubahan pada `code/src/`)
- **Ringkasan:**
  - Membuat file Figma **Pirate Survival - UI** (https://www.figma.com/design/pJp7FXk2DIMR8mJ1wzcjwR), halaman `Lobby HUD`, sebagai uji coba alur Figma → Roblox.
  - Isi: frame `LobbyHud (1280x720)` dengan `LeftMenu` (Classes/Shop/Ship), `PlayButton` (pita merah marun + emas), dan `CurrencyHud` (Pearl & Black Pearl), mengikuti [[Ref_UI_Thematic_Layout_and_Lobby]] dan [[Ref_UI_Pirate_Sailing_HUD]].
  - Komponen lokal: `HudSideButton` (properti `Icon`, `Label`, `Badge`), `PlayBanner`, dan 3 ikon (`Icon/Classes`, `Icon/Shop`, `Icon/Ship`) hasil generate Figma AI.
  - Font: **Merriweather** (tersedia juga sebagai font bawaan Roblox, jadi bisa dipakai 1:1). Palet: kayu cokelat, perkamen, kuningan/emas, merah marun.
  - Item baru [[Design_Backlog]] `LB-10` (tombol menu tepi); `LB-04`, `LB-05`, `SH-01` diberi tautan ke mockup. Belum diimpor ke Studio.

## 2026-12-11 — Aturan Agen Disatukan ke AGENTS.md
- **Tipe:** `Workflow` (Belum ada perubahan pada `code/src/`)
- **Ringkasan:**
  - `AGENTS.md` (root dan `code/`) kini menjadi **satu-satunya sumber aturan** agen. `CLAUDE.md` tidak lagi berupa salinan identik, melainkan hanya mengimpor `@AGENTS.md` (Claude Code membaca `CLAUDE.md`, agen lain membaca `AGENTS.md`).
  - `CLAUDE.md` juga mengimpor [[Session_Brief]] agar Claude memuatnya otomatis di awal sesi. Session Brief tetap tinggal di vault (bukan dipindah ke `AGENTS.md`) karena isinya berubah tiap sesi, sedangkan `AGENTS.md` berisi aturan permanen.

## 2026-12-11 — Spesifikasi Sistem & Animasi UI
- **Tipe:** `Reference` + `Design Decision` (Belum ada perubahan pada `code/src/`)
- **Ringkasan:**
  - Membuat [[Ref_UI_Animation_System]]: spesifikasi lengkap sistem animasi UI (4-Way HUD Retraction, Dimming & Blur + Two-Step Reveal, transisi kamera 3D Stage & Directional Edge Slide-In, Carousel Elevation, Panel Cross-Fade, Staggered List, Micro-Interactions, konsistensi World-to-UI, koreografi timing, tabel parameter Luau `TweenService`, serta disiplin `CanvasGroup` & pembatalan tween untuk mobile).
  - Di-merge ringkasannya ke [[Systems_and_UX]] (bagian 0), [[Asset_Pipeline]] (bagian 2B), [[Design_Backlog]] (`LB-04`, `SH-01`), dan peta navigasi [[00_Start_Here]].

## 2026-12-11 — Referensi UI Tematik, Layout Minimal & Preferensi UX Lobby
- **Tipe:** `Reference` + `Design Decision` (Belum ada perubahan pada `code/src/`)
- **Referensi Visual:**
  - Menyimpan 5 screenshot referensi *100 Crimson Nights* (Loading Screen, Lobby HUD & 3D World, Daily Rewards, Class Shop 3D Stage, Quests Master-Detail) ke `References/Images/Ref_UI_Thematic_Layout_*_2026-12-11.jpg`.
  - Membuat catatan [[Ref_UI_Thematic_Layout_and_Lobby]] dengan bedah per layar, adaptasi ke tema Pirate Murni, dan kebutuhan aset Figma/Blender/Roblox.
- **Preferensi Desain UI/UX User (Di-merge ke Single Source of Truth):**
  - `01_LLM_Rules` (bagian 1), [[Systems_and_UX]] (bagian 0 baru), dan [[Asset_Pipeline]]: standar UI tematik penuh karakter (bukan flat korporat), layout minimal & tidak overwhelm (tengah layar terbuka, ±3 tombol tepi per sisi, 1 CTA `PLAY`, modal blur + Master-Detail/Grid/3D Stage Preview), Loading Screen atmosferik, dan 3D Lobby atraktif dengan signage diegetik.
  - Ditautkan ke [[Design_Backlog]] (`LB-01`, `LB-04`, `LB-05`, `LB-07`, `LB-08`, `SH-01`) dan peta navigasi [[00_Start_Here]].

## 2026-12-11 — Referensi Beginner Ship Hull & Keputusan Universal Ship Barrel
- **Tipe:** `Reference` + `Design Decision` (Belum ada perubahan pada `code/src/`)
- **Referensi Visual & Merge:**
  - Menyimpan lembar referensi orthographic & perspektif kapal awal ke `References/Images/Ref_Ship_Beginner_Hull_2026-12-11.jpg` dan membuat catatan [[Ref_Ship_Beginner_Hull]].
  - Seluruh *takeaways* di-merge ke [[Ship_and_Fortress]] (arsitektur modular *flat-deck*, slot komponen termasuk `FigureheadSlot`, lokasi Ship Nameplate di buritan, tangga tali), [[Ship_Components_and_Tools]] (`StarterHull`: 2 Cannon, 2 Universal Barrel), [[Asset_Pipeline]] (gaya visual 3D kartun kayu hangat), [[Design_Backlog]] (ekstensi kontrak modular `SH-02`), dan peta navigasi [[00_Start_Here]].
- **Keputusan Desain (Universal Ship Barrel):**
  - Barrel di kapal kini bersifat **universal** (satu barrel dapat menampung semua jenis raw resource: Makanan, Kayu, dan Amunisi sekaligus). Di-merge ke [[Systems_and_UX]], [[Ship_and_Fortress]], dan [[Ship_Components_and_Tools]].

## 2026-12-11 — Place 2 (Main Game): Bootstrap & Sesi Kru Tepercaya
- **Tipe:** `Feature` (Main Game) + `Security` + `Cleanup`
- **Keputusan ([[Inbox]] no. 5 lama, diselesaikan *(AI)*):** data sesi Main Game diambil dari **MemoryStore**, bukan TeleportData. Di-merge ke [[Core_Loop_and_Progression]] (Place 2 — Keamanan Sesi).
- **Kode:**
  - `Shared.Config.Session` (`SessionConfig.luau`, baru): `LobbyPlaceId`, nama HashMap `CrewSessions_v1`, TTL 6 jam, retry, `RejectDelay`, `StudioTestSession.Mode`.
  - `ServerShared/CrewSession` (modul baru, bukan service): `write`/`read`/`sanitize`/`isMember` (MemoryStore HashMap, data diperlakukan tidak terpercaya). `Types.CrewSession` baru.
  - Lobby `CrewService.SetSail`: membuat `SessionId` (= `ReservedServerId`), menulis sesi ke MemoryStore **sebelum** teleport (gagal tulis → batal teleport), TeleportData kini hanya `{ SessionId }`.
  - `GameServer/Services/GameSessionService` (baru): ikat sesi dari `game.PrivateServerId`/TeleportData → MemoryStore; hanya anggota yang diterima, lainnya dikembalikan ke Lobby (fallback kick); server publik Place 2 selalu menolak; sesi uji otomatis di Studio. API `GetSession`, `GetMode`, `IsMember`, `IsTestSession`, sinyal `SessionReady`, `MemberJoined`. Attribute Workspace `SessionMode`, `SessionCrewSize`, `SessionIsTest`.
  - `GameClient/Controllers/SessionHudController` (baru): greybox HUD sesi ([[Design_Backlog]] GM-01).
- **Studio Place 2 (`119005176932345`):** prototipe lama (BoatControl, Cannon, InventoryService, ContainerService, ServerInit, itemconfig, Events, RayPos, InventoryController, GUI StarterGui, Script di Boat & WaterBlock) **diarsipkan** ke `code/legacy/place2-prototype/` (referensi untuk sistem Kapal, Inventory, Container; tidak di-sync) lalu dihapus dari place. Terrain laut diisi permanen dari `WaterBlock` (Part dihapus). Objek 3D lama (Island, Boat, Barrel, Model, PlanePart) dibiarkan. Sisa `LobbyServer`/`LobbyShared`/`LobbyClient` yang sempat ter-sync (salah port Rojo) dihapus.
- **Verifikasi (Studio):** Place 2 Play → sesi uji Easy terikat, HUD `Voyage: Easy (Test)` / `Crew aboard: 1/1`; profil pemain v3 termuat di Place 2 (class `Deckhand`); MemoryStore asli: tulis-baca sesi berhasil, `isMember` benar/salah sesuai daftar, sesi tidak ada / tipe salah / mode palsu / tanpa anggota / NaN → ditolak. StyLua & Selene bersih.
- **Belum diuji:** teleport live Lobby → Place 2 (perlu publish kedua place) dan penolakan pemain non-anggota di server live.

## 2026-12-11 — Klarifikasi Istilah: Role → Class (Pemain) + Class Gratis Pemula
- **Tipe:** `Design Decision` + `Code` + `Data Schema`
- **Keputusan user:** yang dimiliki pemain adalah **Class**; istilah **Role** hanya untuk **Ship Crew AI**.
- **Vault:** `Content_Lists/Roles_and_Buffs.md` di-rename menjadi [[Classes_and_Buffs]] (semua wikilink diperbarui); "Player Roles" → "Player Classes"; kolom Ship Crew AI menjadi "Role (Peran di Kapal)"; istilah role pemain diganti class di [[00_Start_Here]], `01_LLM_Rules`, [[Core_Loop_and_Progression]], [[Systems_and_UX]], [[Config_Design]] (`RolesConfig` → `ClassesConfig`), [[Inbox]], [[Design_Backlog]]. Pertanyaan baru di [[Inbox]] no. 6: istilah untuk NPC Fort.
- **Class gratis pemula *(AI)*:** **Deckhand** — generalis Pirate tier Starter, kapasitas Bag standar, otomatis dimiliki semua pemain.
- **Kode:**
  - `Shared.Config.Classes` (`ClassesConfig.luau`, baru): `Order`, `DefaultClass`, `Classes.Deckhand` (`Free`, `BagCapacityMultiplier`).
  - `CrewConfig.Roles`/`DefaultRole` dihapus.
  - Profil **skema v3**: `Classes = { Owned, Equipped }`; class gratis selalu dimiliki, class tak dikenal dibuang saat sanitasi; statistik v2 tetap utuh.
  - `PlayerDataService`: `OwnsClass`, `GetEquippedClass`, `GrantClass`, `SetEquippedClass` (hanya class yang dimiliki).
  - `CrewService`: aksi `SetRole` → **`SetClass`** (`{ Class }`, cek kepemilikan di server, class tersimpan di profil); `CrewMemberInfo.Role` → `Class`. Kontrak `Net/Definitions` diperbarui.
  - `PlayMenuController`: `RoleButton` → **`ClassButton`** (cycle hanya class yang dimiliki, dari `ProfileChanged`).
- **Verifikasi (Studio, 1 pemain):** profil termigrasi ke v3 (owned `Deckhand`, statistik lama tetap); `SetClass` ditolak di luar kru/di luar Staging, class palsu/angka ditolak, `SetRole` lama → "Unknown action."; `SetClass Deckhand` di Staging berhasil, tombol `Class: Deckhand` & label anggota `- Deckhand` tampil; `GrantClass`/`SetEquippedClass` class palsu ditolak. Selene 0 error.

## 2026-12-11 — Fix Invite "Player not found" & Place 2 Terdaftar
- **Tipe:** `Bugfix` + `Config`
- **Bugfix ([[Bugs]] BUG-001):** `CrewService.playerFromUserId` kini menerima UserId negatif (pemain uji Studio Server & Clients). Memperbaiki Invite, Kick, RespondJoinRequest, RespondStagingRequest saat uji multi-pemain di Studio.
- **Config:** `CrewConfig.MainGamePlaceId = 119005176932345` (Place 2 "Game" di universe `9933626870`, dibuat user). Set Sail kini bisa teleport di server live (di Studio tetap ditolak karena TeleportService tidak jalan di Studio).
- **Verifikasi:** Selene 0 error, perubahan tersinkron ke Studio. **Belum diuji:** alur Invite 2 pemain (butuh Test → Server & Clients) dan teleport live.

## 2026-12-11 — Plot Showcase (Papan Statistik + Mannequin) & Statistik Profil v2
- **Tipe:** `Feature` (Lobby) + `Data Schema`
- **Data (`ServerShared/Services/PlayerDataService`):**
  - Skema profil **v2** (`DataConfig.SchemaVersion = 2`, `MaxStatValue = 1e12` baru): `Stats.Modes[Mode] = { Played, Won, WinStreak, BestWinStreak, LoseStreak }`, `Stats.Totals = { EnemyDamage, ShipDamage, EnemiesKilled, Repairs, PlaytimeSeconds }`. Stats v1 (`GamesPlayed`/`GamesWon`) dibuang saat migrasi (hanya data uji).
  - API baru `RecordMatchResult(player, mode, won)` (streak menang/kalah, best streak). `IncrementStat` kini hanya untuk `Stats.Totals` (1..1e9, PlaytimeSeconds ditolak). Playtime dicatat otomatis setiap autosave & saat keluar *(AI)*.
  - Sinyal server baru `PlayerDataService.ProfileUpdated` (dipicu bersama `ProfileChanged` ke klien). `Types`: `ModeStats`, `TotalStatName`, `PlayerStats` baru.
- **Lobby:**
  - `PlotService`: sinyal `PlotAssigned`/`PlotReleased` + `GetSlip(player)`.
  - `PlotShowcaseService` (baru): papan statistik `SurfaceGui` (Extreme tampil "Locked" jika belum `UnlockedLateGame`) + mannequin avatar (`Players:CreateHumanoidModelFromUserIdAsync`, di-anchor, retry) di showcase slip pemilik; refresh papan digabung (`LobbyConfig.Showcase.BoardRefreshDelay`); dibersihkan saat pemain keluar.
  - Greybox Studio baru: `Workspace.Lobby.Showcases` (15 Model `Showcase<i>`) — [[Design_Backlog]] LB-03. **Tersimpan hanya jika file place disimpan.**
- **Verifikasi (Studio, 1 pemain, DataStore asli):** profil v2 termuat, papan & mannequin muncul di Showcase1; input ilegal `RecordMatchResult`/`IncrementStat` ditolak (mode palsu, `won` bukan boolean, PlaytimeSeconds manual, stat asing, NaN, negatif, pecahan); 2 menang + 1 kalah Easy → Played 3 / Won 2 / WinStreak 0 / Best 2 / Lose 1 dan papan ikut ter-refresh (1 SurfaceGui). Selene 0 error/warning.
- **Catatan:** profil uji `BoiledSwan` kini berisi statistik uji (Easy 2/3, EnemyDamage 12345, EnemiesKilled 3). Screenshot visual tidak bisa diambil saat Play (viewport tidak merender lewat MCP) — cek visual manual disarankan.

## 2026-12-11 — Pre-Departure Staging di Kapal Host + Greybox Dock
- **Tipe:** `Feature` (Lobby)
- **Koreksi alur dari user:** Start sebelumnya langsung teleport ke Place 2. Sekarang mengikuti GDD: kumpul kru → slot penuh / host Start → **semua anggota dipindah ke kapal host di Dock** → kustomisasi terakhir → **Set Sail** → teleport.
- **Greybox Studio (disimpan di file place, bukan Rojo):** `Workspace.Lobby.Docks` (3 Dock, 15 `BoatSlip`), `Workspace.Lobby.HostMapTable`, `ServerStorage.Assets.Ships.StarterShip` ([[Design_Backlog]] LB-02, LB-09, SH-02).
- **Kode:**
  - `LobbyServer/Services/PlotService` (baru): setiap pemain mendapat 1 boat slip + kapal sendiri; `GetShip`, `GetDeckSpawns`.
  - `CrewService`: status baru `Staging`; aksi `Start` (naik kapal), `CancelStaging`, `SetRole`, `RequestChange` (Mode / ShipCustomization / Component), `RespondStagingRequest`, `SetSail` (teleport). Otomatis Staging saat slot penuh; host keluar saat Staging → kembali ke Lobby.
  - `CrewConfig`: `Roles` (placeholder *(AI)*), `DefaultRole`, `StagingRequestKinds`, `StagingRequestCooldown`, `StagingRequestExpiry`. `Types`: `CrewStatus` + `Staging`, `CrewMemberInfo.Role`, notifikasi `StagingRequest`.
  - `PlayMenuController`: panel Staging (role, mode, request, Back to Lobby, Set Sail), panel terbuka otomatis saat naik kapal, ProximityPrompt di meja peta.
- **Verifikasi (Studio, 1 pemain):** Host → Start memindahkan karakter ke dek kapal; SetRole (ditolak di luar Staging, role asing ditolak); host tidak bisa RequestChange; ganti mode saat Staging; Set Sail ditolak dengan pesan Place 2 belum ada; Back to Lobby mengembalikan karakter ke spawn; Selene 0 error.
- **Belum diuji:** alur multi-pemain (otomatis Staging saat penuh, request anggota → host) dan teleport live.

## 2026-12-11 — Hapus Protokol Antigravity, Session Brief & Penyelarasan Vault dengan GDD
- **Tipe:** `Docs / Workflow` (Tidak ada perubahan `code/src/`)
- **Ringkasan:**
  - **Protokol multi-agent dihapus:** aturan Lead/Executor, Tier A/B, handoff ke Antigravity, Mode Fallback, dan kunci file dihapus dari `01_LLM_Rules` (bagian 6 lama), `CLAUDE.md`/`AGENTS.md`, dan `code/CLAUDE.md`/`code/AGENTS.md` (pasangan file tetap identik).
  - **Session Brief:** `Logs/Active_Work.md` diganti menjadi [[Session_Brief]] — tour guide singkat untuk agen di chat baru (game apa, posisi sekarang, kerjakan berikutnya, cara kerja, jebakan). Aturan baru `01_LLM_Rules` bagian 6: setiap selesai pekerjaan besar, update vault seperti biasa lalu **tulis ulang** Session Brief. `CLAUDE.md` kini menyuruh agen membaca Session Brief lebih dulu.
  - Folder `Tasks_Handoff/` diganti menjadi `Tasks/` dengan `_Task_Template` umum (tanpa Tier/agen).
  - **Penyelarasan dengan GDD user** (`Roblox Pirate Survival (6).docx`):
    - `01_LLM_Rules` bagian 1: **Wewenang Improvisasi** (desain bukan aturan kaku; lengkapi & perbaiki selama adiktif, intuitif, ramah mobile), pola tema Fantasi ala *Clash of Clans*, dan UI tematik yang konsisten.
    - [[00_Start_Here]]: ringkasan game diperjelas + bagian baru **Pilar Desain** dan **Perjalanan Pemain (Player Journey)**.
    - [[Core_Loop_and_Progression]]: klarifikasi urutan alur Start (kumpul kru → staging di kapal host → Set Sail → teleport) dan aturan Join per visibilitas yang sudah diimplementasi.
    - Audit: isi Design/Content Lists lainnya sudah sesuai dokumen; tidak ada poin GDD yang hilang.

## 2026-12-11 — Aturan Bahasa In-Game: Bahasa Inggris
- **Tipe:** `Docs / Workflow` + `Code (Tier B: teks)`
- **Ringkasan:**
  - `01_LLM_Rules` bagian **1.0** baru: semua teks yang dilihat pemain (UI, notifikasi, pesan error/kick, nama konten) wajib bahasa Inggris; vault, komentar kode, dan komunikasi dengan user tetap bahasa Indonesia. Ringkasan disalin ke `CLAUDE.md`/`AGENTS.md` dan `code/CLAUDE.md`/`code/AGENTS.md` (tetap identik).
  - Menerjemahkan semua teks pemain yang sudah ada ke bahasa Inggris: pesan `CrewService`, label/tombol/toast `PlayMenuController` (misal `Create Crew`, `Your Crew`, `Active Crews`, `Leave Crew`, `Set Sail!`), dan pesan kick `PlayerDataService`. Nama instance/kontrak UI tidak berubah.
  - Terverifikasi di Studio (screenshot Play Menu & pesan error server berbahasa Inggris).

## 2026-12-11 — Hosting / Crew Lobby & Greybox Play Menu
- **Tipe:** `Code (Tier A)` + greybox UI
- **Ringkasan:**
  - **Kontrak Remote baru** (`Net/Definitions`): `CrewAction` (RemoteFunction, klien→server, `(action, payload) -> { Ok, Error }`), `CrewListChanged` (Event, server→klien, daftar kru per pemain), `CrewNotify` (Event, server→klien, undangan/permintaan/kick/error). Hanya dibuat di Place `Lobby`.
  - `Shared.Config.Crew` (`CrewConfig.luau`) *(AI)*: `MainGamePlaceId = 0` (belum ada Place 2), kapasitas default 4 (sementara sampai Hull ada), visibilitas `Public`/`Friends`/`InviteOnly`, masa berlaku & cooldown undangan/Ask to Join, rate limit aksi. `ModesConfig`: `Extreme.RequiresLateGame = true`.
  - `Shared.Types`: `CrewInfo`, `CrewMemberInfo`, `CrewNotification`, `CrewVisibility`, `CrewStatus`.
  - `LobbyServer/Services/CrewService`: aksi `Host`, `UpdateSettings`, `Join`, `AskToJoin`, `RespondJoinRequest`, `Invite`, `RespondInvite`, `Leave`, `Kick`, `Start`. Validasi server: rate limit, tipe/rentang argumen, hak host, status kru, kapasitas, unlock mode Extreme untuk **semua** anggota *(AI)*, cooldown anti-spam, cek ulang state setelah yield. Host keluar → host pindah ke anggota berikutnya; kru kosong dihapus.
  - Aturan visibilitas *(AI)*: `Public` = Join langsung; `Friends` = teman host Join langsung, lainnya Ask to Join; `InviteOnly` = lewat undangan atau Ask to Join yang disetujui host.
  - `Start`: `TeleportAsync` semua anggota sekaligus ke `MainGamePlaceId` dengan `TeleportOptions.ReservedServerId = GenerateGUID` (pengganti `ReserveServer` yang deprecated); gagal teleport → status kru kembali `Open` + notifikasi. Ditolak di Studio dan saat `MainGamePlaceId = 0`.
  - `Shared.Ui.Greybox`: helper UI greybox (frame, label, tombol ≥44px untuk mobile, list, row).
  - Greybox Play Menu `LobbyClient/Controllers/PlayMenuController` ([[Design_Backlog]] LB-04 → `Greybox`).
  - **Verifikasi Studio (1 pemain):** semua input ilegal ditolak (aksi tak dikenal, mode palsu, Extreme terkunci, NaN/99 pemain, payload string, kick diri sendiri, undang pemain palsu); Host → UpdateSettings → Leave berjalan dan UI ikut berubah; Start ditolak dengan pesan jelas; spam 12× → 5 kena rate limit. **Belum diuji:** alur multi-pemain (Join/Invite/Ask/Kick antar 2 klien) dan teleport live.
  - Catatan: di Windows, Rojo kadang mengirim file **baru** dua kali ke Studio (modul ganda); `Loader` mendeteksinya. Solusi: hapus salinan ganda di Studio atau Connect ulang plugin.

## 2026-12-11 — Player Data (Profile DataStore) & Greybox HUD Mata Uang
- **Tipe:** `Code (Tier A)`
- **Ringkasan:**
  - Folder baru `src/serverShared` → `ServerScriptService.ServerShared` (dipasang di `lobby.project.json` & `game.project.json`) untuk modul server yang dipakai kedua Place.
  - `ServerShared/Services/PlayerDataService`: DataStore `PlayerData_v1`, key `User_<UserId>` (siap RTBF; `userIds` dikirim di setiap `UpdateAsync`), **session lock** per `JobId` (retry saat profil dikunci server lain, ambil alih di percobaan terakhir atau jika lock basi > `LockStaleAfter`), save batal jika lock sudah diambil server lain, autosave berkala, simpan + lepas lock saat leave & `BindToClose`, kick jika load gagal total, **mode mock** otomatis di Studio jika akses API ditolak.
  - `Profile.luau`: template default + sanitasi data DataStore (angka finite, integer, 0..batas) + titik migrasi `SchemaVersion`.
  - API server: `GetProfile` (salinan), `IsLoaded`, `AddCurrency` (validasi integer & saldo 0..`MaxCurrencyBalance`), `SetUnlockedLateGame`, `IncrementStat`, sinyal `ProfileLoaded`. Setiap mutasi mengirim snapshot via `ProfileChanged`.
  - `Shared.Config.Data` (`DataConfig.luau`) baru: nama store, prefix key, interval autosave, parameter lock & retry *(AI)*.
  - `Utils.Loader.loadFolders` (multi-folder, cek nama modul ganda).
  - Greybox HUD mata uang `LobbyClient/Controllers/CurrencyHudController` ([[Design_Backlog]] LB-05 → `Greybox`).
  - Hook uji khusus Studio: `ServerStorage.DevPlayerData` (BindableFunction, hanya dibuat jika `RunService:IsStudio()`) untuk memanggil API PlayerDataService dari command bar/MCP.
  - **Verifikasi Studio:** profil dimuat dari DataStore asli (bukan mock), lock terpasang lalu dilepas saat stop; HUD menampilkan nilai server; `AddCurrency` menolak NaN, inf, pecahan, saldo negatif, dan mata uang tak dikenal; Pearl 250 & `GamesPlayed` 1 tetap ada setelah rejoin (Pearl dikembalikan ke 0 setelah uji).

## 2026-12-11 — Design Backlog & Aturan Merapikan Tulisan User
- **Tipe:** `Docs / Workflow` (Tidak ada perubahan `code/src/`)
- **Ringkasan:**
  - Membuat [[Design_Backlog]]: daftar semua model 3D, UI, ikon, VFX, SFX, dan animasi yang perlu dibuat versi final, lengkap dengan kontrak (nama/Tag/Attribute), status (`Planned` → `Greybox` → `Ready for Final` → `In Production` → `Final`), dan kolom `Task` untuk handoff. Diisi awal dengan 8 item Lobby + 1 item gaya UI bersama.
  - `01_LLM_Rules` bagian 1.1: setiap greybox/kebutuhan aset wajib dicatat di [[Design_Backlog]]. Bagian 5.1 baru: tulisan user wajib dirapikan sebelum masuk vault tanpa mengubah makna; bagian ambigu masuk [[Inbox]]. Bagian 7: [[Design_Backlog]] masuk daftar update per-milestone.
  - Ringkasan kedua aturan disalin ke `CLAUDE.md`/`AGENTS.md` dan `code/CLAUDE.md`/`code/AGENTS.md` (tetap identik).
  - Verifikasi fondasi di Studio Lobby: sync Rojo berhasil, playtest mencetak `[Lobby] Server siap` & `[Lobby] Klien siap`, `ReplicatedStorage.Remotes.ProfileChanged` terbuat, `Shared.Config` terbukti read-only.

## 2026-12-11 — Fondasi Rojo Multi-Place & Kerangka `shared`
- **Tipe:** `Code / Architecture (Tier A)` — perubahan pertama pada `code/src/`
- **Ringkasan:**
  - Toolchain: menambah `StyLua@2.6.0` & `selene@0.33.0` ke `rokit.toml`, membuat `stylua.toml`.
  - Rojo: menghapus `default.project.json` template, membuat `lobby.project.json` (Lobby) & `game.project.json` (MainGame). Mount: `src/shared` → `ReplicatedStorage.Shared`, `src/<place>/Server` → `ServerScriptService.<Lobby|Game>Server`, `Client` → `StarterPlayerScripts.<Lobby|Game>Client`, `Replicated` → `ReplicatedStorage.<Lobby|Game>Shared`.
  - `shared/Config`: agregator beku + `BalancingConfig`, `EconomyAndBuffsConfig` (Pearl/BlackPearl, `MaxCurrencyBalance = 1e12` *(AI)*, Instant Revive 10 Robux), `ModesConfig` (layer per mode), `LobbyConfig` *(AI)*.
  - `shared/Net`: **kontrak Remote** di `Definitions.luau` (remote pertama: `ProfileChanged`, Event, Server→Client, Lobby+Game) + `Net.initServer/event/unreliableEvent/func`.
  - `shared/Types` (`PlayerProfile`, `CurrencyName`, `ModeName`), `shared/Utils` (`Freeze`, `Guard`, `RateLimiter`, `Loader`).
  - Bootstrap `Main.server.luau`/`Main.client.luau` untuk Lobby & Game (Loader Services/Controllers).
  - Studio Lobby: menghapus folder kosong lama `ReplicatedStorage.Events` (digantikan `ReplicatedStorage.Remotes` dari `Shared.Net`).
  - Validasi: `stylua --check`, `selene src` (0 error/warning), `rojo build` kedua project berhasil.

## 2026-12-11 — Aturan "Kode Dulu, Visual Greybox" & Koneksi Tool MCP
- **Tipe:** `Docs / Workflow` (Belum ada perubahan pada `code/src/`)
- **Ringkasan:**
  - Menambah `01_LLM_Rules` bagian **1.1 Prioritas Pengerjaan**: kode/logika diutamakan; model 3D, UI, peta, dan VFX yang belum final cukup di-greybox dengan nama/Tag/Attribute final; polish visual menyusul tanpa mengubah kode. Ringkasannya disalin ke `CLAUDE.md`/`AGENTS.md` dan `code/CLAUDE.md`/`code/AGENTS.md` (tetap identik).
  - Memverifikasi koneksi MCP: Roblox Studio (Place `Lobby`, placeId `98497258283953`), Blender, Figma (seat `View`) — dicatat di [[Rojo_and_MCP_Workflow]] bagian 3.1.
  - Audit Studio Lobby: hanya `Baseplate`, `SpawnLocation`, dan folder kosong `ReplicatedStorage.Events`; DataModel masih bernama `RojoTutorial`.
  - Menetapkan urutan prioritas MVP di [[00_Start_Here]] (Rojo Multi-Place → kerangka `shared` → Player Data → greybox Lobby).

## 2026-12-10 — Protokol Pembagian Kerja AI & Mode Fallback
- **Tipe:** `Docs / Workflow` (Belum ada perubahan pada `code/src/`)
- **Ringkasan:**
  - Menulis ulang `01_LLM_Rules` bagian 6: peran **Claude Code = Lead** (Tier A kritis/cornerstone) dan **Antigravity (Gemini) = Executor** (Tier B), kriteria Tier A/B, aturan eskalasi, alur handoff, **Mode Fallback** saat limit Claude habis, dan alur Claude kembali (review perubahan `*(Fallback)*`).
  - Membuat papan status bersama `Active_Work` (Lead, Mode, checkpoint, file dikunci, antrian review Fallback) yang wajib diperbarui di setiap checkpoint kecil.
  - Memperbarui `CLAUDE.md`/`AGENTS.md` (tetap identik), `code/CLAUDE.md`/`code/AGENTS.md`, [[00_Start_Here]], dan `_Task_Template` (field `Tier`).

## 2026-12-10 — Referensi UI: Gaya Ikon & Tombol
- **Tipe:** `Reference` (Belum ada perubahan pada `code/src/` maupun `Design/`)
- **Ringkasan:**
  - Menyimpan screenshot referensi ke `References/Images/` dan membuat catatan [[Ref_UI_Pirate_Sailing_HUD]] yang **hanya** membedah gaya tematik ikon & tombol (sesuai arahan user): ikon objek ilustratif kartun 3D, outline gelap, warna hangat, label serif ber-outline, material kayu/perkamen/besi/emas.
  - Takeaways bertanda `*(AI)*` menunggu persetujuan user sebelum di-merge ke [[Systems_and_UX]] / [[Asset_Pipeline]].

## 2026-12-09 — Keputusan Desain Pra-Produksi (Batch 1)
- **Tipe:** `Design Decision` (Belum ada perubahan pada `code/src/`)
- **Ringkasan (Merge ke Single Source of Truth):**
  - **Skip Time:** Dipicu lewat **voting kru** ([[Core_Loop_and_Progression]], [[Systems_and_UX]]).
  - **Hull & Kapasitas Kru:** Max pemain per sesi dan jumlah bagian hull kapal bersifat **dinamis mengikuti komponen Hull** (makin besar Hull, makin banyak bagian & slot) ([[Core_Loop_and_Progression]], [[Ship_and_Fortress]], [[Ship_Components_and_Tools]]).
  - **Jumlah Layer per Mode:** Easy `3 Layer`, Medium `3 Layer`, Hard `4 Layer`, Extreme `4 Layer` ([[Core_Loop_and_Progression]], [[Map_and_Exploration]], [[World_and_Enemies]]).
  - **Aggressive Wave Proximity:** Radius dibuat modular di `BalancingConfig.luau` (default sementara `80 studs` `*(AI)*`); pemain mati/incapacitate tetap dihitung dari lokasi badannya, pemain DC diabaikan ([[Entities_and_AI]], [[Config_Design]]).
  - **Paid Courier & Starter Bundle:** Fitur Paid Courier ditunda (*deferred*) pasca-MVP; tool Starter Bundle diperlakukan sama dengan tool lain (tetap drop saat mati, hanya langsung didapat di spawn) ([[Core_Loop_and_Progression]], [[Systems_and_UX]], [[Ship_Components_and_Tools]]).
  - **Reroll, Proficiency & Black Pearl:** Item Early–Mid ikut bisa di-reroll setelah `UnlockedLateGame` (kecuali Buff); Role Proficiency naik dari aktivitas in-game (mengalahkan musuh, dll.); Black Pearl dapat dibeli pakai Robux selain Quest/Event ([[Core_Loop_and_Progression]]).
  - **NPC Fort & Scope MVP:** `daftar npc` digabung ke tabel Fortress Garrison NPC di [[Classes_and_Buffs]]; target MVP langsung mencakup **Place 1 (Lobby) dan Place 2 (Main Game)** sekaligus ([[00_Start_Here]], [[Rojo_and_MCP_Workflow]]).

## 2026-12-09 — Inisialisasi Vault & Protokol T3 Code
- **Tipe:** `Docs / Setup` (Belum ada perubahan pada `code/src/`)
- **Ringkasan:**
  - Membuat file instruksi sinkron `CLAUDE.md` & `AGENTS.md` di root workspace dan `code/CLAUDE.md` & `code/AGENTS.md` untuk mode subfolder/Git Worktree.
  - Menginisialisasi struktur Obsidian Vault: [[00_Start_Here]], `01_LLM_Rules`, 5 dokumen desain modular di `Design/`, 3 template daftar kosong di `Content_Lists/`, 3 panduan arsitektur di `Architecture/`, template `References/` & `Tasks_Handoff/`, serta `Logs/` (`Changelog`, `Bugs`, `Inbox`).
  - Menyinkronkan aturan musuh final: tidak ada serangan berkala ke Fort saat eksplorasi; `Aggressive Wave` adalah random event penyerang kapal (khusus saat semua pemain dekat kapal); serangan besar ke Fort hanya saat **Final Siege**.
  - Menandai seluruh sistem di [[00_Start_Here]] sebagai `[ ] Planned` (audit `code/src/` saat ini kosong; `code/default.project.json` masih template `"RojoTutorial"`).
  - Mencatat poin desain yang masih ambigu ke [[Inbox]] untuk keputusan sebelum produksi.
