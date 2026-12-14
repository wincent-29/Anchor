# Content List: Ship Components & Tools

> [!NOTE]
> **Status:** Planned (Template Kosong — Isi Bertahap)  
> Terkait: [[00_Start_Here]] | [[Ship_and_Fortress]] | [[Systems_and_UX]] | [[Core_Loop_and_Progression]] | [[Config_Design]]  
> **Mau menambah isi?** Formulir & alurnya di [[Content_Workflow]].  
> **Aturan:** Semua komponen kapal mendukung **Transmog** dan **Gacha Reroll Stats** (setelah `UnlockedLateGame`). **Cannon dan Sail punya jumlah** (satu kapal memakai lebih dari satu), lihat [[Ship_and_Fortress]] bagian 1.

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
> Level tool mengikuti layer/area penemuan. Tool dari Starter Bundle diperlakukan sama dengan tool lain (hanya langsung didapat di spawn). *(Paid Courier ditunda pasca-MVP.)*

| ID | Nama Tool | Kategori | Tier / Layer Muncul | Damage / Fungsi | Starter Bundle? | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `ShovelT1` | Shovel | Utility | Tier 1 | Menggali tanda X (5 galian *(AI)*) + senjata jarak dekat 15 damage *(AI)* | **Bawaan semua pemain** | `[/] Greybox` |
| `ShovelT2` | Iron Shovel *(AI)* | Utility | Tier 2 / titik tool di pulau | 2x lebih cepat menggali + 22 damage *(AI)* | Tidak | `[/] Greybox` |
| `TBD` | *(Contoh GDD: Cutlass)* | Melee | Tier 1 | TBD | Opsional | `[ ] Draft` |
| `FlintlockT1` | Flintlock | Ranged | Tier 1 / titik tool di pulau | 35 damage, jarak 150 stud, 1 `Bullet` per tembakan; bonus 8 Bullet saat diambil *(AI)* | Tidak | `[/] Greybox` |
| `TBD` | *(Contoh GDD: Shotgun)* | Ranged | Mid | Pakai `Bullet` | Tidak | `[ ] Draft` |
| `TBD` | *(Contoh GDD: Compass / Map)* | Utility | Utility | Navigasi | Tidak | `[ ] Draft` |
