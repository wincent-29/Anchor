# Content List: World, Islands, Events, Enemies & Modes

> [!NOTE]
> **Status:** Planned (Template Kosong — Isi Bertahap)  
> **Mau menambah isi?** Formulir & alurnya di [[Content_Workflow]].  
> Terkait: [[00_Start_Here]] | [[Map_and_Exploration]] | [[Entities_and_AI]] | [[Core_Loop_and_Progression]] | [[Config_Design]]

## 1. Daftar Mode Permainan
| Mode | Fase Tema | Total Layer (Total Hex) | Kuota `[I]` / `[~]` per Layer | Global Timer | Syarat Unlock | Multiplier Reward | Status |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **Easy** | Pirate Murni | **3** (19 hex) | L2 `3/3`, L3 `6/6` | **35 menit** *(AI)* | Default | TBD | `[ ] Draft` |
| **Medium** | Pirate Murni | **3** (19 hex) | L2 `4/2`, L3 `8/4` | **45 menit** *(AI)* | TBD | TBD | `[ ] Draft` |
| **Hard** | Pirate Murni (Gate) | **4** (37 hex) | L2 `4/2`, L3 `7/5`, L4 `10/8` | **60 menit** *(AI)* | TBD | Menang 1x -> `UnlockedLateGame` | `[ ] Draft` |
| **Extreme** | Ekspansi Fantasi | **4** (37 hex) | L2 `4/2`, L3 `8/4`, L4 `11/7` | **70 menit** *(AI)* | `UnlockedLateGame = true` | TBD | `[ ] Draft` |

## 2. Daftar Pulau per Klasifikasi
> Aturan Kumulatif: Tipe lebih tinggi memiliki area/resource/treasure/musuh lebih besar & mewarisi gimmick tipe sebelumnya.

### Pulau Tipe 1 (Kecil — Fokus Resource)
| ID Prefab | Nama Pulau | Misi Beacon | Isi Utama | Layer Muncul | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TBD` | — | — | Resource + Musuh Darat | Layer 2+ | `[ ] Draft` |

### Pulau Tipe 2 (Quest & Bangunan Man-Made)
| ID Prefab | Nama Pulau | Misi Beacon / Quest | Hadiah / Struktur | Layer Muncul | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TBD` | — | — | — | Layer 2–3+ | `[ ] Draft` |

### Pulau Tipe 3 (Cerita / Event Besar)
| ID Prefab | Nama Pulau | Alur Cerita / Event | Misi Beacon | Layer Muncul | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TBD` | — | *(Contoh GDD: Bantu peradaban diserang)* | — | Layer 3+ | `[ ] Draft` |

### Chained Island (Maksimal 1 Rantai per Sesi — Wajib Ada Tipe 3)
| ID Chain | Nama Cerita | Pola Urutan Tipe | Ringkasan Alur Antar Pulau | Hadiah Akhir | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TBD` | — | *(Contoh: `1→3→2` / `3→3→1`)* | — | — | `[ ] Draft` |

> Kuota pulau disetujui user (2026-12-18) dan sama dengan `ModesConfig`. Global Timer diserahkan ke AI: mode yang lebih sulit dan berlayer lebih banyak diberi waktu lebih panjang. Angkanya sudah di `ModesConfig.GlobalTimerMinutes`; timernya sendiri dibuat bersama Final Siege.

### Final Island (Layer Terluar — Terkunci Sampai Semua Pulau Selesai)
| ID Prefab | Nama Final Island | Penjaga (Vessel/Darat) | Hadiah | Mode | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TBD` | — | Banyak Vessel | Tools Tier Tinggi (tanpa buff kru; Beacon-nya melemahkan boss & armadanya) | Semua / Per Mode | `[ ] Draft` |

## 3. Daftar Event Lautan
| ID | Nama Event | Jenis | Kondisi Trigger | Efek / Ancaman | Reward / Drop | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `AggressiveWave` | **Aggressive Wave** | Combat Kapal | Acak setelah waktu aman 7/7/5/5 menit + **semua player dekat kapal** ([[Entities_and_AI]] 2.1) | 1–6 Raider Sloop menyerang kapal pemain & Fortress | Gold + puing per kapal; Treasure belum | `[/] Greybox` |
| `TBD` | *(Contoh GDD: Badai)* | Cuaca | Acak saat berlayar | TBD | — | `[ ] Draft` |
| `TBD` | *(Contoh GDD: Kabut Tebal)* | Cuaca | Acak saat berlayar | TBD | — | `[ ] Draft` |
| `TBD` | *(Contoh GDD: Kraken)* | Monster Laut | Acak saat berlayar | TBD | TBD | `[ ] Draft` |

## 4. Daftar Musuh & Vessel
| ID | Nama | Kategori (`Roaming` / `Wave` / `Final Siege` / `Boss`) | Tipe (`Darat` / `Vessel`) | Fase Tema | Base HP / Damage | Drop | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `Skeleton` | Skeleton | Roaming | Darat | Pirate | 60 HP / 12 damage *(AI)* | 10 Gold untuk kru; 50% menjatuhkan Bullet/Food *(AI)* | `[/] Greybox` |
| `TBD` | *(Contoh GDD: Zombie / Pirate)* | Roaming | Darat | Pirate | TBD | Resource/Treasure | `[ ] Draft` |
| `PirateSloop` | Pirate Sloop | Roaming | Vessel | Pirate | 300 HP / 35 damage per peluru *(AI)* | 60 Gold untuk kru + puing berisi Wood, Cannonball, Bullet *(AI)* | `[/] Greybox` |
| `RaiderSloop` | Raider Sloop | Wave | Vessel | Pirate | 300 HP (×0,6–1,4) / 35 damage per peluru *(AI)* | 90 Gold untuk kru + puing seperti Pirate Sloop *(AI)* | `[/] Greybox` |
| `TBD` | *(Contoh GDD: Final Boss)* | Final Siege | Boss | Pirate / Fantasy | TBD | Win Condition | `[ ] Draft` |
