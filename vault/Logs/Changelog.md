# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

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

