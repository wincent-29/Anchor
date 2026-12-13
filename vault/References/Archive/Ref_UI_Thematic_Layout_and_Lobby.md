# Reference: Desain UI Tematik, Layout Minimal & 3D Lobby Atraktif (*100 Crimson Nights*)

> **Sumber:** 5 screenshot game Roblox *100 Crimson Nights* (dikirim user)  
> **Tanggal:** `2026-12-11`  
> **Terkait Design:** [[Systems_and_UX]] / [[Core_Loop_and_Progression]] / [[Asset_Pipeline]] / [[01_LLM_Rules]] / [[Design_Backlog]] (`LB-01`, `LB-04`, `LB-05`, `LB-07`, `LB-08`, `SH-01`)  
> **Arahan User:** Ini adalah contoh konkret dari **desain tematik** yang diinginkan — **layout minimal, tidak overwhelm**, dan dipadukan dengan **3D Lobby yang menarik**. *(Catatan tema: referensi ini bergaya dark gothic; kita mengadopsi struktur layout, kualitas ornamen tematik, dan komposisi UX-nya, lalu menerjemahkannya ke tema **Pirate Murni** kita: kayu, perkamen, kuningan/emas, tali, dan besi tua).*

> **Untuk AI:** file gambar di catatan ini diblokir; pakai blok **Deskripsi gambar** di bawah tiap gambar *(AI, dari pengamatan 2026-12-12; ukuran adalah perkiraan visual)*. Gambar hanya untuk user di Obsidian.

---

## 1. Ringkasan Visual & Bedah 5 Layar

### A. Loading Screen (Atmosferik & Bersih)
![[Ref_UI_Thematic_Layout_Loading_2026-12-11.jpg]]

- **Deskripsi gambar:**
  - **Komposisi:** Kiri atas: logo game. Kanan tengah: bulan purnama besar di belakang kastel siluet di atas bukit. Bawah: siluet kerumunan dari belakang. Kiri bawah: judul tip, 1–2 baris isi tip, teks status, lalu progress bar selebar kira-kira sepertiga layar.
  - **Warna:** Biru malam dan ungu-merah gelap; satu-satunya warna menyala adalah merah di logo dan bar, serta putih kebiruan bulan.
  - **Detail:** Judul tip krem, isi tip abu terang dan kecil, progress bar tipis berbingkai gelap.
  - **Yang dipakai:** Satu ilustrasi siluet, satu tip, satu bar. Terjemahan bajak laut: siluet kapal dan pulau di depan bulan/matahari terbenam.
- **Komposisi:** Ilustrasi siluet layar penuh yang langsung membangun suasana (*mood*), logo tematik di kiri atas, lalu di kiri bawah hanya ada **1 tip gameplay singkat**, teks status (`Entering the world...`), dan **progress bar tipis** yang elegan.
- **Kekuatan UX:** Nol *clutter*; langsung memberi kesan game serius & dipoles dengan baik sejak detik pertama.

### B. Lobby HUD & 3D Environment (Minimal di UI, Kaya di Dunia 3D)
![[Ref_UI_Thematic_Layout_Lobby_2026-12-11.jpg]]

- **Deskripsi gambar:**
  - **Komposisi:** Kamera di belakang avatar; jalan melingkar menuju gerbang kastel bercahaya di tengah. Tombol menempel di kedua tepi, tengah layar kosong.
  - **Bentuk:** Tombol samping berupa belah ketupat dengan label huruf kapital di bawahnya. Tombol kanan atas berupa pita merah pendek 2×2 yang berselang-seling. `PLAY` pita terlebar, kira-kira seperlima lebar layar.
  - **Warna:** Dunia hitam-ungu dengan cahaya merah; UI merah tua, garis krem, teks krem.
  - **Detail:** Titik merah notifikasi di sudut kanan atas ikon; mata uang berupa tombol `+`, ikon bulan sabit biru, dan angka `33`, dengan `26 Blood Shards` kecil di bawahnya; nama area melayang berwarna neon berbeda (Shop, Classes, Hall of Legends).
  - **Yang dipakai:** Pembagian area tombol, ukuran `PLAY` yang dominan, dan landmark di garis pandang.
- **Layout HUD Minimal (Tengah Layar 100% Terbuka):**
  - **Sisi kiri (3 tombol ikon vertikal):** `CLASSES`, `SHOP`, `PASS` — bingkai tematik seragam + label singkat + titik merah notifikasi (*badge*).
  - **Sisi kanan (3 tombol ikon vertikal):** `DAILY`, `QUESTS`, `AWARDS`.
  - **Pojok kanan atas (grid 2×2 ringkas):** utilitas sekunder (`PROFILE`, `BLESSINGS`, `CODES`, `SETTINGS`).
  - **Pojok kiri bawah:** HUD mata uang (`+` tombol top-up + saldo utama, mata uang sekunder rapi di bawahnya).
  - **Bawah tengah:** Satu tombol CTA utama **`PLAY`** berbentuk pita/spanduk tematik — langsung jadi pusat perhatian tanpa menyaingi dunia 3D.
  - **Pojok kanan bawah:** Tombol `INVITE FRIENDS`.
- **3D Lobby yang Menarik & Diegetik:**
  - Ada *landmark* / titik fokus kuat di depan pemain dengan pencahayaan dramatis dan jalur lantai yang menuntun pandangan.
  - Area fisik seperti `SHOP`, `CLASSES`, dan `HALL OF LEGENDS` punya papan nama 3D diegetik yang terbaca jelas, ditambah papan leaderboard besar di sisi kanan.
  - Pemain tetap merasa Lobby itu seru dijelajahi, sementara HUD tidak menutupi pemandangan.

### C. Daily Rewards Modal (Grid Jelas & Latar Blur)
![[Ref_UI_Thematic_Layout_Daily_2026-12-11.jpg]]

- **Deskripsi gambar:**
  - **Komposisi:** Satu panel besar menutupi sekitar 85% lebar layar. Judul pita di atas, sub-judul minggu dengan panah kiri/kanan, grid 4 kartu di baris atas dan 3 kartu lebih lebar di baris bawah, baris status, lalu `CLOSE` menempel di sudut kanan bawah dan sedikit keluar bingkai.
  - **Bentuk:** Tiap kartu: kepala berisi `DAY n` di kiri dan jumlah di kanan, ikon di tengah, nama hadiah, lalu tombol/status penuh selebar kartu.
  - **Warna:** Panel abu-ungu gelap seperti batu retak, pita merah, teks krem; hari aktif berbingkai emas menyala.
  - **Detail:** Permata merah di sudut dan puncak bingkai, gembok perak untuk hari terkunci.
  - **Yang dipakai:** Anatomi kartu, hanya satu kartu yang menyala, dan hari ke-7 sebagai hadiah terbesar.
- **Fokus:** Latar belakang Lobby 3D di-*blur* (`BlurEffect`), menampilkan 1 panel modal di tengah dengan bingkai berornamen sudut dan tekstur usang (*weathered*).
- **Hierarki State yang Sangat Jelas:**
  - `CLAIMED` → redup/tenang.
  - `CLAIM` (hari aktif) → bingkai emas menyala (*glow*) + tombol pita kontras.
  - `LOCKED` → ikon gembok jelas di tengah kartu.
- **Ringkasan bawah:** Baris status singkat (`Day 3 is ready to claim · 2 day streak`) + tombol `CLOSE` besar di kanan bawah.

### D. Shop / Class Inspection Screen (3D Stage Layout)
![[Ref_UI_Thematic_Layout_ClassShop_2026-12-11.jpg]]

- **Deskripsi gambar:**
  - **Komposisi:** Tengah layar kosong untuk model 3D. 4 tab di atas, 2 panel kecil bertumpuk di kiri (kira-kira 20% lebar), 1 panel detail tinggi di kanan (kira-kira 20%), carousel 4 kartu di bawah tengah, `Back` kiri bawah, saldo kanan bawah.
  - **Bentuk:** Kartu carousel berbentuk perisai runcing di bawah; kartu terpilih lebih besar dan lebih tinggi.
  - **Warna:** Langit oranye–merah sebagai latar, panel gelap, judul pita merah. Warna kepala kartu dan nama perk menandai jenis/tingkat.
  - **Detail:** Panel kanan berurutan: nama, rarity, kalimat pendek, perk 1 terbuka penuh dengan ikon gear, perk 2–3 terlipat dengan gembok, tombol `Buy 91`, catatan `Permanently unlocks Level 1`. Kartu menampilkan diskon miring di sudut, harga, dan harga lama dicoret.
  - **Yang dipakai:** Panel tipis di pinggir, perk terlipat agar tidak penuh teks, dan tombol beli tunggal di bawah detail.
- **Fokus 3D di Tengah:** Saat membuka layar Class/Shop, kamera pindah ke **panggung 3D (*pedestal*)** di tengah layar yang kosong dan lega — UI hanya "mengapung" di pinggir:
  - **Atas:** Tab kategori horizontal (`Daily Deals`, `Owned`, `Locked`, `Skins`) + sub-info timer refresh.
  - **Kiri:** Panel ringkas syarat/progres (`Requirements`) & daftar `Skins` (*tap to preview on pedestal*).
  - **Kanan:** Kartu detail item terpilih (nama, rarity, deskripsi 1 baris, daftar perk bertingkat dengan ikon gear, dan tombol **`Buy`** di bawah).
  - **Bawah tengah:** Carousel kartu horizontal dengan panah kiri/kanan, badge diskon, dan kartu terpilih yang lebih besar/menyala.
  - **Pojok bawah:** `Back` (kiri) dan saldo mata uang (kanan).
- **Kesesuaian untuk Game Kita:** Pola 3D Stage ini sangat ideal untuk **Shop Kapal/Komponen, Transmog, dan Class** di Lobby kita!

### E. Quests Modal (Master-Detail Split + Tab Samping)
![[Ref_UI_Thematic_Layout_Quests_2026-12-11.jpg]]

- **Deskripsi gambar:**
  - **Komposisi:** Panel terpusat kira-kira 60% lebar layar, dibagi garis vertikal menjadi daftar kiri dan detail kanan. Empat tab miring menempel di luar sisi kiri.
  - **Bentuk:** Tab berisi nama di kiri dan jumlah di kanan; tab aktif merah penuh, yang lain gelap berbingkai emas tipis. Item terpilih diberi latar sapuan merah.
  - **Warna:** Panel cokelat-ungu gelap, aksen merah, teks krem, hadiah kristal biru sebagai titik kontras.
  - **Detail:** Tiap item: label jenis kecil, judul, objektif 1 baris, bar tipis + angka `0/3`. Detail: judul pita, checklist objektif, progress, kotak hadiah `x6`, `Reroll · Free`, `CLOSE` di kanan bawah.
  - **Yang dipakai:** Daftar ringkas di kiri, satu detail lega di kanan, dan kata kerja objektif yang ditebalkan.
- **Struktur:** Modal terpusat dengan **tab samping di luar bingkai kiri** (`All`, `Daily`, `Weekly`, `Special` lengkap dengan angka jumlah).
- **Kiri (Daftar):** Daftar quest yang mudah dipindai — badge kategori, judul, objektif 1 baris, dan progress bar tipis (`0/3`, `7/25`).
- **Kanan (Detail):** Menampilkan 1 quest yang dipilih secara lega — objektif, progress bar penuh, kotak hadiah (`Quest Rewards`), tombol aksi (`Reroll · Free`), dan `CLOSE`.

---

## 2. Bedah Teknis di Roblox
- **Mekanik & Alur Interaksi:**
  - **Satu Fokus per Layar:** Tidak ada pop-up bertumpuk atau dinding teks panjang. Saat modal dibuka, aktifkan `Lighting.BlurEffect` (tween `Size` 0 → 14) agar mata langsung fokus ke panel.
  - **Dual Access di Lobby:** Fitur utama (Shop, Class, Host/Play) bisa diakses lewat tombol HUD tepi **maupun** berjalan ke bangunan/meja fisik di 3D Lobby (selaras dengan `HostMapTable` & Dock kita).
  - **Ramah Mobile:** Tombol tepi punya ruang napas, jumlah tombol per sisi dibatasi (±3 ikon utama per sisi), carousel pakai tombol panah + swipe, dan semua area sentuh ≥44px dengan `UIScale` / `UIAspectRatioConstraint`.
- **Gaya Visual & Adaptasi ke Tema Pirate Kita:**
  - **Jangan salin palet dark gothic:** Terjemahkan bahasa desainnya ke **Pirate Murni** (Early–Mid): kayu gelap/hangat, perkamen usang, pita layar/kain merah marun atau biru laut tua, ornamen kuningan/emas/kompas, dan tipografi serif klasik yang bersih (selaras dengan [[Ref_UI_Pirate_Sailing_HUD]]).
  - **Konsistensi Tipografi:** Font serif elegan untuk judul/tombol + teks isi kontras tinggi (krem/putih di atas panel gelap hangat) agar mudah dibaca di layar HP kecil.
- **Ide Implementasi Scripting:**
  - `TweenService`: transisi buka/tutup modal (fade + sedikit scale), efek *glow* pada kartu aktif, dan *camera tween* ke panggung 3D saat masuk layar Shop/Class/Ship Customization.
  - `BlurEffect` di `Lighting`: dikontrol terpusat oleh UI Manager saat ada modal aktif.
  - `ViewportFrame` atau **Live 3D Pedestal Camera** untuk preview Class, Kapal, dan Transmog Komponen.

---

## 3. Kebutuhan Aset Produksi
- **Figma (UI/2D):**
  - 9-Slice bingkai modal tematik bajak laut (tepi kayu/besi tua + ornamen sudut kuningan/kompas).
  - Pita/banner tombol utama (`PLAY`, `CLAIM`, `BUY`, `CLOSE`) bergaya kain layar / spanduk bajak laut.
  - Bingkai ikon tombol HUD tepi (bentuk diamond/medalion/porthole) + set ikon tematik.
  - Tab samping (untuk Quest/Shop) dan kartu item dengan state `Default`, `Active/Glow`, `Claimed`, `Locked`.
- **Blender (Realistis & Bertekstur):**
  - Arsitektur Pulau Lobby dengan *landmark* pusat yang kuat, jalur pandu ke Dock & Shop, papan nama 3D diegetik (`SHIPYARD`, `CLASSES`, `DOCKS`, `LEADERBOARD`), dan panggung 3D (*pedestal*) untuk preview Shop/Class.
- **ElevenLabs (SFX):**
  - Suara buka perkamen / papan kayu saat buka modal, denting koin/kuningan saat `CLAIM` atau `BUY`, klik kayu lembut saat ganti tab.
- **Native Roblox (VFX/Lighting):**
  - `BlurEffect` untuk latar modal, pencahayaan hangat (lentera/obor/matahari sore tropis) di 3D Lobby, serta `UIStroke`/`UIGradient` untuk efek sorotan kartu aktif.

---

## 4. Takeaways for Roblox Pirate Survival
> Disetujui user & sudah di-merge ke [[01_LLM_Rules]], [[Systems_and_UX]], [[Asset_Pipeline]], dan [[Design_Backlog]] (`2026-12-11`).

- [x] **Layout HUD Lobby Minimal:** Tengah layar 100% terbuka untuk memamerkan 3D Lobby; tombol menu utama disusun rapi di sisi kiri/kanan (±3 tombol per sisi), utilitas kecil di kanan atas, mata uang di kiri bawah, dan 1 tombol CTA **`PLAY`** besar di bawah tengah.
- [x] **Modal Fokus & Anti-Overwhelm:** Gunakan latar blur (`BlurEffect`), hierarki visual jelas (`Claimed` / `Active Glow` / `Locked`), pola **Master-Detail** untuk Quest, dan pola **3D Stage Preview** (panel mengapung di pinggir, model 3D lega di tengah) untuk Shop Kapal/Komponen, Transmog, dan Class.
- [x] **Loading Screen Atmosferik:** Ilustrasi siluet bajak laut layar penuh + logo + 1 tip singkat + progress bar tipis di kiri bawah.
- [x] **3D Lobby Atraktif & Diegetik:** Rancang Pulau Lobby agar menarik dipandang & dijelajahi (ada *focal point*, pencahayaan atmosferik, jalur jelas menuju Dock & Shop, papan nama 3D, serta papan leaderboard/Plot Showcase).
- [x] **Adaptasi Tema Pirate Murni:** Terapkan kualitas ornamen & keteraturan layout ini dengan material **kayu, perkamen, kain layar, kuningan/emas, dan kompas** (bukan palet dark gothic).
