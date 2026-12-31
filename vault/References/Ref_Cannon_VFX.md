# Reference: VFX Meriam per Set (SKETSA, menunggu penilaian user)

> **Permintaan user (2026-12-31):** tiap Cannon harus punya VFX tembakan, plus jejak atau bentuk peluru yang menarik.
> **Status:** sketsa rev 1 *(AI)*, 10 set. Belum ada yang dipasang di game. **Jangan mulai membuatnya sebelum user setuju.**
> **Terkait:** [[Ref_Ship_Sets]] (model & warna, terkunci) | [[Combat_Feel_Rules]] 3-4 (cahaya & lapisan) | [[Ref_VFX_13_Layers]] | [[Ship_Components_and_Tools]] 5.1

## 1. Isi tiap set

| Set | Tembakan (moncong) | Jejak | Bentuk peluru |
| :--- | :--- | :--- | :--- |
| Marlin | Mahkota cipratan air biru-putih | Dua pita air berpilin + tetes | Bola biru berparuh & bersirip |
| Ironshell | Cincin asap tebal + sisik terlempar | Cincin sisik segi enam mengelupas + asap | Bola tempurung segi enam |
| Ramhorn | Dua ikal debu seperti tanduk + cincin kejut | Gelang kejut beruntun + debu | Bola besi bertanduk ikal |
| Reefshark | Rahang bergigi menganga | Deretan sirip membelah dua garis buih | Kepala hiu |
| Sea Eagle | Sepasang sayap bulu membuka | Dua garis ujung sayap + bulu rontok | Elang menukik |
| Lionheart | Surai api berlapis + cincin auman | Panji api merah-emas | Kepala singa mengaum |
| Lantern Maiden | Kelopak cahaya hangat | Garis cahaya + lentera kecil melayang naik | Lentera segi enam |
| Ember Bull | Dua tanduk api + asap arang | Ekor api tiga lapis + asap & bara | Bola arang retak bertanduk |
| Stormcaller | Kilat bercabang + awan badai | Tiga kilat memilin inti | Bola petir dicengkeram cakar tembaga |
| Moontide | Sabit raksasa + bintang | Bayangan sabit mengecil + debu bintang | Bulan sabit memeluk bintang |

![[CannonVFX_1_Tingkat_I.jpg]]
**Deskripsi gambar:** Marlin, Ironshell, Ramhorn. Kiri = moncong saat menembak, tengah = jejak, kanan = peluru; panel kanan = peluru dari dekat.

![[CannonVFX_2_Tingkat_II.jpg]]
**Deskripsi gambar:** Reefshark, Sea Eagle, Lionheart. Susunan sama.

![[CannonVFX_3_Tingkat_III_Fantasi.jpg]]
**Deskripsi gambar:** Lantern Maiden, Ember Bull, Stormcaller, Moontide. Susunan sama, pancaran cahaya lebih kuat.

## 2. Aturan saat dibuat di game *(AI)*
- **Hanya tampilan:** ukuran kena (radius 1,2), kecepatan, & lintasan peluru tidak berubah. Penanda jatuh tetap sama.
- **Tingkat I-II** tetap dasarnya letusan mesiu dengan bentuk khas set; **cahaya kuat** baru di Tingkat III, sihir penuh hanya di Fantasi.
- **Asap di sketsa tampak seperti batu** karena digambar dengan balok 3D; di game memakai partikel asap lembut.
- **Pembagian alat:** peluru = `MeshPart` kecil; moncong = mesh yang membesar <= 0,3 dtk lalu terkikis + `ParticleEmitter`; jejak = `Trail` / `Beam` + partikel. Lampu L3 di moncong, lampu kecil ikut peluru yang menyala.
- **Kapal musuh & sekutu** tetap memakai tembakan biasa, supaya set pemain terasa istimewa dan bahaya musuh mudah dikenali.
- Tembakan bawaan sekarang (`CannonballController`) belum berlampu, jadi ikut dibenahi saat set pertama dibuat.
- **Belum digambar:** efek saat peluru kena.

## 3. Membuat ulang gambar
`code/assets/models/source/`: `cannon_vfx_sketch.py -- <folder render> [set ...]` (Blender), lalu `python cannon_vfx_sheet.py <folder render> <folder hasil>`. Geometri peluru (`b_<set>`) bisa jadi titik awal model final.
