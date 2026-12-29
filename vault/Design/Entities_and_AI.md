# Entities & AI

> [!NOTE]
> **Status:** Sebagian greybox — musuh Roaming (`Skeleton`, `PirateSloop`), combat dasar, dan Aggressive Wave (`RaiderSloop`) ada di `code/src/game/` (2026-12-13); Crew AI, Garrison, dan Final Siege masih Planned  
> Terkait: [[00_Start_Here]] | [[Core_Loop_and_Progression]] | [[Ship_and_Fortress]] | [[Map_and_Exploration]] | [[Classes_and_Buffs]] | [[World_and_Enemies]]

## 1. Perbedaan Mutlak: Ship Crew AI vs Fortress Garrison NPC
Kedua sistem ini **terpisah sepenuhnya** (beda ModuleScript, beda perilaku AI, beda penyimpanan DataStore vs Session State):

| Aspek | Ship Crew AI (Crewmates) | Fortress Garrison NPC (Guards) |
| :--- | :--- | :--- |
| **Sifat Kepemilikan** | **Permanen** (disimpan di DataStore Lobby) | **Sementara / Per-Sesi** (hilang saat sesi berakhir) |
| **Cara Mendapatkan** | Dibeli/rekrut di Lobby dengan Pearl / Black Pearl / Robux | **Diselamatkan dari pulau atau didapat selama perjalanan** (keputusan user 2026-12-19) |
| **Area Operasi** | **Kapal dan pulau** (semua Crew AI boleh ikut turun, keputusan user 2026-12-18). Tidak ikut menjaga Fort, karena itu tugas Garrison | **Hanya di area Fort** (tidak bisa naik ke kapal) |
| **Kompleksitas & Skill** | Punya gimmick khusus & stat unik (bisa di-reroll) | Punya HP, **tanpa inventory**, dan lebih sederhana. Tugasnya dibagi oleh satu *hive mind* (1.2) |
| **Slot & Interaksi** | Mengisi Slot Player kosong ATAU Bonus AI Slot di kapal | Pemain bisa menyuruhnya turun dari meriam (`E`) |
| **Kondisi Tumbang** | Bisa *Incapacitate* & di-revive pemain; **tidak bisa mati permanen** | Tumbang dan bisa di-revive; bila terlambat, muncul lagi di Barracks setelah **60 detik** |

### Aturan Slot & UX Ship Crew AI
- **Slot Player Asli:** Boleh diisi oleh Ship Crew AI (penting untuk solo/tim kecil). UI tanda `+` pada slot kru wajib dibuat intuitif agar pemain langsung paham slot bisa diisi *Invite Teman* **atau** *Hire AI yang dimiliki*.
- **Bonus AI Slot (dari Hull besar):** Eksklusif untuk Ship Crew AI — **tidak bisa** diisi pemain asli.
- **Stok Bergilir di Shop (ide user 2026-12-13, Planned):** Shop **tidak** menampilkan semua Crew AI high-tier sekaligus. Stok berganti berkala: misalnya A tersedia, lalu pada pergantian berikutnya B yang tersedia. **Keputusan user 2026-12-18:** untuk sekarang hanya **1** Crew AI high-tier yang tersedia sekali waktu, dan stok berganti **setiap 60 menit**. High-tier yang sedang *in stock* ikut tampil sebagai NPC duduk di **Crew Hall**; saat stok berganti, NPC-nya ikut berganti. Kru tetap di meja lain tidak terpengaruh.
  - *(AI)* Kontrak titik duduk: Part bertag `CrewSeat` dengan Attribute `SeatType` (`Fixed` / `Stock`) dan `SeatIndex`. Arah duduk = `LookVector`.
  - *(AI)* Stok dihitung dari waktu server (jendela waktu + seed), sehingga semua server menampilkan stok yang sama tanpa DataStore. Durasi (60 menit) dan jumlah slot (1) di Config; Shop dan NPC membaca sumber yang sama, plus hitung mundur `Restocks in` supaya pemain kembali lagi.
  - *(AI)* Jika stok atau reroll **diundi berbayar** memakai Robux atau Black Pearl (bisa dibeli Robux): wajib cek `PolicyService` (`ArePaidRandomItemsRestricted`) di server, tampilkan peluang dalam persen sebelum beli, dan sediakan jalur beli langsung.
- **Interaksi Kru:** Pemain bisa memberi item/heal dan memberi perintah ke Ship Crew AI melalui [[Systems_and_UX|Action Menu]] (bagian 1.1).

### 1.2 Guard Fortress & Hive Mind (keputusan user 2026-12-19, Planned, dikerjakan setelah layout disetujui)
- Guard adalah NPC sungguhan, **bukan bagian dari bangunan**. Yang diselamatkan di pulau **langsung tiba di Fortress**.
- **Sumber guard (keputusan user 2026-12-22):** paling rendah dari pulau **Tipe 2**, lewat Interact, diselamatkan, atau quest. **Syarat (user 2026-12-24):** di Tipe 2, pulau dengan 1 guard = langsung diajak tanpa quest, pulau dengan lebih dari 1 guard = semuanya lewat quest; di Tipe 3 selalu lewat quest. Shipbreaker Yard = 1 guard, Raider Outpost & Lighthouse Point = 2 guard (user 2026-12-24, quest-nya: [[Island_Quests]]). *(AI)* Tipe 2 biasa paling banyak 2, Tipe 3 = 2. **Pengecualian (user 2026-12-27): Havenbrook memberi 1–5 guard menurut warga yang selamat** ([[Distress_Signal]] 3.1). Bila semuanya didapat, rata-rata ±9 guard per sesi di Easy dan ±21 di Hard. Batas jumlah guard di Fortress belum ditentukan.
- **Barracks** menaikkan stat & senjata semua guard. Damage senjata kru juga ikut naik ([[Ship_and_Fortress]] 5.3).
- **Satu otak untuk semua guard** membagi tugas kira-kira tiap detik. Jatah penambal menurut HP Fortress:

| HP Fortress | Guard yang menambal |
| :--- | :--- |
| Di atas 70% | Paling banyak 1 |
| 40–70% | 25% |
| 10–40% | 50% |
| 10% ke bawah | **Semua** |

- Sisanya: melawan musuh darat, menduduki meriam yang punya sasaran dalam jangkauan, atau me-revive (1 guard per orang tumbang).
- *(AI)* Guard terdekat yang mendapat tugas, dan tugas dipegang beberapa detik supaya tidak bolak-balik. Guard meninggalkan meriam bila dibutuhkan di tempat lain atau bila pemain memintanya.
- Aggressive Wave tidak bisa menurunkan Fortress di bawah 20%, jadi keadaan "semua menambal" hanya terjadi saat Final Siege.
- Cara guard bertarung bersama (bergiliran, menutup teman): bagian 3.1. **Sudah jalan (2026-12-29):** berjaga di pos & melawan musuh darat di Fortress. Tumbang 30 dtk (bisa ditolong pemain / Crew AI), lalu kembali setelah 60 dtk *(AI)*.
- **Musuh darat di Fortress (sudah jalan, greybox):** mendarat di pantai, mengejar pemain & kru AI tanpa batas jarak, dan menjebol gerbang tertutup yang menghalangi ([[Ship_and_Fortress]] 5.4). Yang belum ada: pendaratan otomatis saat wave; sekarang hanya dari panel DEV `Beach Raid`.

### 1.1 Ship Crew AI di Lapangan (keputusan user 2026-12-18, Planned)
**Keputusan user:**
- Semua Crew AI boleh ikut turun ke pulau, membantu bertarung, dan me-revive.
- Ada **1 Crew AI starter gratis**, supaya pemain solo dan pemain baru tidak tertinggal.
- **Crew AI tidak mengubah dynamic difficulty.** `CrewScaling` dan Aggressive Wave hanya menghitung pemain asli: 1 pemain + 4 AI = 1 pemain tanpa AI.
- AI **tidak bisa mengambil tool**. Semua AI memakai **paket tool tetap yang sama** (Cutlass + Flintlock; Shovel tidak bisa menyerang lagi).
- **Role tidak membatasi tugas (revisi user 2026-12-18).** Semua AI bisa menembak meriam, menambal, bertarung, me-revive, dan loot. Role hanya memberi **satu kelebihan**, misalnya Cannoneer kadang tidak menghabiskan Cannonball, atau Repairman menambal lebih cepat. Daftar: [[Classes_and_Buffs]] 2.
- **AI memakai resource sungguhan.** Setiap AI punya tas sendiri: Wood untuk menambal, Cannonball untuk meriam, Bullet untuk Flintlock. Pemain bisa membuka tas itu, mengambil, dan menaruh isinya.
- **AI tidak pernah makan sendiri.** HP pulih pelan di luar pertarungan; **0 sampai 100% = 5 menit, sama untuk semua jenis AI.** Pemain bisa memberi makan AI (`Feed`).
- Ada perintah lewat Action Menu, misalnya mengumpulkan loot lalu membawanya ke kapal, supaya AI tidak terlalu bergantung pada pemain.
- **Target utama: intuitif dan gampang dikuasai.** Pemain tidak boleh pusing mengatur AI.

**Prinsip intuitif *(AI)*:**
1. **Tanpa perintah pun sudah berguna.** Mode bawaan `Follow`: di darat AI mengikuti pemain, bertarung, dan me-revive sendiri; di kapal AI mengerjakan sendiri apa pun yang mendesak. Perintah hanya pilihan tambahan.
2. **Maksimal 4 perintah**, masing-masing satu ikon + satu kata. Tidak ada slider agresi, formasi, atau pengaturan perilaku.
3. **Status selalu terlihat:** ikon kecil di atas kepala AI dan di kartu kru HUD (`Follow` / `Guard` / `Loot` / `Returning`), plus teks pendek saat AI melakukan hal penting (`"Reviving!"`, `"Bag full, heading back"`, `"Cover me!"`). Teks ini sekaligus mengajari pemain baru cara main.
4. **AI tidak pernah tertinggal.** Saat kapal mulai berlayar, semua AI di darat otomatis kembali; yang terlalu jauh teleport ke kapal di luar pandangan kamera.
5. **Perintah bertahan sampai diganti.** Saat menjalankan perintah apa pun, AI tetap membela diri dan me-revive teman yang tumbang di dekatnya.
6. **Siapa pun di kru boleh memerintah.** Perintah terakhir yang berlaku; `Follow` mengikuti pemain yang memberi perintah.

**Perintah (Action Menu saat tap/klik AI, atau dari kartu kru HUD bila AI jauh) *(AI)*:**

| Perintah | Yang dilakukan AI |
| :--- | :--- |
| `Follow` (bawaan) | **Di darat:** mengikuti pemain itu, bertarung, me-revive. **Di kapal (ide user 2026-12-18):** tidak membuntuti pemain di dek, tetapi langsung berinisiatif sendiri: berkeliling dek dan mengerjakan tugas kapal (lubang besar > meriam > lubang kecil > isi ulang tas). Begitu pemain yang diikuti turun ke darat, AI ikut turun lagi. |
| `Guard Ship` | Tetap di kapal walaupun pemain turun ke darat, dan terus mengerjakan tugas kapal. |
| `Loot` | Menjelajah radius kecil di sekitar titik tempat perintah diberikan: mengambil resource, membuka container, dan mengangkut Treasure fisik yang sudah digali. Saat Bag penuh, AI menyetor ke kapal lalu kembali ke titik itu. Tool yang ditemukan **tidak** diambil, cukup ditandai (ping) untuk pemain. |
| `Return` | Kembali ke kapal sekarang dan menyetor semua bawaan. Begitu pemain yang diikuti juga naik, AI otomatis kembali ke `Follow`, jadi tidak perlu diperintah ulang di pulau berikutnya. |

- HUD juga punya satu tombol **`All Aboard`** untuk memanggil semua AI kembali ke kapal sekaligus.
- Menu yang sama punya `Open Bag` (tas AI, panel slot yang sama dengan Barrel) dan `Feed` (1 Food dari Backpack). Saat pemain berdiri dekat, AI yang sedang berkeliling berhenti sebentar supaya tidak kabur saat menunya dibuka *(AI)*.
- **Isi ulang *(AI)*:** AI berjalan ke Barrel saat tasnya menipis dan menyisakan sedikit stok untuk pemain (`Supply.Items.Keep`). Bila stok habis, AI berkata `"We need Wood!"`. AI hanya menyetor hasil loot-nya sendiri; barang pemberian pemain tetap di tasnya. Saat AI mati, isi tas kembali ke Barrel.
- AI **tidak** menggali, mengambil peta, menyalakan Beacon, atau memilih tujuan. Keputusan besar tetap milik pemain. AI boleh memegang kemudi hanya atas perintah Captain's Wheel (user 2026-12-27, [[Ship_and_Fortress]] 7); selama itu ia tidak ikut turun ke darat.

**Otak AI (skor prioritas, dinilai ulang ±4× per detik) *(AI)*:**
1. **Bertahan hidup:** HP di bawah ambang → mundur ke dekat pemain atau kapal.
2. **Lindungi yang tumbang:** ada musuh dalam radius dekat teman yang tumbang → lawan musuh itu dulu.
3. **Revive:** dimulai bila area sudah aman, **atau** sisa waktu tumbang hampir habis (revive darurat walaupun berisiko). Pemain didahulukan daripada AI. Satu target hanya ditolong satu AI.
4. **Lawan:** musuh yang menyerang pemain > musuh yang menyerang AI > musuh terdekat, dengan giliran dan peran di bagian 3.1. AI tidak mengejar lebih jauh dari batas (*leash*) pemain atau titik loot.
5. **Jalankan perintah aktif.**
- AI yang tumbang bisa di-revive pemain atau AI lain. Bila timer habis, AI muncul lagi di kapal setelah jeda (tidak mati permanen). Treasure yang dibawa jatuh di tempat, sama seperti pemain.
- Semua angka (radius, ambang HP, *leash*, jeda) ada di `AICrewConfig`.

**Keseimbangan *(AI)*:** karena AI tidak menaikkan kesulitan, AI wajib lebih lemah daripada pemain: damage paket tool ±50% dan meriam 75% dari pemain dengan tier yang sama, tier paket = tier tool kru − 1 (minimal Tier 1), dan revive AI sama lamanya dengan pemain. Nilai lebih AI adalah **kenyamanan dan keamanan** (jaga kapal, angkut loot, revive), bukan kekuatan mentah. Crew AI berbayar unggul lewat gimmick, bukan stat besar, supaya tidak pay-to-win. Logika teknis: [[Dynamic_Algorithms]] 4.7.

## 2. Kategori Musuh & Aturan Serangan (Sinkronisasi Final)
> [!IMPORTANT]
> **Aturan Serangan ke Fort (revisi user 2026-12-13):** musuh **Roaming tidak pernah** menyerang Fort. Yang boleh menyerang Fort hanya **Aggressive Wave**, sebagai hukuman bagi kru yang langsung kabur ke Fortress, dan **Final Siege**.

| Kategori Musuh | Target & Waktu Aktif | Bentuk & Perilaku |
| :--- | :--- | :--- |
| **Roaming** | Aktif sepanjang waktu di lautan & sekitar pulau. **Tidak pernah menyerang Fort.** | Penghambat perjalanan antar pulau. Terdiri dari **kapal musuh (vessel)** yang harus ditenggelamkan & **musuh darat** (Skeleton, Drowned, Pirate). Drop resource & treasure. |
| **Aggressive Wave** | Datang **acak setelah waktu aman habis** (bagian 2.1). **WAJIB hanya terpicu ketika SEMUA pemain aktif berada di dekat kapal.** Menyerang **kapal pemain dan Fortress**. | Gelombang kapal cepat yang mencegat dari arah Fortress, dengan peringatan jelas sebelum datang. Drop resource; Treasure menyusul. |
| **Final Siege** *(Bossfight + Ultimate Attack)* | Serangan terbesar ke **Fortress** dan satu-satunya yang bisa menghancurkannya *(AI)*. Dimulai saat **Global Timer = 0**, atau dipanggil kru lewat voting `Summon Siege` setelah Beacon Final Island menyala (keputusan user 2026-12-18). | Serangan akhir berskala besar + Boss melawan Fort & seluruh kru. Boss dan armada kapalnya **lebih lemah** (HP & damage turun) bila Beacon Final Island sudah dinyalakan; kru tidak mendapat buff tambahan ([[Map_and_Exploration]] bagian 5). Dilengkapi indikator jumlah musuh tersisa + highlight target ([[Systems_and_UX]]). |

- **Detail Pengecekan Proximity `Aggressive Wave`:**
  - Radius *"dekat kapal"* dibuat modular di `Balancing/Waves` (`ProximityRadius`) agar mudah diubah (default awal: `80 studs` dari pusat kapal `*(AI)*`).
  - **Pemain Mati / Incapacitate:** Tetap dihitung berdasarkan **lokasi badan/karakter** saat itu (jika jatuh/mati jauh di pulau, dianggap tidak dekat kapal).
  - **Pemain Disconnect (DC):** **Diabaikan** dari pengecekan.
- **Tema & faksi musuh (keputusan user 2026-12-23):** musuh utama adalah **The Fog** (Skeleton & Drowned), lawan sampingan adalah **Raiders** (bajak laut perampok). Keduanya ada sejak Mode Easy. Monster fantasi besar tetap untuk Extreme dan menyusul sebagai update setelah rilis. Daftar lengkap: [[World_and_Enemies]] 4.
- **Peran faksi *(AI)*:** Aggressive Wave = Raiders (cahaya Beacon menarik perompak), Final Siege = The Fog. Setelah Beacon pulau menyala, musuh The Fog di pulau itu tidak muncul lagi.

- **Prototipe musuh Roaming** *(AI)* (greybox 2026-12-13; angka di `Config.Enemies`):
  - **Skeleton:** berkeliaran di titik musuh pulau, mengejar pemain dalam 38 stud, dan memberi ancang-ancang 0,45 detik sebelum memukul supaya bisa dihindari. Bila ditembak dari jauh, ia mengejar selama 8 detik. Muncul lagi setelah 240 detik bila tidak ada pemain di dekatnya.
  - **Pirate Sloop:** berpatroli di hex laut kosong Layer 2 ke atas, menghindari daratan, menjaga jarak ±110 stud, lalu menembak dari sisi kapal. Tidak pernah masuk Layer 1. Tembakannya melubangi bagian hull yang benar-benar terkena.
  - **Jalur kapal musuh:** dua kapal yang mengejar memakai jarak berbeda, mengitari ke arah yang sama, saling menjauh bila kurang dari 90 stud, dan melambat bila ada kapal di depannya. Jadi mereka tidak menumpuk di satu jalur.
  - **Jumlah per layer:** musuh hanya dibuat di layer yang sudah terbuka (keputusan user 2026-12-13). Batas kapal musuh: 3 / 5 / 6 di Layer 2 / 3 / 4.
  - HP musuh dikali `1 / 1.3 / 1.6` di Layer 2 / 3 / 4. **Akan dihapus** (keputusan user 2026-12-23) begitu subspesies & kelas kapal terpasang; sampai saat itu tetap dipakai supaya layer luar tidak jadi terlalu mudah. Gold hasil membunuh dibagi rata ke kru seperti hasil jual Treasure.

### 2.1 Aggressive Wave: Waktu Aman, Undian, & Kekuatan (user 2026-12-19, greybox)
Pemicu dan angkanya dari user; angka kekuatan *(AI)*. Semua di `Config.AggressiveWave`.

1. **Waktu datang (keputusan user 2026-12-19, menggantikan skor pulang):**
   - **Waktu aman:** Easy & Medium 7 menit, Hard & Extreme 5 menit. Berlaku sejak awal sesi dan setiap wave selesai. Wave tidak mungkin datang di dalamnya.
   - **Undian:** setelah itu diundi tiap 12 detik, mulai dari 10%. Peluang naik 5% tiap undian gagal dan 7% tiap Beacon dinyalakan. Beacon selama waktu aman tidak dihitung.
   - **Ditahan:** undian menunggu bila ada pemain di luar kapal atau kapal sedang di Fortress (Layer 1), lalu dilanjutkan begitu semua sudah di dekat kapal.
   - *(AI)* Pertanda samar muncul sekali saat undian pertama mulai. Rincian: [[Dynamic_Algorithms]] 2.3.
2. **Kekuatan:** diputuskan sekali saat terpicu. Satuannya jumlah Raider Sloop.
   - Kemampuan kru = nilai terkecil dari `Cannonball ÷ 9` dan `(HP kapal + Wood × 30) ÷ 300`, dikali faktor jumlah pemain (solo 0,6; 3 orang 1,0).
   - Kekuatan = campuran kekuatan dasar mode dan 70% kemampuan kru. **Di Hard dan Extreme persediaan hampir tidak berpengaruh (keputusan user).**

   | Mode | Dasar di Layer 2 / 3 / 4 | Pengaruh persediaan | Batas kapal |
   | :--- | :---: | :---: | :---: |
   | Easy | 1 / 2 | 80% | 1–3 |
   | Medium | 1,5 / 2,5 | 60% | 1–4 |
   | Hard | 2 / 3 / 4 | 20% | 2–5 |
   | Extreme | 2,5 / 3,5 / 5 | 10% | 2–6 |

   - Sisa pembulatan mengubah HP kapal (0,6–1,4×). Kapal Roaming yang sudah mengejar kru mengurangi ukuran wave.
3. **Serangan:** peringatan 4 detik, lalu kapal muncul ±240 stud dari kapal, diutamakan dari arah Fortress. Kecepatan kejar 27 (StarterShip 30), jadi kabur tetap mungkin.
   - **Kabur ke Fortress tidak aman (keputusan user):** begitu kapal pemain masuk Layer 1, separuh wave (dibulatkan ke atas) menembaki Fortress dan sisanya tetap mengejar kapal.
   - *(AI)* Wave tidak bisa menurunkan HP Fortress di bawah 20%. Perbaikannya: [[Ship_and_Fortress]] bagian 5.
4. **Selesai:** semua kapal wave kalah. *(AI)* Wave juga mundur sendiri bila kapal pemain tenggelam atau setelah 5 menit.
- *(AI)* Penyesuaian kekuatan ini terpisah dari Dynamic Difficulty; batas 10% di sana tidak berlaku di sini.

## 3. Gambaran Sistem Combat
- **Combat Jarak Dekat / Darat (Tools):** Senjata genggam di Hotbar pemain (Cutlass, Flintlock, Shotgun, dll.) untuk melawan musuh individual di darat atau boarding. **Cutlass Tier 1 adalah senjata bawaan semua pemain** (keputusan user 2026-12-22); **Flintlock ditemukan sebagai tool di pulau** (keputusan user 2026-12-13). **Kapal musuh kebal serangan jarak dekat** (keputusan user 2026-12-14).
- **Combat Kapal & Siege (Meriam):**
  - **Manual:** Minigame akurasi bird's-eye di [[Ship_and_Fortress]].
  - **Otomatis:** Didelegasikan ke Cannoneer AI (kapal) atau Garrison NPC (Fort).
- **Drop Musuh:** Musuh Roaming dan Aggressive Wave menjatuhkan Resource & Treasure sesuai algoritma drop ([[Systems_and_UX]]).

### 3.1 AI Combat Berkelompok (keputusan user 2026-12-22, jalan 2026-12-29)
> Acuan: dua video ksatria AI ala Deepwoken (TikTok @qspfx). Videonya, lembar frame, dan ukurannya: [[Ref_AI_Knight_Combat]] (**wajib dilihat sebelum menulis kodenya**). Cara hitung: [[Dynamic_Algorithms]] 4.23.

**Keputusan user:**
- AI tidak boleh hanya mendekat lalu menyerang pemain terdekat. Mereka mengepung, mundur sedikit supaya temannya menggantikan, dan membagi sasaran, baik saat mengeroyok satu orang maupun saat team fight.
- Berlaku untuk **kedua pihak**: musuh, Ship Crew AI, dan guard Fortress. Semuanya memakai taktik penuh, termasuk Skeleton.
- Mundur dipicu **tekanan tersembunyi**: naik saat kena pukul, turun saat istirahat. Tanpa bar dan tanpa tombol baru.
- **Revisi user 2026-12-29:** langsung mengepung dari **3 arah** di semua mode (Hard & Extreme 4), **tanpa giliran**: tiap penyerang memukul menurut cooldown-nya sendiri. Giliran terasa buatan.
- Saat pemain fokus memukul satu musuh, musuh lain menyerang dari **blindspot** supaya yang dipukuli sempat mundur.
- Yang menunggu selalu berjalan mengitari, **acak per individu** (maju, mundur, cepat, lambat), jangan rapi seperti tarian.
- **Tidak ada peran komandan.** Kapten tetap musuh kuat biasa; koordinasi berjalan tanpa pemimpin.

**Yang diambil dari video:** yang tertekan mundur sambil minta ganti; temannya masuk menggantikan; bila pemain mengejar yang mundur, temannya memotong jalan; yang sudah pulih kembali bertarung. **Tidak diambil:** posture bar, tangkisan, dan perintah kapten.

**Peran dalam kelompok *(AI)*** (berganti terus, bukan jenis musuh):

| Peran | Yang dilakukan | Yang dilihat pemain |
| :--- | :--- | :--- |
| `Front` | Menyerang dari sisinya sendiri menurut cooldown-nya | Lawan utama, dari 3 arah |
| `Circle` | Berkeliaran acak pada jarak 8,5–16,5 stud, cenderung ke sisi kosong | Musuh mengepung, belum menyerang |
| `Recover` | Mundur ke belakang temannya sampai tenang | Kesempatan mengejar |
| `Cover` | Berdiri di antara pengejar dan teman yang mundur, atau di depan yang me-revive | Jalan pengejaran tertutup |
| `Shoot` | Musuh ranged: menembak dari jarak senjatanya, pindah tempat sesudah menembak, mundur & memukul dengan popor bila didekati, bergeser bila temannya menghalangi garis tembak | Penembak di belakang; kilat di ujung senjata = saatnya menghindar, mengisi = saatnya menyerang |

**Situasi *(AI)*:**
- **Mengeroyok satu orang:** tempat di depan berikutnya diutamakan untuk yang berada di sisi berlawanan, jadi pemain terjepit dari dua arah, bukan ditumpuk dari satu arah.
- **Team fight:** setiap pemain mendapat lawan dulu, baru sisanya menekan yang terpisah dari temannya. Satu pemain tidak dikerumuni selama temannya dibiarkan bebas.
- **Tinggal satu:** ia menyerang 2 kali, mundur selangkah, lalu menyerang lagi. Ia tidak kabur terus.

**Beda musuh dan tim kita *(AI)*:**

| | Musuh | Crew AI & guard |
| :--- | :--- | :--- |
| Batas penyerang per sasaran | 1 / 2 / 3 / 4 menurut mode | 2 di semua mode, **pemain ikut dihitung** supaya AI tidak merebut lawan pemain |
| Yang dilindungi lebih dulu | Teman yang mundur | Yang me-revive > pemain ber-HP rendah > sesama AI |
| Saat `Recover` | Menjauh | Crew AI menembak Flintlock bila punya Bullet |
| HP di bawah 30% | Tetap bergiliran | `Survive` yang sudah ada tetap menang |

**Supaya adil dan mudah dibaca *(AI)*:**
- Serangan dalam satu kelompok tidak pernah mendarat bersamaan; selalu ada jeda untuk menghindar.
- Paling banyak satu penyerang dari belakang pemain, dengan ancang-ancang 30% lebih lama dan suara yang jelas.
- Yang mundur tidak menyerang, tidak memulihkan HP, dan tidak lebih cepat dari pemain. Mengejarnya selalu layak dicoba.
- Paling banyak separuh kelompok mundur bersamaan, dan satu AI paling sering mundur tiap 8 detik, supaya pertarungan tidak berlarut-larut.
- Balon teks pendek memberi tahu taktiknya: `"Switch!"`, `"Cover me!"`, `"I got you!"`, `"Get behind them!"`. Skeleton memakai bunyi tulang dan ikon, bukan kata. Paling sering satu balon tiap 3 detik per kelompok.

**Batas:** hanya pertarungan darat. Kapal musuh tetap memakai jalurnya sendiri ([[Dynamic_Algorithms]] 2.2).
