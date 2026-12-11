# Reference: Sistem & Animasi UI (Analisis Video *100 Crimson Nights*)

> **Sumber:** Analisis video referensi UI *100 Crimson Nights* (dilampirkan user)  
> **Tanggal:** `2026-12-11`  
> **Terkait Design:** [[Systems_and_UX]] / [[Asset_Pipeline]] / [[01_LLM_Rules]] / [[Ref_UI_Thematic_Layout_and_Lobby]] / [[Design_Backlog]] (`SH-01`, `LB-04`, `LB-07`, `LB-08`)

Sistem UI pada referensi terasa responsif dan rapi karena bertumpu pada empat prinsip utama:
1. **Durasi singkat (*snappy*):** rata-rata `0.15–0.30` detik.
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
2. **Container Entrance:** Bingkai utama modal muncul di tengah layar dengan kombinasi *fade-in* cepat dan gerakan masuk yang tegas (tanpa efek pantulan berlebihan).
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
4. **HUD Tetap Aktif:** Selama menunggu kru, tombol HUD pinggir tetap bisa diakses sehingga pemain tetap bisa membuka menu lain tanpa keluar dari kru.
5. **Integrasi Native Modal:** Tombol `INVITE FRIENDS` memicu modal bawaan Roblox (`SocialService:PromptGameInvite`) dengan latar gelap lalu kembali normal saat ditutup.

---

## 6. Konsistensi Pemicu *World-to-UI*

Zona fisik di Lobby (misal `HostMapTable`, bangunan `SHOP`, portal/stand `CLASSES`, papan `SHOWCASE`/Badges) yang diakses dengan berjalan langsung **wajib memicu rangkaian animasi buka UI yang 100% sama** dengan menekan tombol HUD 2D (HUD menyingkir → latar blur/transisi → modal/kamera terbuka).

---

## 7. Koreografi Urutan Animasi (*Step-by-Step Flow*)

### Alur Buka & Tutup Modal Standar
1. **`T = 0.00s`:** Klik tombol HUD / masuk zona fisik → jalankan tween *HUD Retraction* (4 arah keluar layar) + mulai `BlurEffect` & *dim overlay*.
2. **`T = 0.05s`:** Bingkai utama modal mulai *fade-in* / *scale-in* ke posisi tengah.
3. **`T = 0.15s`:** Konten di dalam modal (daftar item / kartu) mulai *fade-in* atau *staggered slide-in* (jeda `~0.03–0.05s` per item).
4. **Saat klik `CLOSE`:** Modal *fade-out* (`~0.15s`) bersamaan dengan `BlurEffect` kembali ke `0`, lalu HUD 4 arah meluncur masuk kembali ke posisi semula (`~0.25s`).

### Alur Masuk & Keluar Layar `Classes` / 3D Stage (Kamera 3D)
1. **`T = 0.00s`:** Overlay transisi layar penuh naik ke solid (*fade-in* `~0.20s`), bersamaan dengan HUD utama disembunyikan.
2. **`T = 0.20s` (Layar Tertutup Penuh):** Pindahkan `Camera.CameraType = Enum.CameraType.Scriptable` dan ubah `Camera.CFrame` ke sudut *pedestal* 3D; posisikan seluruh panel di luar layar (*off-screen*).
3. **`T = 0.25s`:** Overlay transisi menghilang (*fade-out* `~0.25s`), sementara panel atas, kiri, kanan, dan *carousel* bawah meluncur masuk dari tepi masing-masing (`~0.25–0.30s`).
4. **Saat klik `Back`:** Semua panel meluncur keluar ke tepi masing-masing → overlay menutup layar → kamera dikembalikan ke karakter → overlay terbuka → HUD utama muncul kembali.

---

## 8. Panduan Parameter Teknis Roblox Studio (Luau)

| Pola Animasi | Properti & Objek Roblox | Rekomendasi `EasingStyle` & `Direction` | Durasi Ideal | Catatan Implementasi |
| :--- | :--- | :--- | :--- | :--- |
| **HUD Retraction (4 Arah)** | `Position` pada 4 `Frame` container (Kiri, Kanan, Atas, Bawah) | `Quint` / `Quad` (`Out`) | `0.22s – 0.28s` | Kelompokkan tombol HUD ke dalam 4 container terpisah agar cukup men-tween 4 `Frame`, bukan tiap tombol satu per satu. |
| **Modal Container Masuk** | `Position` / `UIScale` + `CanvasGroup.GroupTransparency` | `Quint` (`Out`) | `0.20s – 0.25s` | Gunakan `UIScale` (`0.94` → `1.0`) agar posisi `AnchorPoint (0.5, 0.5)` tetap presisi di tengah. |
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
