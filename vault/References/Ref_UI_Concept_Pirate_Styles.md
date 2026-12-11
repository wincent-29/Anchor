# Reference: Konsep Gaya UI Bajak Laut (Style B & Style C)

> **Sumber:** Hasil generate mockup UI *Roblox Pirate Survival* (dipilih user dari 3 kandidat)  
> **Tanggal:** `2026-12-11`  
> **Terkait Design:** [[Systems_and_UX]] / [[Asset_Pipeline]] / [[Ref_UI_Thematic_Layout_and_Lobby]] / [[Ref_UI_Animation_System]] / [[Design_Backlog]] (`SH-01`, `LB-04`, `LB-05`, `LB-07`, `LB-08`)

Kedua konsep menerapkan **layout minimal & tidak overwhelm** (tengah layar 100% terbuka untuk 3D Lobby, ±3 tombol tepi per sisi, utilitas 2×2 kanan atas, mata uang kiri bawah, 1 CTA **`PLAY`** bawah tengah, `INVITE FRIENDS` kanan bawah) dengan dua karakter visual bajak laut yang kuat sebagai acuan finalisasi UI.

---

## 1. Style B — Ornate Antique Brass, Dark Timber & Crimson Sail
![[Ref_UI_Concept_Pirate_StyleB_2026-12-11.jpg]]

- **Karakter Visual:** Kontras tinggi, mewah, dan dramatis — paling dekat dengan presisi ornamen *100 Crimson Nights* ([[Ref_UI_Thematic_Layout_and_Lobby]]), tetapi 100% diterjemahkan ke tema nautikal/bajak laut.
- **Elemen Utama:**
  - **Tombol Sisi (Kiri/Kanan):** Bingkai **diamond** kayu gelap (*dark timber*) + lis kuningan antik (*antique brass*) + titik merah notifikasi bersih.
  - **Tombol CTA (`PLAY`, `INVITE FRIENDS`, Utilitas Kanan Atas):** Pita/spanduk kain layar merah tua (*tattered crimson sailcloth*) dengan ornamen kompas kuningan di puncak `PLAY`.
  - **Bar Mata Uang:** Panel kayu gelap berlis kuningan dengan ikon **Pearl** & **Black Pearl** berpendar kontras.
  - **Suasana 3D Lobby:** Pelabuhan senja/malam dengan obor hangat, papan nama 3D (`SHIPYARD`, `CLASSES`), dan papan leaderboard kayu di sisi kanan.

---

## 2. Style C — Nautical Parchment & Antique Cartography
![[Ref_UI_Concept_Pirate_StyleC_2026-12-11.jpg]]

- **Karakter Visual:** Cerah, bersih, berjiwa petualangan peta harta karun (*cartography*), dan sangat mudah dibaca pada layar mobile di segala kondisi pencahayaan.
- **Elemen Utama:**
  - **Tombol Sisi (Kiri/Kanan):** Medali bulat bergaya **porthole / kompas kuningan** dengan ikon 3D ilustratif hangat dan segel lilin merah sebagai *notification dot*.
  - **Tombol CTA (`PLAY`, `INVITE FRIENDS`, Utilitas Kanan Atas):** Gulungan/pita **perkamen krem usang** (*deckled parchment*) dengan ujung gulungan kuningan dan teks serif merah marun/gelap yang sangat tajam.
  - **Bar Mata Uang:** Strip perkamen berlis kayu/kuningan yang ringan dipandang.
  - **Suasana 3D Lobby:** Dermaga pulau tropis sore hari yang cerah, bangunan pelabuhan dengan signage kayu (`SHOP`, `DOCKS`), dan laut toska terang.

---

## 3. Bedah Teknis & Potensi Kombinasi di Roblox
- **Kompatibilitas 4-Way HUD Retraction ([[Ref_UI_Animation_System]]):** Baik Style B maupun Style C sama-sama terbagi bersih ke dalam 4 container (`LeftRail`, `RightRail`, `TopRightUtils`, `BottomBar`) sehingga animasi *retraction* & *slide-in* identik tanpa mengubah arsitektur kode.
- **Kombinasi yang Sangat Kuat *(AI)*:**
  - **HUD & Bingkai Utama dari Style B** (kayu gelap + kuningan antik + pita layar merah untuk CTA `PLAY`) memberi kontras sangat tinggi di atas langit maupun laut biru terang.
  - **Isi Modal & Tab/Peta dari Style C** (tekstur perkamen usang, aksen kompas/porthole, segel lilin merah) membuat halaman berisi teks seperti `Quests`, `Daily Rewards`, dan `Hex Map` terasa lega, cerah, dan sangat nyaman dibaca di HP.
- **Implementasi Native Roblox:**
  - Bingkai panel & pita menggunakan **9-Slice** (`SliceCenter`) dari Figma agar tajam di semua resolusi.
  - Label teks tetap `TextLabel` + `UIStroke` (bukan di-bake ke gambar) agar mendukung bahasa Inggris & lokalisasi ([[01_LLM_Rules]] bagian 1.0).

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
