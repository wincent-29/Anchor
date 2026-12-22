# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---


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
