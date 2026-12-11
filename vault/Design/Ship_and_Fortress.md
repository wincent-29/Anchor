# Ship & Fortress

> [!NOTE]
> **Status:** Sebagian Implemented — bagian 3 (pergerakan kapal, kandas, Push, respawn dermaga) ada di `code/src/game/` sejak 2026-12-11; bagian lain masih Planned (Blueprint)  
> Terkait: [[00_Start_Here]] | [[Core_Loop_and_Progression]] | [[Entities_and_AI]] | [[Systems_and_UX]] | [[Ship_Components_and_Tools]]

## 1. Komponen Kapal, Transmog & Nameplate
| Komponen | Fokus Fungsi |
| :--- | :--- |
| **Helm** | Passive buff untuk **pemain** |
| **Hull** | Inti & bentuk fisik kapal: HP/Defense, jumlah bagian hull (dinamis makin besar), kapasitas pemain/slot kru, kapasitas meriam & barrel, bonus slot [[Entities_and_AI\|Ship Crew AI]] |
| **Sail** | Kecepatan & mobilitas kapal |
| **Cannon** | Daya hancur / damage serangan kapal |
| **Figurehead** | Passive buff untuk **kapal** |

- **Universal Ship Barrels:** Setiap barrel di kapal bersifat **universal** — satu barrel dapat menampung semua jenis raw resource (Makanan, Kayu, Amunisi) sekaligus ([[Systems_and_UX]]). Jumlah slot barrel di kapal ditentukan oleh komponen **Hull**.
- **Arsitektur Modular Hull (Acuan Tier 1 — [[Ref_Ship_Beginner_Hull]]):**
  - **Dek Datar (*Flat-Deck*):** Diutamakan untuk Hull awal agar pergerakan karakter di kapal bergerak tetap lancar dan intuitif di mobile.
  - **Titik Pasang Modular:** Setiap Hull menyediakan slot `Attachment` untuk **Helm** (buritan), **Sail** (tiang utama), **Figurehead** (ujung haluan / *bow*), **Cannon** (bukaan pagar lambung port/starboard), dan **Universal Barrel** (di dek), ditambah tangga tali (*rope ladder*) di sisi lambung untuk naik dari air.
- **Transmog System:** Pemain bisa memakai stat dari Komponen A tetapi menampilkan visual dari skin Komponen B/C yang sudah dimiliki (mencegah tampilan kapal "berantakan" akibat build meta).
- **Ship Nameplate:** Ditempatkan di papan buritan (*stern*) kapal agar pemain bisa menamai kapalnya sendiri untuk imersi/RP. **WAJIB** difilter menggunakan `TextService:FilterStringAsync` di server sebelum disimpan atau ditampilkan ke pemain lain ([[01_LLM_Rules]]).

## 2. Sistem Repair Kapal (Bagian Hull Dinamis & 5 Tingkat Lubang Air)
- **Representasi HP & Bagian Hull Dinamis:** Karena **Hull** adalah inti & bentuk fisik kapal, **jumlah bagian hull bersifat dinamis** — semakin besar Hull, semakin banyak bagian hull-nya (contoh Hull standar: `900 HP` dibagi menjadi `6 bagian` × `150 HP`). Total HP semua bagian tidak harus lebih besar dari total HP kapal.
- **Distribusi Kerusakan:** Serangan meriam merusak **bagian hull secara acak** (tidak harus sesuai titik benturan fisik) dan memunculkan lubang air.
- **Spillover:** Jika HP satu bagian sudah `0`, serangan berikutnya tidak lagi memperbesar lubang bagian tersebut melainkan berpindah ke bagian lain.
- **5 Tingkat Lubang Air:**
  - Semakin besar tingkat lubang (`Tingkat 1–5`), semakin banyak **Kayu** yang dibutuhkan untuk memperbaikinya (contoh: Tingkat 2 membutuhkan 2 Kayu).
  - **Water Leak DOT:** Lubang yang dibiarkan bocor menghasilkan *Damage Over Time* yang besarnya mengikuti **jumlah + tingkat** lubang aktif.
- Dapat diperbaiki manual oleh pemain (interaksi langsung dengan lubang menggunakan Kayu di Bag) atau oleh **Repair AI** ([[Entities_and_AI]]).

## 3. Pergerakan Kapal, Grounding & Kehancuran
- **Kontrol di Helm:** Kamera berubah menjadi **Drone View** di atas kapal agar jarak pandang luas.
- **Aturan Fisika Kapal:**
  - Kapal **tidak bisa mundur**.
  - **Dynamic Turning:** Semakin cepat kapal melaju, semakin lambat radius beloknya.
  - **UI Speedometer:** Seluruh pemain di atas kapal mendapat indikator kecepatan & meteran kapal.
- **Grounding (Gaya *Sea of Thieves*) & Dorong Kapal:**
  - Masuk perairan dangkal atau menabrak daratan membuat kapal melambat lalu berhenti (*stranded*), bukan langsung hancur/despawn.
  - Memaksakan kapal terus melaju saat kandas menimbulkan damage ke hull.
  - **Bebaskan Kapal (`ProximityPrompt` "Dorong Kapal"):** Ditempatkan di sisi lambung untuk memberi gaya dorong terukur menjauhi daratan. **Dilarang** mengandalkan fisika tabrakan badan karakter Roblox (rawan bug & melontarkan pemain).
- **Kapal Tenggelam/Hancur:** Kapal respawn kembali ke dermaga Fort, tetapi **seluruh Resource dan Treasure yang sedang dibawa di kapal hilang**.
- **Detail Implementasi Tahap 1** *(AI)* (Implemented 2026-12-11; angka di `Config.Ships`):
  - **Kemudi:** prompt "Take the Helm" di `HelmSeat` (hanya anggota kru; `CanTouch`/`CanCollide` mati agar tidak auto-sit/tersangkut); lepas lewat aksi `LeaveHelm` (`E`, `Space`, `ButtonB`, atau tombol sentuh `Leave Helm`) — karakter berdiri mulus di tempat mengikuti kecepatan kapal **tanpa melompat**, dan kamera meluncur halus masuk/keluar Drone View. Saat di kemudi, kamera Drone View bisa diputar 360° & diatur sudut vertikal (`18°..72°`) sambil tetap menjaga jarak zoom konstan (klik kanan mouse / seret layar sentuh / stik kanan gamepad). Hanya satu juru mudi; pemain lain bebas bergerak di dek.
  - **Momentum Dek (`DeckCarry`):** saat pemain melompat di atas kapal yang sedang melaju/berbelok, simulasi bersama mempertahankan kecepatan linear + tangensial kapal dan kendali udara relatif terhadap dek selama berada di atas kapal; otomatis dilepas saat mendarat atau melompat keluar sisi kapal.
  - **2 Mode Gerak & Throttle W/S:** Kapal hanya memiliki 2 mode — **`Anchored`** (`TargetSpeed = 0`) dan **`Sailing`** (`TargetSpeed > 0`). Menekan `W` / `Speed +` menambah kecepatan target `+1` (tahan untuk auto-repeat sampai `MaxSpeed`), menekan `S` / `Speed -` mengurangi `-1` hingga `0` (`Anchored`); saat tombol dilepas, kecepatan tetap bertahan. Belok dengan `A`/`D` atau `<`/`>`; kapal tetap tidak bisa mundur.
  - **Kandas:** dicek dari titik di depan haluan; dasar laut lebih dangkal dari `Draft` kapal = kandas. Setiap pulau dikelilingi **cincin beting** agar kapal kandas sebelum menabrak daratan. Damage hanya bila kapal masih di mode `Sailing` (`TargetSpeed > 0`) saat sudah berhenti.
  - **Push Ship:** prompt di kedua sisi lambung, muncul hanya saat kandas; mendorong kapal mundur pelan beberapa detik (cooldown).
  - **Server Authority:** simulasi kapal dijalankan bersama di server & klien (prediksi), jadi kemudi terasa instan tanpa memberi klien kuasa atas posisi kapal.

## 4. Sistem Meriam (Manual Minigame vs Cannoneer AI)
- **Alur Manual:**
  1. **Klaim Meriam:** Pemain mengambil alih & mengunci meriam (mencegah dipakai 2 pemain bersamaan; validasi server).
  2. **Kamera Bird's-Eye:** Kamera naik seperti drone; pemain memilih target dengan *cone angle*.
  3. **Timing Bar Minigame:** Indikator bergerak di bar layar; pemain menekan tombol tembak di zona target:
     - **Zona Miss:** Gagal/meleset.
     - **Zona Normal:** `0.5x – 1.0x` damage.
     - **Zona Sempurna:** `1.1x – 1.3x` damage.
  4. **Feedback & Jeda:** Damage dihitung di server sesuai zona akurasi + efek hit memuaskan dan SFX *crunchy* (dengan variasi pitch/PlaybackSpeed).
- **Otomatisasi:** Dapat didelegasikan ke **Cannoneer AI** ([[Entities_and_AI]]) untuk pertahanan otomatis.

## 5. Fortress (Layer 1) & Merchant
- **Jantung Sesi:** Markas tetap di pusat map (Layer 1). Bisa diperbaiki menggunakan **Kayu** dan di-upgrade menggunakan **Gold**. Jika HP Fort mencapai `0`, sesi berakhir (**Kalah**).
- **Pertahanan:** Diisi oleh [[Entities_and_AI|Fortress Garrison NPC]]. Tidak ada serangan berkala ke Fort saat eksplorasi — serangan besar ke Fort hanya terjadi pada **Final Siege** ([[Entities_and_AI]]).
- **Merchant Fort:**
  - Tempat jual Treasure menjadi Gold, beli item/Garrison NPC, dan tukar Resource.
  - **Stok terbatas**, di-reset otomatis setiap **5 menit**.
- **Fort Barrels:** Penyimpanan raw material berkapasitas besar (stack jauh lebih banyak dari Bag pemain, bisa memakai slot kosong tambahan).
