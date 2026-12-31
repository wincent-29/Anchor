# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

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
