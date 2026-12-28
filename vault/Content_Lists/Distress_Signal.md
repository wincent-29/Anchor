# Distress Signal — Spesifikasi Script Chained Island Pertama

> **Status:** layout polos ketiga pulau & layernya di pembuat peta **sudah ada**; quest, dialog, dan kapal sekutu **belum ada kodenya**. Sumber tunggal cerita ini: alur, algoritma, titik, dan angka.
> **Tanda:** (user) = keputusan user 2026-12-27. *(AI)* = usulan agen, dipakai sebagai bawaan sampai user mengubahnya. Semua angka *(AI)* belum pernah diuji.
> Terkait: [[Island_Quests]] 1–2 (jebakan kode & fondasi quest; **baca dulu**) | [[Dynamic_Algorithms]] 2.1, 2.2, 4.24 | [[Entities_and_AI]] 1.2 (guard) | [[Map_and_Exploration]] 2–5 | [[Design_Backlog]] `SC-20`–`SC-27`.

## 0. Ringkasan
*Beacon menyala sendiri. Dua pelaut meminta tolong: desa mereka diserang Raiders. Selamatkan desanya, lalu balas serang markas Raiders bersama armada desa.*

| | **1. Signal Cove** | **2. Havenbrook** | **3. Redtide Hold** |
| :--- | :--- | :--- | :--- |
| `PrefabId` | `DS1_SignalCove` | `DS2_Havenbrook` | `DS3_RedtideHold` |
| Tipe · ukuran | 1 · 176 × 156 | 3 · 740 × 636 | 2 · 370 × 318 |
| Layer (user) | 2 | **3** | 4 |
| Ada di mode (user) | Semua | Semua | **Hard & Extreme saja** (4 layer) |
| Tema (user) | **Pine Forest** | **Tropis Cerah**, desa bertembok ganda, dua wujud | **Hutan Berkabut**: satu benteng batu tulis gelap, dua menara & jembatan *(AI: pilihan temanya)* |
| Inti | Bicara dengan 2 pelaut | Pertahankan desa, tenggelamkan armada | Hancurkan markas bersama armada sekutu |
| Hadiah | Kapal sekutu ikut bertempur di pulau 2 | Guard sebanyak warga ÷ 10 + 1 senjata legendary | 1 guard (tawanan) + Royal Chest *(AI)* |
| Denah | `tools/island_signal_cove.py` | `tools/island_havenbrook.py` | `tools/island_redtide_hold.py` |

**Keputusan user**
1. Musuh = **Raiders** (bukan Skeleton), termasuk pemilik markas di layer 4.
2. Beacon Signal Cove sudah menyala, tetapi **baru dihitung setelah bicara** dengan kedua pelaut. Merekalah yang menyalakannya sebagai tanda SOS.
3. Beacon Havenbrook ada di **pesisir** dan mati karena Raiders menguasai pantainya. Desa kalah pun, pemain **tetap harus mengusir pasukan darat dan armadanya** sebelum Beacon bisa dinyalakan.
4. Masuk grid hanya memunculkan teks. Pertempuran baru mulai saat pemain mendekat, lalu **tidak berhenti walau ditinggal**.
5. Selama pertempuran warga **hanya angka di layar**, tanpa penjelasan mereka mati atau ke mana. **Sesudah menang** muncul beberapa NPC yang mewakili warga (user, 2026-12-27).
6. Desa punya **2 lapis tembok**. Raiders fokus menjebolnya. **Balai desa hancur = kalah.** Jumlah warga ditentukan darah tembok.
7. 50 warga = 5 guard. Kalah = tanpa hadiah apa pun.
8. Selama masih ada kapal musuh, musuh darat terus datang.
9. Kapal sekutu yang selamat mengikuti pemain. Teman boleh mengambil alih kemudinya; kedua pelaut lalu jadi kru NPC di sana. **Kapal sekutu yang tenggelam tidak pernah muncul lagi**, begitu juga armada.
10. Havenbrook punya **dua wujud** seperti Fortress: rusak & hancur saat datang, lalu dibangun lagi (tidak sempurna: lebih rapi, banyak tambalan).
11. Redtide Hold = **satu bangunan besar** yang kuat dan berdermaga; ruang terbuka hanya halaman depan & teras. Menaranya **menembak terus** dan **hanya bisa dimatikan meriam** kapal kru atau kapal sekutu.
12. Tema hanya dari yang sudah ada (tidak ada Vulkanik).
13. Teks & dialog in-game berbahasa Inggris, tanpa mengambil alih kamera *(AI)*.

## 1. Yang Sudah Ada di Kode
- **Peta:** `WorldConfig.Map.Chain.Stories` (satu cerita). Tiap pulau punya `Layer`; `MapGenerator.buildChain` melewati pulau yang layernya tidak ada di mode itu. Model pulau: Attribute `ChainId = "DistressSignal"`, `ChainIndex` 1–3.
- **Layout:** `Plans/{SignalCove,Havenbrook,RedtideHold}Plan`; showcase `F2` → `CHAINED ISLAND`; `Workspace.Design` Z -4720 & -5180. **Ketiganya sudah bermodel (rev 1, 2026-12-28).** Mesh gerbang, menara, meriam, kincir, & lonceng terpisah supaya bisa digerakkan script: daftar di [[Asset_Pipeline]].
- **Musuh awal:** `IslandContentConfig.Islands` (4 / 19 / 26 Raiders, urut titik `E01`...).
- **Sementara, sampai quest-nya ada:** semua gerbang tembus (`IslandPlansConfig.NoCollide`: `GateOuter`, `GateInner`, `GateHold`), Beacon bisa langsung dinyalakan, dan musuh muncul lagi seperti pulau biasa.
- **Kapal di showcase** (`WorldConfig.Showcase.Ships`) hanya pembanding skala, tanpa AI.

## 2. Alur & State
Satu state milik **seluruh kru**, disimpan di server. `ReplicatedStorage.IslandQuests.DistressSignal` (Configuration, bentuk Attribute sama dengan [[Island_Quests]] 2.5) + Attribute di bawah.

| Attribute | Isi |
| :--- | :--- |
| `Stage` | `Signal` → `Village` → `Battle` → `Won` / `Lost` → `Assault` → `Done` |
| `MetSailors` | boolean |
| `VillageResult` | `""` / `Won` / `Lost` |
| `Villagers`, `VillagersMax` | angka HUD, mis. 38 dari 50 |
| `OuterWall`, `InnerWall`, `TownHall` | 0–1, darah tiap lapis |
| `EnemyShips`, `EnemyShipsMax` | kapal Raiders yang masih mengapung |
| `AllyShips` | kapal sekutu yang masih hidup |

### 2.1 Teks saat masuk grid (`GridArrival`)
- Tiap 1 detik: `HexGrid.fromWorld` dari posisi kapal kru (dan kapal sekutu yang dikemudikan pemain). Sel berganti → bila sel itu pulau cerita, kirim banner **sekali per sesi per pulau**.
- Banner = tulisan besar 4 detik di atas tengah layar, tanpa menahan input. Pakai jalur `GameNotify` bila bentuknya cocok.
- Pemain yang baru masuk tidak menerima banner lama, tetapi melihat `Objective` terbaru.

| Pulau | Syarat | Banner | Objective |
| :--- | :--- | :--- | :--- |
| 1 | Belum bertemu pelaut | `A Beacon burns ahead... but you never lit it.` | `Investigate the strange Beacon` |
| 2 | – | `Smoke on the horizon. This must be their village!` | `Sail to Havenbrook` |
| 3 | `VillageResult = Won` | `Redtide Hold. The raiders' home fort.` | `Gather with the Havenbrook fleet` |
| 3 | `VillageResult = Lost` | `Redtide Hold. No one is coming to help.` | `Destroy Redtide Hold` |

### 2.2 Pulau 1: Signal Cove
| State | Masuk saat | Yang terjadi | Keluar |
| :--- | :--- | :--- | :--- |
| `Signal` | Peta siap | Beacon tampil menyala **redup jingga** (Attribute `Signal = true`), tetapi `Lit` tetap `false`. Prompt `Light Beacon` disembunyikan. Pilar cahayanya terlihat di atas kubah kabut. Kapal pelaut berlabuh di `Berth.AllyShip` | Bicara dengan salah satu pelaut |
| `Village` | Dialog selesai | `Signal` mati, `setLit(true)` lewat jalur Beacon biasa: api biru, kabut pergi, dihitung ke layer. `MetSailors = true`. Kapal pelaut berlayar pergi lalu dihapus di luar pandangan | – |

- **Kenapa `Lit` tidak dari awal:** `BeaconService` membuka layer begitu semua `Lit`. Kalau sudah `true`, layer 3 terbuka tanpa pemain pernah bertemu pelaut.
- Dialog = balon di atas kepala, maju dengan `E`, bisa dilewati. Prompt `Talk` 8 stud di `SailorA` (Finn) & `SailorB` (Maren) *(nama AI)*:
  1. Finn: `You saw our signal! Thank the tides.`
  2. Maren: `Raiders are attacking Havenbrook, our home.`
  3. Finn: `It lies past the fog. Light every Beacon here!`
  4. Maren: `We need supplies first. We'll join you there.`
- Objective berikutnya: `Clear the fog to reach Havenbrook`.
- **4 Raiders** di gundukan barat *(AI)* mencari kedua pelaut. Boleh dilewati, tidak pernah mendekati kemah.
- Kedua pelaut tidak bisa diserang.

### 2.3 Pulau 2: Havenbrook
**Denah:** balai desa di bukit tengah → tembok dalam (gerbang arah 60°, 180°, 300°) → tembok luar (gerbang 0°, 122°, 238°) → tiga pantai pendaratan tepat di depan gerbang luar. Pantai utara (0°) = tempat Beacon. Gerbang dalam sengaja bergeser, jadi penyerang memutar di antara dua tembok dan pemain sempat mengejar.

| State | Masuk saat | Yang terjadi | Keluar |
| :--- | :--- | :--- | :--- |
| `Village` | Layer 3 terbuka | Beacon `MissionLocked`. Kapal musuh diam di `Berth`, Raiders berdiri di pantai. Belum ada yang bergerak, darah tembok penuh | Kapal atau pemain mana pun `≤ 400` stud dari tepi pulau |
| `Battle` | Pemain mendekat | Serentak: kapal musuh lepas sandar & menyerang; Raiders maju ke gerbang; kapal sekutu datang; HUD warga muncul. **Tidak pernah dijeda** | Lihat Menang / Kalah |
| `Won` | Semua kapal musuh tenggelam **dan** semua Raiders di pulau kalah, balai masih berdiri | Warga dibekukan → guard. `SetLocked(beacon, false)`. Kepala desa muncul di `Chief`. Peti legendary di sebelahnya | Beacon menyala |
| `Lost` | Darah balai = 0 | `Villagers = 0`, semua hadiah hangus. Raiders berhenti menyerang bangunan & kembali menguasai pantai Beacon. Bala bantuan berhenti. Kapal sekutu yang masih hidup tetap ikut pemain | Semua kapal musuh **dan** Raiders kalah → `SetLocked(beacon, false)` → Beacon menyala |

- Objective `Battle`: `Sink the raider ships` + `Defend the walls` (dua baris). `Lost`: `Take back the Beacon beach`. Selesai: `Light the Beacon`.
- Banner: tembok luar jebol `The outer wall has fallen!`, tembok dalam `The inner wall has fallen!`, menang `Havenbrook is saved!`, kalah `Havenbrook has fallen.`
- Kepala desa (Chief Alda *(AI)*): `You saved us. Our guards will hold your Fortress.` Di Hard & Extreme ditambah: `Their fort lies beyond the next fog. Our fleet sails with you.`
- **Tanpa jalan buntu:** kalah tidak pernah mengunci Beacon selamanya. Kapal atau Raiders yang tersangkut `> 60` detik tanpa sasaran dipindah ke titik `Berth` / `Landing`-nya.

### 2.4 Pulau 3: Redtide Hold (Hard & Extreme)
User menetapkan idenya: menghancurkan markas Raiders bersama armada. Langkah rincinya *(AI)*.

**Denah (rev 5, "Dua Menara & Jembatan", dipilih user 2026-12-27 dari 3 konsep; kastel yang menyusut ke atas ditolak karena berulang):** menara barat (7 lantai) dan menara timur (5 lantai) mengapit jurang, aula panjang di belakang, tiga jembatan bersilang di atas jurang.

| Y | Menara barat | Menara timur | Penghubung |
|---|---|---|---|
| 4 | `Guard Hall` | `Powder Store` | Jurang; aula & penjara di belakang |
| 24 | `Armory` (pintu dari tangga besar halaman) | `Mess Hall` | `Banquet Gallery` (lantai 2 aula) |
| 44 | `War Room` | `Chart Room` | `First Crossing` (depan) |
| 64 | `Officers' Quarters` | `Sail Loft` | `Second Crossing` (belakang) |
| 84 | `Plunder Store` | `Gun Loft` (buntu, jarahan) | |
| 104 | `Admiral's Hall` | **`Admiral Terrace`**: laksamana & Beacon | `Sky Bridge` |
| 124 | `Treasure Loft` (buntu, jarahan) | | |

- **Rute wajib:** barat Y 44 → jembatan 1 → timur naik ke Y 64 → jembatan 2 → barat naik ke Y 104 → `Sky Bridge` → teras. Barat Y 44 → 64 dan timur Y 84 → teras sengaja tidak bertangga. Halaman → teras ±51 detik jalan tanpa bertarung.
- `Postern` di barat = pintu belakang ke penjara (ujung barat aula). Bangunan sandar: barak (barat), dapur (timur).
- Empat menara meriam beda tinggi (A 86, B 70, C 94, D 62); badannya sampai ke tanah, jadi tetap bisa ditembak dari kapal. Puncak atap menara barat ±Y 196, panji ±Y 225.
- **Script:** lantai bertumpuk, jadi jangan mencari lantai dengan raycast dari atas; pakai `Position.Y` dari Plan. Musuh hanya melihat pemain di lantainya sendiri (`IslandPlansConfig.SightHeight`).

| Langkah | Objective | Yang terjadi |
| :--- | :--- | :--- |
| 1 Kumpul | `Gather with the Havenbrook fleet` | Armada menunggu di `Berth.F01`–`F03`, di luar jangkauan menara. Mulai saat pemain masuk jangkauan menara pertama |
| 2 Bungkam | `Destroy the cannon towers` (0/4) | `Cannon Tower A` (barat laut) & `B` (timur laut) menjaga dermaga; `C` (tenggara) & `D` (barat daya) menjaga belakang. **A dan B hancur sudah cukup untuk lanjut** *(AI)*; dua lainnya tetap menembak sampai dihancurkan |
| 3 Jebol | `Break into the fort` | `Main Gate` atau `Postern`, darah sendiri-sendiri: meriam kapal atau senjata. Satu saja cukup |
| 4 Puncak | `Defeat the Redtide Admiral` | Duel biasa di teras (`E01`, `BroadsideCaptain`), 4 pengawal |
| 5 Lega | `Light the Beacon` | Beacon & Royal Chest. Tawanan di kurungan (`Guard.G01`) diajak tanpa quest (Tipe 2 dengan 1 guard) |

- Tanpa armada (`Lost`), jumlah menara, pintu, dan musuh sama; hanya tanpa bantuan.

## 3. Algoritma
Semua angka di `Shared/Config/DistressSignalConfig` (belum dibuat).

### 3.1 Darah desa & jumlah warga
Tiap **lapis** punya satu darah bersama, bukan per gerbang: mudah dibaca di HUD, dan gerbang mana pun yang diserang berakibat sama.
```text
luar, dalam = sisa darah tembok ÷ darah penuh (0–1)
warga = balai hancur ? 0 : bulatkan(10 + 40 × (0,4 × luar + 0,6 × dalam))
guard = bulatkanKeBawah(warga ÷ 10)          -- 1 sampai 5
```
| Keadaan | Warga | Guard |
| :--- | :---: | :---: |
| Kedua tembok utuh | 50 | 5 |
| Tembok luar habis, dalam utuh | 34 | 3 |
| Luar habis, dalam setengah | 22 | 2 |
| Kedua tembok habis, balai bertahan | 10 | 1 |
| Balai hancur | 0 | 0 |

- **Darah *(AI)*:** luar 3000, dalam 3000, balai 1500. Tidak pulih sendiri. Pemain, kapal sekutu, dan peluru pemain tidak bisa merusaknya.
- **Lapis habis →** ketiga gerbangnya jebol bersamaan (`CanCollide = false`, daun disembunyikan), lalu semua penyerang pindah ke lapis berikutnya.
- Bila tidak dicegah: 12 penyerang × 2 darah/detik ≈ 125 + 125 + 63 detik, ditambah jalan kaki. **Kalah dalam ±6 menit** kalau pemain diam saja.

### 3.2 Pasukan darat
**Dua peran, ditentukan saat muncul:**
- **`Hold`** (`E01`–`E07`): menjaga pantai Beacon, perilaku pulau biasa. Tidak ikut menyerang tembok.
- **`Breach`** (`E08`–`E19` + semua bala bantuan): mengejar **titik gerbang** lapis yang sedang diserang.

**Otak `Breach`** (di atas `LandBrain`, dinilai tiap 0,5 detik):
1. Dipukul pemain dalam 4 detik terakhir, atau ada pemain `≤ 14` stud → lawan pemain itu. Kembali ke tembok bila pemainnya `> 40` stud.
2. Selain itu: jalan ke gerbang terdekat dari lapis aktif yang penyerangnya `< 4`. Titiknya `Places.OuterA–C` → `InnerA–C` → `HallA–C`.
3. Di titik itu: pukul bangunan, 2 darah per detik per orang *(AI)*, dengan ancang-ancang dan suara kayu dipukul.
4. Semua gerbang penuh → menunggu 18 stud di belakangnya.

**Bala bantuan** (terikat kapal: kapal ke-n memakai `Landing.L0n`):
```text
tiap 25 detik, untuk setiap kapal musuh yang masih mengapung:
    bila musuhDaratHidup < batas dan state = Battle:
        tanda 1,5 detik di Landing (cipratan + teriakan), lalu 2 Raiders turun
batas = min(16 + 3 × (pemain − 1), 28)
```
- Kapal tenggelam → `Landing`-nya mati selamanya. Beri tanda jelas: perahu di titik itu ikut pecah.
- Tidak muncul `< 25` stud dari pemain; pakai `Landing` lain milik kapal yang masih hidup, atau tunda satu putaran.
- Musuh cerita: opsi `Mission = true` ([[Island_Quests]] 2.2), tidak muncul lagi setelah 240 detik.

### 3.3 Armada Raiders
| Pemain | 1 | 2 | 3 | 4 | 5+ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Kapal *(AI)* | 2 | 3 | 4 | 5 | 6 |

- Diisi urut `R01`, `R04`, `R05`, `R02`, `R03`, `R06`, jadi ketiga pantai terisi dulu (solo: utara & tenggara). Kelas: Easy semua `PirateSloop`; Medium 1 `PirateBrigantine`; Hard & Extreme separuhnya.
- **Jumlah dikunci saat `Battle` mulai.** Pemain yang keluar atau masuk tidak mengubahnya.
- **Sebelum mulai:** diam, tidak menembak, tetapi bisa ditembak. Tembakan pertama ke kapal mana pun juga memulai `Battle`.
- **Sesudah mulai:** `ShipBrain` biasa dengan batas rumah: tidak pernah keluar dari sel hex pulau itu dan tidak pernah mundur. Kapal cerita **tidak muncul lagi**.
- Jatah sasaran: paling banyak 60% kapal musuh mengincar kapal yang sama, supaya kapal sekutu ikut menanggung tembakan.

### 3.4 Kapal sekutu (`AllyShipService`)
**Kemunculan:** di `Battle`, muncul 450–550 stud di belakang kapal pemain (searah keluar pulau), di laut bebas (`EnemyShipService:IsOpenSea`), lalu berlayar masuk sambil meniup terompet. Tidak bertemu pelaut mustahil terjadi, karena layer 3 butuh Beacon mereka.

**Pilih sasaran** (tiap 1 detik, skor terkecil menang):
```text
skor = jarak − 120 bila sedang menembaki kapal pemain − 60 bila darahnya < 40% − 80 bila sasaran lama
```
| Mode | Kapan | Perilaku |
| :--- | :--- | :--- |
| `Escort` (bawaan) | Tidak ada musuh dalam 500 stud | Mengikuti 70–110 stud di belakang samping kapal pemain, menyamakan kecepatan. Tertinggal `> 900` stud = dipindah ke belakang pemain di luar pandangan |
| `Fight` | Ada kapal musuh dalam 500 stud | Pola tembak sisi lambung milik `ShipBrain`. Tidak menjauh `> 600` stud dari kapal pemain |
| `Siege` | Redtide Hold | Sasaran = menara terdekat, lalu gerbang |
| `Anchor` | Kapal pemain berhenti | Berhenti 60 stud darinya. Di Fortress: tidak masuk dermaga |
| `Crewed` | Pemain duduk di kemudi | Otak berhenti; kedua pelaut jadi kru NPC: menembak meriam & menambal |

- **Darah *(AI)*:** 700, damage meriam 60% dari meriam pemain. **Hanya bisa diperbaiki di Fortress sendiri dengan Gold** (keputusan user 2026-12-28, [[Ship_and_Fortress]] 7), jadi kerusakan dari pulau 2 terbawa ke pulau 3 bila kru tidak pulang dulu. Darah 0 = tenggelam selamanya, `AllyShips` −1, banner `An allied ship was lost.`
- **Ambil alih:** prompt `Take Helm` di kemudi. Turun dari kemudi = kembali ke `Escort` setelah 5 detik.
- Peluru pemain & sekutu tidak saling melukai.
- **Armada Redtide:** 3 kapal bila warga ≥ 40, 2 bila ≥ 20, selain itu 1 *(AI)*. Kapal kedua pelaut ikut bila masih hidup. Setelah menang, armada tetap mengikuti (paling banyak 2 kapal ikut berlayar, sisanya pulang) *(AI)*.

### 3.5 Menara meriam Redtide (`CannonTower`)
```text
tiap 0,25 detik, tiap menara yang hidup:
    sasaran = kapal kru / sekutu terdekat dalam 220 stud dan di sisi laut menaranya; tidak ada → diam
    siap (6 detik sejak tembakan terakhir) → tanda 1,2 detik (moncong menyala + lingkaran di air) → 2 peluru ke titik perkiraan
```
- **Angka *(AI)*:** jangkauan 220, jeda 6 detik, damage 60% meriam kapal musuh d3, darah 900. Tidak memulihkan diri, tidak muncul lagi.
- **Kebal terhadap semua senjata tangan & skill pemain.** Hanya peluru meriam kapal kru dan kapal sekutu yang melukai. Pukulan lain memunculkan `Only ship cannons can break this!` (paling sering tiap 5 detik).
- Tidak menembak pemain yang berjalan kaki, tetapi terus menembak kapal yang diparkir dalam jangkauan. Jadi bersandar sebelum A & B hancur = kapal dirusak selagi ditinggal.
- Hancur: tubuh menara runtuh jadi puing setinggi tembok, asap 10 detik. Dua menara belakang boleh dibiarkan sampai akhir; semuanya mati saat Beacon menyala.
- **Solo tanpa armada wajib tetap bisa:** jeda giliran antar menara 1,5 detik, dan tiap sisi laut paling banyak dijangkau 2 menara.

### 3.6 Dua wujud Havenbrook (`World/IslandDress`, **sudah ada**)
| Wujud | Kapan | Isi |
| :--- | :--- | :--- |
| `Ruin` | Dari awal, selama `Battle`, dan selamanya bila `Lost` | Atap bolong, balok telanjang, bekas ledakan di tembok & rumah, puing, gerobak terguling |
| `Rebuilt` | Beacon menyala sesudah `Won` | Atap utuh bertambal papan & kain, papan menutup bekas ledakan, perancah di menara lonceng, 6 lapak, NPC warga |

- Attribute di Model pulau: `Restored` (nil = ikut `Lit`). **Script quest wajib mengisi `Restored = false` saat kalah**, sebelum Beacon dinyalakan; dan `Villagers` = jumlah warga yang selamat.
- NPC = `Villagers ÷ 5` dibulatkan ke atas, jadi 2–10 (`IslandPlansConfig.Dress`). Titik & pekerjaannya di `HavenbrookRebuiltPlan.Villagers`. Sekarang masih balok berdiri dengan nama pekerjaan; gerak kerjanya dibuat bersama modelnya.
- Semua hiasan tanpa tabrakan, jadi pertukarannya aman di tengah permainan.
- Modelnya: `ServerStorage.Assets.Island_DS2_Havenbrook_{Ruin,Rebuilt}`. Bila Plan sedang digeser user (`Edited`), wujudnya kembali memakai balok.
- Coba di `F2`: berdiri di Havenbrook, tekan `Ruined / Rebuilt`.
- **Belum:** gerbang yang jebol saat `Battle` belum punya versi tambalan (bagian `SC-24`).

### 3.7 Aturan bersama
- **Aggressive Wave ditahan** selama `Battle` dan `Assault`, seperti saat kapal di Fortress.
- Semua pemain tumbang atau berada di laut lain: pertempuran jalan terus.
- `CrewScaling.enemyHealth` berlaku untuk Raiders & kapalnya.
- **Guard hadiah** langsung tiba di Fortress lewat `ReplicatedStorage.FortGuards` ([[Island_Quests]] 2.6), `GuardId` = `Havenbrook1`–`5`. Menggantikan aturan "Tipe 3 = 2 guard" khusus pulau ini. Batas guard Fortress belum diputuskan.

## 4. Titik & Balok (kontrak script)
Posisi dunia dihitung seperti [[Island_Quests]] 2.5. `Berth` berada **di laut** (Y -4 = permukaan air) dan punya `Yaw`; haluan perlu dicek saat dipasang.

| Pulau | Kelompok | Isi |
| :--- | :--- | :--- |
| Signal Cove | `Places` | `Beacon`, `Arrival`, `SailorA`, `SailorB` |
| | `Berth` | `AllyShip` |
| | `Enemy` | `E01`–`E04`; `E05`, `E06` cadangan |
| Havenbrook | `Places` | `Beacon`, `Arrival`, `Chief`, `Merchant`, `OuterA–C`, `InnerA–C`, `HallA–C` (tempat Raiders berdiri saat memukul) |
| | `Enemy` | `E01` kapten, `E02`–`07` pantai Beacon; `E08`–`13` tenggara; `E14`–`19` barat daya |
| | `Landing` | `L01`, `L02` utara; `L03`, `L04` tenggara; `L05`, `L06` barat daya |
| | `Berth` | `R01`–`R06`, pasangan `L01`–`L06` |
| | Balok | `WallOuter`, `WallInner`, `WallTower`; daun `GateOuter` (`Outer Gate A–C`), `GateInner` (`Inner Gate A–C`); `TownHall` |
| Redtide Hold | `Places` | `Beacon`, `Arrival`, `Gate` (depan gerbang utama), `Postern` (depan pintu belakang) |
| | `Enemy` | `E01` laksamana, `E02`–`05` pengawal (teras); `E06`–`10` halaman; `E11`–`12` jurang; `E13`–`14` aula; `E15`–`16` ruang jaga; `E17`–`18` gudang mesiu; `E19`–`20` galeri aula; `E21` barat & `E22` timur Y 24; `E23`–`24` barat & `E25`–`26` timur Y 44; `E27`–`28` timur & `E29`–`30` barat Y 64; `E31` Y 84; `E32`–`33` Y 104 |
| | `Berth` / `Guard` | `F01`–`F03` armada / `G01` tawanan |
| | Balok | `Watchtower` (`Cannon Tower A–D`), daun `GateHold` (`Main Gate`, `Postern`), `FortWall`, `FortBase` (tembok L1), `FortUpper` (tembok L2 ke atas), `UpperDeck` (lantai atas), `UpperRamp` / `UpperPost` / `UpperProp` (tangga, tiang, perabot atas), `FortRoof`, `Lantern` (menyala) |

## 5. Yang Harus Di-script
Urutan pengerjaan. Tiap baris bisa diuji sendiri.

| ID | Modul *(nama AI)* | Isi | Butuh |
| :--- | :--- | :--- | :--- |
| `SC-20` | `Config/DistressSignalConfig` + `Text.DistressSignal` | Semua angka bagian 3 & teks bagian 2 | – |
| `SC-21` | `Services/ChainQuestService` + `Quests/DistressSignal` | State bagian 2, `GridArrival`, banner, Attribute klien | `IslandQuestService` 2.5 bila sudah ada |
| `SC-22` | `Quests/SailorTalk` | NPC greybox, dialog, Beacon redup → menyala | `SC-21`, `BeaconService:SetLocked` & Attribute `Signal` |
| `SC-23` | `FleetService` + `Fleet/*` + `Enemies/ShipTargets` | Kapal sekutu 3.4. **Dasarnya sudah jalan (2026-12-27):** `Escort`, `Fight`, `Anchor`, tenggelam. **Belum:** `Siege`, `Crewed` / `Take Helm`, pemicu cerita | Lihat jebakan 1 |
| `SC-24` | `World/VillageWalls` | Darah 3 lapis, gerbang, jumlah warga 3.1 | `Barriers` |
| `SC-25` | `Quests/HavenbrookBattle` | Pasukan 3.2, armada 3.3, menang / kalah, hadiah | `SC-23`, `SC-24`, `EnemyService` opsi `Mission` + sinyal `Died` |
| `SC-26` | `Quests/RedtideAssault` | Menara menembak, gerbang, laksamana, armada | `SC-23`, menara meriam (sama dengan Pinewatch Fort: jadikan modul bersama) |
| `SC-27` | `Ui/Greybox` kartu pertempuran | Warga, 3 bar darah, sisa kapal; teks saja | `SC-21` |

### Jebakan
1. **Kode sekarang hanya mengenal satu kapal pemain.** `ShipBrain` membaca `context.PlayerHull`, `ShipService:GetSessionShip()` mengembalikan satu model, dan `HullService`, `CannonService`, `StorageService` menempel padanya. Untuk sekutu **jangan** menggandakan `ShipService`: pakai badan & otak kapal musuh (`EnemyFactory`, `ShipBrain`) dengan sisi `Ally`, dan ganti `PlayerHull` jadi daftar sasaran (`ShipTargets.add(hull, side)`), seperti `Enemies/Targets.addSource`. Kerjakan & uji ini **sebelum** pertempuran desa.
2. **`Barriers.nearest` mencari di seluruh dunia**, termasuk gerbang Fortress. Tambahkan pemilik (`Site`) supaya Raiders desa hanya memilih gerbang desa.
3. **Gerbang tertutup juga menahan pemain.** *(AI)* Prompt `Slip Through` 0,4 detik di kedua sisi, memindahkan karakter dari **Server** ke sisi lain. Jangan mematikan kolisi di klien (Server Authority). Gerbang memakai `EnemyFactory.GateGroup`, jadi kru AI sudah bisa menembusnya.
4. **Layout menutup jalan musuh begitu gerbang padat:** jalur AI dari pantai ke dalam memang tidak ada sampai lapisnya jebol. Tujuan `Breach` selalu titik di **luar** gerbang aktif.
5. **`Lit` dibaca banyak sistem** (kabut, layer, musuh, `FinalUnlocked`). Beacon redup wajib memakai Attribute lain (`Signal`).
6. **`LayoutLeash` (130 stud)** membuat Raiders pulang sebelum sampai ke gerbang. `Breach` butuh mode tanpa leash.
7. Pemain bisa menembaki kapal musuh yang masih bersandar dari jauh; itu memulai `Battle` (3.3), jangan dibiarkan jadi kemenangan gratis.
8. `IslandContentService:Populate()` dari panel DEV wajib mengulang state cerita.

### Alat uji DEV yang disarankan
`Meet Sailors`, `Start Battle`, `Damage Walls`, `Sink Raider Ship`, `Win Village`, `Lose Village`, `Spawn Ally Ship`. Tanpa ini tiap uji butuh berlayar dua layer.

### Lolos bila
- [ ] Layer 3 tidak bisa terbuka tanpa bicara dengan pelaut.
- [ ] Banner muncul sekali per pulau, juga dengan 2 pemain di dua kapal.
- [ ] Pemain diam: desa kalah dalam 5–8 menit, lalu Beacon tetap bisa direbut.
- [ ] Solo tanpa kapal sekutu masih bisa menang di Easy.
- [ ] Menenggelamkan kapal benar-benar menghentikan pendaratan di titiknya.
- [ ] Pergi ke layer lain di tengah pertempuran: hasilnya tetap jalan.
- [ ] Kapal sekutu tenggelam tidak pernah kembali, juga setelah pemain keluar-masuk.
- [ ] Easy & Medium selesai rapi di pulau 2, tanpa teks tentang markas.

## 6. Belum Diputuskan User
1. Angka menara meriam (3.5), syarat 2 dari 4 menara, dan hadiah Redtide Hold.
2. Boleh tidaknya pemain menambal tembok desa dengan Wood *(AI: belum, supaya tekanannya jelas)*.
3. Nama pulau, pelaut, dan kepala desa.
