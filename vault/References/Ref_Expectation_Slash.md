# Reference: Video Ekspektasi User (Tebasan + VFX di Studio)

> **Sumber:** video TikTok @bbstudios4, dikirim user 2026-12-23. Salinan: `Videos/Ref_Expectation_Slash_bbstudios4.mp4` (hanya di PC user).
> **Kata user:** *"ini adalah ekspektasiku ketika masuk ke roblox studio, dari segi vfx dan animasi"*, dipakai sebagai patokan *"apakah sudah bagus seperti video ini?"*, *"tapi bukan berarti semua gerakan mengikuti ini"*.
> **Terkait:** [[Animation_VFX_SFX_Workflow]] 2 & 2.2 | [[Combat_Feel_Rules]] 2 & 4
> **Cara pakai:** patokan **mutu**, bukan gerakan yang ditiru. Jejerkan hasil kita dengan lembar di bawah, lalu isi kartu nilai bagian 3.

## 1. Yang Terlihat
Satu klip ±3,3 dtk yang diulang tiga kali. Badan balok polos abu-abu, tanpa baju, lantai gelap kosong. Jendela yang direkam adalah **Roblox Studio** (tab Home, Avatar, UI, Script, Model, Plugins), bukan Blender.

![[Expect_Slash_Windup_Hit.jpg]]
- **Deskripsi gambar:** 15 bingkai/dtk, detik 3,4–5,3. Kilau kecil di bahu, badan diam, lengan ditarik, badan memutih, bintang besar, badan merendah dengan pedang kuning, busur kuning-hitam raksasa, pose akhir lebar.

![[Expect_Slash_30fps.jpg]]
- **Deskripsi gambar:** 30 bingkai/dtk, detik 4,0–5,27. Baris 1–2 ancang-ancang; baris 3–5 kilat bintang; baris 6 tebasan (busur terbesar muncul di **satu bingkai**, 5,07); baris 7 pose ditahan sementara busur menipis.

![[Expect_Slash_Hold_Recover.jpg]]
- **Deskripsi gambar:** 12 bingkai/dtk, detik 5,17–7,08. Pose akhir lebar ditahan, pedang diputar pulang di depan badan, menghilang jadi serpihan, lalu berdiri santai.

## 2. Waktu yang Terbaca (±0,03 dtk)
| Bagian | Detik di video | Lama | Yang dilakukan |
|---|---|---|---|
| Ancang-ancang | 4,00–4,40 | 0,40 | Lengan ditarik pelan, badan condong |
| Tanda | 4,40–4,85 | 0,45 | Badan memutih → bintang besar 4,50–4,63 → menyusut |
| Merendah | 4,93–5,03 | 0,10 | Pedang muncul, lutut turun, badan sudah mulai berputar |
| **Tebasan** | 5,03–5,20 | **±0,15** | Pedang menyapu hampir satu putaran |
| Pose ditahan | 5,20–5,60 | **0,40** | Kaki lebar, lengan lurus; hanya bergeser sedikit, **tidak beku** |
| Pulang | 5,60–6,20 | 0,60 | Satu gerak mengalir, lalu berdiri |

**Kenapa terasa bagus:**
1. **Kontras tempo:** pelan → sangat cepat → ditahan. Tebasan hanya 4–5 bingkai.
2. **Pose akhir yang jelas:** kaki terbuka lebar, badan rendah, lengan dan pedang satu garis. Terbaca walau efeknya dimatikan.
3. **Busur paling besar di bingkai pertama**, lalu **menipis dan terkikis** ±0,2 dtk, bukan memudar serempak.
4. **Busur punya bagian gelap** (hitam) di samping warna terang, jadi bentuknya tegas.
5. **Efek menyisakan ruang di tengah:** karakter tetap terlihat di bingkai paling ramai.
6. **Sisa kecil hidup paling lama:** serpihan kotak putih, garis abu, retakan gelap di lantai.

**Tidak ditiru:** badan yang merendah (user, 2026-12-23: semua serangan tegak), kilat bintang yang menutup badan untuk serangan biasa (batas kilat [[Combat_Feel_Rules]] 7; pakai untuk jurus saja), pedang yang muncul dan hilang, tangan yang jauh dari badan untuk senjata berat (kita dua tangan).

## 3. Kartu Nilai "Apakah Sudah Sebagus Video Ini?"
Beri 0 (kalah jauh), 1 (mendekati), 2 (setara) per baris, **dari video yang diputar**, bukan dari gambar diam saja. Ada angka 0, atau total animasi < 8 dari 12 = belum dikirim ke user.

| # | Animasi | Yang dilihat |
|---|---|---|
| 1 | Ancang-ancang | Arah serangan sudah tertebak sebelum lepas |
| 2 | Tempo | Pelan → meledak → ditahan; bukan satu kecepatan |
| 3 | Badan ikut | Pinggul → dada → senjata berurutan; kaki mantap di kuda-kuda tegak, tidak meluncur ([[Combat_Feel_Rules]] 2.10) |
| 4 | Pose akhir | Siluetnya jelas dalam 1 bingkai tanpa efek |
| 5 | Pose ditahan | Masih hidup, tidak beku dan tidak goyang |
| 6 | Pulang | Satu gerak mengalir, tanpa putaran atau sentakan |

| # | VFX (jurus; serangan biasa jauh lebih tenang) | Yang dilihat |
|---|---|---|
| 7 | Busur | Langsung besar, lalu terkikis |
| 8 | Bentuk | Ada terang dan gelap; karakter tetap terlihat |
| 9 | Sisa | Serpihan atau bekas yang hidup lebih lama dari cahayanya |

`stage/motion_check.py` mengukur sebagian (lama ayunan, kontras, lama ditahan). **Angka itu hanya saringan:** Boarding Axe `v5` yang ditolak user pun lolos semua angkanya.
