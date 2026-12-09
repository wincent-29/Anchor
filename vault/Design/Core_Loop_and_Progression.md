# Core Loop & Progression

> [!NOTE]
> **Status:** Planned (Blueprint — Belum Ada Implementasi di `code/src/`)  
> Terkait: [[00_Start_Here]] | [[Map_and_Exploration]] | [[Ship_and_Fortress]] | [[Entities_and_AI]] | [[Systems_and_UX]] | [[Roles_and_Buffs]] | [[World_and_Enemies]]

## 1. Arsitektur 2-Place & Inspirasi
- **Inspirasi Utama:**
  - *99 Nights in the Forest*: `https://www.roblox.com/share?code=c4b6321115240f4b8d90f2bcdcf7c715&type=ExperienceDetails&stamp=1796542069222`
  - *Dead Rails*: `https://www.roblox.com/share?code=5b0932d94db3e545b9bbdd25b28d0eab&type=ExperienceDetails&stamp=1796542104946`
- **Place 1 — Lobby Server:**
  - Kapasitas: **15 pemain (15 kapal/plot)** per server.
  - Aktivitas: Daily Quest, Premium Shop, beli/kustomisasi kapal, upgrade buff permanen, rekrut [[Entities_and_AI|Ship Crew AI]], pamer plot di Dock, dan form up crew.
- **Place 2 — Main Game Server (Private):**
  - Kru diteleport dari Lobby ke private server khusus sesi mereka.

## 2. Dock, Plot Showcase & Matchmaking Lobby
- **Layout Dock:** Beberapa dock tersebar di pulau Lobby (tidak menumpuk 15–30 kapal di satu dermaga sempit). Bentuk dock bajak laut klasik dengan *finger pier* tegak lurus dari jalur utama membentuk *boat slips* individual (plot pemain).
- **Plot Showcase (Motivasi Pemula):** Menampilkan kapal paling keren milik pemain, papan statistik ([[Systems_and_UX]]), avatar (*mannequin*), dan pencapaian sebagai patokan *goals* pemain baru.
- **Hosting (via Map/Dock atau Tombol `"Play"`):**
  - Setting Host: Visibilitas (`Public` / `Private — Friends Only` / `Invite Only`), Jumlah Player (**dinamis mengikuti kapasitas komponen Hull kapal yang dipakai**), Game Mode, Level Requirement.
  - Menu `"Play"`: Host instan tanpa jalan ke kapal, daftar host aktif (termasuk yang `Private`), kirim invite (penerima dapat popup), `Join Crew` (Public) / `Ask to Join` (Private, pakai cooldown anti-spam).
- **Pre-Departure Staging (Di Kapal Sebelum Teleport):**
  - Terpicu saat semua slot terisi atau host memaksa mulai (opsional kustomisasi akhir):
  - **Host:** Kustom kapal, ganti mode, ganti role sendiri, kick pemain.
  - **Player Lain:** Ganti role sendiri, request ganti mode/kustom kapal, request pasang komponen kapal milik mereka sendiri.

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
| **Black Pearl** | Premium / Langka (**tidak grindable**) | Quest, Event, & **pembelian Robux** | Gacha Reroll Stats, item/role langka |

- **Formula Hadiah Akhir Sesi (Pearl & EXP):**
  - `30%` Performa pemain + `40%` Sejauh mana progres layer/pulau + `30%` Total value musuh yang dikalahkan.
  - *Catatan:* Berlaku pemotongan pro-rata diam-diam untuk Quickjoin dan penalti leaver untuk disconnect/leave ([[Systems_and_UX]]).

## 5. Fase Tema, Tier Mode & Syarat Unlock Late-Game
- **Pacing:** Early–Mid game cepat & mudah agar pemain baru cepat ketagihan; memasuki Late-Game melambat & lebih sulit sehingga butuh strategi/grinding.

| Tier Mode | Fase Tema | Total Layer | Isi & Aturan Progresi |
| :--- | :--- | :---: | :--- |
| **Easy** | **Pirate Murni** | **3 Layer** | Aset, kapal, musuh, role murni bajak laut. Eskalasi visual & power intuitif (makin besar/kokoh). |
| **Medium** | **Pirate Murni** | **3 Layer** | Tantangan bajak laut lanjutan; tetap mengunci tema agar mental model pemula tidak tabrakan. |
| **Hard** | **Gerbang Transisi (Pirate Murni)** | **4 Layer** | Puncak fase bajak laut. **Menang Mode Hard ≥ 1x** mengaktifkan flag permanen `UnlockedLateGame = true`. |
| **Extreme** | **Ekspansi Fantasi (Late-Game)** | **4 Layer** | Terbuka setelah `UnlockedLateGame = true`. Berisi musuh & boss fantasi. |

- **Konten Terbuka saat `UnlockedLateGame = true`:**
  1. Akses **Mode Extreme**.
  2. Pembelian **Role High-Tier** (masing-masing memiliki **1 Active Skill unik**), kapal, komponen, dan Crew AI bertema Ekspansi Fantasi (misal: Kapal Orc, Class Vampire) dengan identitas & gaya main unik (bukan sekadar kenaikan stat linear).
  3. Akses fitur endgame **Gacha Reroll Stats**.

## 6. Gacha Reroll Stats
- **Cakupan:** Berlaku untuk semua item/entitas upgradable **KECUALI Buff** (termasuk item/role **Early–Mid maupun Late-Game** setelah `UnlockedLateGame = true` — berlaku pada Role, Komponen Kapal, dan Ship Crew AI).
- **Base Stat Tetap saat Beli:** Pembelian pertama tidak RNG (contoh: Role *Vampire* langsung mendapat stat dasar tetap `10% lifesteal`).
- **Mekanik Reroll:**
  - Bayar menggunakan **Black Pearl** (bisa dari Quest, Event, atau dibeli pakai **Robux**; tidak grindable) untuk mengundi angka stat lebih besar.
  - Wajib sediakan tombol pilihan **"Simpan Stat Lama / Pakai Stat Baru"** setelah roll.
- **Syarat Khusus Role:** Pemain wajib mencapai level **Proficiency** tertentu pada Role tersebut sebelum bisa membuka Gacha Reroll Stats-nya. **Proficiency** naik dari aktivitas in-game pada umumnya (mengalahkan musuh, objektif, dll. saat memakai Role tersebut).

## 7. Monetisasi (Pay-to-Progress)
- **Starter Bundles Permanen:** Paket agar pemain langsung memulai setiap sesi dengan tool/senjata lebih baik di spawn (contoh: Tier 1 weapon). **Aturan Perilaku:** Diperlakukan **sama persis** dengan tool Hotbar lainnya (bisa jatuh saat mati, tidak ada perlakuan khusus selain langsung didapat di spawn).
- **Black Pearl (Robux):** Dapat dibeli menggunakan Robux (selain dari Quest & Event).
- **Item Premium Eksklusif (Paywall / Non-Grindable):** Kapal premium, meriam premium, dll.
- **Buff Premium:** Buff permanen khusus berbayar.
- **Instant Revive:** `10 Robux` untuk langsung bangkit dengan Full HP saat *Incapacitate* ([[Systems_and_UX]]).
