# Reference: Resep Campuran World Build — *Deepwoken* (Cliff/Greebling) & *World // Zero* (Blender Props)

> **Sumber:** Screenshot asli in-game *Deepwoken* (Monad Studios — `deepwoken.fandom.com`) & *World // Zero* (RedManta — `world-zero.fandom.com`), 4 gambar lokal di `References/Images/Ref_World_DW_*` dan `Ref_World_WZ_*`  
> **Tanggal:** `2026-12-12`  
> **Terkait Design:** [[Ref_World_Arcane_Odyssey_Terrain_and_Buildings]] / [[Map_and_Exploration]] / [[Ship_and_Fortress]] / [[Asset_Pipeline]] / [[01_LLM_Rules]]

> **Untuk AI:** file gambar di catatan ini diblokir; pakai blok **Deskripsi gambar** di bawah tiap gambar *(AI, dari pengamatan 2026-12-12; ukuran adalah perkiraan visual)*. Gambar hanya untuk user di Obsidian.

> [!IMPORTANT]
> **Diperbarui 2026-12-12:** user meminta model **realistis & bertekstur**, semua dibuat di Blender lalu `.glb`. Bagian catatan ini yang menyebut rakitan `Part`/`WedgePart`, palet gradasi `256×256`, *non-hardcore*, atau pohon *fluffy* low-poly **tidak berlaku lagi**. Yang masih dipakai: kedalaman dinding (*greebling*), variasi tone tebing, bibir rumput, dan lentera hangat. Standar yang berlaku: [[Asset_Pipeline]] bagian D.

## 1. Ringkasan Visual & Konteks
- **Keputusan User (2026-12-12):** Mempertahankan ***Arcane Odyssey*** ([[Ref_World_Arcane_Odyssey_Terrain_and_Buildings]]) sebagai fondasi utama pulau & bangunan `Part`/`WedgePart`, lalu mengawinkannya dengan **2 bumbu visual terpilih**:
  1. **Struktur Pulau & Benteng = *Arcane Odyssey* + *Deepwoken*:** Tebing `Part`/`WedgePart` bersih + *Grass-Cap* tipis ala *Arcane Odyssey*, diperkaya dengan **2–3 variasi warna tipis pada batu tebing** serta **bingkai kayu/jendela menjorok (*greebling*)** ala *Deepwoken* agar dinding benteng/bangunan tidak terlihat rata seperti kardus.
  2. **Pohon, Prop & Dekorasi = *World // Zero* (via Blender 5.3):** Mengganti pohon kotak polos dengan aset **pohon palem/kanopi *fluffy*, jalan papan kayu, dan lentera hangat** buatan Blender 5.3 memakai warna gradasi bersih (*non-hardcore*), sehingga tampil modern di atas pulau `Part`/`WedgePart`.
- *(Catatan: Opsi ke-3 terkait referensi layout vertikal pelabuhan & ekspansi bioma Late-Game Fantasy dari Vesteria / Fantastic Frontier sengaja **ditunda dulu** oleh user untuk diputuskan belakangan).*

### A. Lampiran Referensi *Deepwoken* (Multi-Tone Cliffs, Grass-Cap Overhang & Architectural Greebling)
- **Isle of Vigils** *(tebing blok `Slate` dengan variasi 2–3 tone abu tipis + pelat rumput tipis di tiap teras + menara berbingkai balok kayu gelap timbul)*:
  ![[Ref_World_DW_IsleOfVigils_2026-12-12.webp]]
  - **Deskripsi gambar:**
    - **Komposisi:** Pandangan agak tinggi ke kota tebing bertingkat yang tertutup kabut toska; laut di kanan.
    - **Bentuk:** Balok tebing persegi besar dengan tinggi berbeda-beda membentuk teras. Bangunan gelap bergaya pagoda menempel di sisi tebing, dengan menara tinggi ramping di kanan.
    - **Warna:** Batu abu pucat dalam 2–3 tone, kayu hampir hitam, rumput hijau pudar, pohon berbunga merah muda sebagai aksen.
    - **Detail:** Dinding menara berupa kisi balok kayu timbul tegak dan datar, atap bertumpuk yang ujungnya melebar, lumut menjuntai menuruni dinding, bambu, jembatan batu lengkung, tonjolan melengkung cokelat seperti akar/tentakel di depan.
    - **Yang dipakai:** Kisi balok timbul sebagai kedalaman dinding, variasi tone batu antarbalok, dan rumput yang menjuntai melewati bibir tebing. Jangan tiru bentuk pagoda dan pohon merah muda.
- **Lower Erisia** *(teras tebing batu tajam + gerbang lengkung & reruntuhan kuno yang dipahat menyatu dengan dinding tebing)*:
  ![[Ref_World_DW_LowerErisia_2026-12-12.webp]]
  - **Deskripsi gambar:**
    - **Komposisi:** Menghadap reruntuhan gerbang simetris, dibingkai dinding batu besar di kiri dan balok batu di kanan.
    - **Bentuk:** Gerbang lengkung besar di tengah fasad dengan deretan lengkung kecil di atasnya. Di depannya berjajar empat patung raksasa berbentuk balok sederhana dengan tangan menyilang di dada, masing-masing di atas alas.
    - **Warna:** Hampir satu warna: batu abu-krem dengan kabut toska, aksen pohon oranye kering dan lumut hijau.
    - **Detail:** Lis bertingkat di tepi atas, relung lengkung kecil, pilar tipis, undakan lebar di depan gerbang yang sebagian pecah.
    - **Yang dipakai:** Fasad simetris dengan patung penjaga untuk pintu masuk penting (mis. Final Island atau kuil), dan lis/relung sebagai kedalaman dinding.

### B. Lampiran Referensi *World // Zero* (Blender Fluffy Trees, Wooden Boardwalks & Warm Lantern Props)
- **Crescent Cove (World 1)** *(pohon kanopi "fluffy" lembut hasil transfer normal bola di Blender + batu tebing low-poly ber-bevel bersih + jalan batu & palet warna segar non-hardcore)*:
  ![[Ref_World_WZ_CrescentCove_2026-12-12.webp]]
  - **Deskripsi gambar:**
    - **Komposisi:** Padang berbukit dengan jalan setapak berkelok dari depan ke tengah; dua batu raksasa melengkung seperti cakar menjadi landmark.
    - **Bentuk:** Bukit membulat halus. Batu besar runcing melengkung, punggungnya tertutup rumput. Pilar cahaya kuning di belakang batu kiri adalah efek sihir.
    - **Warna:** Hijau sangat jenuh, batu abu gelap, jalan krem-merah muda, aksen semak oranye, langit biru cerah.
    - **Vegetasi:** Tajuk pohon dari gumpalan daun membulat dengan gradasi terang di atas dan gelap di bawah; semak bulat di sepanjang jalan.
    - **Yang dipakai:** Jalan berkelok yang menuntun mata ke landmark, dan pengelompokan semak–batu–pohon di tepi jalan. Warna jenuh dan daun kartunnya **tidak berlaku** (standar sekarang realistis).
- **Whispering Town (World 2)** *(jalan papan kayu lebar bertekstur gradasi bersih, bangunan berbingkai kayu dengan jendela kuning-oranye menyala, dan untaian lentera hangat)*:
  ![[Ref_World_WZ_TownProps_2026-12-12.webp]]
  - **Deskripsi gambar:**
    - **Komposisi:** Alun-alun kota malam hari; jalan papan lebar di kanan menuju deretan rumah, api unggun dan kolam di kiri.
    - **Bentuk:** Rumah sempit beratap pelana sangat curam, lantai atas sedikit menjorok. Papan jalan panjang dengan ujung tidak rata dan arah sedikit melenceng.
    - **Warna:** Dinding plester ungu-abu, rangka kayu hampir hitam, genteng merah-oranye, jendela oranye menyala, langit malam biru jenuh.
    - **Detail:** Rangka kayu diagonal dan silang di dinding, genteng individual terlihat di tepi atap, untaian lampu kecil antarbangunan, lentera di tiang, pagar papan bergerigi, fondasi batu, papan lambang bulat bercahaya di gedung tengah.
    - **Yang dipakai:** Jendela hangat + untaian lampu untuk suasana Tavern, rangka kayu timbul, dan ujung papan yang tidak rata. Warna neon dan bentuk kartunnya **tidak berlaku**.

---

## 2. Bedah Teknis di Roblox & Blender 5.3

### A. Bumbu 1 — *Deepwoken*: Variasi Tone Tebing & *Architectural Greebling*
1. **2–3 Variasi Tone Warna pada Blok Tebing (`CliffTerrain`):**
   - Daripada seluruh balok tebing `Slate` memakai satu angka `Color3` yang sama persis (yang membuat sambungan antar-Part hilang menjadi satu gumpalan abu datar), variasikan tiap balok secara tipis sejauh **`±5–12` nilai RGB** di sekitar warna dasar bioma *(AI)*.
   - Hasilnya: faset-faset tebing langsung terbaca berdimensi dari kejauhan dan Drone View tanpa perlu tekstur PBR berat.
2. **Grass-Cap Inset / Overhang (`TopSurface`):**
   - Pelat penutup rumput (`Grass` / `LeafyGrass`, tebal `1–1.5` stud) dibuat sedikit *overhang* (`0.25–0.75` stud) atau mengikuti kontur atas balok tebing sehingga menimbulkan garis bayangan tipis (*contact shadow*) di bawah bibir rumput (lihat *Isle of Vigils*).
3. **Aturan Kedalaman Dinding (*Greebling* Anti-Kardus):**
   - Setiap bidang dinding Fortress, Dock, atau bangunan pulau **wajib memiliki minimal 2 lapis kedalaman fisik (`0.25–0.5` stud)**:
     - **Lapisan Timbul (+`0.25–0.5` stud):** tiang sudut batu/kayu gelap (`Wood`), balok sabuk horizontal antar-lantai, bingkai kusen pintu/jendela, dan penyangga siku (*corbel*) di bawah atap/balkon.
     - **Lapisan Mundur (−`0.4–0.6` stud):** bidang kaca/bukaan jendela dan relung dinding (*alcove*), sehingga muncul bayangan alami pada fasad bangunan.

### B. Bumbu 2 — *World // Zero*: Kit Prop & Vegetasi *Stylized* di Blender 5.3
1. **Pohon Kanopi *Fluffy* & Palem Stylized (*Spherical Normal Transfer*):**
   - **Cara Kerja di Blender 5.3:** Tajuk daun disusun dari gumpalan *low-poly* (`300–900` tris per pohon), lalu dipasang modifier **`Data Transfer` (Face Corner Data → Custom Normals)** yang mengambil arah normal dari objek bola/kapsul pembungkus (*proxy sphere*).
   - **Hasil Visual:** Pencahayaan matahari Roblox menyapu tajuk daun secara mulus seperti ilustrasi anime/Ghibli (lihat pohon di *Crescent Cove*), menghilangkan kesan kotak-kotak kaku tanpa mengorbankan FPS mobile.
2. **Tekstur Palet Gradasi Kecil (`256×256` PNG, *Non-Hardcore*):**
   - Semua prop Blender (batang pohon, daun, papan jalan kayu, tiang lentera, pagar, batu aksen) cukup di-unwrap ke **tekstur atlas palet gradasi `256×256` px** (`Roughness` tinggi `0.85–1.0`, tanpa *normal map* realistis yang berisik).
   - Warna permukaan diberi gradasi halus dari gelap di bawah ke terang di atas (*baked vertical gradient*) agar prop langsung terasa hidup dan kontras manis di atas struktur pulau `Part`/`WedgePart`.
3. **Jalan Papan Kayu (*Boardwalks*) & Lentera Hangat:**
   - **Jalan Papan Kayu:** Modul susunan papan kayu sedikit bervariasi sudut (`±1–3°`) dengan warna cokelat hangat bersih untuk dermaga, jembatan pulau, dan jalur pelabuhan (lihat *Whispering Town*).
   - **Lentera & Jendela Hangat:** Lentera gantung/tiang besi gelap dengan kaca *emissive* (`Neon` lembut atau warna kuning-oranye terang + `PointLight` `RGB(255, 175, 95)`, `Range 14–22`) sebagai penanda visual jalur pemain dan titik aman (Fort, dermaga, pos pulau).

### C. Ide Implementasi Scripting & Performa Mobile
- **Deterministik di `WorldService` / Generator Pulau:** Saat membangun balok tebing pulau dari `MapSeed`, pilih offset warna `±5–12` RGB secara deterministik dari RNG pulau agar warna tebing konsisten di semua sesi dengan seed yang sama *(AI)*.
- **Instancing Mesh Prop Blender:** Gunakan 1 `MeshPart` master per jenis pohon/lentera/jalan papan di `ReplicatedStorage`/`ServerStorage` (dengan `CollisionFidelity = Box` atau `CanCollide = false` pada tajuk daun & lentera kecil, `CastShadow = false` pada prop kecil) agar *draw call* di perangkat mobile tetap sangat ringan.

---

## 3. Kebutuhan Aset Produksi
- **Studio Native (`Part` / `WedgePart`):**
  - Badan pulau 3-lapis ala *Arcane Odyssey* + variasi 2–3 tone `Slate` & *Grass-Cap* overhang ala *Deepwoken*.
  - Cangkang Fortress & bangunan ber-greebling fisik (`+0.25–0.5` stud bingkai kayu/batu timbul, `−0.5` stud jendela mundur).
- **Blender 5.3 Lokal (`.glb` → Open Cloud, Atlas Palet Gradasi `256×256`):**
  - **Kit Vegetasi (`GM-05`, `LB-01`):** 2–3 varian pohon palem pantai *stylized*, 2–3 pohon kanopi *fluffy* (*spherical normals*), 1 pohon hero besar, semak *fluffy*.
  - **Kit Prop & Jalur (`GM-02`, `GM-05`, `LB-01`, `LB-02`):** modul jalan papan kayu (*wooden boardwalk/plank ramp*), tiang lentera hangat & lentera gantung, batu aksen ber-bevel halus, pagar kayu/tali.
- **Native Roblox (Lighting & VFX):**
  - Kontras kabut atmosfer laut biru-kehijauan lembut terhadap titik cahaya lentera/jendela oranye hangat (`PointLight`).

---

## 4. Takeaways for Roblox Pirate Survival
- [x] **Struktur Pulau & Benteng = *Arcane Odyssey* + *Deepwoken*:** Pertahankan pulau `Part`/`WedgePart` 3-lapis + *Grass-Cap* tipis *Arcane Odyssey*, tambahkan variasi 2–3 tone warna tipis pada balok tebing `Slate` dan *architectural greebling* (bingkai kayu/batu timbul + jendela mundur) agar benteng/bangunan tidak rata (di-merge ke [[01_LLM_Rules]], [[Asset_Pipeline]], [[Map_and_Exploration]], [[Ship_and_Fortress]]).
- [x] **Pohon, Prop & Dekorasi = *World // Zero* via Blender 5.3:** Cetak kit pohon palem/kanopi *fluffy* (normal transfer), jalan papan kayu, dan lentera hangat bertekstur gradasi bersih (`256×256`, non-hardcore) di Blender 5.3 lokal untuk menghiasi pulau `Part`/`WedgePart` (di-merge ke [[01_LLM_Rules]], [[Asset_Pipeline]], [[Map_and_Exploration]], [[Design_Backlog]]).
- [ ] *(Ditunda / Nanti Dulu)* Referensi tata kota vertikal Lobby & siluet/palet pulau ekspansi Late-Game Fantasy (*Vesteria* / *Fantastic Frontier*) belum dikunci sekarang dan akan dibahas saat masuk tahap desain konten terkait.
