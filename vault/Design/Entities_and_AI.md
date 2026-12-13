# Entities & AI

> [!NOTE]
> **Status:** Sebagian greybox — musuh Roaming (`Skeleton`, `PirateSloop`) dan combat dasar ada di `code/src/game/` (2026-12-13); Crew AI, Garrison, Aggressive Wave, dan Final Siege masih Planned  
> Terkait: [[00_Start_Here]] | [[Core_Loop_and_Progression]] | [[Ship_and_Fortress]] | [[Map_and_Exploration]] | [[Classes_and_Buffs]] | [[World_and_Enemies]]

## 1. Perbedaan Mutlak: Ship Crew AI vs Fortress Garrison NPC
Kedua sistem ini **terpisah sepenuhnya** (beda ModuleScript, beda perilaku AI, beda penyimpanan DataStore vs Session State):

| Aspek | Ship Crew AI (Crewmates) | Fortress Garrison NPC (Guards) |
| :--- | :--- | :--- |
| **Sifat Kepemilikan** | **Permanen** (disimpan di DataStore Lobby) | **Sementara / Per-Sesi** (hilang saat sesi berakhir) |
| **Cara Mendapatkan** | Dibeli/rekrut di Lobby dengan Pearl / Black Pearl / Robux | Diselamatkan dari pulau (*rescue* / reward misi) atau dibeli di Merchant Fort pakai Gold |
| **Area Operasi** | **Hanya di atas kapal** (tidak bisa turun ke pulau atau Fort) | **Hanya di area Fort** (tidak bisa naik ke kapal) |
| **Kompleksitas & Skill** | Punya gimmick khusus & stat unik (bisa di-reroll) | Logika sederhana/dasar (tanpa gimmick spesial). Versi *rescue* pulau sedikit lebih kuat daripada versi beli Gold |
| **Slot & Interaksi** | Mengisi Slot Player kosong ATAU Bonus AI Slot di kapal | Mengisi kapasitas/pos pertahanan Fort |
| **Kondisi Tumbang** | Bisa *Incapacitate* & di-revive pemain; **tidak bisa mati permanen** | Bisa mati saat Final Siege (perlu direkrut ulang selama sesi) |

### Aturan Slot & UX Ship Crew AI
- **Slot Player Asli:** Boleh diisi oleh Ship Crew AI (penting untuk solo/tim kecil). UI tanda `+` pada slot kru wajib dibuat intuitif agar pemain langsung paham slot bisa diisi *Invite Teman* **atau** *Hire AI yang dimiliki*.
- **Bonus AI Slot (dari Hull besar):** Eksklusif untuk Ship Crew AI — **tidak bisa** diisi pemain asli.
- **Stok Bergilir di Shop (ide user 2026-12-13, Planned):** Shop **tidak** menampilkan semua Crew AI high-tier sekaligus. Stok berganti berkala: misalnya A tersedia, lalu pada pergantian berikutnya B yang tersedia. High-tier yang sedang *in stock* ikut tampil sebagai NPC duduk di **Crew Hall**; saat stok berganti, NPC-nya ikut berganti. Kru tetap di meja lain tidak terpengaruh.
  - *(AI)* Kontrak titik duduk: Part bertag `CrewSeat` dengan Attribute `SeatType` (`Fixed` / `Stock`) dan `SeatIndex`. Arah duduk = `LookVector`.
  - *(AI)* Stok dihitung dari waktu server (jendela waktu + seed), sehingga semua server menampilkan stok yang sama tanpa DataStore. Durasi dan jumlah slot di Config; Shop dan NPC membaca sumber yang sama, plus hitung mundur `Restocks in` supaya pemain kembali lagi.
  - *(AI)* Jika stok atau reroll **diundi berbayar** memakai Robux atau Black Pearl (bisa dibeli Robux): wajib cek `PolicyService` (`ArePaidRandomItemsRestricted`) di server, tampilkan peluang dalam persen sebelum beli, dan sediakan jalur beli langsung.
- **Interaksi Kru:** Pemain bisa memberi item/heal ke Ship Crew AI melalui [[Systems_and_UX|Action Menu]].

## 2. Kategori Musuh & Aturan Serangan (Sinkronisasi Final)
> [!IMPORTANT]
> **Aturan Mutlak Serangan Musuh:** **TIDAK ADA** serangan berkala ke Fort selama fase eksplorasi. Serangan ke Fort hanya terjadi pada **Final Siege**.

| Kategori Musuh | Target & Waktu Aktif | Bentuk & Perilaku |
| :--- | :--- | :--- |
| **Roaming** | Aktif sepanjang waktu di lautan & sekitar pulau. **Tidak pernah menyerang Fort.** | Penghambat perjalanan antar pulau. Terdiri dari **kapal musuh (vessel)** yang harus ditenggelamkan & **musuh darat** (skeleton, zombie, bajak laut lain, dll.). Drop resource & treasure. |
| **Aggressive Wave** *(Random Event)* | Terpicu acak saat eksplorasi dengan satu target: **menyerang kapal pemain**. **WAJIB hanya terpicu ketika SEMUA pemain aktif berada di dekat kapal.** | Gelombang kapal musuh yang harus dihancurkan. Sistem menampilkan alert jelas (UI + sirine) sebelum gelombang datang. Drop resource & treasure. |
| **Final Siege** *(Bossfight + Ultimate Attack)* | **Satu-satunya** serangan besar ke **Fortress**. Dimulai saat **Global Timer = 0** atau melalui **voting kru untuk Skip Time**. | Serangan akhir berskala besar + Boss melawan Fort & seluruh kru. Dilengkapi indikator jumlah musuh tersisa + highlight target ([[Systems_and_UX]]). |

- **Detail Pengecekan Proximity `Aggressive Wave`:**
  - Radius *"dekat kapal"* dibuat modular di `BalancingConfig.luau` agar mudah diubah (default awal: `80 studs` dari pusat kapal `*(AI)*`).
  - **Pemain Mati / Incapacitate:** Tetap dihitung berdasarkan **lokasi badan/karakter** saat itu (jika jatuh/mati jauh di pulau, dianggap tidak dekat kapal).
  - **Pemain Disconnect (DC):** **Diabaikan** dari pengecekan.
- **Tema Musuh:** Mode Easy/Medium/Hard mengunci seluruh musuh pada tema **Pirate Murni**. Mode Extreme (`UnlockedLateGame = true`) membuka musuh & boss **Ekspansi Fantasi** ([[Core_Loop_and_Progression]]).

- **Prototipe musuh Roaming** *(AI)* (greybox 2026-12-13; angka di `Config.Enemies`):
  - **Skeleton:** berkeliaran di titik musuh pulau, mengejar pemain dalam 38 stud, dan memberi ancang-ancang 0,45 detik sebelum memukul supaya bisa dihindari. Bila ditembak dari jauh, ia mengejar selama 8 detik. Muncul lagi setelah 240 detik bila tidak ada pemain di dekatnya.
  - **Pirate Sloop:** berpatroli di hex laut kosong Layer 2 ke atas, menghindari daratan, menjaga jarak ±110 stud, lalu menembak dari sisi kapal. Tidak pernah masuk Layer 1. Tembakannya melubangi bagian hull yang benar-benar terkena.
  - **Jalur kapal musuh:** dua kapal yang mengejar memakai jarak berbeda, mengitari ke arah yang sama, saling menjauh bila kurang dari 90 stud, dan melambat bila ada kapal di depannya. Jadi mereka tidak menumpuk di satu jalur.
  - **Jumlah per layer:** musuh hanya dibuat di layer yang sudah terbuka (keputusan user 2026-12-13). Batas kapal musuh: 3 / 5 / 6 di Layer 2 / 3 / 4.
  - HP musuh dikali `1 / 1.3 / 1.6` di Layer 2 / 3 / 4. Gold hasil membunuh dibagi rata ke kru seperti hasil jual Treasure.

## 3. Gambaran Sistem Combat
- **Combat Jarak Dekat / Darat (Tools):** Senjata genggam di Hotbar pemain (Cutlass, Flintlock, Shotgun, dll.) untuk melawan musuh individual di darat atau boarding. **Di pulau pertama, Shovel bawaan sekaligus menjadi senjata jarak dekat; Flintlock ditemukan sebagai tool di pulau** (keputusan user 2026-12-13).
- **Combat Kapal & Siege (Meriam):**
  - **Manual:** Minigame akurasi bird's-eye di [[Ship_and_Fortress]].
  - **Otomatis:** Didelegasikan ke Cannoneer AI (kapal) atau Garrison NPC (Fort).
- **Drop Musuh:** Musuh Roaming dan Aggressive Wave menjatuhkan Resource & Treasure sesuai algoritma drop ([[Systems_and_UX]]).
