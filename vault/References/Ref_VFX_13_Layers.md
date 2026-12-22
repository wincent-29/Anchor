# Reference: VFX 13 Lapisan (Kenapa VFX Terlihat Gepeng)

> **Sumber:** video kiriman user 2026-12-22, TikTok/YouTube `@yorusdevs`, "Why VFX look flat" (32 dtk). Versi panjangnya, "Unreal VFX to Roblox Studio", ada di YouTube dan **belum** dilihat.
> **File:** `Videos/Ref_VFX_13_Layers_yorusdevs.mp4` + lembar frame di `Videos/Frames/VFX13_*.jpg`
> **Terkait:** [[Combat_Feel_Rules]] 4.6 (aturan jadinya) | [[Animation_VFX_SFX_Workflow]] 9.6
> **Wajib dilihat langsung** (gambarnya, bukan hanya catatan ini) sebelum membuat VFX baru.

## 1. Inti Videonya
Percobaan pertama: 34 gambar efek disusun di satu lembar flipbook, lalu diputar di satu kartu datar. Dari depan bagus. Begitu kamera berputar ke samping, efeknya tinggal **garis tipis**: "it's a sticker".

Perbaikannya: efek yang sama dibongkar jadi **13 lapisan terpisah** yang punya volume sendiri dan disusun di ruang 3D. Kamera boleh ke mana saja, efeknya tetap berisi.

![[VFX13_Layers.jpg]]
- **Deskripsi gambar:** 12 potongan, kiri ke kanan. (1) Efek utuh di puncaknya. (2) Lapisan ditarik ke atas satu per satu. (3–4) `Spikes`: mahkota duri es, utuh lalu terkikis dari pangkal. (5–6) `Pillar`: tiang runcing, utuh lalu berlubang. (7–8) `Dust`: cincin gumpalan batu/debu kartun dua warna. (9) `Fragments`: kotak kecil terbang. (10–12) `Light and Shadow`: cahaya di lantai, cincin melebar, lalu tinggal bayangan gelap.

## 2. Lapisannya
Nomor yang tampil di video: 1, 3, 4, 6, 11. Sisanya hanya terlihat saat dibongkar, namanya tidak disebut.

| Lapisan | Bentuk | Warna terukur | Tugasnya |
|---|---|---|---|
| **1 Light and Shadow** | Cakram → dua cincin melebar di lantai, plus **bercak bayangan** di bawah tiap gumpalan debu | cahaya `#609DA9`, bayangan `#1C252F` | Menempelkan efek ke lantai |
| **3 Dust** | Cincin gumpalan bersegi, 2 nada abu (terang di atas, gelap di bawah) | `#BBCBD3` / `#55606B` | Kontras gelap di luar inti terang; hilang belakangan |
| **4 Spikes** | Mahkota duri condong **keluar**, panjang tidak rata, satu sisi lebih besar | inti `#EDFBFE`, badan `#C2DDE3` | Siluet utama |
| **6 Pillar** | Tiang tegak ramping, ujung pecah 3 | `#EFFBFE` | Arah vertikal, terbaca dari jauh |
| **11 Fragments** | Kotak kecil ±60 butir; sebagian naik, sebagian menyebar rendah | putih | Gerak sisa |
| lain (tak bernama) | Cincin bergerigi rapat di lantai, cakar kecil di tengah, garis jarum menyebar, percikan pembuka | putih | Mengisi antara tiang dan duri |

## 3. Waktunya
![[VFX13_Full_Timing.jpg]]
- **Deskripsi gambar:** tiap kotak berjarak 1/15 dtk. Mulai 15,27 titik kecil, 15,40 kilat kecil di lantai, 15,47 duri & tiang, 15,53 penuh. Sesudah itu gambarnya dibekukan pembuatnya, lalu lapisannya dibongkar.

| Detik sejak awal | Kejadian | Luas layar yang berubah |
|---|---|---|
| 0,00 | Garis-garis kecil berkumpul ke tengah | 0,2% |
| 0,10 | Kilat di lantai, mahkota kecil muncul | 17% |
| 0,20 | Duri & tiang melesat, debu mulai | 33% |
| **0,27** | **Bentuk penuh** | 38% |

Umur per lapisan saat diputar sendiri (bisa jadi diperlambat pembuatnya; pakai **perbandingannya**, bukan angkanya):

![[VFX13_Layer_Lifetimes.jpg]]
- **Deskripsi gambar:** kotak per 0,05 dtk untuk Spikes, Pillar, Dust, Fragments.

| Lapisan | Tumbuh | Bertahan | Terkikis |
|---|---|---|---|
| Spikes | 0,10 hampir penuh, lalu merayap sampai 0,30 | ±0,35 | ±0,55, dari **pangkal** ke ujung |
| Pillar | 0,25 dari bawah ke atas | ±0,45 | ±0,45, ujung berserabut lalu berlubang |
| Dust | 0,15 melebar | ±0,40 | ±0,30, pecah jadi pulau-pulau |
| Light | paling awal | melebar | memudar duluan; **bayangannya tertinggal terakhir** |

## 4. Yang Dipelajari
1. **Uji putar kamera.** Efek yang hanya bagus dari depan = gagal.
2. Bentuk utama harus **benda bervolume**, bukan gambar di kartu.
3. Hampir semua warna cuma satu keluarga (putih → toska pucat) + abu gelap. Kekayaannya dari bentuk, bukan warna.
4. Bentuk **tidak simetris**: duri kanan lebih panjang, celah di kiri depan. Terasa alami.
5. Tumbuh sangat cepat (≤ 0,3 dtk), hilang dengan **terkikis**, bukan memudar.
6. Bayangan di lantai adalah lapisan tersendiri, dan murah.
7. Pusatnya **kosong**: lantai di tengah terlihat, jadi karakter tidak tertutup.

## 5. Batas Catatan Ini
- Video tidak memperlihatkan cara teknis membuat lapisannya di Studio. Resep di [[Animation_VFX_SFX_Workflow]] 9.6 adalah usulan kita *(AI)* dan belum diuji.
- Suaranya narasi + musik, jadi tidak ada SFX yang bisa dijadikan acuan.
- Es, warna toska, dan bentuk persisnya tidak ditiru; yang dipakai cara menyusunnya.
