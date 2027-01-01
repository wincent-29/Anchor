# Reference: Lambung Kapal Sea of Thieves (Melengkung, Tidak Kotak)

> **Sumber:** [Brigantine](https://seaofthieves.wiki.gg/wiki/Brigantines) & [Hull](https://seaofthieves.wiki.gg/wiki/Hulls) (Sea of Thieves Wiki; gambar tidak disimpan karena milik orang lain)
> **Tanggal:** `2027-01-01`
> **Terkait Design:** [[Ship_and_Fortress]] 1.3, [[Ref_Ship_Beginner_Hull]]

## 1. Ringkasan Visual (dilihat: Brigantine samping & depan, lambung Admiral & Bilge Rat)
- **Samping:** garis geladak melengkung seperti pisang (*sheer*): rendah di tengah, naik jelas di haluan, naik lagi di buritan. Semua lis & papan ikut lengkung itu, tidak ada yang lurus mendatar.
- **Depan:** perut bulat; paling lebar di sekitar garis air, lalu menyempit lagi ke pagar (*tumblehome*).
- **Haluan:** linggi condong & melengkung, badan mengembang penuh sebelum menutup.
- **Buritan:** sudut-sudutnya membulat, papan belakang menyempit ke bawah.
- **Tidak ditiru:** ornamen & proporsi kartunnya.

## 2. Diterapkan di Tradewind & Sovereign (`source/lowerdeck_ship_shape.py`)
- `PROF` = penampang (perut + tumblehome), `main` = garis geladak, `CORNER` = pembulatan buritan, `lean` = condong haluan & buritan.
- Ruang dek bawah memakai kulit yang sama dari dalam (`inner`), dengan rusuk melengkung sebagai penegas bentuk.
- Kolisi disusun per ruas panjang × beberapa tingkat tinggi, bukan satu kotak.

## 3. Takeaways
- [ ] Kapal awal & Wavebreaker masih memakai lambung lama; samakan hanya bila user meminta.
- [ ] Hull baru: mulai dari lengkung ini, cek dari samping, depan, dan buritan sebelum memberi detail.

## 4. Balkon Galleon (acuan kapal ke-7, user 2027-01-01)
> **Sumber:** [Galleon](https://seaofthieves.wiki.gg/wiki/Galleon), tampak samping (gambar tidak disimpan)
- Kamar kapten tepat di bawah geladak kemudi. Pintu ke balkon ada di **dinding samping** kabin, bukan di tengah buritan.
- Balkon berpagar melingkar dari pintu samping ke belakang buritan, disangga siku kayu melengkung.
- Dinding buritan diisi jendela lebar, meja kapten menghadap ke dalam di depannya.
