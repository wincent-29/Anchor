# Workspace Rules — Roblox Pirate Survival

Satu-satunya sumber aturan AI di workspace ini (`CLAUDE.md` hanya mengimpor `@AGENTS.md` + `Session_Brief.md`).
- `vault/` — Obsidian Vault (blueprint desain, arsitektur, referensi, backlog, log).
- `code/` — Repositori Luau Multi-Place Rojo (`code/src/`: `shared`, `serverShared`, `lobby`, `game`).

## 1. Bacaan Awal & Hemat Konteks
- **Wajib di awal sesi:** Baca **`vault/Logs/Session_Brief.md`** saja (lewati jika sudah dimuat otomatis).
- **Baca sesuai tugas (cari dulu, baca bagian yang perlu saja, jangan baca utuh file panjang):**
  - Visi GDD & indeks vault → `vault/00_Start_Here.md`
  - **Sebelum menulis fungsi/modul baru** → `vault/Architecture/Code_Map.md` (modul siap pakai). Detail satu sistem & jebakan Studio → cari namanya di `vault/Architecture/System_Notes.md`
  - Cek fitur sudah ada / riwayat → `code/src/` + `vault/Logs/Changelog.md` (lama: `Changelog_Archive.md`)
  - Kode, Rojo, Config → `vault/Architecture/Rojo_and_MCP_Workflow.md`, `Config_Design.md`
  - **3D dunia & terrain** (pulau, tebing, vegetasi, bangunan, dermaga) → **`vault/Architecture/World_Art_Rules.md`** (aturan baku, wajib) + `Asset_Pipeline.md` bagian D
  - **Membuat/melanjutkan isi `Content_Lists/`** (kapal, komponen, pulau, musuh, tool, event, class, dll.) → **`vault/Architecture/Content_Workflow.md`** (wajib): kirim formulirnya dulu → sketsa → model → pasang. **Pulau & Fortress:** layout polos yang bisa dijalani di game dulu, model baru dibuat setelah user setuju (bagian 2.4)
  - **Animasi karakter/senjata, VFX serangan, SFX dunia** → **`vault/Architecture/Combat_Feel_Rules.md`** (aturan baku gaya Elden Ring & Nightreign: waktu, cahaya, lapisan; wajib) lalu **`Animation_VFX_SFX_Workflow.md`** (cara membuatnya; wajib). Setiap revisi user dicatat di **Log Gaya** (bagian 7) file itu
  - UI & impor aset → `vault/Architecture/Asset_Pipeline.md`
  - Mekanik & konten → `vault/Design/` dan `vault/Content_Lists/` terkait
  - Kontrak greybox/aset atau bug → `vault/Logs/Design_Backlog.md`, `vault/Logs/Bugs.md`, `vault/Logs/Inbox.md`
- **Referensi wajib dilihat langsung (keputusan user 2026-12-22):** sebelum merancang atau membuat apa pun yang punya referensi (VFX, SFX, animasi, AI musuh, model 3D, UI), baca catatan `vault/References/Ref_*` yang terkait **dan buka gambar/lembar frame-nya**, bukan hanya teksnya. Daftarnya di `vault/00_Start_Here.md`. Buka yang terkait saja; `Archive/` tetap tidak perlu kecuali diminta. Sebutkan ke user referensi mana yang dilihat.
- **Menyimpan referensi baru:** gambar kiriman user → `References/Images/`; video → `References/Videos/` + lembar frame di `Videos/Frames/` (cara: `Animation_VFX_SFX_Workflow.md` 9.1). Buat catatan `Ref_*` (`_Reference_Template.md`) dengan **Deskripsi gambar** di bawah tiap `![[file]]`. **`References/Videos/` tidak di-commit** (repo GitHub-nya publik, videonya milik orang lain), jadi hanya ada di PC user. Bila `Images/` ditolak oleh izin `.claude/settings.json`, jangan dicari jalan lain: beri tahu user.
- Batasi output log & ambil screenshot verifikasi secukupnya (cek angka/posisi lewat data).

## 2. Cara Kerja & Single Source of Truth
- **Bahasa:** Komunikasi user, vault, dan komentar kode = **Bahasa Indonesia** (santai, singkat, to-the-point). **Semua teks pemain in-game** (UI, prompt, toast, pesan error/kick, nama konten) + nama internal/Tag/Attribute/Remote = **Bahasa Inggris** (kumpulkan teks di satu tempat per modul).
- **Pendapat & Pendekatan Dulu:** Beri penilaian dulu bila user bertanya rekomendasi. Sebelum mengubah kode/3D/vault, tunjukkan **(1) prompt user yang diperjelas** dan **(2) pendekatan singkat** (langkah, file terdampak, risiko) lalu tunggu persetujuan. *Pengecualian:* pertanyaan biasa, fix sangat kecil, pendekatan sudah disetujui, atau user bilang *"langsung kerjakan"*. Di sesi desain 3D, selalu lapor langkah persis yang akan dikerjakan.
- **Anti-Asumsi (Desain ≠ Implementasi):** `vault/Design/` & `Content_Lists/` adalah blueprint (`Planned`). Bukti fitur sudah ada HANYA isi `code/src/` dan `Changelog.md`.
- **Nilai Sendiri Dulu (permintaan user 2026-12-22):** setiap menguji desain apa pun (animasi, VFX, model, UI, pulau), **lihat gambarnya dan nilai jujur "ini jelek atau tidak?"**, perbaiki, lalu ulangi sampai tidak ada temuan lagi, **baru** lapor ke user. Lolos lint atau 0 error bukan penilaian. Cacat yang bisa diukur (menembus, arah bilah, tumpang tindih) wajib diperiksa alatnya di **semua** bingkai/bagian; cacat jenis baru dari user = buat pemeriksanya. Baca Log Gaya dulu supaya revisi lama tidak terulang (`Animation_VFX_SFX_Workflow.md` 2.1 & 7).
- **Improvisasi Terarah:** Lengkapi/perbaiki desain vault bila ada solusi yang lebih **(1) Adiktif/Dopamine** (variasi `PlaybackSpeed` SFX, feedback hit *crunchy*), **(2) Intuitif**, dan **(3) Ramah Mobile**. Langsung *merge* ke file `Design/` atau `Content_Lists/` terkait dengan penanda `*(AI)*` sampai disetujui user (dilarang buat file tambahan terpisah). Rapikan tulisan user yang masuk vault tanpa mengubah makna; bagian ambigu taruh di `Inbox.md`.
- **Commit, Push, & Rojo Otomatis (keputusan user 2026-12-14):** Setelah perubahan kode selesai dan lolos `stylua` + `selene`, agen langsung **commit sendiri** (satu commit per topik), **push ke GitHub** (`origin main`, tanpa force), dan **menyambungkan Rojo sendiri** ke place terkait (cara: `Session_Brief.md` bagian 4), lalu memastikan isi skrip di Studio sama dengan repo, supaya user tinggal Play. Jangan menghentikan Play yang sedang dipakai user. Publish ke Roblox tetap menunggu permintaan user.
- **Bersihkan Sisa:** Hapus aset/kode percobaan lama dan file backup (`.blend1`) yang tidak dipakai.

## 3. Standar Visual, UI, 3D & Kode
- **Kunci Tema Bertahap:** Early–Mid = **Pirate Murni**; Late–Endgame = **Ekspansi Fantasi** hanya setelah `UnlockedLateGame = true` (menang Mode Hard ≥ 1x). **Pengecualian: tools** boleh fantasi sejak Mode Easy (`Systems_and_UX.md` 1.1).
- **Ramah Anak (keputusan user):** Dilarang ada alkohol, rokok, judi, darah berlebihan, atau apa pun yang bisa membuat game dibatasi untuk anak-anak — di model, tekstur, teks, dan nama (tanpa bar, botol/gelas minuman, kata "Tavern").
- **UI = Style C di `StarterGui` (Figma dulu):** Perkamen tropis cerah bertepi aus/lukisan tangan, kuningan, kayu madu, segel lilin merah, teks merah marun (Style B gothic ditolak). Tengah layar wajib lega; menu sekunder dikumpul di **Logbook**; nama menu sesuai fungsi (`Inventory`, `Tracked Quest`). UI diimpor sebagai objek nyata di `StarterGui` (tidak dibangun kode & tidak disentuh Rojo); kode menyambung lewat **nama kontrak** + animasi `Shared/Ui/HudMotion`. Ingatkan user **Save Place** setelah edit Studio.
- **3D = Blender 5.3 Lokal → `.glb` PBR → Open Cloud → Studio (`Asset_Pipeline.md` bagian D):** Tekstur PBR (`Base Color + Normal + Roughness`) **lembut & kontras rendah** (foto-realistis ditolak user), dilarang polos tanpa tekstur. Dunia & terrain wajib ikut **`World_Art_Rules.md`**: balok besar sederhana ala ***Arcane Odyssey*** + tekstur lembut satu warna per bahan, suasana berbeda per pulau, **tanpa Voxel Smooth Terrain**. **Dilarang ada permukaan sebidang yang bertumpuk:** geser atau beda ukuran jelas (`≥ 0,1` stud), dan model wajib lolos `source/zfight.py` sebelum diunggah (`World_Art_Rules.md` 1.1). Sesi desain langsung kerjakan di Blender → `.glb` (greybox `Part`/`Frame` hanya dipakai saat sesi coding untuk tes logika). VFX wajib native Roblox (`ParticleEmitter`, `Beam`, `Trail`, `TweenService`), dan **setiap efek yang menyala wajib menerangi sekitarnya** (`Combat_Feel_Rules.md` 3).
- **Greybox = Cukup Dikenali (keputusan user):** Satu bentuk dasar + warna khas (barrel = tabung cokelat), atau tulisan/ikon bila itu sudah cukup (Shovel = tulisan "Shovel", tanpa model sekop). Tanpa animasi dan tanpa detail bentuk. Berlaku untuk greybox baru; yang sudah ada tidak perlu diubah.
- **Kode Modular & Config Mudah Diganti (Prioritas User):** Satu sistem = satu Service/Controller (dimuat `Shared.Utils.Loader`), modul kecil satu tanggung jawab, patuh **StyLua & Selene**. **Semua angka tuning** (HP, damage, harga, cooldown, jarak, timer, drop rate, kapasitas) wajib di `Shared/Config/<Domain>Config` — **tanpa magic number di logika** — agar user cukup mengubah satu file Config untuk buff/nerf (`vault/Architecture/Config_Design.md`). **Pakai ulang dulu:** cek `Code_Map.md`; pola yang muncul kedua kalinya dijadikan modul bersama dan dicatat di sana. Logika terpusat via `CollectionService` Tags (tanpa skrip di Workspace/Tool/GUI).
- **Server Authority:** Validasi semua input klien di server + wajib `TextService:FilterStringAsync` untuk teks input pemain (mis. Ship Nameplate).

## 4. Protokol Update Vault (Ringkas)
- **Per-Milestone (maks 2 file rutin):**
  1. Tambah ringkasan padat di `vault/Logs/Changelog.md` (**simpan maks 5 entri terbaru**; pindahkan entri lebih lama utuh ke `Changelog_Archive.md`).
  2. Tulis ulang `vault/Logs/Session_Brief.md` (**maks ±6 KB**, karena dimuat di setiap sesi: posisi sekarang, langkah berikutnya, cara kerja praktis). Detail sistem & jebakan ditulis di `System_Notes.md`, bukan di sini.
  - Update `Design_Backlog.md` atau `Bugs.md` **hanya jika** ada kontrak aset/greybox atau status bug yang berubah. `00_Start_Here.md` adalah indeks GDD statis (jangan di-update per milestone).
- **Git Worktree:** Fokus hanya di `code/src/` dan laporkan ringkasan di akhir respons.
- **`"Sync vault"`:** Jika user mengetik ini, segera sinkronkan semua perubahan sesi ke vault & `Session_Brief.md`.
