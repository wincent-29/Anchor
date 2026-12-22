# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---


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
