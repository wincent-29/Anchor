# Reference: Livery — Cat, Motif, & Ornamen Lambung (SKETSA, MENUNGGU PENILAIAN USER, 2026-12-31)

> **Permintaan user (2026-12-31):** lambung kayu terlalu polos; tambah komponen tampilan (warna, motif, ornamen). Murni tampilan, didapat dengan mengoleksi satu set, bukan dibeli. Mulai dari 3 tingkat Bridging.
> **Aturan main:** [[Ship_and_Fortress]] 1.4 | **Daftar:** [[Ship_Components_and_Tools]] 5.2 | **Gaya:** [[World_Art_Rules]] 1.2 | **Set asal:** [[Ref_Ship_Bridging]]

## 1. Isi tiap tingkat *(AI)*
| Livery | Cat | Motif | Ornamen |
| :--- | :--- | :--- | :--- |
| Ironbound | Kayu tua, bawah air hitam ter | Satu pita biru abu | Sabuk besi tegak, paku keling, gelang besi di sudut buritan & linggi haluan, bingkai papan nama |
| Naval Brass | Arang, bawah air tembaga | Pita krem berjendela meriam semu | Lis kuningan ganda, bingkai jendela, tutup linggi haluan, gelang sudut |
| Gilded | Navy | Jendela berbingkai emas | Lis emas ganda, ukiran sulur emas di haluan & buritan, tutup linggi, bingkai jendela kabin (Wavebreaker) |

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
- [ ] Lubang kebocoran tetap jelas di atas cat gelap (Naval Brass, Gilded) dan tidak tertutup ornamen.
- [ ] Segitiga: Gilded +-9.700, Naval Brass +-4.700, Ironbound +-2.900; Gilded perlu diringankan untuk HP.
