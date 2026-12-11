# Core Loop & Progression

> [!NOTE]
> **Status:** In Progress — Hosting/Crew Lobby + Pre-Departure Staging (`CrewService`, `PlotService`) & Player Data sudah ada di `code/src/`; bagian lain masih blueprint (cek [[Changelog]]).  
> Terkait: [[00_Start_Here]] | [[Map_and_Exploration]] | [[Ship_and_Fortress]] | [[Entities_and_AI]] | [[Systems_and_UX]] | [[Classes_and_Buffs]] | [[World_and_Enemies]]

## 1. Arsitektur 2-Place & Inspirasi
- **Inspirasi Utama:**
  - *99 Nights in the Forest*: `https://www.roblox.com/share?code=c4b6321115240f4b8d90f2bcdcf7c715&type=ExperienceDetails&stamp=1796542069222`
  - *Dead Rails*: `https://www.roblox.com/share?code=5b0932d94db3e545b9bbdd25b28d0eab&type=ExperienceDetails&stamp=1796542104946`
- **Place 1 — Lobby Server:**
  - Kapasitas: **15 pemain (15 kapal/plot)** per server.
  - Aktivitas: Daily Quest, Premium Shop, beli/kustomisasi kapal, upgrade buff permanen, rekrut [[Entities_and_AI|Ship Crew AI]], pamer plot di Dock, dan form up crew.
- **Place 2 — Main Game Server (Private):**
  - Kru diteleport dari Lobby ke private server khusus sesi mereka.
  - **Keamanan Sesi** *(AI — sudah diimplementasi 2026-12-11)*: saat Set Sail, Lobby menulis data sesi (mode, host, daftar UserId anggota) ke **MemoryStore** dengan key = `SessionId` (GUID yang sama dengan `TeleportOptions.ReservedServerId`). Main Game membaca sesi dari MemoryStore dan **hanya menerima pemain yang tercantum sebagai anggota**; TeleportData hanya membawa `SessionId` sebagai petunjuk sehingga manipulasi klien tidak berguna. Pemain tanpa sesi valid (atau yang masuk server publik Place 2) dikembalikan ke Lobby. Di Studio, Main Game memakai sesi uji otomatis (mode `Easy`).

## 2. Dock, Plot Showcase & Matchmaking Lobby
- **Layout Dock:** Beberapa dock tersebar di pulau Lobby (tidak menumpuk 15–30 kapal di satu dermaga sempit). Bentuk dock bajak laut klasik dengan *finger pier* tegak lurus dari jalur utama membentuk *boat slips* individual (plot pemain).
- **Plot Showcase (Motivasi Pemula):** Menampilkan kapal paling keren milik pemain, papan statistik ([[Systems_and_UX]]), avatar (*mannequin*), dan pencapaian sebagai patokan *goals* pemain baru.
  - *Status implementasi (2026-12-11):* papan statistik + mannequin avatar sudah jalan di setiap boat slip (greybox, `PlotShowcaseService`). Pencapaian (*achievements*) belum ada karena sistemnya belum didesain.
  - **Tambahan AI** *(AI)*: Showcase berdiri di sisi darat jalur utama Dock (tepat di depan kapal pemilik) agar terlihat saat pemain berjalan menyusuri Dock. Mode Extreme tampil **"Locked"** di papan bagi pemain yang belum `UnlockedLateGame` sebagai pemancing *goal* jangka panjang.
- **Hosting (via Map/Dock atau Tombol `"Play"`):**
  - Setting Host: Visibilitas (`Public` / `Private — Friends Only` / `Invite Only`), Jumlah Player (**dinamis mengikuti kapasitas komponen Hull kapal yang dipakai**), Game Mode, Level Requirement.
  - **Aturan Join per Visibilitas** *(AI — sudah diimplementasi)*: `Public` = siapa saja langsung Join; `Friends` = teman host langsung Join, pemain lain lewat Ask to Join; `Invite Only` = hanya lewat undangan atau Ask to Join yang disetujui host. Mode Extreme hanya bisa dipilih/diikuti jika **semua** anggota sudah `UnlockedLateGame`.
  - Menu `"Play"`: Host instan tanpa jalan ke kapal, daftar host aktif (termasuk yang `Private`), kirim invite (penerima dapat popup), `Join Crew` (Public) / `Ask to Join` (Private, pakai cooldown anti-spam).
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
3. **Prepare & Automate:** Repair kapal/Fort, belanjakan **Gold** di Merchant/upgrade Fort, rekrut/atur [[Entities_and_AI|Fortress Garrison NPC]] dan [[Entities_and_AI|Ship Crew AI]].
4. **Final Island:** Taklukkan pulau terakhir untuk tools tier tinggi & buff final.
5. **Final Siege (Kondisi Menang/Kalah):**
   - **Mulai:** Saat **Global Timer = 0** atau melalui **voting kru untuk Skip Time** (jika timer habis sebelum Final Island terbuka, tim tetap dipaksa bertahan tanpa buff akhir).
   - **Menang:** Mengalahkan Bossfight + Ultimate Attack pada Final Siege.
   - **Kalah:** HP Fortress hancur sepenuhnya (0 HP).

## 4. Mata Uang & Metagame Permanen
| Currency | Sifat | Sumber | Kegunaan Utama |
| :--- | :--- | :--- | :--- |
| **Gold** | Per-sesi (hilang saat sesi berakhir) | Jual Treasure, drop musuh, peti/misi | Merchant Fort, upgrade Fort, beli Garrison NPC, [[Systems_and_UX\|Paid Courier]] |
| **Pearl** | Permanen (Lobby) | Akhir sesi (menang/kalah) & skor | Upgrade stat permanen (Buff), komponen kapal, buka Ship Crew AI, kosmetik (kapal, senjata, baju) |
| **Black Pearl** | Premium / Langka (**tidak grindable**) | Quest, Event, & **pembelian Robux** | Gacha Reroll Stats, item/class langka |

- **Formula Hadiah Akhir Sesi (Pearl & EXP):**
  - `30%` Performa pemain + `40%` Sejauh mana progres layer/pulau + `30%` Total value musuh yang dikalahkan.
  - *Catatan:* Berlaku pemotongan pro-rata diam-diam untuk Quickjoin dan penalti leaver untuk disconnect/leave ([[Systems_and_UX]]).

## 5. Fase Tema, Tier Mode & Syarat Unlock Late-Game
- **Pacing:** Early–Mid game cepat & mudah agar pemain baru cepat ketagihan; memasuki Late-Game melambat & lebih sulit sehingga butuh strategi/grinding.

| Tier Mode | Fase Tema | Total Layer | Isi & Aturan Progresi |
| :--- | :--- | :---: | :--- |
| **Easy** | **Pirate Murni** | **3 Layer** | Aset, kapal, musuh, class murni bajak laut. Eskalasi visual & power intuitif (makin besar/kokoh). |
| **Medium** | **Pirate Murni** | **3 Layer** | Tantangan bajak laut lanjutan; tetap mengunci tema agar mental model pemula tidak tabrakan. |
| **Hard** | **Gerbang Transisi (Pirate Murni)** | **4 Layer** | Puncak fase bajak laut. **Menang Mode Hard ≥ 1x** mengaktifkan flag permanen `UnlockedLateGame = true`. |
| **Extreme** | **Ekspansi Fantasi (Late-Game)** | **4 Layer** | Terbuka setelah `UnlockedLateGame = true`. Berisi musuh & boss fantasi. |

- **Konten Terbuka saat `UnlockedLateGame = true`:**
  1. Akses **Mode Extreme**.
  2. Pembelian **Class High-Tier** (masing-masing memiliki **1 Active Skill unik**), kapal, komponen, dan Crew AI bertema Ekspansi Fantasi (misal: Kapal Orc, Class Vampire) dengan identitas & gaya main unik (bukan sekadar kenaikan stat linear).
  3. Akses fitur endgame **Gacha Reroll Stats**.

## 6. Gacha Reroll Stats
- **Cakupan:** Berlaku untuk semua item/entitas upgradable **KECUALI Buff** (termasuk item/class **Early–Mid maupun Late-Game** setelah `UnlockedLateGame = true` — berlaku pada Class, Komponen Kapal, dan Ship Crew AI).
- **Base Stat Tetap saat Beli:** Pembelian pertama tidak RNG (contoh: Class *Vampire* langsung mendapat stat dasar tetap `10% lifesteal`).
- **Mekanik Reroll:**
  - Bayar menggunakan **Black Pearl** (bisa dari Quest, Event, atau dibeli pakai **Robux**; tidak grindable) untuk mengundi angka stat lebih besar.
  - Wajib sediakan tombol pilihan **"Simpan Stat Lama / Pakai Stat Baru"** setelah roll.
- **Syarat Khusus Class:** Pemain wajib mencapai level **Proficiency** tertentu pada Class tersebut sebelum bisa membuka Gacha Reroll Stats-nya. **Proficiency** naik dari aktivitas in-game pada umumnya (mengalahkan musuh, objektif, dll. saat memakai Class tersebut).

## 7. Monetisasi (Pay-to-Progress)
- **Starter Bundles Permanen:** Paket agar pemain langsung memulai setiap sesi dengan tool/senjata lebih baik di spawn (contoh: Tier 1 weapon). **Aturan Perilaku:** Diperlakukan **sama persis** dengan tool Hotbar lainnya (bisa jatuh saat mati, tidak ada perlakuan khusus selain langsung didapat di spawn).
- **Black Pearl (Robux):** Dapat dibeli menggunakan Robux (selain dari Quest & Event).
- **Item Premium Eksklusif (Paywall / Non-Grindable):** Kapal premium, meriam premium, dll.
- **Buff Premium:** Buff permanen khusus berbayar.
- **Instant Revive:** `10 Robux` untuk langsung bangkit dengan Full HP saat *Incapacitate* ([[Systems_and_UX]]).
