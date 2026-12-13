# Reference: Layout Dermaga Tulang Ikan (16 Pemain) & Tata Ruang 3-Tingkat Pulau Lobby

> **Sumber:** Foto referensi kiriman user (`References/Images/Ref_Lobby_Fishbone_Dock_Pier_2026-12-12.jpg`) + Spesifikasi Desain Lobby User (Tavern Hub, Outpost Plaza & Fishbone Dock)  
> **Tanggal:** `2026-12-12`  
> **Terkait Design:** [[Core_Loop_and_Progression]] / [[Systems_and_UX]] / [[Asset_Pipeline]]

> **Untuk AI:** file gambar di catatan ini diblokir; pakai blok **Deskripsi gambar** di bawah tiap gambar *(AI, dari pengamatan 2026-12-12; ukuran adalah perkiraan visual)*. Gambar hanya untuk user di Obsidian.

> **Diganti sebagian (2026-12-13):** layout 1 dermaga dan tekstur realistis di catatan ini sudah tidak berlaku. Lihat [[Ref_Lobby_Dock_and_BlockIsland]] dan [[World_Art_Rules]].

## 1. Ringkasan Visual & Konteks
- **Solusi 1 Dermaga untuk 16 Kapal (*Fishbone Marina / Double-Sided Finger Pier*):** **1 jalur kayu utama lebar (`MainPier`) menjorok lurus ke laut**, dengan cabang *finger pier* tegak lurus di kedua sisinya — **8 plot di kiri** dan **8 plot di kanan** (total **16 pemain / 16 kapal**).
- **Komposisi 3-Tingkat Pulau Lobby (*Intentional Sightline*):** Elevasi pulau dibuat menurun bertahap dari **Tavern (atas)** → **Outpost Plaza & Tenda Tematik (tengah)** → **Fishbone Dock & Lautan (bawah)**. Dalam 5 detik pertama sejak spawn di Tavern, garis pandang pemain langsung menangkap tenda-tenda upgrade yang kontras, monumen Hall of Fame, dan barisan kapal megah milik pemain veteran di dermaga bawah.
- Lampiran gambar lokal:
  ![[Ref_Lobby_Fishbone_Dock_Pier_2026-12-12.jpg]]
  - **Deskripsi gambar:**
    - **Komposisi:** Foto marina nyata dari atas jalur utama. Jalur memanjang lurus dari kiri bawah menuju cakrawala; perspektifnya membuat cabang terlihat makin rapat ke ujung. Pos kecil gelap dan deretan kapal layar di kejauhan.
    - **Bentuk:** Jalur utama lurus dan rata, cabang tegak lurus di kiri dan kanan dengan jarak teratur. Cabang jelas lebih sempit daripada jalur utama (kira-kira setengahnya) dan cukup panjang untuk satu kapal. Semua lantai sejajar, rendah, dan dekat ke air. Sudut pertemuan jalur dan cabang bersih tanpa undakan.
    - **Warna:** Papan lantai cokelat keabuan pucat karena cuaca, balok tepi cokelat lebih tua, air hijau-biru gelap dengan pantulan awan.
    - **Detail:** Papan lantai melintang terhadap arah jalan di jalur utama maupun cabang. Balok tepi tebal bertumpuk dua di sisi. Tiang putih pendek berkepala runcing (lampu/listrik) berjajar di kedua tepi jalur utama dekat pangkal cabang. Cleat besi kecil di tepi cabang, tangga logam ke air, gangway berpagar logam di kiri depan.
    - **Yang dipakai:** Irama cabang yang teratur, tiang di tiap pangkal cabang (ganti lentera kayu), cleat/bollard di tepi, dan air terbuka di antara cabang. Elemen logam modern diganti kayu, tali, dan besi tua bergaya *Palo Town* ([[World_Art_Rules]] bagian 6).

## 2. Bedah Teknis di Roblox
- **Mekanik & Alur Interaksi (Diegetik + Ramah Mobile):**
  - **Zonasi Fungsional yang Jelas:**
    1. **Tavern (Spawn Hub):** Karakter, kru, dan misi disatukan di dalam kedai — Bar Utama (Bartender/Recruiter NPC → Recruit & Manage Ship Crew AI + NPC Crew AI duduk meramaikan meja), Papan Pengumuman di pintu keluar (Daily Quest + indikator tanda seru kuning mencolok), dan Meja Peta di tengah (`HostMapTable` → Form Up Crew / Room Code / Quickjoin).
    2. **Outpost Plaza (Halaman Tengah) & Pangkal Dock:** 3 tenda tematik berkanopi kontras (`Shipwright` di pangkal Dock untuk kapal/komponen/Transmog/Nameplate; `Mystic` ungu-biru untuk Permanent Buff & Gacha Reroll Stats; `Black Market` emas untuk Premium Shop), monumen **Hall of Fame** (Top Longest Winstreak per mode + 3 patung avatar), dan **Training Dummy** (1–2 boneka target di pantai untuk uji senjata / Active Skill Class High-Tier).
    3. **Fishbone Dock (16 Plot):** Tiap cabang punya 1 boat slip (`BoatSlip1..16`) dan 1 `PlotShowcase` (papan statistik + mannequin avatar pemilik) yang menghadap ke `MainPier`.
  - **Urutan Pengisian Slip dari Pangkal ke Ujung *(AI)*:** `SlipIndex 1..16` diberi nomor zig-zag mulai dari pasangan terdekat dengan Plaza (`1` = Kiri-1, `2` = Kanan-1, `3` = Kiri-2, `4` = Kanan-2, ..., `15` = Kiri-8, `16` = Kanan-8). Dengan cara ini, server yang baru berisi 4–6 pemain tetap terlihat padat dan hidup tepat di depan mata dari Plaza, bukan terpencar di ujung laut.
  - **Shortcut Teleport UI & Ikon Navigasi:** Dermaga sepanjang 8 baris slip bisa terasa jauh jika dijelajahi jalan kaki berulang kali di HP. Sediakan tombol shortcut UI **`My Ship`** (teleport langsung ke dek/slip kapal sendiri) dan **`Main Hub`** (teleport kembali ke depan Tavern / Outpost Plaza), ditambah penanda visual (`BillboardGui` ringan) untuk lokasi kapal sendiri dan tanda seru kuning pada Daily Quest yang siap diklaim.
- **Dimensi & Skala Geometri di Studio *(AI)*:**
  - **Elevasi Sightline (`SeaLevel = 0`):** Teras Tavern di `Y = +18..20` stud → tangga/ramp turun ke Outpost Plaza di `Y = +9..10` stud → turun ke lantai `MainPier` di `Y = +3.5..4` stud.
  - **`MainPier` (Jalur Utama):** Lebar `24–28` stud agar lalu lintas 16 pemain tetap lega meskipun sisi kiri-kanannya dipasangi tiang lentera dan `PlotShowcase`.
  - **`FingerPier` & Jarak Antar-Slip:** Lebar cabang `8–10` stud, panjang menjorok ke samping `36–44` stud; jarak bersih antar-*finger pier* (`slip width`) sekitar `42–50` stud agar lambung kapal Tier tinggi / Ekspansi Fantasi tidak saling menembus (*clipping*).
- **Gaya Visual 3D (Realistis & Bertekstur, Bentuk *Arcane Odyssey* — [[Asset_Pipeline]] bagian D):**
  - **Pulau & Tavern (Blender):** pantai pasir, tebing batu dengan variasi tone, pelat rumput menjorok, serta Tavern berdinding plester krem dengan rangka kayu gelap timbul `0.25–0.5` stud, fondasi batu, atap miring *overhang*, dan jendela mundur bercahaya hangat.
  - **Dermaga, Tenda & Prop (Blender, acuan *Palo Town* & *Sailor's Lodge*):** Struktur tiang pancang & *cross-bracing* kayu di bawah air + modul papan jalan kayu hangat, tiang tambat (*bollard*) dan lentera besi bercahaya oranye hangat (`PointLight`) di sepanjang `MainPier` (mengadaptasi tiang putih berjajar pada foto referensi menjadi tiang kayu & lentera bajak laut), kanopi kain tenda berwarna kontras, dan pohon palem bertekstur.
- **Ide Implementasi Scripting:**
  - **Satu Kontrak `CollectionService` untuk Stasiun Interaksi (`LobbyStation`):** Setiap NPC/tenda/papan di Tavern & Plaza cukup diberi Tag (misal `HostMapTable` yang sudah ada, serta `LobbyStation` dengan Attribute `StationId = "CrewRecruiter" | "DailyQuest" | "Shipwright" | "Mystic" | "BlackMarket"`) sehingga satu controller klien memasang `ProximityPrompt` dan membuka modal/3D Stage via `HudMotion` yang 100% identik dengan tombol HUD (`DailyQuest` membuka modal `Quests` yang sama dengan `QuestTracker`).
  - **Teleport Lokal / Server Tervalidasi:** Aksi teleport `My Ship` & `Main Hub` memindahkan `HumanoidRootPart` (dengan *cooldown* singkat & pembatalan jika sedang dalam state `Staging` di kapal host agar kru tidak keluar dari dek Staging secara tidak sengaja *(AI)*).
  - **Hall of Fame (`GlobalLeaderboardService`):** Membaca/menyimpan `BestWinStreak` per mode ke `OrderedDataStore` dengan *refresh interval* hemat kuota (misal tiap `120–180` detik) dan merender `CreateHumanoidModelFromUserIdAsync` untuk Top 1–3 di podium Plaza.

## 3. Kebutuhan Aset Produksi
- **Figma (UI/2D):** Tombol ringkas Shortcut Teleport (`My Ship` / `Main Hub`) bergaya Style C, ikon penanda stasiun/navigasi (`!`, jangkar kapal sendiri), serta layar UI masing-masing stasiun (`LB-07`, `LB-08`).
- **Studio:** hanya menata hasil impor, memasang Tag/Attribute, Part kolisi/`BoatSlip` tak terlihat, cahaya, dan VFX.
- **Blender 5.3 Lokal (`.glb`, Realistis & Bertekstur):** cangkang & interior Tavern, modul Fishbone Dock (papan, balok tepi, tiang pancang, palang silang, bollard, lentera, crane), podium Hall of Fame, kanopi 3 tenda tematik (Shipwright, Mystic, Black Market), properti tenda (bola kristal, miniatur kapal, peti emas), meja peta (`LB-09`), boneka target `TrainingDummy`, serta pohon palem.
- **Native Roblox (VFX/Lighting):** Warm Tropical Pirate Daylight (disamakan dengan Place 2), `PointLight` lentera hangat di sepanjang `MainPier` dan di dalam Tavern, glow mistis ungu/biru lembut di Tenda Mystic, kilau emas di Tenda Black Market, dan efek hit ringan pada Training Dummy.

## 4. Takeaways for Roblox Pirate Survival
- [x] **Kapasitas Lobby 16 Pemain dengan 1 Fishbone Dock (8 Kiri + 8 Kanan):** Penomoran slip berpasangan dari pangkal Plaza ke ujung laut *(AI)* serta shortcut UI teleport `My Ship` & `Main Hub` (di-merge ke [[Core_Loop_and_Progression]], [[Systems_and_UX]], [[Design_Backlog]]).
- [x] **Zonasi 3-Tingkat & Sightline 5 Detik Pertama:** Tavern di teras atas (Spawn + Crew AI Bar + Daily Quest Board + Map Table) → Outpost Plaza di tengah (Tenda Tematik + Hall of Fame + Training Dummy) → Fishbone Dock di bawah (di-merge ke [[Core_Loop_and_Progression]]).
- [x] **Elemen Retensi Sosial & Eksperimen di Plaza:** Hall of Fame Global Leaderboard (Top Longest Winstreak per mode + 3 patung avatar) dan Training Dummy untuk menjajal senjata / Active Skill Class High-Tier (di-merge ke [[Core_Loop_and_Progression]], [[Systems_and_UX]], [[Design_Backlog]]).
