# 01 — Permanent LLM Rules

Aturan permanen untuk semua agen AI (**Claude Code** & **Google Antigravity**) di workspace **Roblox Pirate Survival**. Kembali ke [[00_Start_Here]].

---

## 1. Filosofi Game, Visual & Game Feel
- **Adiktif & Memuaskan (Dopamine):** Prioritaskan *game feel* yang terasa padat dan *rewarding* — contoh: variasikan sedikit `PlaybackSpeed`/pitch audio agar SFX tidak repetitif, efek hit meriam *crunchy* sesuai akurasi.
- **Intuitif & Ramah Mobile:** Hindari mekanik rumit yang bikin pusing/overwhelm (UI/animasi boleh kaya rasa, tapi mekanik harus langsung paham). Wajib ringan secara performa dan nyaman secara kontrol di perangkat mobile.
- **5 Menit Pertama Krusial:** Prioritaskan *onboarding* cepat agar pemain baru langsung merasakan keseruan dan tidak langsung *leave*.
- **Gaya Visual & UI:** UI bertema bajak laut yang konsisten (hindari gaya terlalu minimal/korporat). Estetika 3D mengarah ke *stylized low-poly* ala *Sea of Thieves*.
- **Kunci Tema Bertahap:**
  - **Early–Mid Game:** Kunci ketat pada tema **Pirate Murni** (kapal, musuh, role makin besar/kokoh/kuat secara intuitif).
  - **Late–Endgame:** Buka tema **Ekspansi Fantasi** (Kapal Orc, Class Vampire, dll.) **HANYA** setelah `UnlockedLateGame = true` (menang Mode Hard minimal 1x).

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

## 6. Protokol Multi-Agent di T3 Code (`Claude Code <-> Antigravity`)
- **Memori Bersama:** Kedua agen bekerja fleksibel di T3 Code dan berbagi `vault/` sebagai memori bersama.
- **Switch Mid-Thread / Backup Limit:** Jika user mengganti provider/model di tengah thread atau memindahkan pekerjaan ke thread baru (misal saat limit kuota habis), agen pengganti memiliki **wewenang penuh** untuk melanjutkan desain, coding, dan update vault dengan membaca [[00_Start_Here]] dan [[Changelog]].
- **Thread Paralel & Batas Scope:** Saat berjalan paralel dengan thread lain di T3 Code, buat/baca catatan singkat di `vault/Tasks_Handoff/` ([[_Task_Template]]: Tujuan, File target di `code/src/`, Kontrak Config/Remote). **Dilarang keras** mengedit atau me-refactor file di luar scope tugas.
- **Aturan Git Worktree:** Jika sedang berjalan di dalam Git Worktree terpisah, fokus **hanya** pada implementasi di `code/src/` dan laporkan ringkasan perubahan di akhir respons agar pembaruan `vault/` dilakukan dari workspace utama tanpa konflik merge.

## 7. Protokol Update Vault (Per-Milestone)
- **Update Langsung Per-Milestone:** Setiap kali menyelesaikan 1 fitur, memperbaiki bug, atau menetapkan keputusan desain baru (di workspace utama), **langsung** perbarui checklist status di [[00_Start_Here]], [[Changelog]], dan [[Bugs]]. Jangan menunggu akhir sesi agar aman jika sewaktu-waktu terkena limit kuota.
- **Perintah `"Sync vault"`:** Jika user mengetik `"Sync vault"`, segera rangkum semua perubahan sesi ini ke dalam file vault terkait agar siap dilanjutkan oleh agen/model mana pun.
