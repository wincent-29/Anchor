# Reference: Gaya Karakter & NPC Manusia = Avatar Roblox (*Arcane Odyssey*)

> **Sumber:** 4 gambar kiriman user (2026-12-25) + analisis perbandingan Pirate rev 4 vs *Arcane Odyssey* (2026-12-25) + validasi hasil di Studio Main Game (2026-12-26: **Pirate rev 5** & **Drowned rev 2** disetujui; **Skeleton rev 1** dipertahankan).
> **Berlaku untuk:** semua karakter & NPC manusia/humanoid (Pirate, Drowned, NPC Lobby, Merchant, Blacksmith, Shipwright, Guard, Crew AI, tawanan pulau).
> **Terkait:** [[World_and_Enemies]] 4.2 · [[Asset_Pipeline]] bagian D · **Berkas gambar referensi:** belum tersimpan di `Images/` (foldernya ditolak izin agen; user perlu menyimpannya sendiri).

---

## 1. Deskripsi Gambar Referensi Awal
- **A, penembak bertopi biru:** topi lebar berbulu, wajah decal kecil, bahu berlapis biru tua berlis emas, badan berlilit hitam, celana masuk bot hitam, sarung tangan hitam, jubah.
- **B, pembawa kapak:** rambut & brewok gumpal tebal, jubah gelap, badan gempal, warna kompak.
- **C, petarung berambut abu:** lengan telanjang, rompi hitam, sarung tangan & bot hitam, janggut gumpal.
- **D, kapten bertopi segitiga:** topi & jubah gelap berlis tepi, syal, zirah satu lengan, bot bertali.

---

## 2. Analisis: Kenapa Model Prosedural AI ("Stereotip Claude") Gagal di Roblox Studio

Perbandingan antara NPC di ***Arcane Odyssey*** (gaya Roblox asli) melawan model prosedural lama (Pirate rev 1–4):

| Aspek | NPC *Arcane Odyssey* (Roblox Asli) | Stereotip AI / Claude (Pirate Rev 4 — **Ditolak**) | Akar Masalah Teknis |
| :--- | :--- | :--- | :--- |
| **Proporsi & Bentuk Balok** | Blocky R6/R15 **tajam & bersih** (torso `2×2×1`, lengan & kaki `1×2×1` rapat tanpa celah, kaki ~40% tinggi badan, bevel halus). Tanpa jempol mencuat. | Badan seperti **bantal/Playmobil**; lengan kurus & patah di siku; **jempol kotak terpisah** mencuat di tangan; kaki tampak cebol karena sepatu kotak raksasa ke depan. | Superellips tumpul (`EB = 0.30`), lengan terlalu kurus (`0.72` vs `1.0`), mesh jempol terpisah, dan sepatu menonjol terlalu jauh ke `-Z`. |
| **Tekstur 2D vs Detail 3D** | **Baju dasar dilukis di tekstur UV 2D** (kerah, lipatan kemeja, jahitan rompi, celana, sepatu, bayangan AO lembut), lalu **aksesori 3D dipakai seperlunya** untuk siluet. | **Tekstur polos total** seperti plastik, lalu dikompensasi dengan menumpuk ratusan pipa & cincin 3D di seluruh badan (sampai **19.790 tris**!). | Bahan disetel `'flat'` + box-projection acak ke petak warna kecil, sehingga tidak ada detail pakaian 2D sama sekali. |
| **Bahu & Baju (Siluet)** | Aksesori bajak laut otentik & ringan: epaulette berumbai, mantel terbuka berkerah tegas (V-cut / A-line), bahu bersih atau 1 guard kulit asimetris tajam. | **Pauldron "ban Michelin" 3–4 lapis** di hampir semua tier; rompi/mantel mengambang kaku seperti **tabung kardus** dengan lipatan sinus mekanis. | Menumpuk 3–4 cincin `cyl` identik di bahu, membungkus torso dengan `shell` offset tebal + `math.sin()`, dan menaruh **pipa `tube` di semua pinggiran baju** (*over-piped* seperti kue tar). |
| **Rambut & Jenggot** | Mesh rambut UGC *stylized*: massa menyatu dengan helaian pipih meruncing (*faceted clumps*), ada volume & layering. | **6–8 batang sosis/pisang bulat** berjajar vertikal di belakang kepala & dagu. | Menyusun pipa bundar `tube` sejajar secara matematis. |
| **Wajah** | **Face Decal 2D rata** di UV kepala — mata, alis, bekas luka, ekspresi unik antar karakter/tier. | **Wajah 3D menonjol seragam (`😠`)**: mata terlalu kecil & tinggi, alis miring identik di semua tier. | Membangun mata/alis/mulut sebagai lempeng geometri 3D menonjol (`0.06` stud), bukan gambar 2D di UV kepala. |
| **Kesesuaian Konsep** | Grunt *clean* & lincah; duelist ramping; kapten gagah dengan mantel & topi berkarakter. | Semua tier tampak seperti **prajurit kotak berzirah berat**, melanggar konsep karakter & menabrak mantel saat memegang senjata. | Memaksa pauldron berlapis & trim tebal di semua tier demi terlihat "ramai". |

> **Pengecualian Non-Manusia (terbukti di validasi user 2026-12-26):**
> **Skeleton (rev 1)** justru **cocok dan disetujui** dengan geometri tulang prosedural (`skeleton_kit.py`), sementara **Pirate (manusia)** dan **Drowned (humanoid bertubuh utuh)** wajib memakai gaya Blocky Roblox ini. Alasannya: kerangka tulang memang tersusun dari batang/sendi/rusuk dan tidak membawa ekspektasi proporsi avatar manusia, kulit, rambut, atau wajah manusia. Begitu rumus organik/prosedural diterapkan ke NPC manusia/humanoid utuh, efek *uncanny / AI slop* langsung terasa.

---

## 3. Aturan Baku Generate NPC Manusia / Humanoid di Blender

Gunakan resep ini (sudah terbukti lolos di **Pirate rev 5** dan **Drowned rev 2**):

1. **Badan Dasar = Blocky R15 Roblox Asli**
   - Torso `2.0×2.0×1.0`, lengan & kaki `0.94–1.0×2.0×0.94–1.0` (skala lebar boleh disesuaikan tipis untuk tipe kekar seperti Drowned atau ramping seperti Duelist/Abyssal, tetapi tetap balok tajam!).
   - Bevel tepi tipis & konsisten (`~0.04` satuan rig, `segments = 1`, `smooth_angle <= 26°`) agar menangkap cahaya Studio tanpa terlihat seperti bantal.
   - **Tanpa** jempol terpisah, **tanpa** jari individu, dan **tanpa** sepatu kotak raksasa (kaki/sepatu ikut garis balok kaki R15, kaki rata di `y = 0`).
   - Beri celah kecil antar-kaki (`hix = 0.54`, lebar kaki `0.94`) agar manset/cuff kaki tidak pernah z-fighting.
2. **Kepala = Silinder Klasik Roblox + Face Decal 2D**
   - Profil silinder berkubah tipis khas kepala Roblox (`HR ≈ 0.58`), **tanpa** hidung, bibir, atau telinga manusia 3D (pengecualian: sirip telinga tajam non-manusia pada Drowned).
   - **Wajah 2D di UV depan kepala** (`-44°..+44°`), rata sempurna, unik per karakter/tier (ekspresi, bekas luka, kumis/alis, atau taring ramah anak untuk Drowned). Untuk makhluk bertema The Fog (Drowned), titik pupil boleh ditambah mesh `_Glow` Neon tipis tepat di posisi mata 2D agar menyala di kabut.
3. **Atlas Tekstur `1024×1024` Terpadu (1 Set per Faksi/Kelompok NPC)**
   - **Baris atas 1 (`y 0..256`):** 4 Face Decal 2D (`256×256` per karakter/tier).
   - **Baris atas 2 (`y 256..512`):** 4 peta pakaian UV 2D (`256×256`, terbagi kuadran `front`, `back`, `side/arm`, `leg`) — berisi kerah kemeja, kancing, garis baju, rompi, jahitan, celana, ikatan sepatu, dan *soft AO shading*.
   - **Separuh bawah (`y 512..1024`):** 24 petak bahan PBR lembut & kontras rendah (`6×4`) untuk aksesori 3D & senjata.
   - **Wajib:** di `*_tex.py`, bungkus `import numpy / PIL` dalam `try/except ImportError` agar Blender 5.3 (yang tidak punya PIL) tetap bisa mengimpor helper UV (`mat_rect`, `face_rect`, `outfit_rects`).
4. **Aksesori 3D Faceted & Selektif**
   - Pakaian dasar **cukup di tekstur 2D** — aksesori 3D hanya untuk pemecah siluet: topi miring (*jaunty tilt*), kerah lipat/tinggi, mantel terbuka A-line (`open_coat`), sabuk + gesper tajam, 1 pelindung bahu kulit/cangkang atau epaulette berumbai, syal/masker, jubah asimetris.
   - **Rambut & jenggot** dibangun sebagai massa menyatu berfaset tajam (*faceted clumps* meruncing), bukan jejeran pipa bulat.
   - **Anggaran ringan:** target **2.400 – 7.000 tris** per badan (jauh lebih ringan dibanding model prosedural lama 10–20 ribu tris).
5. **Kontrak Impor & Tekstur Roblox Studio**
   - Wajib lolos `source/zfight.py` (**0 tumpukan**, `gap = 0.02`, tanpa melonggarkan ambang).
   - Kemas tekstur final langsung di `.glb` dan klon `SurfaceAppearance` bawaan `.glb` **tanpa mengubah propertinya** (`ColorMap = nil` di `EnemyRigs.luau`) agar Roblox langsung memakai `TexturePack` bawaan `.glb` tanpa error `No asset content representation found` ([[Bugs]] BUG-012).

---

## 4. Daftar "Pasti Ditolak" (Cek Cepat Sebelum Lapor ke User)
- [ ] Badan/lengan membulat seperti bantal/Playmobil, ada jempol mencuat, atau sepatu kotak panjang ke depan.
- [ ] Wajah dibuat dari mesh 3D menonjol atau ekspresi marah identik di semua NPC.
- [ ] Baju polos tanpa detail UV 2D lalu ditambal dengan pipa `tube` di semua tepi baju (*over-piped*).
- [ ] Pauldron bertumpuk 3–4 cincin bulat ("ban Michelin") pada karakter ringan/manusia.
- [ ] Rambut atau jenggot berbentuk deretan pipa sosis sejajar.
- [ ] Ada z-fighting (`ZFIGHT > 0`) atau `SurfaceAppearance` ditimpa unggahan `Image` terpisah yang belum diverifikasi tampil di viewport Studio.

---

## 5. Kit Kode Acuan (Siap Dipakai Ulang untuk NPC Baru)
- **Manusia standar (Pirate, NPC Lobby, Merchant, Guard, Crew AI):** `code/assets/models/source/pirate_kit.py` + `pirate_tex.py` (`r15_brick`, `roblox_head`, `open_coat`, `hair_cap`, `faceted_beard`, `tricorn` / topi lebar).
- **Humanoid kekar / bungkuk (Drowned & varian makhluk laut):** `code/assets/models/source/drowned_kit.py` + `drowned_tex.py`.
- **Pengecualian non-manusia (kerangka tulang):** `code/assets/models/source/skeleton_kit.py` (rev 1).
