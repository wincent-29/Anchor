# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---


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
