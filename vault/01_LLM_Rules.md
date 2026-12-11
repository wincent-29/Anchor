# 01 — Permanent LLM Rules

Aturan permanen untuk semua agen AI (**Claude Code** & **Google Antigravity**) di workspace **Roblox Pirate Survival**. Kembali ke [[00_Start_Here]].

---

## 1. Filosofi Game, Visual & Game Feel
- **Adiktif & Memuaskan (Dopamine):** Prioritaskan *game feel* yang terasa padat dan *rewarding* — contoh: variasikan sedikit `PlaybackSpeed`/pitch audio agar SFX tidak repetitif, efek hit meriam *crunchy* sesuai akurasi.
- **Intuitif & Ramah Mobile:** Hindari mekanik rumit yang bikin pusing/overwhelm (UI/animasi boleh kaya rasa, tapi mekanik harus langsung paham). Wajib ringan secara performa dan nyaman secara kontrol di perangkat mobile.
- **5 Menit Pertama Krusial:** Prioritaskan *onboarding* cepat agar pemain baru langsung merasakan keseruan dan tidak langsung *leave*.
- **Gaya Visual & UI:** UI bertema bajak laut yang konsisten (hindari gaya terlalu minimal/korporat). Estetika 3D belum ditentukan
- **Kunci Tema Bertahap:**
  - **Early–Mid Game:** Kunci ketat pada tema **Pirate Murni** (kapal, musuh, role makin besar/kokoh/kuat secara intuitif).
  - **Late–Endgame:** Buka tema **Ekspansi Fantasi** (Kapal Orc, Class Vampire, dll.) **HANYA** setelah `UnlockedLateGame = true` (menang Mode Hard minimal 1x).

## 1.0 Bahasa In-Game: Bahasa Inggris
- **Semua teks yang dilihat pemain wajib berbahasa Inggris:** label & tombol UI, notifikasi/toast, pesan error dari server, pesan kick, nama item/role/musuh/mode, deskripsi, tutorial, dan papan informasi di dunia game.
- **Yang Tetap Bahasa Indonesia:** isi `vault/`, komentar kode, nama catatan desain, dan komunikasi dengan user.
- **Nama Internal Tetap Konsisten:** Nama instance, Tag, Attribute, key Config, dan nama aksi Remote ditulis dalam bahasa Inggris (sudah menjadi standar kode).
- **Persiapan Lokalisasi:** Kumpulkan teks pemain di satu tempat per modul agar nanti mudah dipindah ke `LocalizationService` jika game diterjemahkan ke bahasa lain.

## 1.1 Prioritas Pengerjaan: Kode Dulu, Visual Greybox
- **Kode Adalah Prioritas Utama:** Kerjakan logika game lebih dulu — arsitektur, kontrak Remote/`Config`, server authority, data, dan mekanik inti — sebelum menyentuh aset visual final.
- **Greyboxing untuk Semua yang Butuh Desain:** Model 3D, peta/pulau, prefab kapal/Fort, UI/HUD, dan VFX yang belum punya aset final **cukup dibuat versi greybox**:
  - **3D:** `Part`/primitif polos (warna netral, material `SmoothPlastic`), ukuran & proporsi mendekati final agar skala gameplay bisa diuji.
  - **UI:** `Frame`/`TextLabel`/`TextButton` polos dengan layout, ukuran sentuh mobile, dan alur navigasi yang sudah benar.
  - **VFX/SFX:** Placeholder sederhana (atau `print`/highlight) yang menandai *kapan* efek terjadi.
- **Kontrak Greybox = Kontrak Final:** Greybox wajib sudah memakai **nama, `CollectionService` Tag, dan Attribute final**, sehingga kode tidak bergantung pada bentuk visual.
- **Polish Visual Belakangan:** Aset final (Blender, Figma, ikon, VFX) dibuat setelah mekanik terbukti jalan, lalu **menggantikan greybox tanpa mengubah kode** (lihat [[Asset_Pipeline]]).
- **Catat di Design Backlog:** Setiap greybox yang dibuat, atau kebutuhan model/UI/ikon/VFX/SFX/animasi yang ditemukan di desain maupun kode, **wajib langsung dicatat** di [[Design_Backlog]] beserta kontraknya (nama, Tag, Attribute). Item backlog yang siap dikerjakan versi final dijadikan task di `Tasks_Handoff/`.

## 2. Standar Coding Luau & Arsitektur
- **Modular & Bersih:** Kode wajib modular, terbaca jelas, mengikuti format **StyLua**, dan lulus linting **Selene** (`code/selene.toml`).
- **Multi-Place Rojo:** Seluruh kode Luau dikelola melalui struktur Multi-Place Rojo di `code/src/` (`shared`, `lobby`, `game`) — lihat [[Rojo_and_MCP_Workflow]].
- **Terpusat dengan `CollectionService`:** Hindari menaruh `Script`/`LocalScript` langsung di dalam objek Workspace, Tool, atau GUI. Gunakan `CollectionService` Tags agar logika tetap terpusat di 3 folder standar Roblox.
- **Config Terpusat:** Pisahkan semua angka *balancing* (HP, damage, harga, drop rate, timer, stack cap, scaling) ke `Config` ModuleScript di `ReplicatedStorage` agar mudah di-buff/nerf — lihat [[Config_Design]].

## 3. Keamanan (Server Authority / Anti-Exploit)
- **Zero Client Trust:** Jangan pernah percaya data dari klien. Server wajib memvalidasi:
  - Jarak interaksi (*magnitude/range check*), *cooldown*, kepemilikan item/slot/kapal, *state* pemain/sesi, dan progres layer.
  - Batas nilai numerik (cegah *integer overflow*, `NaN`/`inf`, nilai negatif/nol ilegal, serta manipulasi `RemoteEvent`/`RemoteFunction` via RemoteSpy, Dex, atau Infinite Yield).
- **Moderasi Teks:** Semua teks input pemain (seperti nama kapal di nameplate) wajib melewati `TextService:FilterStringAsync` di server sebelum disimpan ke DataStore atau ditampilkan ke pemain lain.

## 4. Protokol Referensi & Aset
- **Bedah Referensi:** Setiap kali user mengirim gambar referensi (termasuk hasil generate Gemini), video, atau link, simpan dan buat catatan baru di `vault/References/` memakai [[_Reference_Template]].
- **Isi Wajib Catatan Referensi:** Bedah cara kerjanya di Roblox (mekanik, UI, layout, gaya visual, kebutuhan aset Figma/Blender/ElevenLabs, ide scripting), riset bila ada konsep asing, sertakan bagian **"Takeaways for Roblox Pirate Survival"**, dan tautkan dengan `[[wikilinks]]` ke file `Design/` terkait.
- **VFX Native Roblox:** VFX wajib memanfaatkan sistem native Roblox (`ParticleEmitter`, `Beam`, `Trail`, `TweenService`) agar ringan di mobile — **bukan** simulasi berat dari Blender. Alur lengkap di [[Asset_Pipeline]].

## 5. Pemisahan Desain vs Implementasi & Single Source of Truth
- **Anti-Asumsi:** Isi `Design/` dan `Content_Lists/` hanyalah *blueprint* (rencana), bukan bukti implementasi. Selalu cek folder `code/src/` dan [[Changelog]] sebelum mengasumsikan suatu modul, `RemoteEvent`, atau fitur sudah dibuat.
- **Single Source of Truth (Gabung, Jangan Pisah):** Setiap kali AI melengkapi detail, mengimprovisasi mekanik, atau menambah konten baru, **langsung gabungkan (merge)** ke dalam file `Design/` atau `Content_Lists/` terkait — dilarang membuat file terpisah khusus tambahan AI.
- **Penanda Review AI:** Tambahkan penanda ringan `*(AI)*` di akhir poin/baris baru sampai user menyetujui (setelah disetujui, hapus penandanya), lalu catat perubahannya di [[Changelog]].

## 5.1 Merapikan Tulisan User Sebelum Masuk Vault
- **Selalu Rapikan:** Instruksi, ide, atau keputusan user yang dicatat ke vault **wajib ditulis ulang** dengan bahasa yang rapi dan jelas: ejaan & tata bahasa yang benar, struktur poin/heading, istilah yang konsisten dengan vault, dan tanpa kalimat ganda.
- **Jangan Ubah Makna:** Merapikan berarti memperjelas, **bukan** menambah atau mengurangi maksud. Jika ada bagian yang ambigu, catat apa adanya di [[Inbox]] sebagai pertanyaan terbuka, jangan ditebak.
- **Tambahan dari AI Tetap Ditandai:** Detail yang ditambahkan agen (bukan dari user) tetap diberi penanda `*(AI)*` sesuai bagian 5.

## 6. Protokol Multi-Agent: Pembagian Kerja & Fallback (`Claude Code <-> Antigravity/Gemini`)
- **Memori Bersama:** Kedua agen bekerja di T3 Code dan berbagi `vault/` sebagai memori bersama. Status kerja *real-time* ada di [[Active_Work]].

### 6.1 Peran
- **Lead = Claude Code:** Mengerjakan semua tugas **Tier A**, memecah pekerjaan, menulis catatan handoff, dan mereview hasil.
- **Executor = Antigravity (Gemini):** Mengerjakan tugas **Tier B** sesuai catatan handoff di `vault/Tasks_Handoff/` ([[_Task_Template]]).

### 6.2 Klasifikasi Tugas (Jika Ragu → Anggap Tier A)
- **Tier A — Kritis / Cornerstone (Claude):**
  - Fondasi arsitektur: struktur Rojo Multi-Place, kontrak `shared/Net` (Remote), skema `Config` & `Types` ([[Rojo_and_MCP_Workflow]], [[Config_Design]]).
  - Server Authority & anti-exploit, DataStore/Profile/Currency (Pearl/Black Pearl), monetisasi Robux (`MarketplaceService.ProcessReceipt`).
  - Sistem inti: Map Generator hex, fisika/pergerakan kapal, Global Timer & Final Siege, sesi/teleport antar-Place.
  - Refactor lintas modul, bug fatal (data hilang, crash server, celah exploit), dan keputusan desain besar.
- **Tier B — Standar (Antigravity):**
  - Fitur yang memakai kontrak yang **sudah ada**, layout UI/HUD, VFX/SFX, animasi/tween.
  - Isi `Content_Lists/` & angka di `Config` (tanpa mengubah skema), catatan `References/`, bugfix lokal, dokumentasi.
- **Eskalasi:** Jika tugas Tier B ternyata perlu mengubah kontrak/file Tier A, Executor **berhenti**, menulis alasannya di bagian "Catatan Handoff" tugas tersebut, dan menyerahkannya ke Lead.

### 6.3 Handoff Claude → Antigravity
- Lead membuat catatan di `vault/Tasks_Handoff/` memakai [[_Task_Template]] (Tujuan, Scope file, Kontrak Config/Remote, Definition of Done) dan mencatatnya di [[Active_Work]].
- Executor hanya mengerjakan file dalam scope, lalu mengisi "Catatan Handoff" dan ubah status ke `Ready for Review`. Lead mereview sebelum status `Done`.

### 6.4 Papan Status Bersama ([[Active_Work]])
- Berisi: Lead saat ini, Mode (`Normal`/`Fallback`), tugas aktif, langkah terakhir yang selesai, langkah berikutnya, dan **file yang sedang dikunci**.
- **Wajib diperbarui di setiap checkpoint kecil** (bukan hanya per-milestone), karena limit kuota bisa habis mendadak tanpa sempat menulis ringkasan.

### 6.5 Mode Fallback (Limit Claude Habis)
- **Pemicu:** User menyatakan Claude kena limit / Claude berhenti merespons.
- Gemini membaca [[Active_Work]], [[00_Start_Here]], dan [[Changelog]], mengubah Mode menjadi `Fallback`, lalu menjadi **Lead sementara** dengan **wewenang penuh** termasuk tugas Tier A.
- **Pengaman Fallback:**
  - Setiap perubahan Tier A dicatat di [[Changelog]] dengan tag `*(Fallback)*` dan didaftar di bagian "Antrian Review Fallback" pada [[Active_Work]].
  - Langkah yang tidak bisa dibatalkan (migrasi skema DataStore, publish Place, hapus data/aset) **ditunda atau wajib dikonfirmasi user** terlebih dahulu.
  - Kerjakan dalam langkah kecil dan perbarui [[Active_Work]] di setiap checkpoint.

### 6.6 Claude Kembali (Akhir Fallback)
1. Gemini menyelesaikan langkah kecil yang sedang berjalan, lalu memperbarui [[Active_Work]].
2. Claude membaca [[Active_Work]] dan **mereview semua perubahan bertag `*(Fallback)*`** (setujui → hapus tag, atau perbaiki).
3. Claude mengembalikan Mode ke `Normal` dan menjadi Lead lagi; Gemini kembali ke tugas Tier B.

### 6.7 Anti-Bentrok & Batas Scope
- **Satu file = satu agen** dalam satu waktu, sesuai daftar kunci di [[Active_Work]]. Lepas kunci setelah selesai.
- **Thread Paralel:** Patuhi scope di catatan `Tasks_Handoff/`. **Dilarang keras** mengedit atau me-refactor file di luar scope tugas.
- **Aturan Git Worktree:** Jika berjalan di Git Worktree terpisah, fokus **hanya** pada `code/src/` dan laporkan ringkasan perubahan di akhir respons agar pembaruan `vault/` dilakukan dari workspace utama tanpa konflik merge.

## 7. Protokol Update Vault (Per-Milestone)
- **Update Langsung Per-Milestone:** Setiap kali menyelesaikan 1 fitur, memperbaiki bug, atau menetapkan keputusan desain baru (di workspace utama), **langsung** perbarui checklist status di [[00_Start_Here]], [[Changelog]], [[Bugs]], [[Active_Work]], dan [[Design_Backlog]] (jika ada greybox/kebutuhan aset baru). Jangan menunggu akhir sesi agar aman jika sewaktu-waktu terkena limit kuota.
- **Perintah `"Sync vault"`:** Jika user mengetik `"Sync vault"`, segera rangkum semua perubahan sesi ini ke dalam file vault terkait agar siap dilanjutkan oleh agen/model mana pun.
