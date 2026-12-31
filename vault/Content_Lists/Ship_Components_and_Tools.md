# Content List: Ship Components & Tools

> [!NOTE]
> **Status:** Planned (Template Kosong — Isi Bertahap)  
> Terkait: [[00_Start_Here]] | [[Ship_and_Fortress]] | [[Systems_and_UX]] | [[Core_Loop_and_Progression]] | [[Config_Design]]  
> **Mau menambah isi?** Formulir & alurnya di [[Content_Workflow]].  
> **Aturan:** Semua komponen kapal mendukung **Transmog**; **Gacha Reroll Stats** hanya untuk komponen high-tier (setelah `UnlockedLateGame`). **Cannon dan Sail punya jumlah** (satu kapal memakai lebih dari satu), lihat [[Ship_and_Fortress]] bagian 1.

## 1. Hull (Inti & Bentuk Kapal — HP, Jumlah Bagian Dinamis, Kapasitas Kru/Cannon/Barrel, Bonus AI Slot)
> **Catatan Barrel:** Semua barrel membuka **satu stok kru bersama** (Wood, Food, Cannonball, Bullet, lalu Arrow & Iron Jaw Trap); jumlah slot mengikuti Hull, isi per stack di `Config.Resources` (lihat [[Systems_and_UX]]). `StarterHull` *(AI)*: 24 slot.

| ID | Nama Hull | Fase Tema | Total HP (Jumlah Bagian) | Max Player Slot | Slot Cannon | Slot Sail | Slot Barrel | Bonus AI Slot | Harga / Sumber | Status |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| `StarterHull` | Starter Hull *(Tier 1 Flat-Deck — [[Ref_Ship_Beginner_Hull]])* | Pirate | `1200` *(AI)* (bagian `6×150`) | `4` *(sementara)* | `2` | `1` | `1` | TBD | Starter | `[x] Terpasang` |
| `WavebreakerHull` *(AI, nama usulan)* | Wavebreaker Hull ([[Ship_and_Fortress]] 1.1, [[Ref_Ship_Raised_Quarterdeck]]) | Pirate | `1600` *(AI)* (bagian `8×150`) | `3` | `4` | `1` + side sail | `2` *(AI)* | `0` | TBD | `[/]` Terpasang di Main Game (tombol DEV); belum bisa dibeli |
| `TBD` | *(Contoh GDD: Orc Hull)* | Fantasy | TBD *(bagian lebih banyak)* | TBD | TBD | TBD | TBD | TBD | `UnlockedLateGame` | `[ ] Draft` |

## 2. Helm (Passive Buff untuk Kapal)
| ID | Nama Helm | Fase Tema | Passive Buff Kapal (Base Stat) | Harga / Sumber | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `StarterHelm` *(AI)* | Starter Helm | Pirate | — (roda kayu polos) | Starter | `[x] Terpasang` |
| `IronboundWheel` *(AI)* | Ironbound Wheel | Pirate | Damage kebocoran −25% *(AI)* | Tingkat I | `[ ] Draft` (sketsa menunggu user) |
| `TwinWheel` *(AI)* | Twin Wheel | Pirate | Damage tabrakan & kandas −30% *(AI)* | Tingkat II | `[ ] Draft` (sketsa menunggu user) |
| `GunnersWheel` *(AI)* | Gunner's Wheel | Pirate | Zona Perfect meriam +30% lebar *(AI)* | Tingkat III | `[ ] Draft` (sketsa menunggu user) |
| `TempestWheel` *(AI)* | Tempest Wheel | Fantasy | HP kapal mulai pulih begitu semua lubang tertutup (tanpa jeda), 1,5× lebih cepat *(AI)* | Fantasi, `UnlockedLateGame` | `[ ] Draft` (sketsa menunggu user) |

## 3. Sail (Kecepatan & Mobilitas Kapal)
> **Side sail** bukan baris di sini: ia mengikuti Sail di tiangnya dan menambah 0,5 dari stat-nya ([[Ship_and_Fortress]] 1.2).

| ID | Nama Sail | Fase Tema | Speed Bonus | Turn Modifier | Harga / Sumber | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `StarterSail` *(AI)* | Starter Sail | Pirate | +12 kn, +2 akselerasi *(AI)* | — | Starter | `[x] Terpasang` |
| `LateenSail` *(AI)* | Lateen Sail | Pirate | −4% | +20% | Tingkat I | `[ ] Draft` (sketsa menunggu user) |
| `BattenedSail` *(AI)* | Battened Sail | Pirate | 0; akselerasi & rem +35% | 0 | Tingkat II | `[ ] Draft` (sketsa menunggu user) |
| `CloudchaserSail` *(AI)* | Cloudchaser Sail | Pirate | +12% | −10% | Tingkat III | `[ ] Draft` (sketsa menunggu user) |
| `StormwingSail` *(AI)* | Stormwing Sail | Fantasy | +6%; tembakan Perfect = +15% selama 5 dtk | +6% | Fantasi, `UnlockedLateGame` | `[ ] Draft` (sketsa menunggu user) |

## 4. Cannon (Daya Hancur Kapal)
| ID | Nama Cannon | Fase Tema | Base Damage | Reload / Cooldown | Efek Khusus | Harga / Sumber | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `StarterCannon` *(AI)* | Starter Cannon | Pirate | 60 *(AI)* | 3 dtk *(AI)* | — | Starter | `[x] Terpasang` (rev 2, 2026-12-31) |
| `Carronade` *(AI)* | Carronade | Pirate | 95 | 4,5 dtk | Jarak 130 (awal 240) | Tingkat I | `[ ] Draft` (sketsa menunggu user) |
| `TwinCannon` *(AI)* | Twin Cannon | Pirate | 2 × 36 | 3,6 dtk | Jarak 200, memakai 2 Cannonball | Tingkat II | `[ ] Draft` (sketsa menunggu user) |
| `Culverin` *(AI)* | Culverin | Pirate | 60 | 3,6 dtk | Jarak 340 | Tingkat II | `[ ] Draft` (sketsa menunggu user) |
| `DeckMortar` *(AI)* | Deck Mortar | Pirate | 70 | 5 dtk | Meledak di area 12 stud; ke musuh darat 45 (awal 20) | Tingkat III | `[ ] Draft` (sketsa menunggu user) |
| `StormcoilCannon` *(AI)* | Stormcoil Cannon | Fantasy | 60 | 3,2 dtk | Petir menyambar kapal musuh terdekat, 40% damage | Fantasi, `UnlockedLateGame` | `[ ] Draft` (sketsa menunggu user) |

## 5. Figurehead (Passive Buff untuk Pemain)
| ID | Nama Figurehead | Fase Tema | Passive Buff Pemain (Base Stat) | Harga / Sumber | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Marlin` *(AI)* | Marlin | Pirate | Lari +6%, renang +20% *(AI)* | Tingkat I | `[ ] Draft` (sketsa menunggu user) |
| `SeaTurtle` *(AI)* | Sea Turtle | Pirate | HP pemain +10% *(AI)* | Tingkat I | `[ ] Draft` (sketsa menunggu user) |
| `RamsHead` *(AI)* | Ram's Head | Pirate | Damage melee +8% *(AI)* | Tingkat II | `[ ] Draft` (sketsa menunggu user) |
| `LanternKeeper` *(AI)* | Lantern Keeper | Pirate | Menolong kawan 30% lebih cepat, HP setelah bangkit 50% → 65% *(AI)* | Tingkat III | `[ ] Draft` (sketsa menunggu user) |
| `StormSerpent` *(AI)* | Storm Serpent | Fantasy | Cooldown skill −12% *(AI)* | Fantasi, `UnlockedLateGame` | `[ ] Draft` (sketsa menunggu user) |

### 5.1 Jumlah Komponen Saat Rilis *(AI, usulan 2026-12-31, menunggu persetujuan user)*
- **18 komponen baru + 3 starter:** 14 Pirate (Sail 3, Cannon 4, Helm 3, Figurehead 4) dan 4 Fantasy (satu per slot, satu set bertema badai). Belum termasuk Hull.
- **Dasar jumlah:** satu komponen = satu gaya main yang berbeda. Game sejenis membuka fitur kelasnya dengan 4 (Dead Rails, lalu +7 dalam ±2 minggu) sampai 7 pilihan (99 Nights).
- **Patokan harga:** Tingkat I / II / III = hasil Pearl ±1 / 2 / 3 sesi. Seluruh 14 komponen Pirate = ±27 sesi (±21 jam memakai timer rata-rata Easy–Hard). Cannon dihitung satu pasang per jenis. Harga Pearl diisi setelah hadiah akhir sesi punya angka.
- **Cannon dijual sepasang** (kiri & kanan). Komponen adalah pilihan gaya main, bukan kenaikan stat lurus.
- **Sesudah rilis:** 2–4 komponen per update kecil (Roblox menyebut 2–4 minggu sebagai ritme umum).
- **Bila harus dipangkas:** 9 komponen = Lateen, Cloudchaser, Carronade, Culverin, Deck Mortar, Ironbound, Gunner's Wheel, Sea Turtle, Ram's Head.
- **Sketsa:** `code/assets/models/sketches/ShipParts_0`–`4`, script `source/ship_parts_{sketch,sheet}.py`. **Belum dicek:** Figurehead di bawah tiang haluan & Sail di tiang Wavebreaker.

## 6. Tools (Hotbar In-Game — Tidak Bisa Disimpan di Barrel Kapal)
> Tier tool yang ditemukan mengikuti urutan pulau yang dikunjungi ([[Map_and_Exploration]] 4.2) dan bisa dinaikkan di Blacksmith ([[Systems_and_UX]] 1.1). Tool dari Starter Bundle diperlakukan sama dengan tool lain (hanya langsung didapat di spawn). **Tema tool bebas:** boleh fantasi sejak Mode Easy, tanpa `UnlockedLateGame` ([[Systems_and_UX]] 1.1). *(Paid Courier ditunda pasca-MVP.)*

| ID | Nama Tool | Kategori | Tier Dasar / Sumber | Damage / Fungsi | Starter Bundle? | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `Shovel` | Shovel | Utility | Dasar 1; di pulau mulai T2 | Hanya menggali tanda X, **tidak bisa menyerang** (keputusan user 2026-12-22); jeda 0,6 dtk *(AI)* | **Bawaan semua pemain (T1)** | `[/] Greybox` |
| `Cutlass` | Cutlass | Melee | Dasar 1; di pulau mulai T2 | Jeda 0,5 dtk, jarak 9 stud *(AI)*, skill **Slash Dash** | **Bawaan semua pemain (T1)**, keputusan user 2026-12-22 | `[/] Greybox` |
| `Flintlock` | Flintlock | Ranged | Dasar 1 / titik tool di pulau | Jarak 90 stud, 1 `Bullet` per tembakan; bonus 8 Bullet saat diambil *(AI)* | Tidak | `[/] Greybox` |
| *(25 tool baru)* | Lihat 6.2 | Melee / Ranged / Utility | Lihat 6.2 | Lihat 6.2 | Tidak | `[ ] Draft` |
| `TBD` | *(Contoh GDD: Compass / Map)* | Utility | Utility | Navigasi | Tidak | `[ ] Draft` |

### 6.1 Isi Tiap Tier (keputusan user 2026-12-22)
> Satu baris = satu jenis tool, 4 tier, satu nama + `+N` ([[Systems_and_UX]] 1.1). ID di kode = nama + tier, mis. `CutlassT2`. Tool tanpa skill ditulis `Tidak ada`. Formulir: [[Content_Workflow]] 4.5 (tool baru) & 4.11 (tool yang sudah ada).

| Tool | Tier 1 | Tier 2 | Tier 3 | Tier 4 | Active Skill (sejak didapat) | Mastery (Tier 4) | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Shovel | 5 galian *(AI)* | 3 galian *(AI)* | 2 galian *(AI)* | 1 galian *(AI)* | Tidak ada | TBD | `[/] Greybox` |
| Flintlock | 8 damage | 9 damage *(AI)* | 10 damage *(AI)* | 12 damage *(AI)* | **Ricochet Shot** (keputusan user 2026-12-29): bidik sebentar, lalu satu tembakan kuat yang memantul ke 2 musuh lain di dekat sasaran. 24 / 27 / 30 / 36 damage, pantulan 60% dalam 25 stud, cooldown 10 dtk *(AI)* | TBD | `[/] Greybox` |
| Cutlass | 8 damage | 11 damage *(AI)* | 14 damage *(AI)* | 18 damage *(AI)* | **Slash Dash** (nama *(AI)*; keputusan user 2026-12-20, gaya Sea of Thieves): tahan min. 0,7 dtk → lepas → melesat lurus 28 stud *(AI)* sambil menebas; **menembus dan mengenai semua musuh di jalurnya**, lebar jalur ±7 stud *(AI)*, tiap musuh kena sekali. Sesudahnya membungkuk ±0,5 dtk *(AI)* dan tidak bisa menyerang. 24 / 32 / 41 / 53 damage per musuh menurut tier, cooldown 8 dtk *(AI)*. Tombol `R` / `L2` / tombol layar | Usul *(AI)*: mengalahkan musuh dengan Slash Dash = langsung bisa dash lagi | `[/] Greybox`: skill, animasi, & SFX jalan; combo 3 pukulan, klip diam/jalan/sprint, & model terpasang 2026-12-29 (menunggu penilaian user); Mastery belum |

### 6.2 Tool Baru yang Disetujui (keputusan user 2026-12-22)
> **Status semua baris:** `[ ] Draft`, belum ada kode, model, atau animasinya. Sebelum dikerjakan: damage per tier → sketsa ([[Content_Workflow]] 2). Kolomnya sama dengan formulir [[Content_Workflow]] 4.5. Aturan umum (skill, stack, peluru): [[Systems_and_UX]] 1 dan 1.1. **Patokan animasi & VFX: [[Combat_Feel_Rules]] 2.6 & 4.8** (wajib dibuka).
> **Tier** = tier dasar. ✦ = fantasi. **Cooldown skill *(AI)*:** S ±6 dtk, M ±10, L ±18. Damage per tier ditentukan saat formulir, setara dengan tool lain setier. Nama bertanda *(AI)* boleh diganti user.

**Melee**

| Tool | Archetype | Tier | Serangan biasa | Active Skill (cooldown) | Mastery (Tier 4) | Inspirasi |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- |
| Boarding Axe ✅ | Heavy | 1 | Sedang; pukulan ke-3 lebih berat | **Cleave Down** (M *(AI)*): angkat kapak ±0,6 dtk dengan gerak melambat, lalu bacok lurus ke bawah. Sasaran utama kena penuh (±3×), musuh di sekitar titik jatuh kena 50%; d1–d3 terpental, radius membesar per tier (user 2026-12-29) | Mengalahkan sasaran utama dengan Cleave Down langsung mengisi penuh cooldown-nya | Ide user |
| Boarding Pike ✅ | Spear | 1 | Tusukan terjauh, tapi sempit | **Charge Forth** (M): lari menusuk, musuh terdorong di ujung tombak. Tahan = lebih jauh | Musuh yang menabrak dinding kena damage tambahan | – |
| Dual Dagger ✅ | Twin Blades | 1 | Tercepat dan terpendek; bonus damage dari belakang | **Crosscut Vault** (M): menebas silang sambil salto ke belakang, lalu tekan lagi untuk menerjang masuk kembali | Terjangan kedua mengenai semua musuh di jalurnya | Ide user |
| Captain's Greatsword (**draft**, user 2026-12-29: tidak ada di game) | Heavy | 1 | Lambat, 3 pukulan: sapuan, sapuan balik, hantaman (1,5× damage) | **Lion Leap** (M): salto ke depan lalu membanting pedang | Tekan lagi saat mendarat untuk **sapuan mendatar** (sweep), bukan bantingan kedua | Ide user |
| Broken Anchor | Heavy | 2 | Paling lambat; dorongan terbesar | **Anchor Drop** (L): putar jangkar, lempar, seret kembali bersama musuh, lalu **langsung disusul hantaman yang melempar musuh menjauh** | Jangkar menancap 2 dtk dan menahan musuh di sekitarnya sebelum ditarik | Obsidiron Hammer (99 Nights) + ide user |
| Venom Daggers *(AI)* ✦ | Twin Blades | 2 | Sangat cepat; racun menumpuk. **Sepasang**, satu di tiap tangan *(AI)* | **Venom Burst** (M): ledakkan semua racun sekaligus | Racun menular ke musuh terdekat | Poison Claws (99 Nights) |
| Tidecaller Trident ✦ | Spear | 3 | Tusukan dengan cipratan kecil di ujung | **Riptide Throw** (M): lempar trident sampai menancap. Tekan lagi = meluncur ke sana di atas arus air dan menabrak semua musuh di jalur | Saat tiba, air meledak di sekitar pemain | Ide user |
| Emberbrand ✦ | Blade | 3 | Kecepatan sedang; pukulan ke-3 membakar | **Kindle** (L): bilah menyala 8 dtk dan tiap tebasan meninggalkan api | Tekan lagi untuk menghabiskan api dalam satu tebasan besar | Infernal Sword (99 Nights) |
| Glacier Maul ✦ | Heavy | 3 | Berat; musuh melambat | **Frostquake** (L): **ayunkan palu ke bawah** (bukan hentakan kaki), jalur es merambat ke depan. Musuh yang kena **melambat gerak dan serangannya**, tidak membeku diam | Musuh yang terkena es pecah saat mati dan melukai sekitarnya | Ide user |
| Stormcleaver Halberd ✦ | Heavy | 3 | Ayunan melingkar lebar | **Thunder Vault** (L): lompat, hilang dalam kilat, lalu jatuh di titik bidikan | Petir kedua menyusul di titik yang sama | Electrocutioner (Dead Rails) |
| Soul Lantern Mace *(AI)* ✦ | Blade | 3 | **Gada lentera satu tangan:** lentera besi terpasang kaku di ujung gagang pendek, tanpa rantai (keputusan user 2026-12-23; dulu Flail) | **Call the Drowned** (L): lepaskan isi lentera jadi roh awak yang bertarung 12 dtk. **Kekuatannya mengikuti meteran lentera (5 bar)**; tiap bar membuat lentera lebih terang dan efeknya lebih kuat. *(AI)* 1 musuh dikalahkan = 1 bar | Dua roh sekaligus | Jade Sword (Dead Rails) + ide user |

**Ranged** (tidak memakan peluru saat skill, kecuali Volley Gun)

| Tool | Archetype | Tier | Jenis peluru | Jumlah per tembakan | Serangan biasa | Active Skill (cooldown) | Mastery (Tier 4) | Inspirasi |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| Blunderbuss ✅ | Long Gun | 1 | `Bullet` | 2 | Area **kerucut**: makin jauh makin lebar, damage makin kecil. Tidak menghitung peluru satu per satu | **Powder Kick** (M): tembakan yang melempar musuh dan mendorong pemain mundur | **2 stack** (keputusan user 2026-12-22; pemakaian di udara dihapus) | Blunderbuss (Sea of Thieves), Tactical Shotgun (99 Nights) |
| Marksman Musket | Long Gun | 1 | `Bullet` | 1 | Sangat jauh, isi ulang lama | **Hunter's Mark** (M): tandai titik lemah; seluruh kru +10% damage ke sasaran | Tanda pindah ke musuh berikutnya saat sasaran mati | Eye of Reach (Sea of Thieves) |
| Throwing Knives | Thrown | 1 | Tanpa (pisau sendiri) | 1 pisau; bawaan 1, Mastery 3 | Pisau **menembus musuh** dan baru berhenti saat kena lingkungan. Kembali otomatis ±1 dtk *(AI)* setelah semua pisau habis dilempar | **Recall** (S): tarik pisau lebih awal. Saat kembali pisau menebas musuh di jalurnya dan **menembus lingkungan**. Cooldown baru dimulai setelah pisau kembali (juga yang otomatis); selama itu pisau belum bisa dilempar | Membawa **3 pisau** | Throwing Knives (Sea of Thieves) + ide user |
| Hunter's Bow *(AI)* | Bow | 1 | `Arrow` | 1 | Tembakan cepat, racun ringan | **Lure Arrow** *(AI)* (M): musuh menyerbu titik panah, bukan kru | Panah meledak saat waktunya habis | Lure Dart (Sea of Thieves) |
| Twin Pistols | Pistol | 2 | `Bullet` | 1 | Dua tembakan cepat, bergantian kanan dan kiri *(AI)* | **Deadeye Roll** (S): berguling lalu menembak dua musuh terdekat | **2 stack** | Double Barrel Pistol (Sea of Thieves) |
| Siege Crossbow | Long Gun | 2 | `Arrow` | 1 | Baut melengkung berat, isi ulang lambat | **Powder Bolt** (M): baut menancap lalu meledak setelah 1,5 dtk | **2 stack** | Crossbow (99 Nights), Black Powder Dart (Sea of Thieves) |
| Storm Petrel Bow | Bow | 2 | `Arrow` | 1 | Tahan untuk lebih kuat | **Falling Rain** (L): hujan panah di satu area | Hujan mengikuti bidikan | – |
| Volley Gun | Long Gun | 2 | `Bullet` | 1 per laras, 1–7 *(AI)* | Tujuh laras; tahan untuk melepas lebih banyak | **Endless Volley** *(AI)* (L): **7 detik tanpa isi ulang**. Tetap memakan `Bullet` | Selama skill, tembakan lebih cepat (tetap memakan `Bullet`) | Maxim Gun (Dead Rails) + ide user |
| Tempest Pistol ✦ | Pistol | 3 | `Bullet` | 1 | Listrik menyambar 1 musuh di dekat sasaran | **Lightning Rod** (L): tembakkan tiang yang menyambar musuh di sekitarnya | Menembak tiang memicu sambaran besar | Electrocutioner (Dead Rails) |
| Wraith Rifle ✦ | Long Gun | 3 | `Bullet` | 2 | Peluru roh menembus semua musuh | **Phantom Line** (M): peluru meninggalkan garis roh yang meledak setelah 1 dtk | **2 stack** | Ghost Crossbow (99 Nights) |
| Siren Trident *(AI)* ✦ | Berdiri sendiri | 3 | Charge (terisi sendiri) | 1 kecil, 2 sedang, 3 besar *(AI)* | Gelembung sihir; tahan = besar tapi lambat | **Tempest Chorus** *(AI)* (L): angkat trident ke atas; selama 3,5 dtk menembakkan **15 proyektil sihir** beruntun ke musuh **acak** di sekitar | Skill berlangsung **lebih lama**: 5 dtk *(AI)*, irama tembakan sama, jadi ±21 proyektil | Trident of Dark Tides (Sea of Thieves) + ide user |

✅ = sudah jadi di Main Game (model, animasi, VFX, SFX, skill). Angkanya di `Config/Moves/<Tool>` & `ToolsConfig`.

**Utility** (tanpa fungsi dasar: menekan tombol serang = langsung memakai Active Skill)

| Tool | Tier | Active Skill (cooldown) | Tiap upgrade *(AI)* | Mastery (Tier 4) | Inspirasi |
| :--- | :---: | :--- | :--- | :--- | :--- |
| War Horn | 1 | **Rally** (L): kru di sekitar bergerak lebih **cepat** dan **defense naik** selama 8 dtk | Radius dan lama | Rally juga mempercepat revive | Ide AI |
| Storm Lantern ✦ | 3 | **Flare** (L): semua musuh dalam radius jadi **lebih rapuh** (menerima damage lebih besar dari seluruh kru) | Radius | Menyala otomatis walau lentera tidak dipegang, selama ada di Hotbar | Ide AI + ide user |
| Mermaid's Harp ✦ | 3 | **Healing Tide** *(AI)* (L): gelombang air bercahaya menyebar dan memulihkan semua kru yang dilewati | Jumlah pulih | Kru tumbang yang dilewati gelombang **langsung bangkit** | Ide user |

- **Iron Jaw Trap bukan tool**, melainkan resource ([[Systems_and_UX]] 1).
- *(AI)* Kedua trident wajib beda siluet dan warna supaya tidak tertukar.
- *(AI)* **Efek dipakai bersama** (racun, bakar, lambat, rapuh, tarik, dorong) dibuat sebagai satu sistem, bukan per senjata.

### 6.3 Archetype Senjata (keputusan user 2026-12-23)
> **Archetype = kerangka serangan biasa** yang dipakai bersama: jumlah tangan, urutan arah pukulan, dan pola waktunya. Kode: `Config/ArchetypesConfig`; tiap senjata menyebut `Archetype`-nya di `ToolsConfig`. File Blender disimpan per archetype.
> **Selalu dibuat unik per senjata:** Active Skill & Mastery, cara memegang saat diam dan jalan, tempo & berat, model, VFX, dan suara ([[Combat_Feel_Rules]] 2.6, 2.7, 2.12).

| Archetype | Tangan | Serangan biasa | Senjata sekarang | Cocok untuk ide baru *(AI)* |
| :--- | :--- | :--- | :--- | :--- |
| **Blade** | 1 | kanan → kiri; kiri → kanan; naik ke atas | Cutlass, Emberbrand, Soul Lantern Mace | rapier, pedang lengkung, gada kecil, kapak kecil |
| **Heavy** | 2 | kanan → kiri; kiri → kanan; hantaman lurus ke bawah | Boarding Axe, Captain's Greatsword, Broken Anchor, Glacier Maul, Stormcleaver Halberd | palu, dayung besar, kemudi kapal, gergaji raksasa |
| **Spear** | 2 | tusuk; sapuan batang; tusukan panjang *(AI)* | Boarding Pike, Tidecaller Trident | tombak karang, galah kait, harpun tangan |
| **Twin Blades** | 1 senjata per tangan | kanan; kiri; silang dua bilah *(AI)* | Dual Dagger, Venom Daggers | cakar, sepasang kait, sepasang sabit |
| **Pistol** | 1 | tembak satu tangan | Flintlock, Twin Pistols, Tempest Pistol | pistol suar, pistol harpun kecil |
| **Long Gun** | 2 | tembak dua tangan, popor di bahu atau pinggang | Blunderbuss, Marksman Musket, Siege Crossbow, Volley Gun, Wraith Rifle | meriam tangan, senapan harpun |
| **Bow** | 2 | tarik tali, lepas | Hunter's Bow, Storm Petrel Bow | busur tulang, busur kembar |
| **Thrown** | 1 | lempar dari atas bahu | Throwing Knives | kapak lempar, harpun lempar, bom kerang |

- **Pengecualian:** Boarding Pike tetap satu tusukan yang diulang dan Dual Dagger tetap dua tebasan (user: *"gapapa kalau monoton juga khusus buat ini"*). Di kode: `OwnCombo = true`. Senjata lain di kelompoknya tetap memakai urutan tabel.
- **Berdiri sendiri: Siren Trident** (keputusan user). Dipegang seperti tombak tetapi menyihir dari jauh, jadi semua geraknya dibuat khusus.
- **Tanpa archetype:** Shovel, War Horn, Storm Lantern, Mermaid's Harp (tidak punya serangan biasa).
- *(AI)* Twin Pistols memakai gerak Pistol yang dicerminkan ke tangan kiri.

**Menguji senjata baru** (tiga-tiganya harus "ya"):
1. Jumlah tangan dan cara memegangnya sama dengan archetype itu?
2. Arah pukulannya masuk akal untuk bentuk senjatanya? (tombak tidak menghantam, palu tidak menusuk)
3. Bentuknya kaku? Rantai, cambuk, dan tali butuh gerak sendiri.

Ada satu "tidak" = **jangan dipaksakan**. Beri tahu user, lalu pilih: revisi model senjatanya, buat archetype baru bila geraknya akan dipakai lagi, atau buang.

## 7. Ship Component Sesi (Ditemukan di Pulau, Dipasang di Shipwright Fortress)
> Hanya berlaku selama sesi, berbeda dari komponen permanen di bagian 1–5. Dibawa seperti Treasure, efeknya sudah tertentu, dan tidak mengubah tampilan kapal. Aturan: [[Ship_and_Fortress]] 5.2. Formulir: [[Content_Workflow]] 4.12.

| ID *(AI)* | Nama (roleplay) | Efek | Tahap pulau muncul | Status |
| :--- | :--- | :--- | :--- | :--- |
| `SturdierWood` | Sturdier Wood | +150 HP kapal | TBD | `[ ] Draft` |
| `CleanRust` | Clean Rust | Damage meriam naik; angka awal +10% *(AI)* | TBD | `[ ] Draft` |
