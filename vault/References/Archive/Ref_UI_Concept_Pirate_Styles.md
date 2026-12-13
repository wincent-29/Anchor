# Reference: Konsep Gaya UI Bajak Laut (Style B & Style C)

> **Sumber:** Hasil generate mockup UI *Roblox Pirate Survival* (dipilih user dari 3 kandidat)  
> **Tanggal:** `2026-12-11`  
> **Terkait Design:** [[Systems_and_UX]] / [[Asset_Pipeline]] / [[Ref_UI_Thematic_Layout_and_Lobby]] / [[Ref_UI_Animation_System]] / [[Design_Backlog]] (`SH-01`, `LB-04`, `LB-05`, `LB-07`, `LB-08`)

> **Status Arsip:** Keputusan resmi user (2026-12-11) = **murni Style C** (Style B ditolak karena terlalu gothic). Spesifikasi aktif sudah di-merge ke [[Asset_Pipeline]] & [[Systems_and_UX]]. Catatan ini disimpan sebagai arsip di Obsidian; AI tidak perlu membacanya.

Kedua konsep menerapkan **layout minimal & tidak overwhelm** (tengah layar 100% terbuka untuk 3D Lobby, ±3 tombol tepi per sisi, utilitas 2×2 kanan atas, mata uang kiri bawah, 1 CTA **`PLAY`** bawah tengah, `INVITE FRIENDS` kanan bawah) dengan dua karakter visual bajak laut yang kuat sebagai acuan finalisasi UI.

---

## 1. Style B — Ornate Antique Brass, Dark Timber & Crimson Sail
![[Ref_UI_Concept_Pirate_StyleB_2026-12-11.jpg]]

- **Deskripsi gambar:**
  - **Komposisi:** Avatar membelakangi kamera di tengah dermaga yang lurus menuju kastel di atas tebing. Kiri: kapal bertiang; kanan: papan leaderboard kayu dan rumah berangka kayu. HUD di empat tepi.
  - **Bentuk:** Tombol samping belah ketupat (kiri `CLASSES`, `SHOP`, `SHIP`; kanan `DAILY`, `QUESTS`, `AWARDS`). `PLAY` persegi panjang berbingkai logam dengan kompas dan sulur logam di puncaknya.
  - **Warna:** Kayu cokelat tua hampir hitam, kuningan kusam, kain merah tua, teks krem; latar senja ungu dengan obor oranye.
  - **Detail:** Ikon emas bergaya timbul, kain sobek di tepi pita, sudut bingkai berornamen, panel mata uang dua baris (`Pearl` putih, `Black Pearl` ungu gelap) dengan tombol `+` di sisi kanan, tali tebal antartiang dermaga.
  - **Yang dipakai:** **Tidak dipakai untuk UI** (user memilih Style C). Yang masih berguna: suasana dermaga malam, lentera gantung, dan papan nama kayu.

- **Karakter Visual:** Kontras tinggi, mewah, dan dramatis — paling dekat dengan presisi ornamen *100 Crimson Nights* ([[Ref_UI_Thematic_Layout_and_Lobby]]), tetapi 100% diterjemahkan ke tema nautikal/bajak laut.
- **Elemen Utama:**
  - **Tombol Sisi (Kiri/Kanan):** Bingkai **diamond** kayu gelap (*dark timber*) + lis kuningan antik (*antique brass*) + titik merah notifikasi bersih.
  - **Tombol CTA (`PLAY`, `INVITE FRIENDS`, Utilitas Kanan Atas):** Pita/spanduk kain layar merah tua (*tattered crimson sailcloth*) dengan ornamen kompas kuningan di puncak `PLAY`.
  - **Bar Mata Uang:** Panel kayu gelap berlis kuningan dengan ikon **Pearl** & **Black Pearl** berpendar kontras.
  - **Suasana 3D Lobby:** Pelabuhan senja/malam dengan obor hangat, papan nama 3D (`SHIPYARD`, `CLASSES`), dan papan leaderboard kayu di sisi kanan.

---

## 2. Style C — Nautical Parchment & Antique Cartography
![[Ref_UI_Concept_Pirate_StyleC_2026-12-11.jpg]]

- **Deskripsi gambar:**
  - **Komposisi:** **Gaya UI resmi.** Avatar menghadap kamera di dermaga kayu diagonal; pantai dengan toko `SHOP` dan `DOCKS` di kiri–tengah, kapal layar di kanan. Logo pita perkamen di kiri atas.
  - **Bentuk:** Tombol samping lingkaran kuningan dengan paku keliling, isi perkamen, dan ikon di tengah; label menumpuk di tepi bawah lingkaran. `PLAY` gulungan perkamen terbuka dengan batang penggulung kuningan di kiri-kanan, kira-kira seperempat lebar layar. Utilitas 2×2 dan `INVITE FRIENDS` berupa papan perkamen berbingkai kayu dengan sudut kuningan.
  - **Warna:** Krem perkamen dengan tepi cokelat terbakar, kuningan emas, teks cokelat tua; `PLAY` merah marun beroutline krem. Latar toska cerah, pasir krem, hijau tropis.
  - **Detail:** Segel lilin merah berlambang di kanan atas ikon sebagai notifikasi, hiasan kompas/jangkar/pedang pudar di perkamen, ikon 3D berwarna (tengkorak bertopi dan pedang silang, peti, kemudi, peta, gulungan dan pena bulu, piala kompas), panel mata uang dua baris dengan `+`.
  - **Yang dipakai:** Bahan perkamen + kuningan + segel lilin, bingkai bulat, serta tepi aus yang tidak rapi.

- **Karakter Visual:** Cerah, bersih, berjiwa petualangan peta harta karun (*cartography*), dan sangat mudah dibaca pada layar mobile di segala kondisi pencahayaan.
- **Elemen Utama:**
  - **Tombol Sisi (Kiri/Kanan):** Medali bulat bergaya **porthole / kompas kuningan** dengan ikon 3D ilustratif hangat dan segel lilin merah sebagai *notification dot*.
  - **Tombol CTA (`PLAY`, `INVITE FRIENDS`, Utilitas Kanan Atas):** Gulungan/pita **perkamen krem usang** (*deckled parchment*) dengan ujung gulungan kuningan dan teks serif merah marun/gelap yang sangat tajam.
  - **Bar Mata Uang:** Strip perkamen berlis kayu/kuningan yang ringan dipandang.
  - **Suasana 3D Lobby:** Dermaga pulau tropis sore hari yang cerah, bangunan pelabuhan dengan signage kayu (`SHOP`, `DOCKS`), dan laut toska terang.

---

## 3. Keputusan Teknis yang Dipakai di Roblox
- **Murni Style C (Keputusan User 2026-12-11):** Style B ditolak sepenuhnya. Seluruh HUD & modal memakai Style C (perkamen krem aus, kuningan, kayu madu, segel lilin merah, teks serif merah marun).
- **4-Way HUD Retraction:** Terbagi ke container tepi (`TopLeftMenu`, `LeftMenu`, `RightMenu`, `CurrencyHud`, `BottomBar`) yang dikelola `Shared/Ui/HudMotion`.
- **Native Roblox:** Bingkai panel & pita memakai **9-Slice** (`SliceCenter`) dari Figma; teks tetap `TextLabel` + `UIStroke` (bahasa Inggris, tidak di-bake ke gambar).

---

## 4. Kebutuhan Aset Produksi
- **Figma (UI/2D):**
  - Bingkai ikon HUD (pilihan *diamond* kuningan Style B atau *porthole* bulat Style C) + set ikon bajak laut ilustratif.
  - 9-Slice pita kain merah (`PLAY` / CTA) dan 9-Slice panel kayu gelap & perkamen untuk modal.
  - Ornamen sudut kuningan/kompas dan ikon segel lilin merah untuk *notification badge*.
- **Native Roblox:** `UIScale`, `UIStroke`, `BlurEffect` latar modal, dan modul tween sesuai [[Ref_UI_Animation_System]].

---

## 5. Takeaways for Roblox Pirate Survival
- [x] Jadikan **Style B** (kontras tinggi: kayu gelap, kuningan antik, pita layar merah) dan **Style C** (keterbacaan tinggi: perkamen krem, *porthole*/kompas kuningan, segel lilin) sebagai acuan visual resmi untuk tahap produksi UI di Figma ([[Design_Backlog]] `SH-01`, `LB-04`, `LB-05`, `LB-07`, `LB-08`).
- [x] Diputuskan user (2026-12-11): **murni Style C** untuk seluruh UI — Style B terlalu gothic. Tetap dengan material aus/tidak rapi.
- [x] Mockup Figma pembanding sudah dibuat: halaman **Lobby HUD - Style B vs C** (https://www.figma.com/design/pJp7FXk2DIMR8mJ1wzcjwR?node-id=4-109) — `LeftMenu`, `TopRightUtils`, `CurrencyHud`, `PlayButton`, `InviteButton` dalam kedua gaya. *(AI)*
- [x] Diterapkan di mockup [Figma `Lobby HUD v2`](https://www.figma.com/design/pJp7FXk2DIMR8mJ1wzcjwR?node-id=9-109) dan diimpor ke Roblox (`Config.Ui.Images`, `Shared/Ui/Skin`).
