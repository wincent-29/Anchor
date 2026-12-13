# Reference: Sistem & Animasi UI (Analisis Video *100 Crimson Nights*)

> **Sumber:** Analisis video referensi UI *100 Crimson Nights* (dilampirkan user); **analisis frame demi frame** rekaman `showcase animasi.mp4` (48 dtk, ±25 fps) — lihat bagian 10 *(AI)*  
> **Tanggal:** `2026-12-11`  
> **Terkait Design:** [[Systems_and_UX]] / [[Asset_Pipeline]] / [[01_LLM_Rules]] / [[Ref_UI_Thematic_Layout_and_Lobby]] / [[Design_Backlog]] (`SH-01`, `LB-04`, `LB-07`, `LB-08`)

> **Untuk AI:** file gambar di catatan ini diblokir; pakai blok **Deskripsi gambar** di bawah tiap gambar *(AI, dari pengamatan 2026-12-12; ukuran adalah perkiraan visual)*. Gambar hanya untuk user di Obsidian.

Sistem UI pada referensi terasa responsif dan rapi karena bertumpu pada empat prinsip utama:
1. **Durasi singkat (*snappy*):** rata-rata `0.15–0.30` detik. *(AI) Hasil analisis frame: aslinya lebih cepat lagi — HUD keluar ±0.10 dtk, modal settle ±0.12–0.15 dtk, tutup ±0.08 dtk (bagian 10).*
2. **Arah gerak konsisten:** setiap elemen masuk/keluar sesuai tepi asalnya di layar.
3. **Manajemen fokus:** HUD utama menyingkir saat modal terbuka (*4-Way HUD Retraction*).
4. **Sinkronisasi 2D ↔ 3D:** animasi UI 2D terhubung mulus dengan objek fisik, zona lobby, dan transisi kamera 3D.

---

## 1. Manajemen HUD Utama (*4-Way HUD Retraction*)

Saat pemain membuka jendela modal besar (`Profile`, `Settings`, `Codes`, `Achievements`, `Battle Pass`, `Shop`, `Play Menu`), layar tidak menumpuk modal di atas tombol HUD. Seluruh kelompok HUD utama bergerak keluar layar secara serentak sesuai tepi asalnya:

- **HUD Kiri** (`CLASSES`, `SHOP`, `PASS`, & bar mata uang kiri bawah): bergeser keluar ke arah **kiri** (`X` negatif).
- **HUD Kanan** (`DAILY`, `QUESTS`, `AWARDS`, & `INVITE FRIENDS`): bergeser keluar ke arah **kanan** (`X` positif).
- **HUD Kanan Atas** (`PROFILE`, `BLESSINGS`, `CODES`, `SETTINGS`): bergeser keluar ke arah **atas** (`Y` negatif).
- **HUD Bawah Tengah** (tombol `PLAY`): bergeser keluar ke arah **bawah** (`Y` positif).

Ketika modal ditutup (`CLOSE`), seluruh kelompok HUD meluncur kembali masuk ke posisi semula secara bersamaan. Pola ini menjaga layar tetap bersih dan langsung mengarahkan mata pemain ke tengah.

---

## 2. Transisi Modal & Fokus Visual (*Dimming & Blur*)

Setiap jendela modal standar menggunakan pola transisi berlapis untuk menciptakan kedalaman (*depth*):

1. **Background Dimming & Blur:** Begitu modal dipicu, latar belakang 3D digelapkan dengan overlay hitam semi-transparan dan diburamkan (`Lighting.BlurEffect`).
2. **Container Entrance:** Bingkai utama modal muncul di tengah layar dengan kombinasi *fade-in* cepat dan gerakan masuk yang tegas (tanpa efek pantulan berlebihan). *(AI) Frame menunjukkan bingkai masuk dari skala kecil sambil **sedikit miring** lalu tegak ("tilt-settle"), bersamaan dengan HUD keluar — tanpa jeda.*
   - *(AI)* **Modal Swap:** pindah dari satu modal ke modal lain (Profile → Settings) tidak mengembalikan HUD; modal lama pudar ±0.05 dtk, modal baru turun sedikit dari atas lalu settle ±0.08 dtk.
3. **Konten Menyusul (*Two-Step Reveal*):** Pada modal berisi banyak data (seperti `Shop`, `Quests`, atau `Battle Pass`), bingkai struktur utama muncul lebih dulu, diikuti isi katalog/daftar item sepersekian detik kemudian agar layar tidak terasa berat atau *stutter*.

---

## 3. Animasi Khusus per Menu

### A. Menu `Classes` / `Shipyard & Transmog` (Transisi Layar Penuh & Kamera 3D)
Menu ini tidak berupa kotak modal di atas lobby, melainkan mengambil alih kamera pemain sepenuhnya menuju area *pedestal* 3D (di game kita: preview **Class**, **Ship Hull/Komponen**, dan **Transmog**).

- **Screen Transition Overlay (Penutup Loading Kamera):**
  - Saat tombol ditekan atau karakter masuk ke zona fisik di Lobby, muncul overlay transisi gelap (vignette/fade cepat) sekitar `0.25–0.35` detik.
  - Perpindahan `Camera.CFrame` dilakukan tepat saat layar tertutup penuh, sehingga perubahan sudut pandang ke panggung 3D terasa mulus tanpa *hard cut*.
- **Directional Edge Slide-In/Out:**
  - Begitu overlay terbuka, seluruh panel UI masuk serentak dari tepi masing-masing:
    - Bar kategori (`Daily Deals`, `Owned`, `Locked`, `Skins`) meluncur turun dari **atas**.
    - Panel `Requirements` & `Skins` meluncur masuk dari **kiri**.
    - Panel detail item (nama, *rarity*, deskripsi, *perks*, tombol `Buy`, bar mata uang) meluncur masuk dari **kanan**.
    - *Carousel* kartu pilihan & tombol `Back` meluncur naik dari **bawah**.
  - Saat tombol `Back` diklik, seluruh panel meluncur keluar kembali ke tepi asalnya sebelum overlay menutup layar dan mengembalikan kamera ke karakter.
- **Carousel Selection & Elevation:**
  - Kartu yang sedang dipilih berada pada posisi **lebih tinggi (`Y-offset` naik)** dan **sedikit lebih besar** dibanding kartu di sebelahnya, disertai bingkai/glow lebih terang.
  - Saat berpindah kartu (klik langsung atau panah `<` / `>`), kartu baru terangkat mulus sementara kartu lama turun sejajar.
- **Panel Cross-Fade saat Ganti Item:**
  - Panel kiri dan panel kanan melakukan *quick cross-fade* (transparansi turun singkat → data diperbarui → kembali terlihat) agar pergantian informasi terasa halus, tidak kaku.

### B. Menu Daftar Bertingkat / `Battle Pass` (*Staggered List Reveal*)
- Setelah bingkai utama terbuka, kartu-kartu hadiah per tier meluncur masuk dari arah **kiri ke posisi masing-masing secara berurutan (*staggered*)** dengan jeda sangat singkat antar-kartu, disertai *fade-in*.
- Mendukung *horizontal scrolling* responsif.

### C. Menu `Shop` (*Sticky Preview & Smooth Tab Scrolling*)
- **Split Layout:** Sisi kiri berisi katalog panjang yang bisa di-scroll; sisi kanan adalah panel *preview* item yang tetap diam (*sticky*).
- **Navigasi Tab Terhubung Scroll:** Mengklik tab kategori di atas otomatis menggulir katalog kiri ke kategori tujuan, sementara indikator tab aktif (garis bawah & sorotan warna) langsung berpindah mengikutinya.

### D. Menu `Settings` & `Profile` (Navigasi Tab Instan)
- Terbagi menjadi sidebar kiri (`Video`, `Performance`, `Audio`, `Controls`, `Accessibility`, `Vanity`) dan sub-tab atas.
- Perpindahan tab ditandai perubahan *fill* warna dan *border* tab aktif; konten langsung diperbarui secara responsif tanpa jeda animasi yang menghambat.
- *(AI) Koreksi:* Profile dan Settings adalah **modal terpisah**; perpindahan di antaranya memakai pola **Modal Swap** (bagian 2), bukan tab instan.

---

## 4. Micro-Interactions & Umpan Balik Hover

- **Contextual Tooltip (Teks Melayang):** Mengarahkan kursor ke tombol ikon HUD atau lencana memunculkan kotak teks kecil melayang di dekat kursor/ikon (misal `"Classes"`, `"Shop"`, `"Redeem a code"`, `"Achievements"`, atau progres `"Famed Slayer - 0/10"`). *(Catatan mobile: tooltip hanya untuk pointer/hover, tidak menghalangi tap).*
- **Hover Highlight & Elevation:** Tombol utama (`PLAY`, `CLOSE`, `Back`, tab kategori, panah *carousel*) memberi umpan balik instan berupa peningkatan kecerahan, perubahan *glow* tepi, atau sedikit pembesaran skala saat di-*hover*.
- **Notification Badge:** Ikon HUD (`DAILY`, `QUESTS`, `AWARDS`, `PASS`) memiliki indikator titik merah kecil di sudut kanan atas untuk menandakan ada hadiah/progres yang belum diklaim.

---

## 5. Transisi State Party / Kru & Sinkronisasi Dunia 3D

Saat pemain menekan `PLAY` (atau berinteraksi di dunia 3D seperti `HostMapTable` / zona Dock di Lobby kita), perubahan state UI 2D tersinkronisasi penuh dengan objek 3D:

1. **Perubahan Objek 3D:** Indikator visual di dunia (cincin/lampu/efek di area host/dock) berubah warna instan menandakan state aktif.
2. **Morphing Area Bawah:** Tombol `PLAY` besar bertransisi menjadi tombol aksi keluar/batal yang lebih ramping, disertai bar status anggota & slot `INVITE` yang muncul dengan *slide-up* + *fade-in*.
3. **Header Status:** Bagian atas tengah menampilkan status jumlah kru/hitung mundur secara halus.
4. ~~**HUD Tetap Aktif:** Selama menunggu kru, tombol HUD pinggir tetap bisa diakses.~~ *(AI) Koreksi dari analisis frame (35.6–36.2 dtk):* begitu pemain masuk pad party, **HUD samping menyingkir** (retraction), bar bawah berganti jadi slot anggota + tombol `LEAVE PARTY` (slide-up ±0.15 dtk), dan teks status + angka hitung mundur muncul di atas tengah. Cincin pad 3D berganti warna (merah → emas) bersamaan.
5. **Integrasi Native Modal:** Tombol `INVITE FRIENDS` memicu modal bawaan Roblox (`SocialService:PromptGameInvite`) dengan latar gelap lalu kembali normal saat ditutup.

---

## 6. Konsistensi Pemicu *World-to-UI*

Zona fisik di Lobby (misal `HostMapTable`, bangunan `SHOP`, portal/stand `CLASSES`, papan `SHOWCASE`/Badges) yang diakses dengan berjalan langsung **wajib memicu rangkaian animasi buka UI yang 100% sama** dengan menekan tombol HUD 2D (HUD menyingkir → latar blur/transisi → modal/kamera terbuka).

---

## 7. Koreografi Urutan Animasi (*Step-by-Step Flow*)

### Alur Buka & Tutup Modal Standar *(AI: timing direvisi dari analisis frame)*
1. **`T = 0.00s`:** Klik tombol HUD / masuk zona fisik → jalankan tween *HUD Retraction* (4 arah keluar layar) + mulai `BlurEffect` & *dim overlay* + bingkai modal mulai *tilt-settle* (skala `0.9` & miring → `1.0` & tegak), semuanya serentak.
2. **`T = 0.04s`:** Sub-panel bertanda `MotionEdge` meluncur dari tepinya.
3. **`T = 0.12s`:** Konten di dalam modal (daftar item / kartu) mulai *staggered* (jeda `~0.04s` per item).
4. **Saat klik `CLOSE`:** Modal pudar + mengecil (`~0.10s`) bersamaan dengan `BlurEffect` kembali ke `0`, HUD 4 arah meluncur masuk kembali (`~0.18s`).
5. **Modal → modal:** pakai *Modal Swap* (bagian 2); HUD & blur tetap.

### Alur Masuk & Keluar Layar `Classes` / 3D Stage (Kamera 3D)
1. **`T = 0.00s`:** Overlay transisi layar penuh naik ke solid (*fade-in* `~0.20s`), bersamaan dengan HUD utama disembunyikan.
2. **`T = 0.20s` (Layar Tertutup Penuh):** Pindahkan `Camera.CameraType = Enum.CameraType.Scriptable` dan ubah `Camera.CFrame` ke sudut *pedestal* 3D; posisikan seluruh panel di luar layar (*off-screen*).
3. **`T = 0.25s`:** Overlay transisi menghilang (*fade-out* `~0.25s`), sementara panel atas, kiri, kanan, dan *carousel* bawah meluncur masuk dari tepi masing-masing (`~0.25–0.30s`).
4. **Saat klik `Back`:** Semua panel meluncur keluar ke tepi masing-masing → overlay menutup layar → kamera dikembalikan ke karakter → overlay terbuka → HUD utama muncul kembali.

---

## 8. Panduan Parameter Teknis Roblox Studio (Luau)

| Pola Animasi | Properti & Objek Roblox | Rekomendasi `EasingStyle` & `Direction` | Durasi Ideal | Catatan Implementasi |
| :--- | :--- | :--- | :--- | :--- |
| **HUD Retraction (4 Arah)** | `Position` pada 4 `Frame` container (Kiri, Kanan, Atas, Bawah) | `Quint` / `Quad` (`Out`) | ~~`0.22s – 0.28s`~~ `0.15s – 0.18s` *(AI)* | Kelompokkan tombol HUD ke dalam 4 container terpisah agar cukup men-tween 4 `Frame`, bukan tiap tombol satu per satu. |
| **Modal Container Masuk** | `Position` / `UIScale` + `CanvasGroup.GroupTransparency` | `Quint` (`Out`) | `0.20s – 0.25s` | Gunakan `UIScale` (`0.94` → `1.0`) agar posisi `AnchorPoint (0.5, 0.5)` tetap presisi di tengah. *(AI) Tambah `Rotation` (`-2.5°` → `0`) untuk tilt-settle; `UIScale` mulai `0.9`.* |
| **Modal Swap** *(AI)* | `Position` (`Y` `-20px` → `0`) + `GroupTransparency`; modal lama pudar | `Back` (`Out`) masuk, `Quad` (`In`) keluar | `0.20s` / `0.08s` | HUD & blur tidak disentuh. |
| **Tab → Scroll ke Section** *(AI)* | `ScrollingFrame.CanvasPosition` | `Quint` (`Out`) | `0.35s` | Hitung posisi target dari `AbsolutePosition` lalu clamp ke batas kanvas. |
| **Angka Pop & Count-Up** *(AI)* | `UIScale` (`1.25` → `1`) + `NumberValue` → `Text` | `Back` (`Out`) / `Quad` (`Out`) | `0.30s` / `0.50s` | Untuk mata uang bertambah, hitung mundur, hadiah. |
| **Background Blur & Dim** | `Lighting.BlurEffect.Size` + `Frame.BackgroundTransparency` | `Quad` (`Out`) | `0.20s` | `Blur.Size`: `0` → `12–16`; `BackgroundTransparency`: `1` → `0.45`. |
| **Staggered List** | Loop kartu + `task.delay(index * 0.04, ...)` pada `Position` & transparansi | `Quint` (`Out`) | `0.22s – 0.25s` / kartu | Batasi *stagger* hanya pada 6–8 item pertama yang terlihat di layar agar item akhir tidak menunggu terlalu lama. |
| **Panel Cross-Fade** | `CanvasGroup.GroupTransparency` | `Quad` (`InOut`) | `0.10s` out + `0.15s` in | Efisien untuk me-fade seluruh isi panel serentak tanpa iterasi `Descendants`. |
| **Carousel Elevation** | `Position` (`Y` offset `-10` s.d. `-18` px) + `UIScale` (`1.0` → `1.08`) | `Back` atau `Quint` (`Out`) | `0.18s – 0.22s` | Simpan kartu di dalam wrapper `Frame` agar `UIListLayout` tidak menimpa animasi `Y-offset`. |
| **Hover Button / Icon** | `UIScale` (`1.0` → `1.05`) + `UIStroke.Transparency` / warna | `Quad` atau `Back` (`Out`) | `0.12s – 0.15s` | Pastikan `Tween` baru langsung membatalkan `Tween` lama saat *hover spam*. |
| **Tooltip Melayang** | `CanvasGroup.GroupTransparency` + `Position` (geser tipis `4–6` px) | `Quad` (`Out`) | `0.10s – 0.12s` | Beri `ZIndex` tertinggi agar tidak terpotong frame HUD di sebelahnya. |
| **Transisi Layar Kamera** | `ImageLabel` full-screen di `ScreenGui` dengan `DisplayOrder` tertinggi | `Sine` (`InOut`) | `0.20s` in / `0.25s` out | Aktifkan `IgnoreGuiInset = true` agar overlay menutup layar 100% sampai area topbar Roblox. |

---

## 9. Optimasi Mobile & Adaptasi ke Tema Pirate Survival

- **Disiplin `CanvasGroup` (Ramah Mobile):** `CanvasGroup` sangat praktis untuk *fade* satu panel penuh, tetapi memakan memori tekstur tambahan pada perangkat *mobile*/spek rendah. Gunakan hanya pada panel yang benar-benar butuh animasi transparansi serentak, dan **jangan** menaruh `CanvasGroup` di dalam `CanvasGroup` lain (*nested*).
- **Debounce & Pembatalan Tween:** Simpan referensi `Tween` aktif per elemen (atau pakai modul helper UI Tween terpusat di `Shared.Ui`) agar klik cepat / *hover spam* langsung memanggil `tween:Cancel()` tanpa membuat UI macet di posisi tanggung.
- **Adaptasi Tema Pirate Murni (Early–Mid):** Referensi video memakai gaya *dark gothic* (`Quint.Out` berat dengan warna gelap/merah). Untuk **Roblox Pirate Survival** yang lebih hangat & petualangan, seluruh struktur, koreografi, dan timing di atas diterapkan sama persis — cukup gunakan `Back.Out` halus pada pop-up/kartu agar terasa lebih hidup dan ubah warna overlay/glow ke palet kayu hangat, perkamen, dan emas/kuningan (selaras [[Ref_UI_Thematic_Layout_and_Lobby]] & [[Ref_UI_Pirate_Sailing_HUD]]).

---

## 10. Analisis Frame Demi Frame *(AI)*

Rekaman `showcase animasi.mp4` (1920x1080, 48 dtk, ±25 fps) diekstrak per frame (`0.04 dtk`) di titik-titik transisi. Hasilnya mengoreksi timing di bagian 7–8 dan menambah pola yang sebelumnya terlewat.

| Transisi (detik di video) | Yang terlihat per frame | Durasi |
| :--- | :--- | :--- |
| **Buka modal** Profile (18.12–18.28) | HUD samping & bar bawah keluar ke tepi; latar blur + gelap; bingkai muncul pudar, kecil & **miring tipis**, lalu tegak & settle. Daftar di dalam (hasil pencarian) muncul satu per satu (18.48–18.60). | ±0.15 dtk; isi menyusul ±0.3 dtk |
| **Modal swap** Profile → Settings (20.40–20.52) | Profile pudar; Settings turun dari atas ±20 px lalu settle. HUD tetap tersembunyi. | ±0.12 dtk |
| **Tutup modal** (23.45–23.65) | Modal pudar sangat cepat; HUD meluncur kembali dari tepi; blur hilang. | ±0.08 + 0.15 dtk |
| **Shop layar penuh** (10.71–11.21) | Dunia tertutup panel penuh; tab bar turun dari atas, panel preview masuk dari kanan (dengan kilau), lalu grid kartu katalog fade-in berurutan. | ±0.5 dtk total |
| **Tab Shop** (12.63–12.99) | Klik tab menggulir katalog ke section-nya (*ease out*), indikator tab ikut pindah. | ±0.35 dtk |
| **Classes / 3D stage** (6.45–7.33) | HUD pudar → layar gelap dengan **glow di tengah** (ditahan ±0.15 dtk, kamera pindah) → layar baru terbuka; panel detail kanan mengisi diri (konten "tumbuh"). | ±0.9 dtk total |
| **Battle Pass** (30.5–32.0) | Jalur hadiah digulir horizontal dengan halus. | – |
| **Party pad** (35.60–36.08) | Masuk pad → HUD samping menyingkir, bar bawah jadi slot anggota + `LEAVE PARTY` (slide-up), status + angka hitung mundur di atas tengah; cincin pad 3D merah → emas. | ±0.15 dtk |

Frame kunci:
- ![[Ref_UI_Animation_Frames_ModalOpen_2026-12-11.jpg]]
  - **Deskripsi gambar:**
    - **Isi:** Grid 4×4, detik 18.00–18.60.
    - **Urutan:** 18.00–18.12 Lobby dengan HUD lengkap → 18.16 modal Profile sangat pudar dan HUD samping mulai keluar → 18.20 modal setengah terlihat, miring tipis → 18.24–18.28 hampir penuh dan tegak → 18.32 HUD samping hilang; `PLAY` masih turun di tepi bawah → 18.48–18.60 baris hasil pencarian muncul satu per satu.
    - **Yang dipakai:** Modal sudah terbaca dalam ±4 frame; isi daftar menyusul belakangan.
- ![[Ref_UI_Animation_Frames_ModalSwap_2026-12-11.jpg]]
  - **Deskripsi gambar:**
    - **Isi:** Grid 4×4, detik 20.40–21.00.
    - **Urutan:** 20.40 Profile masih terlihat → 20.44 Profile meredup → 20.48 Settings sudah terlihat di posisi sedikit lebih tinggi → 20.52–20.60 turun ke posisi akhir → sisanya diam. Latar gelap tidak berkedip saat pergantian.
    - **Yang dipakai:** Panel berganti di atas latar gelap yang tetap; HUD tidak dimunculkan dulu.
- ![[Ref_UI_Animation_Frames_ShopOpen_2026-12-11.jpg]]
  - **Deskripsi gambar:**
    - **Isi:** Grid 4×4, detik 10.66–11.41.
    - **Urutan:** 10.66–10.71 Lobby → 10.76 layar menghitam, panel preview kanan muncul pudar dengan kilau emas → 10.81–11.06 preview penuh (hadiah unggulan, 4 ikon isi, tombol beli) sementara area katalog masih kosong → 11.11 kartu pertama mulai pudar masuk → 11.16 baris atas (2 kartu besar) lalu baris bawah (3 kartu) → 11.26 lengkap.
    - **Yang dipakai:** Preview unggulan muncul lebih dulu, katalog menyusul baris demi baris.
- ![[Ref_UI_Animation_Frames_ScreenTransition_2026-12-11.jpg]]
  - **Deskripsi gambar:**
    - **Isi:** Grid 4×4 (15 frame), detik 6.45–7.57, selang 0.08 dtk.
    - **Urutan:** 6.45 Lobby → 6.53–6.61 kamera sudah berpindah ke langit oranye; HUD lama masih terlihat lalu meredup → 6.69–6.85 layar hitam dengan pendar merah kecil di tengah → 6.93 UI baru mulai samar → 7.01 panel kiri, tab, carousel, dan panel kanan (masih kosong) terlihat → 7.09–7.41 isi panel kanan memanjang dari atas ke bawah → 7.49 selesai.
    - **Yang dipakai:** Perpindahan kamera ditutupi layar gelap berpendar, lalu panel detail mengisi diri.
- ![[Ref_UI_Animation_Frames_PartyPad_2026-12-11.jpg]]
  - **Deskripsi gambar:**
    - **Isi:** Grid 4×4, detik 35.60–36.20.
    - **Urutan:** 35.60–35.68 pemain masuk cincin pad merah-oranye, HUD samping dan `PLAY` masih ada → 35.72 HUD samping hilang, `PLAY` turun → 35.76–35.80 cincin berubah menjadi kuning emas, deretan slot anggota bulat muncul di bawah → 35.92 ke atas tombol `LEAVE PARTY` naik dari bawah. Angka hitung mundur besar (`15`) dan jumlah pemain tetap di atas tengah.
    - **Yang dipakai:** Perubahan warna cincin 3D dan HUD terjadi bersamaan sebagai konfirmasi masuk kru.

## 11. Adaptasi ke Roblox Pirate Survival *(AI)*

Diimplementasi di `Shared/Ui/HudMotion` + `Config.Ui.Motion` (2026-12-11). Prinsip: koreografi dan kecepatan ikut referensi, rasa disesuaikan pilar game ([[00_Start_Here]]) dan Style C ([[01_LLM_Rules]] bagian 1).

- [x] **Timing snappy, overshoot tipis:** angka mendekati video, tetapi pop-up memakai `Back.Out` halus agar terasa hidup (pirate petualangan, bukan gothic berat).
- [x] **Tilt-settle (`ModalTilt = -2.5°`):** kesan perkamen/peta dilempar ke meja. Tetap ringan di HP (hanya `Rotation` + `UIScale`).
- [x] **Modal tidak bertumpuk:** `openModal` otomatis men-swap modal yang sedang terbuka (sesuai aturan "hindari pop-up bertumpuk"). `openModal(modal, true)` hanya untuk dialog kecil yang memang harus di atas modal lain.
- [x] **Sub-panel `MotionEdge`:** Attribute `MotionEdge` (`Top`/`Left`/`Right`/`Bottom`) pada Frame di dalam modal membuatnya meluncur dari tepinya — desainer cukup memberi Attribute di Studio, tanpa ubah kode (pola Shop/Classes).
- [x] **`scrollTo` & `crossFade`:** siap dipakai tab Shop, jalur hadiah horizontal, dan ganti item Classes/Shipyard.
- [x] **`pop` & `countTo` (dopamine):** dipasang di HUD mata uang — Pearl/Black Pearl yang bertambah dihitung naik + pop.
- [x] **`screenTransition(onCovered)`:** tutup layar warna **kayu gelap hangat** (bukan hitam-merah gothic) dengan slot glow lentera di tengah (tekstur menunggu [[Design_Backlog]]), lalu buka. Untuk Classes/Shipyard 3D Stage nanti.
- [ ] **Party/Staging state:** pola party pad (HUD samping menyingkir, bar bawah jadi slot kru + tombol keluar, status/hitung mundur dengan `pop` per detik) diterapkan saat panel Play Menu & Staging didesain di Figma — kontraknya di [[Design_Backlog]] `LB-04`.
