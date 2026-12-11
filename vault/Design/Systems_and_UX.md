# Systems, UX, Scoring & Balancing Algorithms

> [!NOTE]
> **Status:** Planned (Blueprint — Belum Ada Implementasi di `code/src/`)  
> Terkait: [[00_Start_Here]] | [[Core_Loop_and_Progression]] | [[Ship_and_Fortress]] | [[Entities_and_AI]] | [[Config_Design]]

## 1. Resource, Inventory (Bag), Hotbar & Storage
- **3 Resource Utama (Terbatas & Respawn):**
  - **Makanan:** Memulihkan HP pemain (atau force-feed teman).
  - **Kayu:** Memperbaiki lubang kapal, Fort, & struktur (juga dipakai Repair AI).
  - **Amunisi:** Peluru flintlock (senjata genggam) & cannonball (meriam kapal/Fort).
- **Bag (Raw Materials):**
  - Diambil dari container (*barrel*, *box*, *bag*). Tidak di-equip langsung — digunakan lewat interaksi kontekstual (repair lubang, isi meriam, makan).
  - **Max Stack Cap per Item:** Contoh `Wood: 5`, `Food: 10`, `Ammo: 12`. Jika penuh, pemain tidak bisa mengambil lagi meski masih ada slot kosong di Bag.
  - **Kapasitas Dinamis per Class:** Dipengaruhi Class pemain (contoh: *Repairman* membawa lebih banyak Wood). Disiapkan lewat `BagCapacityMultiplier` per class di `ClassesConfig` *(AI)*.
- **Ship & Fort Barrels:** Kapasitas stack jauh lebih besar dari Bag; jika satu stack penuh, otomatis memakai slot barrel kosong berikutnya.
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
  - **Tampil di Nametag / Leaderboard:** Longest winstreak per mode.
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
