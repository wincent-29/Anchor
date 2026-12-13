# Reference: Hutan Berkabut Bertekstur & HUD Survival (Game Roblox Survival)

> **Sumber:** 4 screenshot game Roblox survival kiriman user (nama game belum diketahui — lihat [[Inbox]]) · **Tanggal:** `2026-12-12` · **Status:** `Aktif`
> **Terkait:** [[World_Art_Rules]] · [[Map_and_Exploration]] (2.2) · [[Systems_and_UX]] (1, Hotbar & Bag)

## Ringkasan untuk AI (baca bagian ini saja kecuali butuh detail)
- **Gaya dunia:** siluet geometri sederhana/blocky (batang pohon raksasa, tajuk kotak, pelat batu ber-bevel) **dibalut tekstur resolusi tinggi** (lumut, batu tulis, kulit kayu berserat) + kabut tebal berlapis → kesan realistis & megah tanpa poly tinggi.
- **Suasana:** gelap-lembap, hijau lumut & biru-abu kabut — **bukan** untuk Lobby tropis cerah; cocok untuk pulau berbahaya / Layer luar.
- **HUD survival:** 4 tombol menu bulat di kiri tengah, HP + Hunger kiri bawah, hotbar 4 slot bawah tengah (angka slot + jumlah stack + kapasitas Bag `0/10`), prompt `Z Open Bag` kanan bawah, banner `Day 2` atas tengah.
- **Takeaways (poin dunia `[x]` sudah di-merge ke [[World_Art_Rules]] 2026-12-13; HUD belum):**
  - [x] Kunci realisme = **kepadatan tekstur, bukan jumlah tris**: modul pulau/tebing Blender boleh bentuk faset sederhana asal tekstur PBR tajam & ber-tiling rapi (selaras anggaran tris [[Asset_Pipeline]] D). *(AI)*
  - [x] Kabut berlapis (`Atmosphere.Density/Haze` + warna kabut per bioma) untuk skala & kedalaman; dipakai pada Exploration Fog Layer luar ([[Map_and_Exploration]] 3). *(AI)*
  - [x] Varian bioma "hutan berkabut" untuk pulau Tipe 2–3 berbahaya (tetap Pirate Murni: hutan lebat + reruntuhan benteng batu). *(AI)*
  - [ ] Layout HUD Main Game: HP kiri bawah, hotbar tengah bawah dengan nomor slot + stack + kapasitas Bag, prompt buka Bag di kanan bawah; ukuran disesuaikan mobile & tema Style C. *(AI)*

## Detail Gambar
![[Ref_World_MoodyForest_01_StoneWall_2026-12-12.jpg]]
![[Ref_World_MoodyForest_02_GiantTrees_2026-12-12.jpg]]
![[Ref_World_MoodyForest_03_StoneSlab_2026-12-12.jpg]]
![[Ref_World_MoodyForest_04_BarkTrunk_2026-12-12.jpg]]

- **Deskripsi gambar (gabungan 4 gambar):**
  - **01 Stone Wall:** sudut pandang rendah ke tembok batu raksasa miring + menara batu berjendela lengkung di kiri; bata batu gelap bertekstur tajam, langit/kabut hijau-toska.
  - **02 Giant Trees:** batang pohon gelap sangat besar, tajuk blocky di kejauhan tertutup kabut biru-abu, kabin kayu samar; tanah rumput lumut realistis dengan bayangan tajuk pekat.
  - **03 Stone Slab:** pelat batu tulis datar berlapis dengan tepi ber-bevel tebal di kiri, rumpun rumput, semak dari kubus daun, lapisan kabut antar-pohon.
  - **04 Bark Trunk:** pangkal pohon raksasa dengan tekstur kulit kayu bergaris chevron besar, ramp papan kayu, sumur beratap di kejauhan, jalan pelat batu, rumput lumut.
  - **UI (sama di semua gambar):** tombol bulat kuningan gelap + pita sapuan kuas merah tua (`Journal`, `Settings`, `Quests`, `Emotes`) di kiri tengah; emblem bulan sabit merah + bar `HEALTH` merah & `HUNGER` oranye dengan persen di kiri bawah; hotbar 4 slot bingkai gelap (`Small Bag 0/10`, `Axe`, `Acid Cap x1`, `Morsel x1`) dengan penanda merah vertikal di slot aktif; `Z Open Bag` + label `SMALL BAG` kanan bawah; crosshair oranye kecil di tengah; banner `Day 2` pita merah di atas.
  - **Yang dipakai:** prinsip bentuk sederhana + tekstur padat, kabut berlapis, dan susunan HUD survival. **Tidak dipakai:** palet gelap-gothic untuk UI (UI tetap Style C).
