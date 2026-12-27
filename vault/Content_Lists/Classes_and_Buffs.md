# Content List: Classes, NPCs, Buffs & AI Crew

> [!NOTE]
> **Status:** Planned (Template Kosong — Isi Bertahap)  
> **Mau menambah isi?** Formulir & alurnya di [[Content_Workflow]].  
> Terkait: [[00_Start_Here]] | [[Core_Loop_and_Progression]] | [[Entities_and_AI]] | [[Config_Design]]  
> **Aturan Tema:** Early–Mid = Pirate Murni | Late (`UnlockedLateGame = true`) = Ekspansi Fantasi. High-Tier Class punya 1 Active Skill + Proficiency Gate untuk Reroll.

> [!IMPORTANT]
> **Istilah (klarifikasi user 2026-12-11):** Pemain memakai **Class**. Istilah **Role** HANYA dipakai untuk **Ship Crew AI** (peran AI di kapal, misal Cannoneer, Repair). Jangan menyebut class pemain sebagai "role".

## 1. Player Classes
> Dimiliki permanen di profil (`Classes.Owned`), class aktif di `Classes.Equipped`; dipilih saat Pre-Departure Staging. Config: `Shared.Config.Classes` (`ClassesConfig.luau`).

| ID | Nama Class | Fase Tema | Tier | Passive / Kapasitas | Active Skill (High-Tier) | Base Stat (Rerollable) | Harga / Unlock | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `Deckhand` | Deckhand *(AI)* | Pirate | Starter (pemula) | Generalis tanpa spesialisasi; kapasitas Bag standar (`BagCapacityMultiplier` = 1 untuk semua resource) | — | — (tidak di-reroll) | **Gratis** — otomatis dimiliki semua pemain | `[x] Implemented` |
| `TBD` | *(Contoh GDD: Repairman)* | Pirate | Early | +Max Wood Bag | — | TBD | TBD | `[ ] Draft` |
| `TBD` | *(Contoh GDD: Vampire)* | Fantasy | High-Tier | Lifesteal saat serang | TBD | `10% Lifesteal` | `UnlockedLateGame` | `[ ] Draft` |

> **Class pembawa kapal sekutu (keputusan user 2026-12-28, Planned):** sebagian class membawa kapal sekutu beserta kaptennya ke pelayaran. Ini satu-satunya jalan mendapat sekutu dari Lobby; selebihnya dari cerita. Class mana dan harganya belum ditentukan. Aturan armada: [[Ship_and_Fortress]] 7.

## 2. Ship Crew AI (Permanen — Kapal & Pulau)
> Simpan di DataStore Lobby. Mengisi Slot Player kosong atau Bonus AI Slot. Bisa di-reroll. **Hanya Ship Crew AI yang punya Role.** Semua AI boleh ikut turun ke pulau; **Role tidak membatasi tugas (revisi user 2026-12-18):** semua AI melakukan semua pekerjaan dengan paket tool yang sama; Role hanya memberi satu kelebihan (angka di `AICrewConfig.Roles.<Role>.Ability`). Perilaku & perintah: [[Entities_and_AI]] 1.1.

| ID | Nama Crew AI | Fase Tema | Role (kelebihan) | Gimmick & Base Stat | Harga (Pearl / Black Pearl / Robux) | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `Deckhand` *(AI: nama)* | Starter gratis (keputusan user 2026-12-18) | Pirate | *(AI)* Deckhand | *(AI)* +2 slot tas | Gratis | `[ ] Draft` (greybox jalan) |
| `TBD` | *(AI: contoh)* Boarder | Pirate | Boarder | *(AI)* 20% peluang serangan melee 2× damage | TBD | `[ ] Draft` |
| `TBD` | *(Contoh GDD: Cannoneer AI)* | Pirate | Cannoneer | 25% peluang menembak tanpa menghabiskan Cannonball (ide user, angka *(AI)*) | TBD | `[ ] Draft` |
| `TBD` | *(Contoh GDD: Repair AI)* | Pirate | Repair | Menambal 2× lebih cepat (ide user, angka *(AI)*) | TBD | `[ ] Draft` |

## 3. Fortress Garrison NPC (Daftar NPC Penjaga Fort — Per-Sesi)
> Guard = NPC yang **diselamatkan dari pulau atau didapat selama perjalanan** (keputusan user 2026-12-19; tidak lagi dibeli dengan Gold). Tanpa gimmick dan tanpa inventory; stat & senjatanya naik lewat Barracks. Cara kerja: [[Entities_and_AI]] 1.2.

| ID | Nama Guard | HP | Senjata | Didapat dari | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `TBD` | — | — | — | Pulau Tipe 2 ke atas (orangnya per pulau: [[World_and_Enemies]] 2) | `[ ] Draft` |

## 4. Buffs Permanen (Lobby & Premium)
> **Aturan:** Buff **TIDAK** termasuk sistem Gacha Reroll Stats.

| ID | Nama Buff | Kategori (Free/Premium) | Efek per Level | Max Level | Biaya Upgrade (Pearl / Robux) | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `TBD` | — | — | — | — | — | `[ ] Draft` |
