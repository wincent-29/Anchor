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

- **Universal Ship Barrels:** Setiap barrel di kapal bersifat **universal** — semua barrel kapal berbagi **satu stok kru** untuk semua resource (Wood, Food, Cannonball, Bullet) ([[Systems_and_UX]]). Jumlah slot stok dan jumlah barrel ditentukan oleh komponen **Hull**.
- **Arsitektur Modular Hull (Acuan Tier 1):**
  - **Bentuk `StarterShip`:** lambung kayu gemuk membulat, panjang ±3× lebar; haluan lancip lebih tinggi dari tengah, buritan rata berbentuk U. Pagar tebal yang merendah di tengah, dek satu lantai tanpa kabin, satu tiang bulat di tengah. Dua bukaan meriam (satu per sisi, **tidak sejajar**), 2 slot barrel dekat haluan, kemudi dekat buritan, tangga tali di starboard, daun kemudi berengsel besi, papan nama & lentera di buritan. Kayu hangat berserat PBR, besi aus, tali.
  - **Dek Datar (*Flat-Deck*):** Diutamakan untuk Hull awal agar pergerakan karakter di kapal bergerak tetap lancar dan intuitif di mobile.
  - **Titik Pasang Modular:** Setiap Hull menyediakan slot `Attachment` untuk **Helm** (buritan), **Sail** (tiang utama), **Figurehead** (ujung haluan / *bow*), **Cannon** (bukaan pagar lambung port/starboard), dan **Universal Barrel** (di dek), ditambah tangga tali (*rope ladder*) di sisi lambung untuk naik dari air.
- **Transmog System:** Pemain bisa memakai stat dari Komponen A tetapi menampilkan visual dari skin Komponen B/C yang sudah dimiliki (mencegah tampilan kapal "berantakan" akibat build meta).
- **Ship Nameplate:** Ditempatkan di papan buritan (*stern*) kapal agar pemain bisa menamai kapalnya sendiri untuk imersi/RP. **WAJIB** difilter menggunakan `TextService:FilterStringAsync` di server sebelum disimpan atau ditampilkan ke pemain lain (`AGENTS.md`).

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
  - **UI Speedometer:** Seluruh pemain di atas kapal mendapat kecepatan kapal di bar kecil tengah atas, dan cincin HP di ikon kapal ([[Systems_and_UX]] bagian 1).
- **Grounding (Gaya *Sea of Thieves*) & Dorong Kapal:**
  - Masuk perairan dangkal atau menabrak daratan membuat kapal melambat lalu berhenti (*stranded*), bukan langsung hancur/despawn.
  - Memaksakan kapal terus melaju saat kandas menimbulkan damage ke hull.
  - **Bebaskan Kapal (`ProximityPrompt` "Dorong Kapal"):** Ditempatkan di sisi lambung untuk memberi gaya dorong terukur menjauhi daratan. **Dilarang** mengandalkan fisika tabrakan badan karakter Roblox (rawan bug & melontarkan pemain).
- **Kapal Tenggelam/Hancur:** Kapal respawn kembali ke dermaga Fort, tetapi **seluruh Resource dan Treasure yang sedang dibawa di kapal hilang**.
- **Detail Implementasi Tahap 1** *(AI)* (Implemented 2026-12-11; angka di `Config.Ships`):
  - **Kemudi:** prompt "Take the Helm" di `HelmSeat` (hanya anggota kru; `CanTouch`/`CanCollide` mati agar tidak auto-sit/tersangkut); lepas lewat aksi `LeaveHelm` (`E`, `Space`, `ButtonB`, atau tombol sentuh `Leave Helm`) — karakter berdiri mulus di tempat mengikuti kecepatan kapal **tanpa melompat**, dan kamera meluncur halus masuk/keluar Drone View. Saat di kemudi, kamera Drone View bisa diputar 360° & diatur sudut vertikal (`18°..72°`) sambil tetap menjaga jarak zoom konstan (klik kanan mouse / seret layar sentuh / stik kanan gamepad). Hanya satu juru mudi; pemain lain bebas bergerak di dek.
  - **Momentum Dek (`DeckCarry`):** saat pemain melompat di atas kapal yang sedang melaju/berbelok, simulasi bersama mempertahankan kecepatan linear + tangensial kapal dan kendali udara relatif terhadap dek selama berada di atas kapal; otomatis dilepas saat mendarat atau melompat keluar sisi kapal.
  - **2 Mode Gerak & Throttle W/S:** Kapal hanya memiliki 2 mode — **`Anchored`** (`TargetSpeed = 0`) dan **`Sailing`** (`TargetSpeed > 0`). Menekan `W` / `Speed +` menambah kecepatan target `+1` (tahan untuk auto-repeat sampai `MaxSpeed`), menekan `S` / `Speed -` mengurangi `-1` hingga `0` (`Anchored`); saat tombol dilepas, kecepatan tetap bertahan. Belok dengan `A`/`D` atau `<`/`>`; kapal tetap tidak bisa mundur.
  - **Kandas (revisi user 2026-12-11):** kapal **hanya kandas saat ujung haluan benar-benar menyentuh daratan** (Part `Ground`, cek `ContactDistance` 2 stud + kecepatan × 0.06 dtk di depan haluan). Cincin beting (`Shoal`) kini hanya visual (`Grounding.ShoalGrounds = false`), sehingga kapal bisa **merapat ke pantai lalu berhenti (`Anchored`) tanpa dianggap kandas** — pemain bisa turun ke pulau. Saat menabrak daratan kapal berhenti cepat (`Deceleration 80`); kemudi tetap bisa dibelokkan (`× 0.6`) agar bisa lepas sendiri tanpa Push. Damage hanya bila kapal masih `Sailing` (`TargetSpeed > 0`) sambil menempel daratan.
  - **Push Ship:** prompt di kedua sisi lambung, muncul hanya saat kandas; mendorong kapal mundur pelan beberapa detik (cooldown).
  - **Server Authority:** simulasi kapal dijalankan bersama di server & klien (prediksi), jadi kemudi terasa instan tanpa memberi klien kuasa atas posisi kapal.

### 3.1 Renang di Permukaan Ombak *(AI)* (permintaan user 2026-12-11)
- Pemain yang jatuh/terjun ke laut berenang **di permukaan ombak yang terlihat** (bukan di Terrain Water tersembunyi di `SeaLevel - 3.8`), ikut naik-turun ombak Gerstner (`GameShared/SwimSimulation`, Server Authority + `time()`).
- Cara kerja: root di bawah permukaan ombak → state `Swimming` dipaksa (state darat dimatikan sementara) + AlignPosition Y `SwimFloat` menahan root `1.1` stud di bawah permukaan; gerak horizontal tetap kontrol renang bawaan.
- **Menyelam:** arahkan kamera/stik ke bawah (atau sudah > 6 stud di bawah) → tarikan permukaan dilepas.
- **Keluar air:** tekan Jump di dekat permukaan → dorongan naik `42` stud/dtk, cukup untuk naik ke tepi pulau/Fort. Angka di `Config.Waves.Swim`.
- Terrain Water sengaja tetap di bawah palung ombak agar visualnya tidak menembus ombak dan dek kapal tidak "kebanjiran" saat kapal turun di palung.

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
- **Gaya Arsitektur Fortress & Dermaga:** ikuti [[World_Art_Rules]] bagian 5–6 (ukuran, kit modular, interior, kolisi, dermaga kayu). Dengan *footprint* yang sama, visual naik mengikuti level upgrade Fort: palisade kayu → benteng batu potong → citadel bertingkat *(AI)*.
- **Pertahanan:** Diisi oleh [[Entities_and_AI|Fortress Garrison NPC]]. Tidak ada serangan berkala ke Fort saat eksplorasi — serangan besar ke Fort hanya terjadi pada **Final Siege** ([[Entities_and_AI]]).
- **Merchant Fort:**
  - Tempat jual Treasure menjadi Gold, beli item/Garrison NPC, dan tukar Resource.
  - **Jual Treasure (keputusan user 2026-12-13, greybox):** peti **tidak perlu dibawa** ke depan Merchant. Mendekati Merchant langsung membuka panel berisi daftar peti milik kru, dengan pilihan **jual satu** atau **jual semua**. Sumber data: `ReplicatedStorage.CrewTreasures` (terisi otomatis begitu peti dipegang atau masuk kapal).
  - **Pembagian Gold (keputusan user 2026-12-13, greybox):** Gold **terpisah per pemain**, bukan dompet kru. Hasil jual Treasure dibagi rata ke semua pemain di sesi. Contoh: Treasure 50 Gold dengan 5 pemain = 10 Gold per orang. *(AI)* Hasil bagi yang tidak bulat dibulatkan ke atas, supaya tidak ada Gold yang hilang.
  - Pemain bisa mengirim Gold miliknya ke pemain lain lewat Action Menu ([[Systems_and_UX]] bagian 2).
  - *(AI)* Peti di dek baru bisa dijual kalau kapal berada di dekat merchant, dan peti yang dipegang kalau pembawanya berada di dekat merchant. Jadi perjalanan pulang tetap berisiko.
  - **Stok terbatas**, di-reset otomatis setiap **5 menit**.
  - **Merchant di pulau besar (keputusan user 2026-12-13, greybox):** merchant juga muncul di beberapa pulau besar dengan stok lebih terbatas. *(AI)* Pulau Tipe 3, 1–2 per peta; hanya menjual barang, sedangkan Treasure tetap dijual di Fortress.
  - Semua jenis merchant memakai satu sistem; barang, harga, stok, dan letaknya diatur di `Config.Merchant`.
- **Fort Barrels:** Penyimpanan raw material berkapasitas besar (satu stok bersama, slot jauh lebih banyak daripada kapal).
