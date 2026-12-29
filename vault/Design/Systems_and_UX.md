# Systems, UX, Scoring & Balancing Algorithms

> [!NOTE]
> **Status:** In Progress — prototipe greybox Bag, stok kapal, Hotbar, Shovel, peta harta, dan tumbang & revive ada di `code/src/game/` (2026-12-13); bagian lain masih Planned  
> Terkait: [[00_Start_Here]] | [[Core_Loop_and_Progression]] | [[Ship_and_Fortress]] | [[Entities_and_AI]] | [[Config_Design]]

## 0. Preferensi Desain UI & UX (Arahan User)
> Standar aset & animasi UI: [[Asset_Pipeline]] bagian B & `Shared/Ui/HudMotion`.

- **Prinsip Utama:** **Tematik, minimal, dan tidak overwhelm.** UI kaya nuansa bajak laut (bingkai berornamen, pita/spanduk, tekstur kayu/perkamen/kuningan, font serif jelas), tetapi tata letaknya lega dan langsung terbaca.
- **Komposisi HUD Lobby (v2 — [Figma `Lobby HUD v2`](https://www.figma.com/design/pJp7FXk2DIMR8mJ1wzcjwR?node-id=9-109)):**
  - Isi HUD hanya memuat fitur yang memang ada/direncanakan di vault.
  - **Zona aman mobile:** pemain berjalan di Lobby, jadi **kiri bawah = thumbstick** dan **kanan bawah = tombol lompat**; pojok kiri atas dipakai top bar Roblox. Tidak ada tombol HUD di zona itu.
  - **Layout ringkas HP *(AI)*:** di layar dengan sisi terpendek < 500 px, `LeftMenu` naik ke pojok kiri atas dan `LogbookButton` pindah ke kanan `Shop`, karena empat tombol vertikal menabrak thumbstick. Posisinya diatur lewat Attribute `CompactPosition` / `CompactAnchorPoint` di Studio.
  - **Tengah layar 100% bebas.** Banyak fitur juga bisa dicapai dengan berjalan ke lokasinya (Dock, meja peta, papan Shop/Classes), jadi HUD dibuat ramping.
  - **Kiri atas (di bawah top bar Roblox):** `LogbookButton` (ikon buku) → popover **Captain's Log** berisi `Profile & Stats`, `Redeem Codes`, `Settings`, `Updates` *(AI)*, `How to Play` *(AI)*. Isi menu bisa ditambah nanti (arahan user: "menu lain yang cocok"). Tidak ada tombol Profile terpisah.
  - **Kiri tengah (`LeftMenu`):** `Shop`, `Classes`, `Inventory`. **Inventory** = tempat mengecek semua **komponen kapal** dan **Ship Crew AI** yang dimiliki (menggantikan tombol Ship).
  - **Kanan tengah (`RightMenu`):** `QuestTracker` — kartu quest yang sedang dilacak (judul, progress bar, hadiah); ketuk = modal Quests. Di bawahnya `InviteButton` versi ringkas.
  - **Kanan atas:** `CurrencyHud` (Pearl & Black Pearl) + `BuyButton` (beli Black Pearl via Robux).
  - **Bawah tengah:** CTA **`PLAY`** besar (gulungan perkamen).
  - **Shortcut Navigasi Cepat (`Teleport to Ship` & `Teleport to Hub`):** Tombol UI ringkas untuk berpindah instan ke plot kapal sendiri di Fishbone Dock (**`My Ship`**) atau kembali ke area utama Crew Hall & Outpost Plaza (**`Main Hub`**), ramah jempol mobile dan tetap menjaga tengah layar bebas *(AI: diletakkan mengapit atau di dekat `BottomBar` / di bawah `RightMenu`, otomatis disembunyikan saat pemain sedang dalam status `Staging` di kapal host)*.
  - **Belum ditampilkan** (sistemnya belum didesain): Awards/Achievements, Pass.
- **Gaya Material UI (Style C):** Perkamen krem bertepi aus/lukisan tangan, kuningan, kayu madu, segel lilin merah, teks merah marun. Bentuk bingkai jelas (medallion porthole, plakat, gulungan) namun autentik tidak terlalu rapi. Ikon ilustrasi 3D ber-outline tebal; teks tetap `TextLabel` + `UIStroke`.
- **Pola Layar & Modal:**
  - **Modal Umum (Daily Rewards, Quests, Play Menu):** Latar belakang 3D di-*blur* (`BlurEffect`), 1 bingkai terpusat, perbedaan status sangat kontras (`Claimed` redup, `Ready/Active` glow emas + CTA kontras, `Locked` ikon gembok).
  - **Quests / Daftar Tugas:** Gunakan pola **Master-Detail** (tab kategori di luar sisi kiri, daftar ringkas + progress bar di kolom kiri, detail & reward di kolom kanan).
  - **Shop, Class & Ship Customization:** Gunakan pola **3D Stage Preview** — objek 3D (karakter/kapal/komponen) tampil lega di tengah panggung, sedangkan tab atas, panel detail kanan, daftar skin/syarat kiri, dan carousel bawah mengapung rapi di tepi layar.
  - **Panel Shop, Classes & Inventory Lobby (keputusan user 2026-12-18, wireframe `code/assets/ui/wireframes/Lobby_Panels_v2.html`, mockup Style C [Figma `Lobby Panels`](https://www.figma.com/design/538ifnmSWwhhIdUK1WwvY6)):**
    - **Satu Shop bertab** (`Ship`, `Mystic`, `Premium`). Tombol HUD membuka tab terakhir; post Shipwright/Mystic/Black Market langsung membuka tab miliknya.
    - **Tab Ship:** pemain baru otomatis punya Starter Hull, Helm, Sail, dan 2 Cannon. Setelah itu semua komponen dibeli **satuan**, tanpa paket kapal. "Upgrade" = membeli komponen yang lebih kuat. Skin untuk Transmog juga dijual di sini.
    - **Tab Mystic:** buff permanen (**max level berbeda per buff**) dan **satu-satunya tempat Gacha Reroll**. Reroll berlaku **per buah**: buah dengan stat sama ditumpuk, hasil reroll yang berbeda jadi baris sendiri (juga di Inventory).
    - **Black Pearl tidak dijual di tab Premium.** Modal paket Black Pearl hanya terbuka lewat tombol `+` di `CurrencyHud`, atau setelah pemain setuju di pertanyaan singkat saat Black Pearl kurang.
    - **Classes:** class dibeli dan dipakai di layar Classes. Class boleh punya outfit pengenal, wajib ada toggle on/off (*(AI)* satu pengaturan untuk semua class, tersimpan di profil).
    - **Inventory:** tempat memasang komponen, **Transmog**, dan **Ship Nameplate** (pindah dari Shipwright). Hull dengan slot lebih sedikit melepas part yang tidak muat, dengan peringatan dulu. Tombol Customize Ship saat Staging membuka layar yang sama.
    - **Staging:** part yang ditawarkan kru hanya dipinjam **satu sesi**. *(AI)* Perubahan host di Staging juga hanya satu sesi; perubahan permanen dibuat di Inventory di luar Staging.
    - **Ditunda:** semua UI Crew AI (tab Crew, Recruiter, slot kru). Sudah diputuskan: urutan kru cadangan untuk kursi pemain kosong diatur pemain.
  - **Loading Screen:** Ilustrasi atmosferik layar penuh, logo di pojok atas, serta 1 tip singkat + progress bar tipis di pojok bawah (tanpa dinding teks).
- **3D Lobby yang Menarik (Diegetik — Crew Hall, Outpost Plaza & Fishbone Dock):**
  - Lobby disusun dalam **3 tingkat ketinggian (*Intentional Sightline*)**: **Crew Hall (atas, Spawn Hub)** → **Outpost Plaza (tengah: Tenda Tematik, Hall of Fame, Training Dummy)** → **Fishbone Dock 16 Plot (bawah: 2 dermaga × 4 plot × 2 sisi)** ([[Core_Loop_and_Progression]], [[Ref_Lobby_Hub_and_Fishbone_Dock]]).
  - **Pemetaan Stasiun Fisik ↔ UI (World-to-UI):** Fitur inti bisa diakses lewat tombol HUD **atau** berinteraksi langsung (`ProximityPrompt`) di stasiun fisiknya dengan animasi `HudMotion` yang 100% sama:
    - **Crew Hall:** Meja Rekrutmen (Recruiter NPC) → Recruit & Manage Ship Crew AI (`Shop`, stok high-tier bergilir: [[Entities_and_AI]]); Papan Pengumuman di pintu keluar (dengan indikator tanda seru kuning mencolok saat ada klaim) → Daily Quest (membuka modal `Quests` yang sama dengan klik HUD `QuestTracker`); Meja Peta tengah (`HostMapTable`) → Form Up Crew / Room Code / Quickjoin (`PlayMenu`).
    - **Outpost Plaza & Pangkal Dock (3 Tenda Tematik):** Tenda Shipwright → Beli Kapal, Upgrade Komponen, Transmog & Ship Nameplate (`Shop`); Tenda Mystic (ungu/biru + bola kristal) → Permanent Buff & Gacha Reroll Stats; Tenda Black Market (emas) → Premium Shop (Robux).
  - **Ikon Navigasi Diegetik & World Markers:** Papan penunjuk arah 3D + indikator ikon kontekstual yang ringan (`BillboardGui` dengan jarak tampil terukur untuk penanda lokasi kapal sendiri `My Ship`, nama tenda saat didekati, dan tanda seru kuning `!` pada Papan Daily Quest).
- **Standar Animasi & Motion UI (`Shared/Ui/HudMotion` + `Config.Ui`):** *(Sudah diimplementasi: retraction 4 arah, blur & dim, modal tilt-settle & swap tanpa tumpuk, sub-panel `MotionEdge`, popover, stagger, hover/tooltip, `scrollTo`, `crossFade`, `pop`/`countTo` mata uang, `screenTransition` untuk 3D Stage)*
  - **Snappy & Konsisten:** Durasi pendek (`0.15–0.30s`), arah gerak mengikuti tepi asal elemen, menggunakan `TweenService` (`Quint`/`Quad`/`Back.Out` halus untuk nuansa bajak laut yang hidup).
  - **4-Way HUD Retraction:** Membuka modal besar menggeser 4 container HUD (Kiri, Kanan, Kanan Atas, Bawah Tengah) keluar layar secara serentak, lalu meluncur masuk kembali saat modal ditutup.
  - **Fokus Berlapis:** Modal memakai *dim overlay* + `Lighting.BlurEffect` + *Two-Step Reveal* (bingkai dulu, lalu konten/*staggered list*).
  - **3D Stage Camera Transition:** Layar penuh seperti `Classes` & `Shipyard/Transmog` memakai *full-screen transition overlay* (`IgnoreGuiInset = true`) untuk menyembunyikan perpindahan `Camera.CFrame`, diikuti *Directional Edge Slide-In*, *Carousel Elevation*, dan *Panel Cross-Fade*.
  - **Konsistensi World-to-UI & Optimasi Mobile:** Interaksi zona fisik Lobby memicu animasi 100% sama dengan tombol HUD; wajib batalkan tween aktif (`tween:Cancel()`) saat klik cepat, dan hindari *nested* `CanvasGroup` demi memori mobile.

## 1. Resource, Inventory (Bag), Hotbar & Storage
- **6 Resource Utama (Terbatas & Respawn) — keputusan user 2026-12-13, ditambah 2026-12-22:** *(Arrow & Iron Jaw Trap masih `Planned`)*
  - **Food:** Memulihkan HP pemain (atau force-feed teman). Cukup satu angka `Food`; bentuknya di dunia boleh beragam (pisang, mangga, kelapa). Tanpa sistem lapar. HP tidak pulih sendiri, supaya Food berguna *(AI)*.
  - **Wood:** Memperbaiki lubang kapal, Fort, & struktur (juga dipakai Repair AI).
  - **Cannonball:** Amunisi meriam kapal & Fort.
  - **Bullet:** Amunisi senjata api genggam. **Terpisah** dari Cannonball dan **tidak boleh unlimited**; diperlakukan sama seperti resource lain.
  - **Arrow** (keputusan user 2026-12-22): Amunisi busur dan crossbow. Aturannya sama dengan Bullet. *(AI)* Isi 1 stack: Backpack 24, stok kapal 100.
  - **Iron Jaw Trap** (keputusan user 2026-12-22): Jebakan untuk pertahanan, terutama Fortress. Didapat dari barrel, **maksimal 10 per stack**.
    - **Sekali pakai:** hilang setelah menjepit satu musuh. Bisa dipasang di **semua daratan** (Fortress & pulau), tidak di dek kapal.
    - *(AI)* Dipasang dari Backpack dengan mengetuk slotnya, dan hanya menjepit musuh. Jumlah yang terpasang bersamaan dibatasi demi HP; batas, lama jepit, dan damage ditentukan saat dibuat.
- **Panel item ala *Sea of Thieves* (keputusan user 2026-12-13):**
  - Backpack, container, barrel kapal, dan memberi item ke teman memakai **bentuk panel yang sama**: kiri = sumber, kanan = Backpack. Banyak slot kosong yang bisa **digulir**.
  - Slot baru terisi (ikon + `jumlah/max`) setelah itemnya didapat. **Jenis resource tidak pernah dibocorkan** ke pemain lewat slot kosong, teks error, atau daftar; jumlah slot tidak mengikuti jumlah jenis resource.
  - Ketuk slot = pindahkan sebanyak yang muat; tombol **Take All** / **Store All** untuk cepat.
  - *(AI)* Backpack dibuka lewat tombol di ujung Hotbar (`Q`). Saat dibuka di dekat teman kru, sisi kiri menampilkan Backpack teman itu untuk **memberi** (tidak bisa mengambil). Tanpa sumber, mengetuk Food = makan.
- **Backpack (Raw Materials):**
  - Diambil dari container (*barrel*, *crate*, pohon buah *(AI)*). Tidak di-equip langsung — digunakan lewat interaksi kontekstual (repair lubang, isi meriam, makan).
  - *(AI)* 20 slot, maksimal **1 stack per jenis resource** (`Config.Resources.Bag`). Isi 1 stack: Wood 10, Food 5, Cannonball 10, Bullet 24.
  - **Kapasitas Dinamis per Class:** pengali isi stack lewat `BagCapacityMultiplier` di `ClassesConfig` (contoh: *Repairman* membawa lebih banyak Wood).
- **Penyimpanan Kapal & Fort — satu stok bersama (keputusan user 2026-12-13):**
  - Semua barrel di kapal membuka **stok kru yang sama**; isi tiap barrel tidak diatur satu per satu.
  - Isi per stack lebih besar daripada Backpack (*(AI)* Wood 50, Food 30, Cannonball 50, Bullet 100). **1 stack penuh → lanjut ke slot kosong berikutnya.** Jumlah slot mengikuti **Hull** (`StorageSlots` di `ShipsConfig`, [[Ship_and_Fortress]]).
  - Fort Barrels memakai aturan yang sama dengan slot jauh lebih banyak.
- **Hotbar (Tools):**
  - Letaknya klasik di **tengah bawah layar** (keputusan user 2026-12-13).
  - **Slot tetap terbatas** (keputusan user 2026-12-13; jumlah awal 4 *(AI)*, `Config.Tools.HotbarSlots`). Khusus senjata, shovel, compass, key item quest. **Tidak bisa** disimpan di storage kapal.
  - **Tool bawaan:** setiap pemain selalu punya **Cutlass Tier 1** (senjata) dan **Shovel Tier 1** (utility, hanya menggali, **tidak bisa menyerang**) — keputusan user 2026-12-22, menggantikan Shovel sebagai senjata jarak dekat. Tool bawaan tidak jatuh saat mati *(AI)*.
  - *(AI)* Tool yang ditemukan menggantikan tool **yang sama** dengan tier lebih rendah di slotnya; tool sama yang setara atau lebih rendah ditolak. Senjata berbeda memakai slot sendiri.
  - **Membuang tool (user 2026-12-29):** seret ikonnya keluar dari Hotbar lalu lepas; tool jatuh di depan pemain dan bisa diambil kru. *(AI)* Tool bawaan tidak bisa dibuang, dan di laut ditolak. PC: tahan `Left Alt` atau buka Backpack untuk mendapat kursor.
  - Jika Hotbar penuh: harus drop salah satu tool atau tinggalkan tool baru *(opsional Paid Courier ditunda dulu untuk pasca-MVP)*.
  - **Tool dari Starter Bundle (Robux):** Diperlakukan **sama persis** dengan tool lainnya (tetap jatuh saat mati); bedanya hanya langsung dimiliki saat spawn.
  - **Level Tools:** tiap tool punya Tier 1–4 dengan warna dan +N (bagian 1.1). Tier yang ditemukan mengikuti **urutan pulau yang dikunjungi**, bukan layer ([[Map_and_Exploration]] bagian 4.2), dan bisa dinaikkan di Blacksmith.
- **Paid Courier** *(Deferred / Diabaikan dulu untuk MVP — nama final TBD)*: Jasa mengirim tool dari Hotbar langsung kembali ke Fortress tanpa membuangnya; tarif **Gold** dihitung berdasarkan value tool tersebut.

### 1.1 Tier & Upgrade Tool (keputusan user 2026-12-22)
> Menggantikan aturan 3 tier (2026-12-15), yang membuat semua pedang terasa sama sampai skill-nya terbuka di Tier 3. **Status:** tier, warna, +N, dan skill sudah jalan di Main Game; upgrade di Blacksmith masih `Planned`.

| Tier | Warna | Contoh `Greatsword` (tier dasar 1) | Contoh `Moonlight Sword` (tier dasar 3) |
| :---: | :--- | :--- | :--- |
| 1 | Putih | Greatsword | - |
| 2 | Biru | Greatsword +1 | - |
| 3 | Ungu | Greatsword +2 | Moonlight Sword |
| 4 | Emas | Greatsword +3 | Moonlight Sword +1 |

*(Kedua nama hanya contoh, belum masuk daftar konten.)*
- **Tema bebas sejak awal (keputusan user 2026-12-22):** tool boleh bertema fantasi di semua mode, tanpa syarat `UnlockedLateGame` ([[Core_Loop_and_Progression]] bagian 5).
  - **Bentuk tetap cocok di dunia bajak laut** (contoh: pedang terkutuk, pistol badai, tongkat dukun laut); yang fantasi adalah kekuatan dan efeknya. Tanpa senjata sci-fi atau modern.
  - **Tidak otomatis lebih kuat:** tool fantasi memakai tier dan aturan damage yang sama dengan tool pirate.
  - Tool pirate biasa (Shovel, Cutlass, Flintlock) tetap ada.
- **Warna = kekuatan, +N = jumlah upgrade.** Warna lebih menonjol daripada +N di Hotbar, papan nama di pulau, dan pesan.
- **Tier dasar:** tiap tool punya tier dasar dan tidak pernah muncul di bawahnya, tapi bisa ditemukan sebagai versi +N.
- **Tier 4 (emas) hanya dari upgrade**, tidak pernah ditemukan.
- **Satu nama & satu model per tool.** Tier dibedakan warna/kilau.
- **Damage per detik kurang lebih setara di tier yang sama.** Senjata langka unggul di skill unik dan hemat upgrade, bukan di angka.
- **Serangan biasa tiap senjata juga harus beda** (kecepatan, jangkauan, lebar, atau satu sifat kecil), karena skill punya cooldown.
- **Active Skill ada sejak senjata didapat**, dan damage-nya ikut naik bersama tier. Shovel tanpa skill; Cutlass bawaan sudah membawa Slash Dash.
  - *(AI)* Hanya bisa dipakai selama tool itu dipegang, dibatasi cooldown, dan tombolnya terpisah dari Active Skill Class. Di HP tombolnya muncul di samping tombol serang hanya bila tool-nya punya skill.
- **Stack skill (keputusan user 2026-12-22):** skill tertentu bisa menyimpan 2 pemakaian. Bila cooldown selesai dan skill belum dipakai, cooldown berikutnya langsung berjalan untuk stack kedua. Dengan 2 stack, skill bisa dipakai dua kali berturut-turut.
- **Skill tidak memakan peluru (keputusan user 2026-12-22)**, kecuali ditulis lain di [[Ship_Components_and_Tools]] 6.2 (Volley Gun).
- **Utility tanpa fungsi dasar (keputusan user 2026-12-22):** menekan tombol serang langsung memakai Active Skill. Shovel juga utility, tapi tanpa skill: tombolnya langsung menggali.
- **Mastery (Tier 4):** satu bonus per senjata yang mengubah cara skill dipakai, bukan sekadar angka. Isinya dipilih user per senjata ([[Ship_Components_and_Tools]] 6.1).
- **Upgrade:** naik satu tier setiap kali di **Blacksmith** ([[Ship_and_Fortress]] bagian 5.1) dengan **Upgrade Material + Gold**.
- **Upgrade Material** (nama in-game `Iron Ingot` *(AI)*): **satu jenis untuk semua tool**. Perilakunya sama seperti resource lain: masuk Backpack, bisa ditumpuk, dan disimpan di stok kapal/Fort.
  - *(AI)* Isi 1 stack: Backpack 5, stok kapal 20. Sumber: container pulau (jarang), jatuhan musuh, dan makin sering di tahap pulau akhir. Tidak dijual Merchant, supaya penjelajahan tetap berarti.
  - Jumlah per pulau diatur supaya tiap pemain realistis punya satu senjata emas sebelum Final Siege, juga di Easy yang hanya 9 pulau. Hitung lagi saat Blacksmith dibuat.
- **Biaya awal:** T1 → T2 = 2 material + 100 Gold; T2 → T3 = 3 + 175; T3 → T4 = 5 + 300 (total 10 material + 575 Gold). *(AI)* Dibayar pemilik tool, karena Gold terpisah per pemain. Material boleh diambil dari Backpack dan stok kapal yang bersandar di dekat Blacksmith.
- *(AI)* Tool hasil upgrade mengikuti aturan yang sama dengan tool temuan bertier sama, termasuk jatuh saat mati. Tool bawaan (Cutlass, Shovel) boleh di-upgrade; bila jatuh, pemain tetap punya versi Tier 1-nya.
- *(AI)* Tool temuan yang tier-nya sama atau lebih rendah bisa dilebur menjadi 1 Upgrade Material, jadi tidak ada temuan yang sia-sia.

- **Layout HUD Main Game (keputusan user 2026-12-18, tema Style C):** HP pemain kiri bawah, Hotbar tengah bawah + kapasitas Bag, tombol buka Bag kanan bawah. Tengah layar tetap lega. *(AI)* Di HP, HP pemain naik di atas area thumbstick dan tombol Bag di atas tombol lompat.

  - **Keputusan user 2026-12-28:** minimap + HP kapal di **kanan atas** (kiri atas dipakai chat Roblox; daftar pemain bawaan dimatikan di Main Game), dan Captain's Wheel berbentuk **lingkaran penuh**, bukan setengah. Sketsa: `code/assets/ui/wireframes/Main_Game_HUD_v2.html` (disetujui user). Gambar final Style C: [Figma `Main Game HUD`](https://www.figma.com/design/538ifnmSWwhhIdUK1WwvY6?node-id=23-465), 12 layar PC + 5 layar HP, disetujui user & **terpasang di `StarterGui` Main Game (2026-12-28)**. Ikon: `code/assets/ui/hud/` (dirender `code/assets/ui/renders/render_hud_icons.py`).

- **HUD pelayaran (keputusan user 2026-12-13):**
  - Satu bar kecil di tengah atas: jumlah kru di kapal + kecepatan kapal. Nama mode (`Voyage: Easy`) tidak ditampilkan.
  - HP kapal dipisah: **ikon kapal bulat dengan cincin HP** di samping minimap. Cincin dibagi garis pembatas tiap **300 HP** (`Config.GameHud.ShipHealth`), jadi kapal yang lebih tebal terlihat punya lebih banyak sektor. Tulisan kecil di bawahnya hanya muncul saat perlu: `Leaks: N` atau `Recovering` *(AI)*.

- **Mode Aktivitas (keputusan user 2026-12-13, greybox):** saat melakukan satu kegiatan kapal, semua UI, tombol, dan prompt lain dimatikan supaya tidak ada yang terpencet. Server juga menolak aksi tas/tool dari pemain yang sedang duduk.
  - **Selalu terlihat:** HP pemain, HP kapal, dan notifikasi penting.
  - **Kemudi:** ditambah bar kecepatan, minimap, dan map. **Meriam:** hanya HUD meriam. **Tambal & dorong kapal:** berlaku hanya selama tombolnya ditahan.
  - Kegiatan baru cukup 1 entri di `Config.GameHud.Activity.List`.
- **Captain's Wheel (user 2026-12-27, greybox):** roda perintah kapal di atas Hotbar, rincian di [[Ship_and_Fortress]] 7. Tetap terlihat saat di kemudi.

## 2. Incapacitate, Mati & Action Menu Kru
- **Alur Tumbang:**
  1. **Incapacitate (30 detik):** Bisa di-revive pemain lain, langsung bangkit Full HP dengan **10 Robux** (belum dibuat), atau pilih **Give Up & Die**.
  2. **Mati (40 detik respawn):** Setelah timer habis, respawn di atas kapal.
  - **Greybox (2026-12-13):** saat tumbang, pemain lepas dari kemudi/meriam, Treasure yang dibawa jatuh di tempat, dan musuh mengabaikannya. Teman menahan `H` di dekatnya; penanda nama + sisa waktu terlihat dari jauh. Angka di `LifeConfig`.
  - *(AI)* Pemain tumbang bisa merayap pelan ke arah teman. Revive butuh 4 detik, bangkit dengan 50% HP, lalu kebal 2 detik. Bila timer habis saat teman sedang menolong, pemain tidak mati sampai pertolongan itu selesai. `Give Up` harus ditekan dua kali supaya tidak salah pencet.
- **Aturan Drop saat Mati / Leave:**
  - **Tools di Hotbar:** Dijatuhkan ke tanah.
  - **Raw Resource di Bag:** Otomatis dikembalikan ke **Barrel Kapal** (berlaku juga jika pemain keluar sesi).
- **Action Menu (Klik/Tap Teman Kru atau Ship Crew AI):**
  - `Give Item`: Memberikan resource atau tools ke mereka (*one-way*, tidak bisa mengambil dari mereka).
  - `Heal`: *Force-feed* makanan untuk menyembuhkan mereka.
  - `Give Gold` (ide user 2026-12-13, nama tombol *(AI)*): Mengirim Gold milik sendiri ke pemain lain. Hanya untuk pemain, tidak untuk Ship Crew AI *(AI)*. Jumlah dan saldo divalidasi server. Sementara (greybox) tombolnya ada di panel Backpack saat dibuka di dekat teman.
  - **Khusus Ship Crew AI (keputusan user 2026-12-18):** perintah `Follow`, `Guard Ship`, `Loot`, `Return`, plus tombol HUD `All Aboard`; lalu `Open Bag` (tas AI, bisa mengambil **dan** menaruh) dan `Feed` (revisi user 2026-12-18). Aturan lengkap di [[Entities_and_AI]] 1.1. *(AI)* Di HP, menu muncul melingkar di sekitar AI yang di-tap, dengan tombol besar; perintah aktif disorot.

## 3. Tutorial On-the-Go & Global Timer UI
- **Tutorial Mandatory Non-Locking:**
  - Tidak mengunci pemain dari aktivitas lain atau langsung main bareng teman.
  - **Kontekstual (On-the-Go):** Misi muncul hanya saat relevan (misal tutorial meriam baru muncul saat ada musuh).
  - **Anti-Bug Auto-Hide:** Jika momen aksi terlewat (misal kapal keburu tenggelam sebelum repair), sembunyikan dulu tutorialnya.
  - **Interaktif & Ringkas:** Pakai indikator dunia nyata (tanda panah/highlight, bukan sekadar papan teks) + panel daftar tutorial selesai/belum. Cukup cover basic agar sisanya dieksplorasi sendiri.
- **Global Timer & Final Siege HUD:**
  - Menampilkan sisa waktu menuju Final Siege. Durasi per mode: [[World_and_Enemies]] bagian 1.
  - Tombol voting **`Summon Siege`** *(AI: nama)* muncul setelah Beacon Final Island menyala, untuk memanggil Final Siege tanpa menunggu timer (keputusan user 2026-12-18, menggantikan Skip Time).
  - *(AI)* Voting: mulai bila satu anggota menekan, lolos bila lebih dari separuh kru online setuju dalam 20 detik; setelah lolos ada hitung mundur 10 detik supaya kru sempat bersiap di Fortress. Gagal = tombol bisa dipakai lagi setelah 60 detik.
  - *(AI)* Setelah Beacon Final Island menyala, tampilkan `Boss Weakened` di dekat timer sampai Final Siege dimulai.
  - Saat Final Siege aktif: tampilkan indikator sisa musuh + highlight posisi musuh.

## 4. Quickjoin, SOS Beacon & Anti-Exploit Leave
- **Join via Code & Quickjoin:** Pemain bisa masuk sesi berjalan pakai kode unik atau lewat **Quickjoin** (mencari host Public atau **SOS Beacon** yang ditembakkan host saat ada kru keluar).
- **Pro-Rata Quickjoin (Silent):** Pemain yang masuk di tengah sesi (misal saat Layer 3) tidak mendapat reward penuh untuk progres sebelum ia bergabung (**tidak perlu** ditampilkan notifikasi pemotongan).
- **Improper Leave / Disconnect (Anti-Exploit):**
  - Pemain yang DC diberi opsi *rejoin* ke sesi yang sama.
  - Jika menolak atau sesi sudah penuh: tetap berhak atas reward parsial sesuai progres sebelum leave, namun:
    1. **Ditahan hingga sesi resmi berakhir** (mencegah exploit join–leave berulang untuk duplikasi reward).
    2. Dikenakan **potongan penalti leaver** (ditampilkan jelas agar pemain tahu rewardnya dipotong).
    3. Tetap menampilkan layar ringkasan hasil akhir (apa yang ia lewatkan -> memicu FOMO).

## 5. Scoring, Lobby Stats & Developer Analytics
- **End-of-Match Scoreboard (In-Game & MVP):**
  - Cannon Damage | Jumlah Mati | Jumlah Musuh Dibunuh | Perbaikan | Nilai Treasure | Revives Done | Healing ke Tim | Skor Rating.
- **Statistik Lobby:**
  - **Tampil di Plot Kapal:** Jumlah menang/mode, total match/mode, current winstreak/mode, total damage ke musuh, total damage ke kapal musuh, total musuh dibunuh, total perbaikan, total playtime (jam).
    - *Implementasi (2026-12-11):* profil skema v2 `Stats.Modes[Mode] = { Played, Won, WinStreak, BestWinStreak, LoseStreak }` dan `Stats.Totals = { EnemyDamage, ShipDamage, EnemiesKilled, Repairs, PlaytimeSeconds }`. Main Game kelak memanggil `PlayerDataService:RecordMatchResult(player, mode, won)` dan `IncrementStat(player, name, amount)`.
    - *(AI)* Playtime dihitung otomatis dari total waktu online di **semua Place** (Lobby + Main Game), dicatat setiap autosave & saat keluar.
  - **Tampil di Nametag & Hall of Fame (Global Leaderboard Plaza):** Longest winstreak per mode (`BestWinStreak`). Di tengah Outpost Plaza berdiri monumen/papan besar **Hall of Fame** yang menampilkan daftar global Top Longest Winstreak per mode (`OrderedDataStore`) beserta **3 patung avatar pemain peringkat teratas** (`CreateHumanoidModelFromUserIdAsync` dengan cache periodik hemat kuota *(AI)*).
  - **Disembunyikan (Internal):** Current losestreak per mode.
- **Developer Analytics (Roblox `AnalyticsService` / Funnel Events):**
  - Layer Progression Rate (deteksi *difficulty spike*), Session End Reason (kalibrasi durasi sesi), Item Lobby Upgrade Terpopuler, Death Cause, Win Rate per Class, Win Rate per Komponen Kapal, Item Robux Terlaris.

## 6. Algoritma Balancing Inti
> Status, rumus, dan saran tiap algoritma: [[Dynamic_Algorithms]].

| Algoritma                    | Aturan Utama                                                                                                                                                                                                |
| :--------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Resource Drop**            | Isi drop (container / musuh) dihitung dari tingkat kesulitan, stok resource pemain saat ini, dan Game Mode.                                                                                                 |
| **Friendship Buff**          | Bonus buff in-game untuk setiap teman Roblox dalam sesi; makin banyak makin besar dengan *diminishing return*.                                                                                              |
| **Island Tool Spawns**       | Setiap pulau punya beberapa *fixed spawn spots*; jumlah tool diundi berbobot lalu dibagi acak ke titik, sisanya **zonk**. Treasure Map memakai titik yang sama. Detail: [[Map_and_Exploration]] bagian 4.1. |
| **Dynamic Difficulty (DDA)** | Penyesuaian halus saat kapal/Fort hampir hancur atau tim terlalu OP. Tidak boleh terasa kentara & wajib punya **batas maksimal ketat** (misal nerf maks `10%`).                                             |
| **Multiplayer Scaling** | Dynamic difficulty menurut jumlah pemain (keputusan user 2026-12-14). Makin banyak pemain: peluang drop tool naik **linear**, **tier** Treasure naik (jumlahnya tetap), resource naik **sedikit** karena dipakai bersama, dan ambang Aggressive Wave ikut naik. Tool tier tinggi mengikuti urutan pulau yang dikunjungi ([[Map_and_Exploration]] 4.2, keputusan user 2026-12-15). Frekuensi spawn & HP musuh hanya berubah minimal. |
| **Pengatur Tempo** | Setelah pertempuran berat, musuh Roaming mereda sebentar supaya kru sempat menambal dan looting. |
| **Anti-sial Tool** | Makin lama kru tidak menemukan tool bagus, makin besar peluangnya di pulau berikutnya. |
| **Bantuan Sesi Pertama** | Kru pemula mendapat pulau awal yang lebih ramah dan pasti berisi satu tool. |
| **Pemilih Daily Quest** | Quest harian mengikuti mode yang sudah terbuka dan kebiasaan main. |
| **Deteksi AFK** | Pemain yang diam lama tidak mendapat hadiah progres dan tidak dihitung saat menentukan kekuatan musuh. |
