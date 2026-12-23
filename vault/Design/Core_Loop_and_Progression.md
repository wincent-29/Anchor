# Core Loop & Progression

> [!NOTE]
> **Status:** In Progress — Hosting/Crew Lobby + Pre-Departure Staging (`CrewService`, `PlotService`) & Player Data sudah ada di `code/src/`; bagian lain masih blueprint (cek [[Changelog]]).  
> Terkait: [[00_Start_Here]] | [[Map_and_Exploration]] | [[Ship_and_Fortress]] | [[Entities_and_AI]] | [[Systems_and_UX]] | [[Classes_and_Buffs]] | [[World_and_Enemies]]

## 1. Arsitektur 2-Place & Inspirasi
- **Inspirasi Utama:**
  - *99 Nights in the Forest*: `https://www.roblox.com/share?code=c4b6321115240f4b8d90f2bcdcf7c715&type=ExperienceDetails&stamp=1796542069222`
  - *Dead Rails*: `https://www.roblox.com/share?code=5b0932d94db3e545b9bbdd25b28d0eab&type=ExperienceDetails&stamp=1796542104946`
- **Place 1 — Lobby Server:**
  - Kapasitas: **16 pemain (16 kapal/plot)** per server (`LobbyConfig.MaxPlayers`).
  - Aktivitas: Spawn di **Crew Hall** (rekrut [[Entities_and_AI|Ship Crew AI]], cek Daily Quest, form up crew/Quickjoin di Map Table), belanja & eksperimen di **Outpost Plaza** (Shipwright, Mystic Buff & Gacha Reroll, Black Market Premium Shop, Hall of Fame Global Leaderboard, Training Dummy), serta pamer plot kapal di **Fishbone Dock** ([[Ref_Lobby_Hub_and_Fishbone_Dock]]).
- **Place 2 — Main Game Server (Private):**
  - Kru diteleport dari Lobby ke private server khusus sesi mereka.
  - **Keamanan Sesi** *(AI — sudah diimplementasi 2026-12-11)*: saat Set Sail, Lobby menulis data sesi (mode, host, daftar UserId anggota) ke **MemoryStore** dengan key = `SessionId` (GUID yang sama dengan `TeleportOptions.ReservedServerId`). Main Game membaca sesi dari MemoryStore dan **hanya menerima pemain yang tercantum sebagai anggota**; TeleportData hanya membawa `SessionId` sebagai petunjuk sehingga manipulasi klien tidak berguna. Pemain tanpa sesi valid (atau yang masuk server publik Place 2) dikembalikan ke Lobby. Teleport yang gagal dicoba lagi ke sesi yang sama; anggota yang tertinggal kembali ke Staging dan bisa menyusul. Di Studio, Main Game yang dibuka langsung memakai sesi uji otomatis (mode `Easy`).

## 2. Tata Ruang Pulau Lobby, Crew Hall Hub, Outpost Plaza, Fishbone Dock & Matchmaking
- **Sightline (Garis Pandang) 3-Tingkat yang Disengaja:**
  - Ketinggian pulau disusun menurun bertahap dari **Crew Hall (atas)** → **Outpost Plaza & Tenda (tengah)** → **Fishbone Dock & Lautan (bawah)**.
  - Tujuannya agar dalam **5 detik pertama** sejak spawn, pemain baru langsung melihat tenda-tenda upgrade yang kontras di Plaza, monumen Hall of Fame, serta deretan kapal megah milik pemain veteran di dermaga bawah (acuan: [[Ref_Lobby_Hub_and_Fishbone_Dock]]).
- **Zona 1 — Crew Hall (Spawn Point & Hub Karakter/Kru/Misi, ala *Sea of Thieves*):**
  - Pemain pertama kali bangun/spawn di dalam Crew Hall (atau tepat di pintu depannya menghadap Plaza & Lautan). Semua aktivitas terkait karakter, kru, dan misi disatukan di sini:
    1. **Meja Rekrutmen (Recruiter NPC) → Recruit & Manage [[Entities_and_AI|Ship Crew AI]]:** `ui: shop`. Meja besar dengan buku daftar kru, pena bulu, dan stempel; dinding belakang berisi roda kemudi, panji, dan poster kru. **Tidak ada bar atau unsur alkohol** (keputusan user, agar game tetap boleh dimainkan anak-anak).
       - **Kru yang duduk di meja** (keputusan user) ada dua jenis: **tetap** (`FixedCrew1..6`, model dan tempatnya tidak pernah berubah) dan **bergilir** (`StockCrew1..3`, di meja berkarpet merah) yang menampilkan Crew AI high-tier yang sedang dijual. Untuk sekarang hanya **satu** yang tampil (`StockCrew1`, keputusan user 2026-12-18); dua kursi lainnya cadangan. Aturan stoknya di [[Entities_and_AI]].
    2. **Papan Pengumuman (Notice Board dekat pintu keluar) → Daily Quest:** Diletakkan tepat di jalur keluar Crew Hall dengan tanda seru kuning menyala (`ui: logbook`) agar pemain tidak lupa klaim Pearl atau Black Pearl setiap login (membuka modal `Quests` yang sama dengan klik HUD `QuestTracker`).
    3. **Meja Peta (`Map Table` di tengah ruangan) → Form Up Crew / Quickjoin:** Pemain berinteraksi di meja peta (`HostMapTable`, `ui: play`) untuk melihat room yang sedang hosting, memasukkan kode sesi, atau melakukan Quickjoin.
- **Zona 2 — Outpost Plaza (Halaman Tengah Antara Crew Hall & Dock):**
  - **3 Post Tematik (keputusan user: post permanen sisi terbuka yang agak besar, bukan tenda kain & bukan bangunan):** Masing-masing memiliki warna atap dan properti khas agar fungsinya langsung terbaca dari jauh:
    1. **Post Shipwright (di atas panggung `HarbourPlatform`, di antara dua dermaga)** `(ui: shop)`: Tempat membeli kapal baru, upgrade komponen (`Helm`, `Hull`, `Sail`, `Cannon`, `Figurehead`), sistem **Transmog** (mengganti tampilan visual komponen), dan mengganti nama kapal (**Ship Nameplate**). *Visual:* tumpukan kayu, meriam pajangan, dan miniatur kapal di atas meja.
    2. **Post Mystic / Fortune Teller (petak Plaza barat, dekat dermaga):** Khusus untuk **Permanent Buff Upgrade** pemain dan **Gacha Reroll Stats** menggunakan Black Pearl. *Visual:* tenda ungu/biru tua dengan lentera bercahaya dan bola kristal — memisahkan area reroll ke tenda mistis membuat momen gacha terasa lebih spesial dan memicu dopamin.
    3. **Post Black Market / Emporium (atap emas; petak Plaza timur, dekat dermaga):** Khusus untuk **Premium Shop** (bundling Robux / Starter Bundle, kapal & meriam premium, Black Pearl, Buff Premium, serta kosmetik eksklusif). *Visual:* tenda paling mencolok beraksen emas, peti harta karun terbuka, dan bendera mewah.
  - **Hall of Fame (Papan Leaderboard Global):** Monumen atau papan kayu besar di tengah Plaza untuk memajang **Top Longest Winstreak per Mode** beserta **3 patung avatar pemain peringkat teratas**.
  - **Area Uji Coba Mini (Training Dummy):** `1–2` boneka target di pinggir pantai dekat tenda Plaza agar pemain bisa langsung mengetes senjata atau **Active Skill** dari **Class High-Tier** baru mereka, atau sekadar memukul target sambil menunggu teman selesai kustomisasi kapal.
- **Zona 3 — Dermaga Tulang Ikan (*Fishbone Marina / Double-Sided Pier* — 16 Pemain):**
  - **Layout 2 Dock × 4 Plot × 2 Sisi (keputusan user 2026-12-13):** dua jalur kayu sejajar menjorok ke laut, masing-masing 4 cabang kiri + 4 cabang kanan = **16 plot**. Panjangnya sekitar separuh versi 1 dermaga yang dinilai terlalu panjang. Di antara keduanya ada **panggung pelabuhan tinggi** (crane + Shipwright) sebagai landmark dan titik pandang ke semua kapal.
  - **Ukuran awal *(AI)*:** jalur utama lebar `14`, lantai `Y = 4`; cabang `8 × 40`; jarak bersih antar-cabang `42`; sumbu dermaga di `X = ±75`; panjang ±`215`. **Semua bisa diubah user** lewat Attribute `ProceduralModel` ([[World_Art_Rules]] 6.3).
  - **Urutan Slip *(AI)*:** `SlipIndex 1..16` diisi per baris dari pangkal, sisi dalam (dekat panggung) lebih dulu: `1` = dermaga barat sisi dalam, `2` = timur sisi dalam, `3` = barat sisi luar, `4` = timur sisi luar, lalu baris berikutnya. Server sepi tetap terlihat ramai di dekat Plaza.
  - *Status: terpasang di Studio (2026-12-13).* Tombol **Sprint** sudah ada (`LB-20`, 2026-12-18): Shift / L3 / tombol HP, angka di `LobbyConfig.Sprint`.
  - **Shortcut Teleport UI:** Tersedia tombol UI cepat untuk **Teleport ke Kapal Sendiri (`My Ship`)** dan **Teleport ke Main Hub (`Main Hub` — Crew Hall & Outpost Plaza)** agar pemain tidak lelah berjalan bolak-balik di sepanjang dermaga ([[Systems_and_UX]]).
- **Plot Showcase (Motivasi Pemula):** Menampilkan kapal paling keren milik pemain, papan statistik ([[Systems_and_UX]]), avatar (*mannequin*), dan pencapaian sebagai patokan *goals* pemain baru.
  - *Status implementasi (2026-12-11):* papan statistik + mannequin avatar sudah jalan di setiap boat slip (greybox, `PlotShowcaseService`). Pencapaian (*achievements*) belum ada karena sistemnya belum didesain.
  - **Tambahan AI** *(AI)*: Showcase berdiri di pangkal tiap *finger pier* di tepi `MainPier` (tepat di depan kapal pemilik) agar langsung terlihat saat pemain berjalan menyusuri dermaga utama. Mode Extreme tampil **"Locked"** di papan bagi pemain yang belum `UnlockedLateGame` sebagai pemancing *goal* jangka panjang.
- **Hosting (via Map/Dock atau Tombol `"Play"`):**
  - Setting Host: Visibilitas (`Public` / `Private — Friends Only` / `Invite Only`), Jumlah Player (**dinamis mengikuti kapasitas komponen Hull kapal yang dipakai**), Game Mode, Level Requirement.
  - **Aturan Join per Visibilitas** *(AI — sudah diimplementasi)*: `Public` = siapa saja langsung Join; `Friends` = teman host langsung Join, pemain lain lewat Ask to Join; `Invite Only` = hanya lewat undangan atau Ask to Join yang disetujui host. Mode Extreme hanya bisa dipilih/diikuti jika **semua** anggota sudah `UnlockedLateGame`.
  - Menu `"Play"`: Host instan tanpa jalan ke kapal, daftar host aktif (termasuk yang `Private`), kirim invite (penerima dapat popup; bila belum punya kru, invite sekaligus menjadikan pengirim host), `Join Crew` (Public) / `Ask to Join` (Private, pakai cooldown anti-spam).
- **Pre-Departure Staging (Di Kapal Sebelum Teleport):**
  - **Urutan Alur Start** *(sudah diimplementasi 2026-12-11)*: `Host & kumpulkan kru` → `slot penuh (otomatis) / host menekan Start` → **semua anggota dipindah ke dek kapal host di Dock Lobby (Staging)** → host menekan **Set Sail** → teleport ke Main Game.
  - **Tambahan AI** *(AI)*: Host punya tombol **Back to Lobby** untuk membatalkan Staging (kru kembali ke Lobby dan bisa menerima anggota lagi). Jika host keluar saat Staging, Staging batal karena kapalnya milik host lama. Selama Staging, kru tertutup untuk Join/Invite baru. Request anggota ke host berlaku 60 detik dengan cooldown 5 detik.
  - Terpicu saat semua slot terisi atau host memaksa mulai (opsional kustomisasi akhir):
  - **Host:** Kustom kapal, ganti mode, ganti class sendiri, kick pemain.
  - **Player Lain:** Ganti class sendiri, request ganti mode/kustom kapal, request pasang komponen kapal milik mereka sendiri.
  - *Status implementasi:* ganti class (hanya class yang dimiliki), ganti mode, kick, dan semua request (mode diterapkan saat host menerima) sudah jalan. **Kustom kapal & komponen** masih tombol greybox ("coming soon") sampai sistem komponen kapal ada. Class yang tersedia baru **Deckhand** (gratis pemula) — daftar lengkap di [[Classes_and_Buffs]]. Class pilihan tersimpan di profil sehingga terbawa ke sesi berikutnya.

## 3. Core Gameplay Loop (In-Game)
1. **Prepare Fort (Layer 1):** Rapikan Fortress, cek persediaan awal, nyalakan Beacon Fort untuk membuka Layer 2.
2. **Explore & Gather (Layer 2..N):** Berlayar menaklukkan pulau, kumpulkan Resource & Treasure, nyalakan Beacon setiap pulau ([[Map_and_Exploration]]).
3. **Prepare & Automate:** Repair kapal/Fort, belanjakan **Gold** di Merchant/upgrade Fort, naikkan tier tool di **Blacksmith** dan pasang Ship Component di **Shipwright Fortress** ([[Ship_and_Fortress]] 5.1–5.2), rekrut/atur [[Entities_and_AI|Fortress Garrison NPC]] dan [[Entities_and_AI|Ship Crew AI]].
4. **Final Island:** Setelah semua Beacon lain menyala, taklukkan pulau terakhir untuk tools tier tinggi, lalu nyalakan Beacon-nya untuk **melemahkan boss & armada boss** Final Siege sekaligus membuka opsi **memanggil Final Siege** sendiri (keputusan user 2026-12-18).
5. **Final Siege (Kondisi Menang/Kalah):**
   - **Mulai:** Saat **Global Timer = 0**, atau lebih awal bila kru **memanggilnya sendiri** lewat voting `Summon Siege` yang baru terbuka setelah Beacon Final Island menyala (keputusan user 2026-12-18, menggantikan Skip Time). Jika timer habis sebelum Beacon Final menyala, tim tetap dipaksa bertahan melawan boss & armadanya berkekuatan penuh.
   - **Menang:** Mengalahkan Bossfight + Ultimate Attack pada Final Siege.
   - **Kalah:** HP Fortress hancur sepenuhnya (0 HP).

## 4. Mata Uang & Metagame Permanen
| Currency | Sifat | Sumber | Kegunaan Utama |
| :--- | :--- | :--- | :--- |
| **Gold** | Per-sesi & per pemain (hilang saat sesi berakhir) | Jual Treasure (dibagi rata ke semua pemain), drop musuh, peti/misi | Merchant Fort, upgrade tool di Blacksmith, pasang Ship Component, upgrade Fort, beli Garrison NPC, [[Systems_and_UX\|Paid Courier]] |
| **Pearl** | Permanen (Lobby) | Akhir sesi (menang/kalah) & skor | Upgrade stat permanen (Buff), komponen kapal, buka Ship Crew AI, kosmetik (kapal, senjata, baju) |
| **Black Pearl** | Premium / Langka (**tidak grindable**) | Quest, Event, Black Pearl Chest yang sangat langka ([[Map_and_Exploration]]), & **pembelian Robux** | Gacha Reroll Stats, item/class langka |

- **Formula Hadiah Akhir Sesi (Pearl & EXP):**
  - `30%` Performa pemain + `40%` Sejauh mana progres layer/pulau + `30%` Total value musuh yang dikalahkan.
  - **Level pemain (keputusan user 2026-12-14, Planned):** dihitung dari total EXP yang didapat di akhir sesi, dan dipakai untuk *Level Requirement* saat host. *(AI)* Profil cukup menyimpan total EXP; level dihitung dari angka itu.
  - *Catatan:* Berlaku pemotongan pro-rata diam-diam untuk Quickjoin dan penalti leaver untuk disconnect/leave ([[Systems_and_UX]]).

## 5. Fase Tema, Tier Mode & Syarat Unlock Late-Game
- **Pacing:** Early–Mid game cepat & mudah agar pemain baru cepat ketagihan; memasuki Late-Game melambat & lebih sulit sehingga butuh strategi/grinding.

| Tier Mode | Fase Tema | Total Layer | Isi & Aturan Progresi |
| :--- | :--- | :---: | :--- |
| **Easy** | **Pirate Murni** | **3 Layer** | Aset, kapal, musuh, class murni bajak laut. Eskalasi visual & power intuitif (makin besar/kokoh). |
| **Medium** | **Pirate Murni** | **3 Layer** | Tantangan bajak laut lanjutan; tetap mengunci tema agar mental model pemula tidak tabrakan. |
| **Hard** | **Gerbang Transisi (Pirate Murni)** | **4 Layer** | Puncak fase bajak laut. **Menang Mode Hard ≥ 1x** mengaktifkan flag permanen `UnlockedLateGame = true`. |
| **Extreme** | **Ekspansi Fantasi (Late-Game)** | **4 Layer** | Terbuka setelah `UnlockedLateGame = true`. Berisi musuh & boss fantasi; monsternya menyusul sebagai update setelah rilis, sebelum itu memakai musuh klasik ([[World_and_Enemies]] 4). |

- **Pengecualian: Tools (keputusan user 2026-12-22):** kunci tema di atas **tidak berlaku untuk tools**. Tool bertema fantasi bisa ditemukan sejak Mode Easy, supaya pemain baru langsung merasakan serunya. Kapal, komponen, musuh, class, dan Crew AI tetap terkunci. Aturan tool: [[Systems_and_UX]] 1.1.
- **Pengecualian: mayat hidup (keputusan user 2026-12-23):** faksi The Fog (Skeleton, Drowned, dan kapalnya) boleh muncul sejak Mode Easy, karena merekalah musuh utama cerita. Rincian: [[World_and_Enemies]] 4.
- **Konten Terbuka saat `UnlockedLateGame = true`:**
  1. Akses **Mode Extreme**.
  2. Pembelian **Class High-Tier** (masing-masing memiliki **1 Active Skill unik**), kapal, komponen, dan Crew AI bertema Ekspansi Fantasi (misal: Kapal Orc, Class Vampire) dengan identitas & gaya main unik (bukan sekadar kenaikan stat linear).
  3. Akses fitur endgame **Gacha Reroll Stats**.

## 6. Gacha Reroll Stats
- **Cakupan (keputusan user 2026-12-18):** hanya item/entitas **high-tier** (Class, Komponen Kapal, Ship Crew AI), baik bertema Early–Mid maupun Late-Game, setelah `UnlockedLateGame = true`. Item starter/tier rendah dan **Buff** tidak bisa di-reroll.
- **Base Stat Tetap saat Beli:** Pembelian pertama tidak RNG (contoh: Class *Vampire* langsung mendapat stat dasar tetap `10% lifesteal`).
- **Mekanik Reroll:**
  - Bayar menggunakan **Black Pearl** (bisa dari Quest, Event, atau dibeli pakai **Robux**; tidak grindable) untuk mengundi angka stat lebih besar.
  - Wajib sediakan tombol pilihan **"Simpan Stat Lama / Pakai Stat Baru"** setelah roll.
- **Syarat Khusus Class:** Pemain wajib mencapai level **Proficiency** tertentu pada Class tersebut sebelum bisa membuka Gacha Reroll Stats-nya. **Proficiency** naik dari aktivitas in-game pada umumnya (mengalahkan musuh, objektif, dll. saat memakai Class tersebut).

## 7. Monetisasi (Pay-to-Progress)
- **Starter Bundles Permanen:** Paket agar pemain langsung memulai setiap sesi dengan tool/senjata lebih baik di spawn (contoh: Tier 1 weapon). **Aturan Perilaku:** Diperlakukan **sama persis** dengan tool Hotbar lainnya (bisa jatuh saat mati, tidak ada perlakuan khusus selain langsung didapat di spawn).
- **Black Pearl (Robux) — keputusan user 2026-12-14:** Dapat dibeli menggunakan Robux (selain dari Quest, Event, & Black Pearl Chest).
  - *(AI)* Karena bisa dibeli, **Gacha Reroll Stats** kemungkinan besar termasuk *paid random item* Roblox: cek `PolicyService` (`ArePaidRandomItemsRestricted`) di server dan tampilkan peluang tiap hasil dalam persen sebelum reroll.
- **Item Premium Eksklusif (Paywall / Non-Grindable):** Kapal premium, meriam premium, dll.
- **Buff Premium:** Buff permanen khusus berbayar.
- **Instant Revive:** `10 Robux` untuk langsung bangkit dengan Full HP saat *Incapacitate* ([[Systems_and_UX]]).
