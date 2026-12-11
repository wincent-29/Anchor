# 01 — Permanent LLM Rules

Aturan permanen untuk semua agen AI di workspace **Roblox Pirate Survival**. Kembali ke [[00_Start_Here]].

---

## 1. Filosofi Game, Visual & Game Feel
- **Wewenang Improvisasi (Arahan User):** Desain di vault **bukan aturan kaku** — contoh angka, nama, dan alur hanyalah gambaran. Agen **wajib melengkapi** bagian yang kurang dijelaskan dan **boleh mengganti** usulan desain jika ada solusi yang lebih baik, selama memenuhi tiga syarat:
  1. **Adiktif (Dopamine):** Memperkuat rasa puas, progres, dan keinginan untuk main lagi.
  2. **Intuitif:** Mekanik langsung bisa dipahami tanpa penjelasan panjang. Kompleksitas boleh ada di UI/animasi/efek, **bukan** di aturan main.
  3. **Ramah Mobile:** Ringan secara performa dan nyaman dikontrol di layar sentuh.
  - Setiap improvisasi di-*merge* ke file `Design/`/`Content_Lists/` terkait dengan tanda `*(AI)*` (bagian 5).
- **Adiktif & Memuaskan (Dopamine):** Prioritaskan *game feel* yang terasa padat dan *rewarding* — contoh: variasikan sedikit `PlaybackSpeed`/pitch audio agar SFX tidak repetitif, efek hit meriam *crunchy* sesuai akurasi.
- **Intuitif & Ramah Mobile:** Hindari mekanik rumit yang bikin pusing/overwhelm (UI/animasi boleh kaya rasa, tapi mekanik harus langsung paham). Wajib ringan secara performa dan nyaman secara kontrol di perangkat mobile.
- **5 Menit Pertama Krusial:** Prioritaskan *onboarding* cepat agar pemain baru langsung merasakan keseruan dan tidak langsung *leave*.
- **Gaya Visual, UI & UX (Preferensi User):**
  - **Tematik Penuh Karakter:** UI bertema bajak laut yang konsisten (kayu, perkamen, kain layar/pita, kuningan/emas, besi tua, tipografi serif bersih) — hindari gaya flat/minimalis korporat (acuan: [[Ref_UI_Thematic_Layout_and_Lobby]] & [[Ref_UI_Pirate_Sailing_HUD]]).
  - **Layout Minimal & Tidak Overwhelm:** Tengah layar harus selalu terbuka lega; batasi tombol HUD di tepi kiri/kanan secara simetris & rapi; satu CTA utama (`PLAY`) di bawah tengah; hindari pop-up bertumpuk atau layar penuh teks.
  - **3D Lobby Atraktif:** Lobby bukan sekadar ruang tunggu kosong — harus menarik secara visual dengan *landmark* pusat, pencahayaan atmosferik, jalur pandu yang jelas, serta papan/bangunan diegetik (Dock, Shipyard/Shop, Classes, Showcase/Leaderboard).
  - **Estetika 3D:** *Stylized low-poly* kartun kayu hangat (acuan: [[Ref_Ship_Beginner_Hull]]).
  - **Tema UI Terpilih = Style C (2026-12-11):** perkamen tropis cerah — krem, kuningan, kayu madu, segel lilin merah, teks merah marun ([[Ref_UI_Concept_Pirate_Styles]]). Style B (gelap/merah) **ditolak karena terlalu gothic**.
  - **Autentik, Tidak Terlalu Rapi:** bentuk bingkai tetap jelas (kotak, lingkaran, plakat), tetapi tepinya kasar, aus, sedikit tidak simetris, bertekstur lukisan tangan. Hindari garis lurus sempurna/vektor terlalu halus.
  - **Referensi = Gaya, Bukan Layout:** game referensi (mis. *Crimson Nights*) hanya dipakai untuk gaya; layout **tidak boleh meniru apa adanya**.
  - **Isi HUD dari Kebutuhan Vault:** HUD hanya memuat fitur yang memang ada/direncanakan; buat ringkas. Menu sekunder (Profile/Stats, Redeem Codes, Settings, dll.) dikumpulkan dalam satu tombol **Logbook** (buku), bukan tombol terpisah. Tombol sekunder (mis. Invite) kecil dan diletakkan dekat panel yang relevan.
  - **Nama Sesuai Fungsi:** pilih nama yang menjelaskan isinya (contoh: "Ship" → **Inventory** untuk komponen kapal + Ship Crew AI; "Daily Quest" → **Tracked Quest**).
  - **Animasi UI:** wajib mengikuti [[Ref_UI_Animation_System]] (sudah diimplementasi di `Shared/Ui/HudMotion`).
- **Kunci Tema Bertahap:**
  - **Early–Mid Game:** Kunci ketat pada tema **Pirate Murni** (kapal, musuh, class makin besar/kokoh/kuat secara intuitif).
  - **Late–Endgame:** Buka tema **Ekspansi Fantasi** (Kapal Orc, Class Vampire, dll.) **HANYA** setelah `UnlockedLateGame = true` (menang Mode Hard minimal 1x). Polanya seperti *Clash of Clans*: tema baru muncul setelah ruang improvisasi tema awal habis. Setiap tier fantasi punya identitas & gaya main unik, bukan sekadar kenaikan stat linear.

## 1.0 Bahasa In-Game: Bahasa Inggris
- **Semua teks yang dilihat pemain wajib berbahasa Inggris:** label & tombol UI, notifikasi/toast, pesan error dari server, pesan kick, nama item/class/musuh/mode, deskripsi, tutorial, dan papan informasi di dunia game.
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
- **Figma Dulu untuk UI (Preferensi User):** Desain UI dibuat di Figma terlebih dahulu, baru dibawa ke Roblox (alur: [[Asset_Pipeline]]).
- **Sudah Ada di Figma = Jangan Greybox:** Elemen yang asetnya sudah ada di Figma tidak dibuat greybox lagi; greybox hanya untuk elemen yang belum didesain.
- **UI Diatur Langsung di Studio (Preferensi User, 2026-12-11):** User ingin bisa melihat dan mengotak-atik tampilan HUD langsung di Roblox Studio tanpa menekan Play. Karena itu UI hasil Figma **diimpor sebagai objek nyata di `StarterGui`** (ScreenGui/ImageLabel/TextLabel dengan aset Figma, tersimpan di file place), **bukan dibangun oleh kode**:
  - **Tampilan = Studio, Perilaku = Kode:** controller hanya mencari elemen lewat **nama** lalu memasang klik, animasi ([[Ref_UI_Animation_System]] via `Shared/Ui/HudMotion`), dan data. Posisi, ukuran, warna, font, dan gambar bebas diubah di Studio.
  - **Nama = Kontrak:** nama elemen di kolom Kontrak [[Design_Backlog]] tidak boleh diganti tanpa mengubah kode.
  - **Simpan Place:** karena UI hidup di file place, user wajib menyimpan/publish place setelah perubahan (sama seperti greybox 3D Lobby). Rojo tidak menyentuh `StarterGui`.
  - Alur impor: [[Asset_Pipeline]] bagian B.
- **Polish Visual Belakangan:** Aset final (Blender, Figma, ikon, VFX) dibuat setelah mekanik terbukti jalan, lalu **menggantikan greybox tanpa mengubah kode** (lihat [[Asset_Pipeline]]).
- **Catat di Design Backlog:** Setiap greybox yang dibuat, atau kebutuhan model/UI/ikon/VFX/SFX/animasi yang ditemukan di desain maupun kode, **wajib langsung dicatat** di [[Design_Backlog]] beserta kontraknya (nama, Tag, Attribute). Item backlog yang siap dikerjakan versi final dijadikan catatan task di `Tasks/` ([[_Task_Template]]).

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

## 6. Kesinambungan Antar Sesi: Session Brief
- **Tujuan:** Agen di chat baru (model apa pun) harus bisa langsung melanjutkan pekerjaan tanpa membaca seluruh riwayat. [[Session_Brief]] adalah **tour guide** untuk agen tersebut.
- **Kapan Ditulis Ulang:** Setiap selesai pekerjaan **besar** — sistem/fitur selesai, keputusan desain besar, perubahan arsitektur, atau sebelum sesi berakhir. Lakukan **setelah** update vault biasa (bagian 7).
- **Isi Wajib (Singkat, Maksimal ±1 Halaman):**
  1. **Game Ini Apa:** 2–3 kalimat + link ke [[00_Start_Here]].
  2. **Posisi Sekarang:** Sistem yang sudah jalan & terverifikasi, yang setengah jadi, dan yang belum dimulai.
  3. **Kerjakan Berikutnya:** Daftar berurutan dengan alasan singkat dan file/dokumen yang perlu dibaca untuk tiap langkah.
  4. **Cara Kerja Praktis:** Perintah penting (Rojo, StyLua, Selene), ID Place/Universe, cara menguji di Studio.
  5. **Jebakan & Keputusan Terbuka:** Hal yang mudah salah, serta pertanyaan yang menunggu jawaban user (tautkan [[Inbox]]).
- **Tulis Ulang, Bukan Menambah:** Session Brief selalu mencerminkan kondisi **terkini**. Riwayat tetap di [[Changelog]].
- **Aturan Git Worktree:** Jika berjalan di Git Worktree terpisah, fokus **hanya** pada `code/src/` dan laporkan ringkasan perubahan di akhir respons agar pembaruan `vault/` dilakukan dari workspace utama tanpa konflik merge.

## 7. Protokol Update Vault (Per-Milestone)
- **Update Langsung Per-Milestone:** Setiap kali menyelesaikan 1 fitur, memperbaiki bug, atau menetapkan keputusan desain baru (di workspace utama), **langsung** perbarui checklist status di [[00_Start_Here]], [[Changelog]], [[Bugs]], dan [[Design_Backlog]] (jika ada greybox/kebutuhan aset baru). Untuk pekerjaan besar, lanjutkan dengan menulis ulang [[Session_Brief]] (bagian 6). Jangan menunggu akhir sesi agar aman jika sewaktu-waktu terkena limit kuota.
- **Perintah `"Sync vault"`:** Jika user mengetik `"Sync vault"`, segera rangkum semua perubahan sesi ini ke dalam file vault terkait dan tulis ulang [[Session_Brief]] agar siap dilanjutkan oleh agen/model mana pun.

## 8. Preferensi Cara Kerja dengan User
- **Bahasa:** komunikasi bahasa Indonesia yang santai, singkat, dan langsung ke inti.
- **Pendapat Dulu:** jika user bertanya ("apakah ini good practice?"), beri penilaian/rekomendasi dulu sebelum mengeksekusi.
- **Perkuat Prompt Dulu:** untuk tugas desain besar, susun ulang (enhance) prompt/rencana lalu minta konfirmasi sebelum mulai.
- **User Memeriksa Sebelum Masuk Vault:** preferensi, keputusan, atau ringkasan penting ditunjukkan dulu ke user; baru dimasukkan ke vault setelah disetujui.
- **Bersihkan yang Tidak Terpakai:** aset lama, kode cadangan, dan sisa percobaan dihapus, jangan dibiarkan menumpuk.
- **Satu Sumber Aturan:** aturan agen hanya di `AGENTS.md` + catatan vault; jangan dipecah ke banyak file.
