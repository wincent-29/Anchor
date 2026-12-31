# Bugs Tracker

Catat bug implementasi, edge-case exploit, atau masalah performa mobile di sini. Perbarui status segera setelah diperbaiki dan catat fix-nya di [[Changelog]]. Kembali ke [[00_Start_Here]].

---

## Open Bugs
### [BUG-014] Klip serangan yang baru diunggah tidak tergambar pada pemakaian pertama
- **Severity:** `Low`
- **Area:** `Main Game`
- **Reproduksi:** terjadi sekali: Play pertama sesudah `CutlassSlash1` diunggah. Track berjalan (bobot 1, Action3, panjang benar) tetapi badan tetap di pose diam; pukulan tetap mengenai. Pulih setelah klipnya dimuat lagi di sesi yang sama; tidak terulang di Play berikutnya.
- **Dampak / Root Cause:** belum pasti; dugaan: isi klip belum siap saat track pertama kali dibuat.
- **Status:** `[ ] Open` (ditemukan 2026-12-29, pantau)

### [BUG-013] Musuh naik ke atas kantong loot dan tampak mengambang
- **Severity:** `Low`
- **Area:** `Main Game`
- **Reproduksi:** kalahkan musuh, lalu biarkan musuh lain mengejar melewati kantong `World.Props.EnemyDrop`; badannya terangkat 1,2–1,4 stud. Berlaku untuk semua musuh darat.
- **Dampak / Root Cause:** `EnemyDrop.Body` ikut dianggap pijakan oleh Humanoid musuh.
- **Status:** `[ ] Open` (ditemukan 2026-12-25)

<!-- Template Entri Bug:
### [BUG-008] Cahaya jurus tertinggal dan menerangi seluruh halaman
- **Severity:** `Medium`
- **Area:** `Main Game`
- **Reproduksi:** Crosscut Vault mengenai 4 musuh; lantai & dinding tetap terang 1–3 dtk sesudah semua lampu mati.
- **Dampak / Root Cause:** Roblox tetap menggambar lampu yang hanya di-`Enabled = false`, ditambah 2 lampu per musuh yang bertumpuk.
- **Status:** `[x] Fixed` (2026-12-22, `LightPool`: lampu dibuang saat padam, kilat berdekatan digabung), diuji: 3 kali jurus, 4 musuh, terang kembali normal, 0 lampu tersisa.

### [BUG-007] Mengalahkan musuh tidak memberi Gold
- **Severity:** `High`
- **Area:** `Main Game`
- **Reproduksi:** kalahkan musuh dengan senjata apa pun; Gold tidak bertambah.
- **Dampak / Root Cause:** `EnemyRewardService` memanggil `GoldService:GetReceivers`, yang dihapus saat refactor 2026-12-22. Errornya juga memotong langkah setelah kill.
- **Status:** `[x] Fixed` (2026-12-22, memakai `GameSessionService:GetMembers`), diuji: +10 Gold per Skeleton.

### [BUG-001] Judul Singkat Bug
- **Severity:** `Critical` | `High` | `Medium` | `Low`
- **Area:** `Lobby` | `Game` | `Shared` | `UI` | `Physics` | `Security`
- **Reproduksi:** Langkah singkat memicu bug.
- **Dampak / Root Cause:** ...
- **Status:** `[ ] Open` | `[/] Fixing` | `[x] Fixed` (Tanggal & Commit/File)
-->
## Fixed Bugs
### [BUG-012] Rumput & daun Birch Meadow tampil putih kebiruan di Studio
- **Severity:** `Medium`
- **Area:** `Main Game`
- **Reproduksi:** buka Amber Meadow atau Lighthouse Point (lama maupun baru) pada 2026-12-25; rumput `AmberGrass` & semua tanaman Birch putih, juga di mode Edit.
- **Dampak / Root Cause:** dugaan di sisi Roblox. Gambarnya `Approved` dan bisa dibaca (`CreateEditableImageAsync`), tetapi Output menulis `No asset content representation found`. Mengganti `SurfaceAppearance` atau membuang Normal/Roughness tidak menolong. Tekstur Hutan Berkabut sempat sama lalu pulih sendiri ±15 menit kemudian.
- **Status:** `[x] Fixed` (2026-12-25): `AmberGrass`, `BirchLeaf`, `BirchBark` diunggah ulang dengan ID baru. **Temuan akar masalah lengkap (2026-12-25):** (1) gambar yang diunggah **terpisah** via Open Cloud `assetType: "Image"` sering gagal punya *content representation* untuk `SurfaceAppearance` meski `Approved` (tampil abu-abu), sedangkan tekstur di dalam `.glb` langsung siap pakai; (2) **mengubah properti `SurfaceAppearance` apa pun setelah impor** (termasuk `ColorMap` atau `MetalnessMap`) memicu Roblox Cloud membuat `TexturePack` baru secara asinkron (`73474720646396`, `119153190332675`, `89517752389967`) yang error `No asset content representation found` hingga selesai dibaking ±1–5 menit. **Aturan baku:** kemas tekstur final di `.glb` dan klon `SurfaceAppearance` bawaan `.glb` utuh (`ColorMap = nil` di `EnemyRigs.luau` untuk semua 3 faksi). **Tambahan (2026-12-31, set Marlin):** gambar warna di dalam `.glb` pun bisa macet putih > 5 menit; mengunggah ulang berkas yang **sama** tidak menolong karena Roblox memakai lagi ID gambar lama. Ubah isi gambarnya sedikit (mis. warna satu tingkat) supaya dapat ID baru. Catatan: warning `rbxassetid://203785492` (*Asset type does not match requested type*) = Audio pihak ketiga tahun 2015 dari plugin Studio, tidak ada di kode/aset game kita.

### [BUG-011] Atap balai Raider Outpost tembus pandang di pojok buritan
- **Severity:** `Medium`
- **Area:** `Main Game`
- **Reproduksi:** lihat pojok atap balai dari samping atas (rekaman user 2026-12-24): langit terlihat menembus atap, dan kamera bisa masuk ke dalamnya.
- **Dampak / Root Cause:** kulit lambung hanya satu sisi (Roblox tidak menggambar sisi belakang muka), papan buritan tidak mengikuti lengkungnya, dan inti padatnya lebih kecil dari lambungnya. `zfight.py` hanya mencari tumpukan, bukan lubang.
- **Status:** `[x] Fixed` (2026-12-24: kulit dua sisi, penutup buritan pejal, balok inti `HallCore`), diuji di Play dari sudut yang sama. Pagar geladak Shipbreaker Yard yang cacatnya sama ikut diperbaiki. Pemeriksa baru: `source/see_through.py`.

### [BUG-010] Musuh, peti, dan jarahan muncul melayang di atas atap
- **Severity:** `High`
- **Area:** `Main Game`
- **Reproduksi:** titik isi di dalam balai Kapten Raider Outpost muncul ±40 stud di atas atapnya (laporan user 2026-12-24). Juga terjadi di permainan asli, bukan hanya di showcase.
- **Dampak / Root Cause:** `Surface.find` mencari lantai dari langit bila titiknya di dalam bangunan atau mepet dinding, lalu berhenti di penghalang tak terlihat (`Barrier`) di atas atap. Jarahan musuh yang mati di dekat dinding terkena masalah yang sama.
- **Status:** `[x] Fixed` (2026-12-24: titik Plan membawa tinggi lantainya, `Surface.find` hanya naik ke langit bila acuannya terkubur di dalam balok, dan `Barrier` ditembus), diuji: 389 titik di 8 pulau berlayout + pulau yang terundi di peta asli.

### [BUG-009] Skill `R` tidak keluar di dekat gerbang atau lambung yang rusak
- **Severity:** `Medium`
- **Area:** `Main Game`
- **Reproduksi:** berdiri ≤ 12 stud dari gerbang rusak sambil memegang senjata, tekan `R` → skill tidak keluar, walau kayu untuk menambal pun tidak punya.
- **Dampak / Root Cause:** `RepairPrompt` (`ProximityPrompt`, tombol `R` dari `HullConfig.Key`) menelan tombolnya sebelum `UseSkill`. Dulu tambal hanya saat tenang; kini gerbang rusak justru muncul di tengah pertempuran.
- **Fix (keputusan user):** semua tombol aksi benda memakai `E`, jadi `R` hanya untuk skill.
- **Status:** `[x] Fixed` (2026-12-23), diuji: skill kapak keluar tepat di depan gerbang hancur, lalu tahan `E` menambalnya

### [BUG-006] Air bawaan Roblox menembus laut kita
- **Severity:** `Medium`
- **Area:** `Lobby` / `Game` (visual)
- **Reproduksi:** Lobby Play → lihat laut di dekat dermaga: petak biru tua/pucat berkilau berpindah-pindah.
- **Dampak / Root Cause:** Terrain Water di file place Lobby setinggi Y -0,39, padahal lembah ombaknya bisa sampai ±-0,45, jadi air Roblox muncul di setiap lembah. Main Game memakai lapisan yang sama di Y -3,8 (tidak pernah tertangkap menembus, tapi membengkokkan siluet dasar laut).
- **Status:** `[x] Fixed` (2026-12-22: Terrain Water dihapus di kedua place; menyelam & kabut bawah air dibuat sendiri)

### [BUG-005] Tekstur laut melompat saat pemain berpindah
- **Severity:** `Medium`
- **Area:** `Game` (visual)
- **Reproduksi:** Place 2 Play → berlayar/berenang > 20 stud: pola air tiba-tiba bergeser.
- **Dampak / Root Cause:** ubin melompat per 20 stud, pola tekstur berulang per 70 stud (horizon 160). Peredaman tepi ombak juga ikut melompat.
- **Status:** `[x] Fixed` (2026-12-13, `shared/Ocean/OceanRenderer`: lompatan = `TextureRepeat`)

### [BUG-002] Bidang horizon laut terpotong 2048 stud, Terrain Water cyan terlihat di sudut
- **Severity:** `Low`
- **Area:** `Game` / `UI` (visual)
- **Reproduksi:** Place 2 Play → lihat laut jauh dari ketinggian (Drone View tinggi / kamera debug): muncul pola tangga biru cyan di luar ubin ombak.
- **Dampak / Root Cause:** `OceanController` membuat 4 Part horizon dengan lebar `HorizonSize = 4200`, tetapi ukuran Part Roblox dibatasi **2048 stud** per sumbu (`HorizonNorth` terbaca `2048 × 0.2 × 1820`). Sudut di luar horizon kosong sehingga Terrain Water (diisi seluas peta oleh `WorldService`) terlihat. Makin terasa sejak peta hex membesar (s.d. ±2000 stud dari pusat).
- **Usulan Fix:** pecah tiap sisi horizon jadi beberapa Part ≤ 2048, atau pakai 1 MeshPart datar yang di-scale.
- **Status:** `[x] Fixed` (2026-12-13, `shared/Ocean/OceanRenderer`: 8 bidang ≤ 2048 stud, `Terrain.WaterColor` disamakan dengan warna laut)

### [BUG-004] Lobby tidak punya boat slip: kapal pemain & Staging tidak jalan
- **Severity:** `High`
- **Area:** `Lobby`
- **Reproduksi:** Place 1 Play → Output: `[Plot] Tidak ada slip kosong untuk <pemain>`; tidak ada kapal di `Workspace.LobbyShips`.
- **Dampak / Root Cause:** greybox dock lama dihapus saat Langkah Desain 1, sedangkan Fishbone Dock (LB-02) belum ada. Tanpa kapal, `CrewService.boardHostShip` mengembalikan `false` sehingga kru tidak bisa naik ke kapal host.
- **Usulan Fix:** buat Fishbone Dock dengan 16 Part bertag `BoatSlip` (`SlipIndex 1..16`) + 16 Model bertag `PlotShowcase`, lalu `LobbyConfig.MaxPlayers = 16`.
- **Status:** `[x] Fixed` (2026-12-13; Fishbone Dock 16 slip + 16 showcase dibangun, kapal & Staging teruji dengan 1 pemain)

### [BUG-003] Kapal "stuck" kandas saat mendekati pulau, tidak bisa berhenti di pantai
- **Severity:** `High`
- **Area:** `Game` / `Physics`
- **Reproduksi:** Place 2 → layarkan kapal ke pulau mana pun → kapal kandas di beting jauh sebelum daratan, flag `Grounded` tidak lepas, kemudi terkunci.
- **Dampak / Root Cause:** probe kandas melihat 6–9 stud di depan haluan dan menghitung `Shoal` (puncak `-3`, lebih dangkal dari `Draft 4`) sebagai dangkal; saat kandas `targetTurn = 0` sehingga kapal tidak bisa belok keluar.
- **Fix:** kandas hanya bila ujung haluan menyentuh Part `Ground`, beting diabaikan (opsional lewat `Grounding.ShoalGrounds`), `Anchored` di pantai bukan kandas, kemudi tetap aktif × 0.6.
- **Status:** `[x] Fixed` (2026-12-11, `ShipSimulation.luau`, `ShipsConfig.luau`)

### [BUG-001] Invite ke pemain lain gagal "Player not found." saat uji Studio
- **Severity:** `Medium`
- **Area:** `Lobby`
- **Reproduksi:** Studio Test → Server & Clients (2 pemain) → Host kru → tekan Invite pada pemain lain.
- **Dampak / Root Cause:** Pemain uji Studio memakai **UserId negatif** (-1, -2, ...), sedangkan `CrewService.playerFromUserId` hanya menerima rentang `1..2^53`. Ikut memengaruhi `Kick`, `RespondJoinRequest`, dan `RespondStagingRequest`. Di server live UserId selalu positif, jadi bug hanya muncul saat uji multi-pemain di Studio.
- **Fix:** rentang diubah ke `-2^53..2^53` (kecuali 0); tetap aman karena `Players:GetPlayerByUserId` hanya mengembalikan pemain yang benar-benar ada di server.
- **Status:** `[x] Fixed` (2026-12-11, `code/src/lobby/Server/Services/CrewService.luau`) — perlu dikonfirmasi ulang lewat uji 2 pemain.
