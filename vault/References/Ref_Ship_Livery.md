# Reference: Livery — Cat, Motif, & Ornamen Lambung (SKETSA REV 2, MENUNGGU PENILAIAN USER, 2026-12-31)

> **Permintaan user (2026-12-31):** lambung kayu terlalu polos; tambah komponen tampilan (warna, motif, ornamen). Murni tampilan, didapat dengan mengoleksi satu set, bukan dibeli. Mulai dari 3 tingkat Bridging.
> **Aturan main:** [[Ship_and_Fortress]] 1.4 | **Daftar:** [[Ship_Components_and_Tools]] 5.2 | **Gaya:** [[World_Art_Rules]] 1.2 | **Set asal:** [[Ref_Ship_Bridging]]

## 1. Isi tiap tingkat *(AI)*
| Livery | Cat | Motif | Ornamen |
| :--- | :--- | :--- | :--- |
| Ironbound | Kayu diminyaki, tanpa cat | - | 3 sabuk besi per sisi, 1 gelang di linggi haluan |
| Naval Brass | Kayu | Satu pita krem kusam | 1 lis perunggu tipis, 1 gelang di linggi haluan |
| Gilded | Navy kusam di lambung atas (& kabin), bawahnya kayu gelap | - | 1 lis emas redup, 1 gelang di linggi haluan, bingkai papan nama |

> **Rev 1 ditolak user (2026-12-31): "terlalu mewah".** Bridging wajib sederhana supaya set tematik terlihat lebih keren. **Disimpan untuk set tematik:** cat penuh di seluruh lambung, ukiran, jendela meriam semu, lis ganda, tutup linggi haluan, bingkai jendela kabin. Kode ukiran & jendela rev 1 ada di riwayat git `ship_livery.py` (commit `1fb8300`).

![[LiveryBridging_1_KapalAwal.jpg]]
**Deskripsi gambar:** Empat kolom (kayu polos sekarang, Ironbound, Naval Brass, Gilded) x empat tampak (utuh, samping, haluan, buritan) di kapal awal.

![[LiveryBridging_2_Wavebreaker.jpg]]
**Deskripsi gambar:** Susunan yang sama di Wavebreaker.

## 2. Cara dibuat (berlaku untuk Livery berikutnya)
- **Cat = satu tekstur per Livery** (`Hull_<set>`, 8 baris). `repaint()` memindahkan muka lambung ke baris bawah / pita / atas, sama untuk semua Livery; jadi tiap kapal cukup satu mesh lambung siap cat, dan ganti Livery = ganti tekstur.
- **Ornamen = mesh sendiri per kapal**, memakai tekstur `Set_<set>` yang sudah ada. Tangga tali dihindari, 0 permukaan bertumpuk di keenam versi.
- Serat & sambungan papan tetap terlihat, cat aus tipis di tepi papan. Hindari kayu merah polos (ciri kapal Pirate).
- `code/assets/models/source/`: `ship_livery_tex.py` (tekstur) -> `ship_livery.py` (bangun & render) -> `ship_livery_sheet.py` (lembar).

## 3. Sebelum dipasang
- [ ] Penilaian user atas sketsa.
- [ ] Lubang kebocoran tetap jelas di atas cat navy & pita krem dan tidak tertutup ornamen.
- [x] Ringan: 870-1.350 segitiga per Livery per kapal.
