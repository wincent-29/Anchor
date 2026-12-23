# Ref — Cara Memegang Pedang Besar Saat Diam & Jalan

> **Sumber:** ditonton per frame 2026-12-23 atas permintaan user: [Greatsword](https://www.youtube.com/watch?v=wKvkL7GdKGw) & [Colossal, Arcane Odyssey](https://www.youtube.com/watch?v=1wc68nCzOlU), [100 Crimson Nights](https://www.youtube.com/watch?v=FxRUez6s-sA) (4:03–5:12), [Deepwoken](https://www.youtube.com/watch?v=IHeAmZqe2jo).
> **Kata user:** *"idle animation waktu megangnya masi cacat, harusnya jangan disamain axe"*, *"jangan langsung menebak bagusnya gimana, riset game lain"*.
> Lembar frame hanya ada di PC user (`Videos/Frames/`).

## 1. Yang Terlihat
![[Deepwoken_Greatsword_Idle.jpg]]
- **Deskripsi gambar:** karakter kotak Roblox, dua tangan di depan dada, bilah menyilang lewat bahu kanan ke belakang atas.

![[CN_Greatsword_Idle.jpg]]
- **Deskripsi gambar:** 100 Crimson Nights, pedang ditumpangkan di bahu, melintang di belakang kepala, satu tangan di gagang.

![[AO_Colossal_Idle.jpg]] ![[AO_Greatsword_Idle.jpg]]
- **Deskripsi gambar:** Arcane Odyssey. Colossal: pedang di bahu, satu tangan. Greatsword biasa: dua tangan di pinggul kanan, bilah rendah mendatar ke kanan belakang.

## 2. Kesimpulan
| Game | Tangan | Letak bilah |
|---|---|---|
| Deepwoken | 2 | Di bahu kanan, ujung ke belakang atas |
| 100 Crimson Nights, Arcane Odyssey (Colossal) | 1 | Di bahu / belakang leher |
| Arcane Odyssey (Greatsword biasa) | 2 | Rendah di pinggul kanan |

**Tidak ada yang memegang bilah tegak di depan muka.** Beratnya ditopang bahu, bukan lengan. Dipilih: **bahu kanan, dua tangan** (tetap sesuai keputusan "senjata berat = 2 tangan").

## 3. Patokan Lolos (semua wajib ya)
1. Sekali lihat siluetnya beda dari kapak: ujung bilah di **belakang** badan, bukan di depan.
2. Dari kamera pemain, bilah terbaca panjang dan **tidak menutupi kepala, titik bidik, atau badan**.
3. Beratnya masuk akal: bilah lewat **tepat di atas bahu** (celah ≤ 0,4 stud), tidak melayang dan tidak menembus.
4. Kedua tangan di gagang, siku turun (lengan atas ≤ 50° dari badan), tidak ada lengan yang menyilang muka.
5. Kaki selebar bahu, lutut hampir lurus, berat di satu kaki; badan tidak kaku lurus.
6. Bernapas pelan: bilah ikut bahu, bukan bergerak sendiri.
7. Jalan: bilah tetap di bahu. Serangan berangkat dari bahu dan pulang ke bahu lewat jalan terpendek.

8. **Terbaca santai, bukan siaga** (user, 2026-12-23): bilah naik ≤ 25°, siku ≤ 50° dari badan, lutut hampir lurus, berat di satu kaki.
9. Tidak menutupi titik bidik saat diam (`aim_clear.py`).

10. **Dilihat dari atas, bilah lurus ke belakang, sejajar arah punggung** (user, 2026-12-23: *"terlalu menyamping, kalo secara realistis pasti gaenak"*): maks 15° dari lurus, saat diam, jalan, sprint, dan melangkah menyamping. Diukur `pose_check.py` ("arah"), dilihat lewat `pose_views.py` (kolom terakhir = dari atas).

## 4. Hasil `v8` revisi 2 (terpasang)
- Di Play: bilah -3° s/d 4° dari lurus belakang (sprint maks 13°; sebelumnya 47° ke kanan), naik 22°, jarak kedua tangan 0,79–1,07 stud selama semua gerakan & serangan.
- **Kuncinya badan, bukan bilahnya:** dada menyerong 54° ke kanan (bahu kiri maju, kepala tetap ke depan), jadi gagang yang menyilang dada tetap membuat bilah lurus ke belakang.
- **Bahu digeser sedikit dari torso** (ide user, lazim di game Roblox lain; maks 0,4 stud): celah bilah ke bahu 0,34 → 0,17 stud dan lengan tidak masuk ke dada.
- Langkah menyamping & serong memakai klip kaki sendiri (`Legs` di Config senjatanya), karena klip umum memutar dada ke depan dan bilahnya ikut menyamping.
- Sisa: saat sprint tepi bilah masih menyentuh titik bidik; saat diam & jalan bersih.
- **Satu tangan dicoba lalu ditolak user** ("two handed bukan one handed").

## 5. Hasil `v7` (diganti)
- Celah bilah ke bahu 0,32 stud (sebelum tangan kanannya ditaruh kode: 0,84), tangan kiri 0,05 stud dari letaknya di gagang.
- Batas badan kotak: lengan bawah menempel ke dada (≤ 0,26 stud) dan bilah belum benar-benar menyentuh bahu. Ditekan lebih rendah = lengan masuk ke dada atau tangan kiri lepas.
