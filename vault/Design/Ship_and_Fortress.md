# Ship & Fortress

> [!NOTE]
> **Status:** Sebagian Implemented — bagian 3 (pergerakan kapal, kandas, Push, respawn dermaga) ada di `code/src/game/` sejak 2026-12-11; bagian 2 (lubang & tambal), meriam manual bagian 4, dan Merchant bagian 5 sudah greybox (2026-12-13); sisanya masih Planned (Blueprint)  
> Terkait: [[00_Start_Here]] | [[Core_Loop_and_Progression]] | [[Entities_and_AI]] | [[Systems_and_UX]] | [[Ship_Components_and_Tools]]

## 1. Komponen Kapal, Transmog & Nameplate
| Komponen | Fokus Fungsi |
| :--- | :--- |
| **Helm** | Passive buff untuk **kapal** |
| **Hull** | Inti & bentuk fisik kapal: HP/Defense, jumlah bagian hull (dinamis makin besar), kapasitas pemain/slot kru, kapasitas meriam & barrel, bonus slot [[Entities_and_AI\|Ship Crew AI]] |
| **Sail** | Kecepatan & mobilitas kapal |
| **Cannon** | Daya hancur / damage serangan kapal |
| **Figurehead** | Passive buff untuk **pemain** |

*(Buff Helm & Figurehead ditukar, keputusan user 2026-12-14.)*

> **Beda istilah:** tabel di atas = komponen kapal **permanen** dari Shipwright di Lobby (dibeli dengan Pearl). **Ship Component** yang ditemukan di pulau hanya berlaku selama sesi dan dipasang di Shipwright Fortress, lihat bagian 5.2.

- **Cannon & Sail punya jumlah (keputusan user 2026-12-14):** keduanya didapat dan disimpan sebagai part berjumlah (contoh `Starter Cannon ×2`), karena satu kapal bisa memakai lebih dari satu. Kapal awal: 2 cannon, 1 layar. Hull, Helm, dan Figurehead cukup satu per kapal.
  - *(AI)* Satu slot memakai satu part. Jumlah slot Cannon & Sail ditentukan oleh Hull.
  - *(AI)* Satu part Sail bisa dipasang di slot layar mana pun; bentuknya mengikuti slot (layar utama atau layar depan).
  - **Boleh campur jenis** (keputusan user 2026-12-18), misalnya 1 Starter Cannon + 1 cannon baru. Tiap cannon memakai stat-nya sendiri; stat Sail dirata-rata dari semua slot layar, supaya kapal dengan banyak layar tidak otomatis lebih cepat.

- **Universal Ship Barrels:** Setiap barrel di kapal bersifat **universal** — semua barrel kapal berbagi **satu stok kru** untuk semua resource (Wood, Food, Cannonball, Bullet) ([[Systems_and_UX]]). Jumlah slot stok dan jumlah barrel ditentukan oleh komponen **Hull**.
- **Arsitektur Modular Hull (Acuan Tier 1):**
  - **Bentuk `StarterShip`:** lambung kayu gemuk membulat, panjang ±3× lebar; haluan lancip lebih tinggi dari tengah, buritan rata berbentuk U. Pagar tebal yang merendah di tengah, dek satu lantai tanpa kabin, satu tiang bulat di tengah. Dua bukaan meriam (satu per sisi, **sejajar kiri-kanan**, keputusan user 2026-12-14; letak di `Config.Ships`), 1 barrel di starboard dekat haluan (keputusan user 2026-12-14), kemudi dekat buritan, tangga tali di starboard, daun kemudi berengsel besi, papan nama & lentera di buritan. Kayu hangat berserat PBR, besi aus, tali.
  - **Dek Datar (*Flat-Deck*):** Diutamakan untuk Hull awal agar pergerakan karakter di kapal bergerak tetap lancar dan intuitif di mobile.
  - **Titik Pasang Modular:** Setiap Hull menyediakan slot `Attachment` untuk **Helm** (buritan), **Sail** (tiang utama), **Figurehead** (ujung haluan / *bow*), **Cannon** (bukaan pagar lambung port/starboard), dan **Universal Barrel** (di dek), ditambah tangga tali (*rope ladder*) di sisi lambung untuk naik dari air. **Tangga tali tidak dipanjat: tekan `E` dan pemain langsung berdiri di dek** (keputusan user 2026-12-31, berlaku untuk semua kapal yang bisa dinaiki).
- **Transmog System:** Pemain bisa memakai stat dari Komponen A tetapi menampilkan visual dari skin Komponen B/C yang sudah dimiliki (mencegah tampilan kapal "berantakan" akibat build meta).
- **Ship Nameplate:** Ditempatkan di papan buritan (*stern*) kapal agar pemain bisa menamai kapalnya sendiri untuk imersi/RP. **WAJIB** difilter menggunakan `TextService:FilterStringAsync` di server sebelum disimpan atau ditampilkan ke pemain lain (`AGENTS.md`).

### 1.1 Kapal Kedua: Wavebreaker Berkabin (model disetujui user & terpasang di Main Game, 2026-12-31)
- **Tanpa dek bawah (keputusan user 2026-12-31).** Sebagai gantinya ada **kabin di buritan dengan tangga di luar**, kemudi di atapnya. Kabin **selebar lambung sampai ujung buritan, tanpa ruang di luarnya** (user, rev 2). 4 meriam, 1 tiang, **3 pemain**, tanpa bonus kru AI.
- Lambung **50 × 21** *(angka AI; user: lebih lebar, sedikit lebih panjang dari rev 1 47 × 17)*. *(AI)* Geladak depan kabin datar, ruang dalam kabin ±18 × 12 × 7 berpintu tanpa daun, tangga di depan kabin sisi kiri, 2 barrel di dalam kabin.
- **Angka *(AI)*:** HP 1600 (8 bagian × 150), 36 slot stok, 62 kn, belok lebih berat dari kapal awal. Coba: `F2` → `SHIP` → `Use Wavebreaker`.
- **Patokan ukuran kapal pemain (user 2026-12-31):** kapal tertinggi hanya sedikit lebih besar dari Man o' War musuh (104 × 46), jadi ±110 × 48 *(AI)*; kapal di antaranya tidak boleh lebih lebar dari kapal musuh setingkat ([[World_and_Enemies]] 4.3).
- Sketsa: `sketches/WavebreakerCabin_1_Kapal.png` & `_2_KabinSideSail.png`; ukuran: `source/wavebreaker_cabin_shape.py`. **Model:** `sketches/Wavebreaker_1_Model.png` (`source/wavebreaker_ship.py`, `models/WavebreakerKit.glb`).

### 1.2 Side Sail (keputusan user 2026-12-31, berlaku)
- Versi lengkap dari layar: selain layar utama, tiang itu punya **side sail**: layar segitiga di **depan** tiang yang **menyatu dengan haluan** (terikat di tiang haluan; user, rev 2). Ada atau tidaknya ditentukan oleh Hull, per tiang *(AI)*.
- **Tanpa slot sendiri.** Tampilan & kustomisasinya selalu mengikuti Sail yang terpasang di tiang itu (termasuk Transmog *(AI)*).
- **Bonus +0,5 dari stat Sail yang terpasang**, jadi tiang bersamping = stat Sail × 1,5. Yang dikali hanya stat dari Sail, bukan kecepatan dasar kapal *(AI)*. Kapal bertiang banyak: kalikan tiap tiang dulu, baru dirata-rata *(AI)*.
- **Angka *(AI)*:** `StarterSail` = +12 kn & +2 akselerasi, dipisah dari kapalnya (`Balancing/PlayerShip.Sails`). Kapal awal 48 + 12 = 60 kn; Wavebreaker 44 + 18 = 62 kn. Belum ada pemasangan Sail lain; usulan 10 Sail sudah memakai satuan ini ([[Ship_Components_and_Tools]] 3); bonus belok belum ada di kode.

### 1.3 Kapal Ke-3 & Ke-4: Berdek Bawah (rev 2 terpasang di Main Game 2027-01-01, menunggu penilaian user)
- **Dari user:** keduanya punya dek bawah, barrel di atas & di bawah, lebih panjang dari Wavebreaker, 4 pemain. Kapal ke-3 + 1 kru AI. Kapal ke-4 + 2 kru AI dan berkabin seperti Wavebreaker tapi lebih besar.
- **Revisi user 2027-01-01:** dek bawah lega & sedikit barang; kapal ke-4 punya back sail; keduanya 3 meriam per sisi; tiap lubang di dek bawah menyucurkan air dari retakannya, **tanpa genangan di lantai**; dalam dek agak *gloomy*; **ruang dek mengikuti bentuk lambung, tidak kotak**; **lambung melengkung ala *Sea of Thieves***, tidak blocky ([[Ref_Ship_SoT_Hull]]).

| | `Tradewind` *(AI, nama usulan)* | `Sovereign` *(AI, nama usulan)* |
| :--- | :--- | :--- |
| Lambung (panjang × lebar) | 69 × 25 | 85 × 31 |
| Buritan | geladak naik, kemudi di atasnya | kabin selebar lambung, kemudi di atapnya |
| Tiang | 2 + side sail | 2 + side sail + back sail |
| Cannon | 6 (3 per sisi) | 6 (3 per sisi) |
| Barrel | 2 atas + 2 bawah | 2 atas + 4 bawah |
| Dek bawah (lebar tengah × panjang) | panjang 64, tinggi 9,6 | panjang 78, tinggi 10 |
| HP *(AI)* / per bagian / jumlah bagian | 2000 / 180 / 8 | 2600 / 190 / 10 |
| Kecepatan dasar *(AI)*, slot stok *(AI)* | 43, 48 | 41, 64 |

- **Tinggi di atas air (revisi user 2027-01-01):** makin besar kapal, makin tinggi, tetapi **seproporsi kapal musuh** (versi 9-16,5 stud ditolak: terlalu tinggi). Geladak di atas air *(AI)*: Tradewind 7,5, Sovereign 8,8, kapal ke-5 9,8, ke-6 11,2, ke-7 12,8 stud. Lantai dek bawah **tetap di bawah garis air** (disetujui user).
- **Ruang dek bawah (revisi user 2027-01-01, berlaku untuk kelima kapal):** agak sempit secara vertikal (±10 stud) dan **strukturnya seperti *Sea of Thieves***: dinding papan hampir lurus, gading tebal, langit-langit rendah berbalok. Dinding melengkung ditolak ([[Ref_Ship_SoT_Hull]] 5).
- **Kamera kemudi (user 2027-01-01):** makin besar kapal, makin jauh: 89 (awal), 100, 125, 150, 175, 190, 205 stud; layar kapal sendiri tembus pandang selama mengemudi *(AI)*. Angka: `ShipsConfig.Stats.<kapal>.HelmCameraDistance`.
- Angka: `Balancing/PlayerShip`; letak: `ShipsConfig`. Coba: `F2` → `SHIP` → `Use Tradewind` / `Use Sovereign`. Kesembilan Livery & set sudah ada untuk keduanya.
- **Dek bawah bisa dimasuki (keputusan user 2026-12-30)**, lantainya di bawah garis air sehingga tanpa jendela. Lubang ada di dindingnya dan ditambal dari dalam (`E`, biaya Wood sama); kru AI ikut turun menambal.
- **Belum:** batas 4 pemain & jumlah kru AI per kapal belum ditegakkan kode, harga & pembelian, suara air menyucur.

### 1.3.1 Kapal Ke-5: Tiga Tiang (sketsa disetujui user; terpasang di Main Game 2027-01-01, menunggu penilaian user)
- **Peran Hull (keputusan user 2027-01-01):** Hull bukan konten endgame, melainkan **pembuka jumlah pemain**. Kapal 1–3 **diberikan gratis**; kapal ke-4 dan seterusnya barulah *entry level* *(AI, tafsiran: yang mulai dibeli)*. Kapan kapal 1–3 diberikan: belum diputuskan.
- **Dari user:** 3 tiang, bonus kru AI tetap 2, **satu dek bawah saja**, nama menyusul.
- **Usulan *(AI)*:** 5 pemain, lambung 104 × 35 (diperpanjang atas permintaan user 2027-01-01), 8 cannon (4 per sisi, semua di geladak utama), 3 tiang + side sail + back sail, 8 barrel (2 atas, 6 bawah), kabin satu tingkat dengan kemudi di atapnya.
- **Ciri bentuk *(AI)*:** geladak depan naik 3,2 stud dengan dua tangga pendek, supaya pemain di haluan bisa melihat melewati pagar yang melengkung tinggi.
- Dek bawah setinggi 10 stud, sepanjang lambung, lantai tengah lapang.
- Sketsa: `sketches/Ship5_Sketch.png` & `Ship5_Lineup.png`; ukuran: `source/lowerdeck_ship_shape.py` (`HULL=5`). Model: `sketches/Ship5_Model.png` & `Ship5_Sets.png`. Coba: `F2` → `SHIP` → `Use Ship 5`; kesembilan set & Livery sudah ada.

### 1.3.2 Dek Bawah Sepanjang Lambung & Serangan Kabut (permintaan user 2027-01-01)
- **Dek bawah, lentera, dekor, & lentera haluan kapal awal sudah terpasang (2027-01-01), menunggu penilaian user.** Gambar: `sketches/LowerDeck_Rev3.png`. Remangnya diatur di `ShipsConfig.LowerDeckMood` & `LowerDeckLamp`. Serangan kabut belum dibuat.
- **Berlaku untuk ketiga kapal berdek bawah:** ruangnya memakai **seluruh panjang lambung**, tidak terpotong di tengah. Di ujung yang melengkung boleh dipangkas sedikit. *(AI)* Lantai kedua ujung dinaikkan ±3 stud (panggung bertangga) karena lunas naik di sana.
- **Penerangan:** hanya lentera, kesan *dimly lit*. Dekor secukupnya dan **menempel di dinding**; lantai tengah wajib lega karena akan jadi arena bertarung.
- **Kapal awal** juga mendapat lentera di ujung haluan.
- **Serangan kabut dek bawah (ide user, `Planned`, JANGAN dikerjakan dulu):** kabut muncul dari dek bawah kapal kru dan musuh The Fog spawn dari sana, sehingga kru harus turun melawan musuh di dek bawah sambil menjaga kapal. Kapal tanpa dek bawah: belum diputuskan.
  - *(AI, saran untuk nanti)* tanda awal: lentera meredup & berubah kebiruan dan kabut merembes dari lubang tangga; musuh muncul di kedua panggung ujung; serangan selesai bila semua musuh kalah. Jangan bersamaan dengan Aggressive Wave.

### 1.3.3 Kapal Ke-6 & Ke-7 (terpasang di Main Game 2027-01-01, menunggu penilaian user)
- **Dari user:** kapal ke-6 = 5 pemain + 3 kru AI; kapal ke-7 = 6 pemain + 4 kru AI dan **terakhir untuk sekarang**. Selain itu semuanya usulan *(AI)*.

| *(AI)* | Kapal ke-6 | Kapal ke-7 |
| :--- | :--- | :--- |
| Lambung (panjang × lebar) | 112 × 40 | 120 × 47 (diperpanjang atas permintaan user 2027-01-01; Man o' War musuh 104 × 46) |
| Tiang | 3 + side sail + back sail | 4 + side sail + back sail |
| Cannon | 10 (5 per sisi) | 12 (6 per sisi) |
| Barrel | 2 atas + 8 bawah | 2 atas + 10 bawah |
| Haluan | geladak naik 3,6 stud | kabin depan berisi ranjang kru AI, atapnya geladak |
| Buritan | kabin + geladak kemudi satu undakan lagi di atasnya | kabin dua tingkat (atas = kamar kapten) dengan balkon keliling |
| Dek bawah (tinggi) | 9,8; 1 tangga | 10,7; 2 tangga (yang kedua di dalam kabin buritan) |

- **Kemudi selalu di geladak tertinggi**, supaya kamera di belakang juru mudi tidak terhalang dinding dan pandangannya melewati haluan.
- **Balkon kapal ke-7 bisa dimasuki dari kabin, seperti Galleon *Sea of Thieves* (permintaan user 2027-01-01).** *(AI)* Balkon selebar 4,6 stud melingkari buritan setinggi lantai kamar kapten. Masuknya lewat pintu tanpa daun di **kedua sisi** kamar kapten, jendela besar tetap di tengah buritan, meja kapten di depannya. Balkon menjorok ±4,6 stud di belakang lambung (112 stud tidak termasuk balkon) dan tidak lebih lebar dari perut kapal. Acuan: [[Ref_Ship_SoT_Hull]] 4.
- Undakan panggung buritan di dek bawah kapal ke-7 dibagi kiri-kanan karena tiang ke-4 berdiri tepat di depannya.
- Coba: `F2` -> `SHIP` -> `Use Ship 6` / `Use Ship 7`, lalu tombol set mana pun (kesembilan set & Livery ada). Angka *(AI)* di `Balancing/PlayerShip`: HP `3800` / `4600`, kecepatan `55` / `53` dengan side sail, slot `96` / `112`, bagian lambung `14` / `16`.
- **Belum:** nama, batas pemain / kru AI, pembelian, dan pemakaian kamar kapten & ranjang kru (baru hiasan).
- Sketsa: `sketches/Ship6_Sketch.png`, `Ship7_Sketch.png`, & `Ship7_Lineup.png` (barisan ketujuh kapal); model: `Ship6_Model.png`, `Ship7_Model.png`; set: `Ship6_Sets.png`, `Ship7_Sets.png`; ukuran: `source/lowerdeck_ship_shape.py` (`HULL=6` / `7`), lembar: `lowerdeck_ship_sheet_67.py`.

### 1.4 Livery: Cat, Motif, & Ornamen Lambung (keputusan user 2026-12-31; tampilan Bridging terpasang, sistem koleksi belum)
- **Murni tampilan, tanpa buff.** Slot sendiri, terpisah dari Hull.
- **Tidak dijual.** Terbuka setelah pemain **mengoleksi semua komponen satu set yang sama**: Helm, Sail, Figurehead, & Cannon. **Hull tidak termasuk set**, karena Hull hanya layout kapal.
- **Set Bridging cukup 3 komponen** (Sail, Cannon, Helm), karena tidak punya Figurehead *(AI)*.
- *(AI)* Syaratnya **dimiliki**, tidak harus terpasang; Cannon cukup satu pembelian. Sekali terbuka = permanen, bisa dipakai di semua Hull dan dicampur dengan set lain.
- *(AI)* Toko menampilkan kemajuan set (`3 / 4`) beserta pratinjau Livery-nya, dan saat lengkap muncul `Livery Unlocked`.
- **Livery Bridging sengaja sederhana (user 2026-12-31)**; kemewahan (cat penuh, ukiran, emas) disimpan untuk set tematik.
- **WAJIB: setiap Livery harus ada untuk SEMUA kapal (keputusan user 2026-12-31).** Bentuk tiap Hull berbeda, jadi:
  - **Livery baru** -> buat untuk semua Hull yang sudah ada.
  - **Hull baru** -> buat semua Livery yang sudah ada untuk Hull itu. Hull belum dianggap selesai sebelum ini lengkap.
  - Yang belum lengkap memunculkan peringatan `[ShipParts] ... belum dibuat untuk ...` di Output setiap Play di Studio. Langkahnya: [[Ref_Ship_Livery]] 3.
- Tampilan & cara membuat: [[Ref_Ship_Livery]].

## 2. Sistem Repair Kapal (Bagian Hull Dinamis & 5 Tingkat Lubang Air)
- **Representasi HP & Bagian Hull Dinamis:** Karena **Hull** adalah inti & bentuk fisik kapal, **jumlah bagian hull bersifat dinamis** — semakin besar Hull, semakin banyak bagian hull-nya (contoh `StarterShip`: `6 bagian` × `150 HP`). **HP kapal wajib lebih besar daripada jumlah HP semua bagian** (keputusan user 2026-12-13), supaya ada cadangan untuk menampung damage air dari lubang. Angka awal `StarterShip`: HP kapal `1200`, jumlah bagian `900` *(AI)*.
- **Distribusi Kerusakan (keputusan user 2026-12-13):** Tembakan meriam merusak **bagian hull yang benar-benar terkena tembakan** (bukan acak) dan memunculkan lubang air di bagian itu.
- **Merembet (keputusan user 2026-12-13):** Jika lubang di satu bagian sudah terlalu besar (tingkat 5 *(AI)*), kerusakan berikutnya di bagian itu merembet ke bagian lain, dimulai dari yang bersebelahan *(AI)*, sampai akhirnya semua bagian bisa ikut berlubang.
- **5 Tingkat Lubang Air:**
  - **Biaya tambal = tingkat lubang** (keputusan user 2026-12-13): tingkat 1 butuh 1 **Kayu**, tingkat 3 butuh 3 Kayu, tingkat 5 butuh 5 Kayu.
  - **Water Leak DOT:** Lubang yang dibiarkan bocor menghasilkan *Damage Over Time* yang besarnya mengikuti **jumlah + tingkat** lubang aktif. *(AI)* Angka awal `0.4` HP/dtk per tingkat.
  - **Boleh menambal sebagian (keputusan user 2026-12-13):** kayu kurang tetap bisa dipakai; tiap 1 Kayu menurunkan lubang 1 tingkat. Satu prompt saja yang menjelaskannya: `Repair (2 Wood)` bila cukup, `Patch (3 of 5 Wood)` bila sebagian, `Needs 5 Wood` bila tidak punya Kayu.
  - **HP kapal pulih perlahan setelah semua lubang tertutup (keputusan user 2026-12-13).** Selama masih ada satu lubang, HP tidak pulih. *(AI)* Mulai 4 detik sejak kerusakan terakhir, 6 HP/dtk.
  - **Satu tombol `E` untuk semua aksi benda (keputusan user 2026-12-23):** pemain cukup mendekat; jarak tombolnya kecil dan hanya benda terdekat yang terlihat di layar yang aktif ([[System_Notes]] "Tombol aksi"). Di bawah angka HP kapal hanya muncul satu tulisan kecil: `Leaks: 4` atau `Recovering`.
  - *(AI)* Kandas mengurangi HP kapal tanpa membuat lubang. Angka di `Config.Hull` dan `Config.Ships`.
- Dapat diperbaiki manual oleh pemain (interaksi langsung dengan lubang menggunakan Kayu di Bag) atau oleh **Repair AI** ([[Entities_and_AI]]).

## 3. Pergerakan Kapal, Grounding & Kehancuran
- **Kontrol di Helm:** Kamera berubah menjadi **Drone View** di atas kapal agar jarak pandang luas.
- **Aturan Fisika Kapal:**
  - Kapal **tidak bisa mundur**.
  - **Dynamic Turning:** Semakin cepat kapal melaju, semakin lambat radius beloknya.
  - **UI Speedometer:** Seluruh pemain di atas kapal mendapat kecepatan kapal di bar kecil tengah atas, dan cincin HP di ikon kapal ([[Systems_and_UX]] bagian 1).
- **Grounding (Gaya *Sea of Thieves*) & Dorong Kapal:**
  - Masuk perairan dangkal atau menabrak daratan membuat kapal melambat lalu berhenti (*stranded*), bukan langsung hancur/despawn.
  - Memaksakan kapal terus melaju saat kandas menimbulkan damage ke hull.
  - **Bebaskan Kapal (`ProximityPrompt` "Dorong Kapal"):** Ditempatkan di sisi lambung untuk memberi gaya dorong terukur menjauhi daratan. **Dilarang** mengandalkan fisika tabrakan badan karakter Roblox (rawan bug & melontarkan pemain).
- **Kapal Tenggelam/Hancur:** Kapal respawn kembali ke dermaga Fort. **Seluruh Resource di kapal hilang**, sedangkan **Treasure di dek mengapung di lokasi tenggelam** dan bisa diambil lagi (keputusan user 2026-12-15, Planned; di kode Treasure masih langsung hilang).
  - **Penanda (keputusan user 2026-12-15):** setiap kapal pemain hancur, lokasinya **ditandai di map** dan diberi **flare** yang terlihat dari jauh, walaupun tidak ada Treasure di dek.
  - *(AI)* Peti mengapung ±3 menit, lalu tenggelam dan hilang. Tanda dan flare hilang saat waktunya habis atau semua peti sudah diambil. Tanpa peti, keduanya hanya tampil ±30 detik.
  - *(AI)* Kapal hancur lagi di tempat lain: tiap lokasi punya tanda, flare, dan waktunya sendiri.
  - *(AI)* Peti yang mengapung bukan milik kru sampai dipegang atau ditaruh di dek lagi.
  - Treasure yang sedang dipegang pemain **tetap di tangannya** saat kapal hancur (keputusan user 2026-12-15).
  - **Ship Component (keputusan user 2026-12-15):** yang dibawa di dek **dan yang sudah terpasang** ikut lepas, lalu mengapung dengan aturan yang sama seperti Treasure di atas. Kapal baru kembali ke stat dasar sampai component-nya dipasang lagi (bagian 5.2).
  - Kru kembali ke kapal baru lewat portal, lihat bagian 3.2.
- **Detail Implementasi Tahap 1** *(AI)* (Implemented 2026-12-11; angka di `Config.Ships`):
  - **Kemudi:** prompt "Take the Helm" di `HelmSeat` (hanya anggota kru; `CanTouch`/`CanCollide` mati agar tidak auto-sit/tersangkut); lepas lewat aksi `LeaveHelm` (`E`, `Space`, `ButtonB`, atau tombol sentuh `Leave Helm`) — karakter berdiri mulus di tempat mengikuti kecepatan kapal **tanpa melompat**, dan kamera meluncur halus masuk/keluar Drone View. Saat di kemudi, kamera Drone View bisa diputar 360° & diatur sudut vertikal (`18°..72°`) sambil tetap menjaga jarak zoom konstan (klik kanan mouse / seret layar sentuh / stik kanan gamepad). Hanya satu juru mudi; pemain lain bebas bergerak di dek.
  - **Momentum Dek (`DeckCarry`):** saat pemain melompat di atas kapal yang sedang melaju/berbelok, simulasi bersama mempertahankan kecepatan linear + tangensial kapal dan kendali udara relatif terhadap dek selama berada di atas kapal; otomatis dilepas saat mendarat atau melompat keluar sisi kapal.
  - **2 Mode Gerak & Throttle W/S:** Kapal hanya memiliki 2 mode — **`Anchored`** (`TargetSpeed = 0`) dan **`Sailing`** (`TargetSpeed > 0`). Menekan `W` / `Speed +` menambah kecepatan target `+1` (tahan untuk auto-repeat sampai `MaxSpeed`), menekan `S` / `Speed -` mengurangi `-1` hingga `0` (`Anchored`); saat tombol dilepas, kecepatan tetap bertahan. Belok dengan `A`/`D` atau `<`/`>`; kapal tetap tidak bisa mundur.
  - **Kandas (revisi user 2026-12-11):** kapal **hanya kandas saat ujung haluan benar-benar menyentuh daratan** (Part `Ground`, cek `ContactDistance` 2 stud + kecepatan × 0.06 dtk di depan haluan). Cincin beting (`Shoal`) kini hanya visual (`Grounding.ShoalGrounds = false`), sehingga kapal bisa **merapat ke pantai lalu berhenti (`Anchored`) tanpa dianggap kandas** — pemain bisa turun ke pulau. Saat menabrak daratan kapal berhenti cepat (`Deceleration 80`); kemudi tetap bisa dibelokkan (`× 0.6`) agar bisa lepas sendiri tanpa Push. Damage hanya bila kapal masih `Sailing` (`TargetSpeed > 0`) sambil menempel daratan.
  - **Push Ship:** prompt di kedua sisi lambung, muncul hanya saat kandas; mendorong kapal mundur pelan beberapa detik (cooldown).
  - **Server Authority:** simulasi kapal dijalankan bersama di server & klien (prediksi), jadi kemudi terasa instan tanpa memberi klien kuasa atas posisi kapal.

### 3.1 Renang di Permukaan Ombak *(AI)* (permintaan user 2026-12-11)
- Pemain yang jatuh/terjun ke laut berenang **di permukaan ombak yang terlihat**, ikut naik-turun ombak Gerstner (`GameShared/SwimSimulation`, Server Authority + `time()`).
- Cara kerja: root di bawah permukaan ombak → state `Swimming` dipaksa (state darat dimatikan sementara) + AlignPosition Y `SwimFloat` menahan root `1.1` stud di bawah permukaan; gerak horizontal tetap kontrol renang bawaan.
- **Menyelam:** arahkan kamera/stik ke bawah (atau sudah > 6 stud di bawah) → pemain menahan kedalamannya, naik-turun ikut arah gerak (Jump = naik), dan diam di tempat bila tombol dilepas *(AI)*.
- **Keluar air:** tekan Jump di dekat permukaan → dorongan naik `42` stud/dtk, cukup untuk naik ke tepi pulau/Fort. Angka di `Config.Waves.Swim`.
- Game tidak memakai Terrain Water bawaan Roblox, supaya tidak ada air lain yang menembus ombak atau "membanjiri" dek kapal.

### 3.2 Portal Kembali ke Kapal (keputusan user 2026-12-15, Planned)
Mirip *mermaid* di *Sea of Thieves*, tetapi pemain masuk ke portal.
- **Kapan:** portal hanya terbuka saat kapal kru hancur, lalu tutup **60 detik** kemudian.
- **Siapa:** semua kru yang jauh dari kapal baru, termasuk yang sedang di pulau *(AI: portalnya di laut dekat pantai)*. Satu portal per pemain; *(AI)* hanya pemiliknya yang bisa melihat dan memakainya.
- **Mendekat:** selama pemain belum masuk, letak portal diperbarui **setiap 10 detik** supaya makin dekat kepadanya, total **6 letak** (detik 0, 10, 20, 30, 40, 50 *(AI)*). *(AI)* Jarak awal 60 stud, terakhir 10 stud, dihitung dari letak pemain saat itu.
- **Syarat masuk:** tangan harus kosong. Treasure (dan ship component) yang dipegang harus dijatuhkan dulu. *(AI)* Yang dijatuhkan di laut mengapung dengan batas waktu yang sama seperti peti lain. Tool di Hotbar dan isi Backpack tetap terbawa.
- **Tujuan:** *(AI)* dek kapal baru di dermaga Fortress.
- **Tidak sempat masuk:** portal tetap tutup (keputusan user 2026-12-18), juga untuk pemain solo atau kru yang semuanya tertinggal. Pemain bisa **dijemput teman**, atau **bunuh diri (Reset)** untuk respawn di kapal dengan hukuman mati biasa ([[Systems_and_UX]] 2).
- **UI:** pemberitahuan saat portal terbuka dan setiap kali letaknya berubah, dan letak portal tampil di map. *(AI)* Juga di minimap, dengan sisa waktu dan jarak. Bila tangan penuh, prompt menjelaskan bahwa barangnya harus dijatuhkan dulu.
- *(AI)* Kapal hancur lagi saat portal masih terbuka: hitungan 60 detik dimulai ulang. Pemain tumbang tidak bisa masuk sampai di-revive.
- **Greybox:** kotak hijau. Wujud akhirnya diputuskan nanti.

## 4. Sistem Meriam (Manual Minigame vs Cannoneer AI)
- **Alur Manual:**
  1. **Klaim Meriam:** Pemain mengambil alih & mengunci meriam (mencegah dipakai 2 pemain bersamaan; validasi server).
  2. **Kamera Bird's-Eye:** Kamera naik seperti drone; pemain memilih target dengan *cone angle*.
  3. **Timing Bar Minigame:** Indikator bergerak di bar layar; pemain menekan tombol tembak di zona target:
     - **Zona Miss:** Gagal/meleset.
     - **Zona Normal:** `0.5x – 1.0x` damage.
     - **Zona Sempurna:** `1.1x – 1.3x` damage.
  4. **Feedback & Jeda:** Damage dihitung di server sesuai zona akurasi + efek hit memuaskan dan SFX *crunchy* (dengan variasi pitch/PlaybackSpeed).
- **Detail prototipe greybox** *(AI)* (2026-12-13; angka di `Config.Combat.Cannon`):
  - `StarterShip` punya 2 meriam, satu per sisi. `E` untuk duduk, `E`/`Space` untuk turun. Satu meriam hanya untuk satu pemain.
  - Satu tembakan memakai 1 **Cannonball dari Backpack** penembak; isi ulang 3 detik; jarak 40–240 stud; bidikan ±40° dari arah laras. Damage dasar 60 ke kapal dan 20 *(AI)* ke musuh darat (keputusan user 2026-12-14: dipisah dan diperkecil), sebelum dikali zona.
  - **Tanpa Cannonball, meriam tidak bisa diduduki (keputusan user 2026-12-13):** prompt-nya sudah tertulis `Needs a Cannonball`. Kalau peluru habis saat duduk, muncul `Out of cannonballs` dan pemain turun sendiri.
  - Penanda di laut menunjukkan tempat jatuh peluru. Zona Miss menjatuhkan peluru 22–36 stud di **samping** bidikan, jadi tulisan `Missed!` selalu sesuai dengan yang terlihat.
- **Otomatisasi:** Dapat didelegasikan ke **Cannoneer AI** ([[Entities_and_AI]]) untuk pertahanan otomatis (belum dibuat).

## 5. Fortress (Layer 1) & Merchant
- **Jantung Sesi:** Markas tetap di pusat map (Layer 1). Bisa diperbaiki menggunakan **Kayu** dan di-upgrade menggunakan **Gold**. Jika HP Fort mencapai `0`, sesi berakhir (**Kalah**).
- **Gaya Arsitektur Fortress & Dermaga:** ikuti [[World_Art_Rules]] bagian 5–6 (ukuran, kit modular, interior, kolisi, dermaga kayu). Dengan *footprint* yang sama, visual naik mengikuti level upgrade Fort: palisade kayu → benteng batu potong → citadel bertingkat *(AI)*.
- **Bentuk kastil (disetujui user 2026-12-19 setelah revisi ukuran, greybox):** kastil 128 × 132 stud di tengah pulau pasir 200 × 200, **dikelilingi pantai landai di semua sisi**. Semua teras berada di tengah. Denah & ukuran persis: `FortressLayoutConfig`; referensi: [[Ref_Fortress_Castle_and_Beach]].
  - **Halaman (Y 0):** tembok luar setinggi 16 yang bisa dijalani, 4 menara sudut + 1 di tengah belakang, Merchant, tempat Blacksmith & Shipwright, 2 tanjakan ke atas tembok.
  - **Teras 2 (Y 12, 82 × 70):** area Barracks & Workshop (kosong sampai dibeli, 5.3). Naik lewat tangga besar dan Inner Gate. Tangga ke teras 3 berada di sisi kiri, sejajar tembok (keputusan user 2026-12-19).
  - **Teras 3 (Y 22, 50 × 40):** benteng utama berpintu dengan tangga di dalam; atapnya (Y 36) berisi satu meriam dan bendera. Beacon ada di halaman bawah, kiri tangga besar (keputusan user 2026-12-19).
  - **Pantai:** musuh darat bisa mendarat dari sisi mana saja. Satu-satunya jalan masuk adalah gerbang (5.4).
  - **Tanpa rongga tersembunyi:** semua balok padat sampai ke tanah, supaya NPC tidak terjebak di dalamnya.
- **Pertahanan:** 6 meriam (5.3) yang ditembakkan pemain, nanti juga oleh [[Entities_and_AI|guard]] (bagian 1.2). Musuh Roaming tidak menyerang Fort; yang menyerang hanya **Aggressive Wave** (bila kru kabur ke Fortress) dan **Final Siege** ([[Entities_and_AI]] bagian 2).
- **HP per bagian (keputusan user 2026-12-19, greybox):** HP Fortress terbagi ke 8 bagian tembok, sama seperti bagian hull kapal. Tembakan merusak bagian terdekat dan memunculkan **retakan** tingkat 1–5. Menambal: tahan `R` di retakan, biaya Wood = tingkatnya. *(AI)* 375 HP per bagian (total 3000); tulisan letak retakan terlihat menembus tembok supaya cepat ditemukan. Tidak ada cara memulihkan HP selain menambal. Bar HP hanya muncul saat diserang atau HP-nya baru berubah. Angka di `Config.Fortress`.
- **Merchant Fort:**
  - Tempat jual Treasure menjadi Gold, beli item, dan tukar Resource.
  - **Jual Treasure (keputusan user 2026-12-13, greybox):** peti **tidak perlu dibawa** ke depan Merchant. Mendekati Merchant langsung membuka panel berisi daftar peti milik kru, dengan pilihan **jual satu** atau **jual semua**. Sumber data: `ReplicatedStorage.CrewTreasures` (terisi otomatis begitu peti dipegang atau masuk kapal).
  - **Pembagian Gold (keputusan user 2026-12-13, greybox):** Gold **terpisah per pemain**, bukan dompet kru. Hasil jual Treasure dibagi rata ke semua pemain di sesi. Contoh: Treasure 50 Gold dengan 5 pemain = 10 Gold per orang. *(AI)* Hasil bagi yang tidak bulat dibulatkan ke atas, supaya tidak ada Gold yang hilang.
  - Pemain bisa mengirim Gold miliknya ke pemain lain lewat Action Menu ([[Systems_and_UX]] bagian 2).
  - *(AI)* Peti di dek baru bisa dijual kalau kapal berada di dekat merchant, dan peti yang dipegang kalau pembawanya berada di dekat merchant. Jadi perjalanan pulang tetap berisiko.
  - **Stok terbatas**, di-reset otomatis setiap **5 menit**.
  - **Merchant di pulau besar (keputusan user 2026-12-13, greybox):** merchant juga muncul di beberapa pulau besar dengan stok lebih terbatas. *(AI)* Pulau Tipe 3, 1–2 per peta; hanya menjual barang, sedangkan Treasure tetap dijual di Fortress.
  - Semua jenis merchant memakai satu sistem; barang, harga, stok, dan letaknya diatur di `Config.Merchant`.
- **Barrel stok (keputusan user 2026-12-19, pengganti Storehouse):** 12 barrel, **4 di tiap lantai**, semuanya membuka **stok yang sama**. Selalu ada, tanpa batas slot, terpisah dari barrel kapal, dan aman saat kapal tenggelam. Tampilannya sengaja beda dari barrel pulau: lebih besar, kayu gelap, gelang merah, jangkar emas.
- **Suasana (keputusan user 2026-12-19):** hutan tropis lebat. Batu gelap berlumut, sulur di tembok, tanah berumput, pohon besar; pasir hanya di tepi air.

- **Terbengkalai sebelum Beacon menyala (keputusan user 2026-12-20):** Fortress ditemukan kotor & rusak, tetapi tidak hancur total: lumut dan sulur tebal, bendera jatuh, panji sobek, puing dan papan berserakan, lampu padam. Saat Beacon Fortress menyala, modelnya langsung berganti ke versi bersih dan Fortress mulai beroperasi sebagai tempat aman para NPC. Transisinya menunggu cinematic dari user.
  - **Yang tidak berubah oleh Beacon:** HP tembok dan HP gerbang. Keduanya tetap diperbaiki pemain dengan Wood.
  - *(AI)* HP awal 40% tidak merata (±24 Wood), keempat gerbang hancur (10 Wood per gerbang). Stok awal kapal (10 Wood) pas untuk satu gerbang.
  - *(AI)* Merchant Fortress dan tiang bangunan baru ada setelah Beacon menyala; barrel stok bisa dipakai dari awal.

### 5.1 Blacksmith (keputusan user 2026-12-15, Planned)
- NPC untuk menaikkan tier tool dengan Upgrade Material + Gold. Aturan tier dan biayanya: [[Systems_and_UX]] bagian 1.1.
- **Letak:** di Fortress dan di **beberapa pulau besar**. *(AI)* Memakai cara yang sama dengan Merchant pulau: Pulau Tipe 3, 1–2 per peta, tidak di pulau yang sudah ada Merchant-nya bila masih ada pulau lain.
- *(AI)* **Panel:** pilih tool di Hotbar → terlihat stat sekarang dan stat tier berikutnya, Active Skill, Mastery di Tier 4, dan biayanya. Satu tombol `Upgrade`; bila kurang, tombolnya menyebut apa yang kurang.
- *(AI)* Upgrade selalu berhasil (tanpa peluang gagal) dan langsung jadi, dengan suara palu dan percikan api sebagai hadiah.

### 5.2 Shipwright Fortress & Ship Component (keputusan user 2026-12-15, Planned)
Versi di dalam sesi dari Shipwright Lobby: memperkuat kapal dengan temuan dari pulau.
- **Ship Component** ditemukan di pulau-pulau dan mewarisi perilaku **Treasure**: benda fisik yang diangkat, dibawa, dan diletakkan, dengan aturan kepemilikan yang sama (milik kru selama dipegang atau ada di dek; [[Map_and_Exploration]] bagian 5).
- **Efeknya sudah tertentu** untuk tiap component. Contoh dari user: `Sturdier Wood` = +150 HP kapal, `Clean Rust` = damage meriam naik. Nama itu hanya penjelasan roleplay; **tampilan kapal tidak berubah**. Daftar: [[Ship_Components_and_Tools]] bagian 7.
- **Memasang:** di **Shipwright Fortress**, dengan menyerahkan component + **Gold dari pemain yang memasang**. *(AI)* Biaya awal 100 Gold.
  - *(AI)* Sama seperti menjual Treasure: component tidak perlu dibawa ke depan NPC, cukup kapal atau pembawanya berada di dekat Shipwright. Panel menampilkan component milik kru dan slot kapal.
- **Slot terbatas:** *(AI)* 4 slot per kapal. Bila penuh, component baru menukar salah satu yang terpasang.
  - *(AI)* Component yang ditukar kembali menjadi benda di dekat Shipwright, jadi masih bisa dipasang lagi atau dijual. Jenis yang sama boleh dipasang lebih dari sekali dan memakai slot masing-masing.
- **Berlaku untuk kapal kru** selama sesi, bukan untuk pemain tertentu, dan tidak terbawa ke Lobby.
- **Kapal hancur:** semua component yang terpasang ikut lepas, mengapung di lokasi tenggelam, dan bisa diambil lagi (bagian 3). *(AI)* Memasang ulang component yang pernah dibayar gratis, supaya kru tidak dihukum dua kali.
- *(AI)* Component yang tidak dipakai bisa dijual ke Merchant dengan harga rendah, jadi temuan kembar tetap berguna.

### 5.3 Meriam & Bangunan Fortress (revisi user 2026-12-19, greybox)
Bayar dengan **Gold** di tiang kuning: **tahan `E`** untuk menuang sedikit demi sedikit. Boleh dilepas, dilanjutkan, dan **patungan**. Angka: `FortBuildsConfig`.

| Bangunan | Letak | Fungsi per level |
| :--- | :--- | :--- |
| `Cannon` × 6 | 4 menara sudut, tengah tembok belakang, atap benteng utama (ke dermaga) | Damage, kecepatan isi ulang, dan jangkauan naik |
| `Workshop`, maks. 1 per Fortress | Teras 2 | HP maksimum **setiap bagian** tembok dan gerbang naik (20 / 45 / 80%) |
| `Barracks`, maks. 1 per Fortress | Teras 2 | Damage senjata **kru** (pemain & Ship Crew AI, bukan meriam) naik 10 / 20 / 30% *(AI)*. Nanti juga stat & senjata **semua guard** |

- **Barracks & Workshop bukan bangunan, tetapi area terbuka** (keputusan user 2026-12-19). Awalnya kosong, isinya bertambah tiap level *(AI)*: Barracks = orang-orangan latihan & rak pedang → sasaran tembak & kanopi → panji, zirah, & perisai. Workshop = meja kerja & kayu → batu asah & balok batu → derek kayu. Bagian tengahnya selalu bisa dilewati.
- **Meriam harus diduduki.** Pemain memakainya persis seperti meriam kapal (`E`, timing bar, Cannonball dari Backpack). Meriam kosong diam.
- *(AI)* Bangunan tidak punya HP sendiri; semua kerusakan masuk ke bagian tembok.
- **Ditunda user:** pertahanan selain Cannon (Chain Net, Shooter Post). Blueprint dari pulau: setelah MVP.

### 5.4 Gerbang (keputusan user 2026-12-19, greybox)
- **4 gerbang:** `Front` (dermaga), `East`, `West`, dan `Inner` (tangga besar ke teras 2, lapis pertahanan kedua). Angka & letak: `FortGatesConfig`.
- **Pemain membuka & menutup** dengan `E`. Semua gerbang **mulai dalam keadaan hancur**, dengan sisa papan di ambangnya, dan harus dibangun lagi (keputusan user 2026-12-20).
- **Musuh darat wajib menghancurkan gerbang tertutup** sebelum bisa masuk. *(AI)* Bila ada gerbang lain yang terbuka dan tidak terlalu jauh, mereka memutar ke sana.
- *(AI)* 400 HP per gerbang (4 Skeleton ± 15 detik). Gerbang hancur = terbuka sampai ditambal dengan `E`: 2 Wood per tingkat, 10 Wood dari hancur. Semua kru diberi tahu saat gerbang hancur.
- *(AI)* Kru AI (nanti juga guard) menembus gerbang tertutup, supaya tidak tertinggal di luar.

## 7. Captain's Wheel & Armada (permintaan user 2026-12-27, greybox)
Supaya pemain bisa melepas kemudi untuk menembak & menambal. Angka: `ShipOrdersConfig`; algoritma: [[Dynamic_Algorithms]] A11.
- **Roda:** setengah kemudi di atas Hotbar, hanya terlihat di atas kapal. Tahan (`C`, `R3`, atau ikon), geser kiri / kanan, lepas; lepas di tengah = batal. Saat tidak ditahan hanya ikon kecil + status (`Sailing 420 m`, `Fighting!`).
  - **Kiri = `Sail to Mark`:** ke tanda kru di map (ketuk map untuk memasang, ketuk tandanya untuk menghapus; satu tanda untuk satu kru). Bisa tanpa kru AI, tetapi 80% kecepatan *(AI)*.
  - **Kanan = `Combat`:** butuh minimal 1 kru AI di kapal (keputusan user: tidak bisa solo). Ia memegang kemudi, jadi tidak menembak atau menambal *(AI)*.
  - Sisi yang sedang berjalan berubah jadi `Take Over`. Duduk di kemudi juga mengambil alih. Pilihan yang belum bisa dipakai redup beserta alasannya.
- **Sail:** tetap berlayar walau diserang *(AI)*; merapat sampai haluan hampir menyentuh pantai, lalu tanda dihapus. Tidak masuk layer terkunci.
- **Combat:** mencari musuh dalam 700 stud, menjaga sisi lambung ke arah musuh supaya meriam pemain bisa menembak, tidak mengejar lebih dari 1.400 stud dari tempat perintah diberikan, dan mundur di bawah 30% HP *(AI)*.
- **Kapal sekutu:** maks 2, 700 HP, damage meriam 60% *(AI)*. Awaknya milik kapal itu dan tidak bisa dipindahkan (keputusan user). Di luar Combat mereka mengawal dan hanya membalas; saat Combat tiap kapal mengambil musuh berbeda, mengeroyok bila musuh kurang. Tenggelam = hilang untuk sesi itu.
- **Cara mendapatkannya (keputusan user 2026-12-28, Planned):** terutama dari **cerita** ([[Distress_Signal]] 3.4), dan kadang dari Lobby lewat **Class** tertentu yang membawa kapal sekutu ([[Classes_and_Buffs]] 1). Kapten **tidak** dijual atau dibuka tersendiri di Lobby. *(AI)* Batas 2 kapal berlaku untuk keduanya. Sekarang baru bisa lewat panel DEV atau `ShipOrdersConfig.Fleet.StartingFleet`.
- **Perbaikan (keputusan user 2026-12-28, greybox):** kapal sekutu **hanya bisa diperbaiki di Fortress sendiri, dibayar Gold**. Di laut dan di pulau HP-nya tidak pulih, jadi pulang ke Fort adalah bagian dari menjaga armada. Kapal utama tetap ditambal sendiri seperti biasa (bagian 2).
  - *(AI)* Tiang `Fleet Repair` di dermaga, hanya muncul bila kru punya sekutu. Tahan `E`: Gold mengalir dan kapal yang paling rusak pulih dulu; boleh sebagian, boleh patungan. 0,1 Gold per HP (700 HP = 70 Gold).
  - *(AI)* Sekutu harus ikut merapat (450 stud dari dermaga) dan tidak bertarung selama 10 detik.
  - *(AI)* Sekutu dengan HP di bawah 25% berhenti bertarung dan hanya mengawal sampai diperbaiki ke 60%.
