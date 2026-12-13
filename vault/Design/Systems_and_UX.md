# Systems, UX, Scoring & Balancing Algorithms

> [!NOTE]
> **Status:** Planned (Blueprint — Belum Ada Implementasi di `code/src/`)  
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
- **3 Resource Utama (Terbatas & Respawn):**
  - **Makanan:** Memulihkan HP pemain (atau force-feed teman).
  - **Kayu:** Memperbaiki lubang kapal, Fort, & struktur (juga dipakai Repair AI).
  - **Amunisi:** Peluru flintlock (senjata genggam) & cannonball (meriam kapal/Fort).
- **Bag (Raw Materials):**
  - Diambil dari container (*barrel*, *box*, *bag*). Tidak di-equip langsung — digunakan lewat interaksi kontekstual (repair lubang, isi meriam, makan).
  - **Max Stack Cap per Item:** Contoh `Wood: 5`, `Food: 10`, `Ammo: 12`. Jika penuh, pemain tidak bisa mengambil lagi meski masih ada slot kosong di Bag.
  - **Kapasitas Dinamis per Class:** Dipengaruhi Class pemain (contoh: *Repairman* membawa lebih banyak Wood). Disiapkan lewat `BagCapacityMultiplier` per class di `ClassesConfig` *(AI)*.
- **Ship Barrels (Universal) & Fort Barrels:**
  - **Universal Ship Barrel:** Setiap barrel di kapal bersifat **universal** — satu barrel dapat menampung **semua jenis raw resource** (Makanan, Kayu, dan Amunisi) sekaligus di dalamnya, tidak dipisah per jenis resource. Jumlah barrel di kapal mengikuti slot pada komponen **Hull** ([[Ship_and_Fortress]]).
  - **Kapasitas Stack:** Kapasitas stack di Ship & Fort Barrels jauh lebih besar daripada Bag pemain; jika satu stack penuh, otomatis memakai slot kosong berikutnya.
- **Hotbar (Tools):**
  - Khusus senjata, compass, map, key item quest. **Tidak bisa** disimpan di storage kapal.
  - Jika Hotbar penuh: harus drop salah satu tool atau tinggalkan tool baru *(opsional Paid Courier ditunda dulu untuk pasca-MVP)*.
  - **Tool dari Starter Bundle (Robux):** Diperlakukan **sama persis** dengan tool lainnya (tetap jatuh saat mati); bedanya hanya langsung dimiliki saat spawn.
  - **Level Tools:** Mengikuti area penemuan (layer akhir lebih sering drop tools level tinggi).
- **Paid Courier** *(Deferred / Diabaikan dulu untuk MVP — nama final TBD)*: Jasa mengirim tool dari Hotbar langsung kembali ke Fortress tanpa membuangnya; tarif **Gold** dihitung berdasarkan value tool tersebut.

## 2. Incapacitate, Mati & Action Menu Kru
- **Alur Tumbang:**
  1. **Incapacitate (30 detik):** Bisa di-revive pemain lain, langsung bangkit Full HP dengan **10 Robux**, atau pilih **Give Up & Die**.
  2. **Mati (40 detik respawn):** Setelah timer habis, respawn di atas kapal.
- **Aturan Drop saat Mati / Leave:**
  - **Tools di Hotbar:** Dijatuhkan ke tanah.
  - **Raw Resource di Bag:** Otomatis dikembalikan ke **Barrel Kapal** (berlaku juga jika pemain keluar sesi).
- **Action Menu (Klik/Tap Teman Kru atau Ship Crew AI):**
  - `Give Item`: Memberikan resource atau tools ke mereka (*one-way*, tidak bisa mengambil dari mereka).
  - `Heal`: *Force-feed* makanan untuk menyembuhkan mereka.

## 3. Tutorial On-the-Go & Global Timer UI
- **Tutorial Mandatory Non-Locking:**
  - Tidak mengunci pemain dari aktivitas lain atau langsung main bareng teman.
  - **Kontekstual (On-the-Go):** Misi muncul hanya saat relevan (misal tutorial meriam baru muncul saat ada musuh).
  - **Anti-Bug Auto-Hide:** Jika momen aksi terlewat (misal kapal keburu tenggelam sebelum repair), sembunyikan dulu tutorialnya.
  - **Interaktif & Ringkas:** Pakai indikator dunia nyata (tanda panah/highlight, bukan sekadar papan teks) + panel daftar tutorial selesai/belum. Cukup cover basic agar sisanya dieksplorasi sendiri.
- **Global Timer & Final Siege HUD:**
  - Menampilkan sisa waktu menuju Final Siege.
  - Tombol **Voting Skip Time** muncul untuk mempercepat masuk ke Final Siege saat Final Island sudah ditaklukkan & Fort siap.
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
| Algoritma | Aturan Utama |
| :--- | :--- |
| **Resource Drop** | Isi drop (container / musuh) dihitung dari tingkat kesulitan, stok resource pemain saat ini, dan Game Mode. |
| **Friendship Buff** | Bonus buff in-game untuk setiap teman Roblox dalam sesi; makin banyak makin besar dengan *diminishing return*. |
| **Island Tool Spawns** | Setiap pulau punya beberapa *fixed spawn spots*; tiap titik roll acak antara **zonk** atau **tool acak**. |
| **Dynamic Difficulty (DDA)** | Penyesuaian halus saat kapal/Fort hampir hancur atau tim terlalu OP. Tidak boleh terasa kentara & wajib punya **batas maksimal ketat** (misal nerf maks `10%`). |
| **Multiplayer Scaling** | Skala perubahan **minimal** (karena tim kecil dibantu Ship Crew AI). **Hanya** memodifikasi: peluang drop tools tier tinggi (bukan frekuensi munculnya titik tools), frekuensi spawn musuh, dan HP musuh. |
