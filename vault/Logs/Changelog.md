# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---


## 2026-12-22 — Tools Bebas dari Kunci Tema
- **Tipe:** desain, tanpa perubahan kode (diubah: `AGENTS.md`, [[00_Start_Here]], [[Core_Loop_and_Progression]] 5, [[Systems_and_UX]] 1.1, [[Ship_Components_and_Tools]] 6, [[Content_Workflow]] 4.5).
- **Keputusan user:** tools boleh bertema fantasi sejak Mode Easy supaya pemain langsung merasakan serunya; kapal, komponen, musuh, class, dan Crew AI tetap terkunci sampai `UnlockedLateGame`.
- **Isi (usul AI, disetujui user):** bentuk tool tetap cocok di dunia bajak laut, kekuatannya ikut tier yang sama, dan tool pirate biasa tetap ada.
- **Belum ada:** tool fantasi apa pun di Main Game.

## 2026-12-22 — Border Lobby & Kapal (pemain tidak bisa masuk ke air)
- **Tipe:** fitur (baru: `LobbyBorderService`, `lobby/Server/Border/{Outline,ShipRing}`; diubah: `LobbyConfig`, `CrewService`, `PlotService`, `LobbyCameraController`).
- **Keputusan user:** border pulau cukup persegi sederhana (pojok daratan boleh tidak terjangkau); dermaga wajib mulus; tiap kapal punya border sendiri saat berkumpul sebelum berlayar.
- **Isi:** dinding tak terlihat; dermaga dibaca dari lantainya sendiri; pintu di papan titian tertutup saat Staging. Yang tetap jatuh ke air, atau respawn saat Staging, dikembalikan otomatis.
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

