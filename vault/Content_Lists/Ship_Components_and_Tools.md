# Content List: Ship Components & Tools

> [!NOTE]
> **Status:** Planned (Template Kosong — Isi Bertahap)  
> Terkait: [[00_Start_Here]] | [[Ship_and_Fortress]] | [[Systems_and_UX]] | [[Core_Loop_and_Progression]] | [[Config_Design]]  
> **Mau menambah isi?** Formulir & alurnya di [[Content_Workflow]].  
> **Aturan:** Semua komponen kapal mendukung **Transmog**; **Gacha Reroll Stats** hanya untuk komponen high-tier (setelah `UnlockedLateGame`). **Cannon dan Sail punya jumlah** (satu kapal memakai lebih dari satu), lihat [[Ship_and_Fortress]] bagian 1.

## 1. Hull (Inti & Bentuk Kapal — HP, Jumlah Bagian Dinamis, Kapasitas Kru/Cannon/Barrel, Bonus AI Slot)
> **Catatan Barrel:** Semua barrel membuka **satu stok kru bersama** (Wood, Food, Cannonball, Bullet); jumlah slot mengikuti Hull, isi per stack di `Config.Resources` (lihat [[Systems_and_UX]]). `StarterHull` *(AI)*: 24 slot.

| ID | Nama Hull | Fase Tema | Total HP (Jumlah Bagian) | Max Player Slot | Slot Cannon | Slot Sail | Slot Barrel | Bonus AI Slot | Harga / Sumber | Status |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| `StarterHull` | Starter Hull *(Tier 1 Flat-Deck — [[Ref_Ship_Beginner_Hull]])* | Pirate | `1200` *(AI)* (bagian `6×150`) | `4` *(sementara)* | `2` | `1` | `1` | TBD | Starter | `[x] Terpasang` |
| `TBD` | *(Contoh GDD: Orc Hull)* | Fantasy | TBD *(bagian lebih banyak)* | TBD | TBD | TBD | TBD | TBD | `UnlockedLateGame` | `[ ] Draft` |

## 2. Helm (Passive Buff untuk Kapal)
| ID | Nama Helm | Fase Tema | Passive Buff Kapal (Base Stat) | Harga / Sumber | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `StarterHelm` *(AI)* | Starter Helm | Pirate | — (roda kayu polos) | Starter | `[x] Terpasang` |

## 3. Sail (Kecepatan & Mobilitas Kapal)
| ID | Nama Sail | Fase Tema | Speed Bonus | Turn Modifier | Harga / Sumber | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `StarterSail` *(AI)* | Starter Sail | Pirate | — (kain putih polos) | — | Starter | `[x] Terpasang` |

## 4. Cannon (Daya Hancur Kapal)
| ID | Nama Cannon | Fase Tema | Base Damage | Reload / Cooldown | Efek Khusus | Harga / Sumber | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `StarterCannon` *(AI)* | Starter Cannon | Pirate | 60 *(AI)* | 3 dtk *(AI)* | — | Starter | `[x] Terpasang` |

## 5. Figurehead (Passive Buff untuk Pemain)
| ID | Nama Figurehead | Fase Tema | Passive Buff Pemain (Base Stat) | Harga / Sumber | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TBD` | — | — | — | — | `[ ] Draft` |

## 6. Tools (Hotbar In-Game — Tidak Bisa Disimpan di Barrel Kapal)
> Tier tool yang ditemukan mengikuti urutan pulau yang dikunjungi ([[Map_and_Exploration]] 4.2) dan bisa dinaikkan di Blacksmith ([[Systems_and_UX]] 1.1). Tool dari Starter Bundle diperlakukan sama dengan tool lain (hanya langsung didapat di spawn). *(Paid Courier ditunda pasca-MVP.)*

| ID | Nama Tool | Kategori | Tier / Layer Muncul | Damage / Fungsi | Starter Bundle? | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `ShovelT1` | Shovel | Utility | Tier 1 | Menggali tanda X (5 galian *(AI)*) + senjata jarak dekat 15 damage *(AI)* | **Bawaan semua pemain** | `[/] Greybox` |
| `ShovelT2` | Iron Shovel *(AI)* | Utility | Tier 2 / titik tool di pulau | 2x lebih cepat menggali + 22 damage *(AI)* | Tidak | `[/] Greybox` |
| `CutlassT1`–`T3` *(AI)* | Cutlass | Melee | Tier 1–3 | 18 / 24 / 31 damage, jeda 0,5 dtk, jarak 9 stud *(AI)*; baru bisa didapat dari panel DEV | TBD | `[/] Greybox` |
| `FlintlockT1` | Flintlock | Ranged | Tier 1 / titik tool di pulau | 35 damage, jarak 150 stud, 1 `Bullet` per tembakan; bonus 8 Bullet saat diambil *(AI)* | Tidak | `[/] Greybox` |
| `TBD` | *(Contoh GDD: Shotgun)* | Ranged | Mid | Pakai `Bullet` | Tidak | `[ ] Draft` |
| `TBD` | *(Contoh GDD: Compass / Map)* | Utility | Utility | Navigasi | Tidak | `[ ] Draft` |

### 6.1 Isi Tiap Tier (Keputusan user 2026-12-15, Planned)
> Satu baris = satu jenis tool. Active Skill opsional dan hanya di Tier 3; tulis `Tidak ada` bila tool-nya tidak punya. Formulir: [[Content_Workflow]] 4.5 (tool baru) & 4.11 (tier tool yang sudah ada).

| Tool | Tier 1 | Tier 2 menambah | Tier 3 menambah | Active Skill (Tier 3) | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Shovel | 15 damage, 5 galian *(AI)* | 2x lebih cepat menggali, 22 damage *(AI)* | TBD | TBD | Tier 1–2 `[/] Greybox` |
| Flintlock | 35 damage, jarak 150 stud *(AI)* | TBD | TBD | TBD | Tier 1 `[/] Greybox` |
| Cutlass | 18 damage *(AI)* | 24 damage *(AI)* | 31 damage *(AI)* | **Slash Dash** (nama *(AI)*; keputusan user 2026-12-20, gaya Sea of Thieves): tahan min. 0,7 dtk → lepas → melesat lurus 28 stud *(AI)* sambil menebas; **menembus dan mengenai semua musuh di jalurnya**, lebar jalur ±7 stud *(AI)*, tiap musuh kena sekali. Sesudahnya membungkuk ±0,5 dtk *(AI)* dan tidak bisa menyerang. 70 damage per musuh, cooldown 8 dtk *(AI)*. Tombol `R` / `L2` / tombol layar | `[/] Greybox`: skill, animasi, & SFX jalan di Main Game; model pedang masih balok |

## 7. Ship Component Sesi (Ditemukan di Pulau, Dipasang di Shipwright Fortress)
> Hanya berlaku selama sesi, berbeda dari komponen permanen di bagian 1–5. Dibawa seperti Treasure, efeknya sudah tertentu, dan tidak mengubah tampilan kapal. Aturan: [[Ship_and_Fortress]] 5.2. Formulir: [[Content_Workflow]] 4.12.

| ID *(AI)* | Nama (roleplay) | Efek | Tahap pulau muncul | Status |
| :--- | :--- | :--- | :--- | :--- |
| `SturdierWood` | Sturdier Wood | +150 HP kapal | TBD | `[ ] Draft` |
| `CleanRust` | Clean Rust | Damage meriam naik; angka awal +10% *(AI)* | TBD | `[ ] Draft` |
