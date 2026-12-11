# Reference: Gaya Tematik Ikon & Tombol UI Bajak Laut

> **Sumber:** Screenshot game Roblox bertema pelayaran bajak laut (dikirim user) — `![[Ref_UI_Pirate_Sailing_HUD_2026-12-10.png]]`  
> **Tanggal:** `2026-12-10`  
> **Terkait Design:** [[Systems_and_UX]] / [[Asset_Pipeline]]  
> **Fokus (arahan user):** Hanya **design tematik ikon dan tombol**. Layout HUD, alur quest, dan fitur di screenshot **tidak** dijadikan acuan.  
> **Status:** Inspirasi gaya saja, bukan untuk ditiru. Semua ikon dibuat ulang dengan identitas kita sendiri.

![[Ref_UI_Pirate_Sailing_HUD_2026-12-10.png]]

## 1. Ringkasan Visual
- Ikon berbentuk **objek ilustratif bergaya kartun 3D**, bukan simbol datar: kantong goni berjangkar (Bag), peta harta bergulung (Daily), peti harta merah-emas (Shop).
- Tiap ikon punya **label teks tebal di bawahnya**, ditempel langsung tanpa kotak tombol.
- Ikon sekunder lebih kecil tapi tetap bertema benda bajak laut: buku profil, bendera tengkorak, segel lilin merah, kemudi kapal.
- Bingkai panel (potret, bar HP, koin) memakai **kayu, perkamen, besi, dan aksen emas**.

## 2. Bedah Gaya Ikon & Tombol

### Ikon
| Aspek | Ciri di referensi | Catatan untuk kita |
|---|---|---|
| Bentuk | Objek nyata dunia bajak laut, siluet jelas dan agak "gemuk" | Ikon harus terbaca dari siluet saja di layar HP kecil. |
| Shading | Cel/soft shading dengan highlight terang dan bayangan lembut | Konsisten satu arah cahaya (kiri atas). |
| Outline | Garis gelap tipis-sedang di sekeliling objek | Membuat ikon tetap kontras di atas laut biru terang. |
| Warna | Hangat dan jenuh: cokelat kayu, krem perkamen, merah, emas | Hindari biru/toska di ikon supaya tidak tenggelam di warna laut. |
| Sudut pandang | Sedikit miring 3/4, terasa bervolume | Pilih satu sudut untuk seluruh set ikon. |
| Detail tema | Jangkar di kantong, tanda X di peta, gembok emas di peti | Satu detail khas bajak laut per ikon cukup, jangan ramai. |

### Tombol & Label
- **Tanpa kotak latar:** ikon besar langsung jadi area sentuh. Area sentuh tetap dibuat lebih besar dari gambarnya (hitbox transparan) supaya nyaman di mobile.
- **Label:** font serif tebal, isi krem/putih, **outline cokelat gelap tebal**, sedikit tumpang tindih dengan bagian bawah ikon.
- **Tombol sekunder:** ikon kecil sejajar horizontal, dipisah garis tipis krem dari tombol utama.
- **Bingkai bulat** (potret pemain, potret NPC) memakai kayu tebal dengan paku/baut, gaya porthole kapal.
- **Bar & panel:** papan kayu horizontal dengan ujung besi, isi bar warna jenuh (hijau HP), angka di dalam bar dengan outline.

## 3. Kebutuhan Aset Produksi
- **Figma (UI/2D):**
  - Set ikon utama (± 256×256 px, PNG transparan) dengan aturan gaya di atas.
  - Set ikon sekunder (± 128×128 px).
  - Bingkai bulat kayu (porthole), papan kayu 9-slice untuk bar/panel, potongan perkamen 9-slice.
  - Style guide kecil: palet warna, tebal outline, font label.
- **Native Roblox:** label pakai `TextLabel` + `UIStroke` (outline) agar teks bisa dilokalisasi, jangan di-bake ke gambar. Animasi tekan tombol pakai `TweenService` (scale 1 → 0.9 → 1) dan sedikit miring saat hover.
- **ElevenLabs (SFX):** klik kayu/tutup peti untuk tombol, variasi `PlaybackSpeed` sesuai [[Asset_Pipeline]].

## 4. Takeaways for Roblox Pirate Survival
> Usulan *(AI)*, belum di-merge ke `Design/` sampai user setuju.

- [ ] Gaya ikon resmi game: **objek ilustratif kartun 3D, outline gelap, warna hangat**, satu detail bajak laut per ikon. *(AI)*
- [ ] Tombol utama = ikon besar + label serif tebal ber-outline, tanpa kotak latar; tombol sekunder = ikon kecil sejajar. *(AI)*
- [ ] Material bingkai UI: **kayu, perkamen, besi, emas** (sejalan dengan tema di [[Asset_Pipeline]] dan [[01_LLM_Rules]]). *(AI)*
- [ ] Hindari warna biru/toska dominan di ikon agar kontras dengan laut. *(AI)*
- [ ] Buat ikon versi kita sendiri untuk menu yang kita punya (misal Bag, Daily Quest, Shop, Crew, Hex Map, Ship Components) dengan objek berbeda dari referensi. *(AI)*
