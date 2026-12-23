# Reference: Kaki Terkunci Saat Menyerang (100 Crimson Nights & Arcane Odyssey)

> **Sumber:** rekaman layar user 2026-12-23 (bagian kedua: 100 Crimson Nights, kapak satu tangan) + [video Arcane Odyssey](https://www.youtube.com/watch?v=ZjpHYq1LxWk) detik 114,7–117,8 dan 133,0–136,1.
> **Kata user:** *"animasi saat menyerang, kakinya juga ikut diam agar tidak aneh dan ngelock kesitu"*, lalu *"dikunci aja, dan kayaknya berlaku untuk semua animasi ketika menyerang habis itu kasi agak slow dikit aja jalannya"*.
> **Terkait:** [[Combat_Feel_Rules]] 2.10 | [[Animation_VFX_SFX_Workflow]] 2.2 | [[System_Notes]] "Berdiri & melangkah dengan tool"

![[Locked_Legs_100CrimsonNights.jpg]]
- **Deskripsi gambar:** 10 bingkai/dtk, detik 19,2–23,8, kamera belakang. Baris 1 berlari biasa. Baris 2 dst. menyerang: kaki kiri di belakang, kaki kanan di depan terbuka ke kanan, dan **kedua telapak tidak berpindah lagi** di semua ayunan berikutnya. Hanya badan atas dan kapak yang bergerak.

## Yang Terbaca
| | 100 Crimson Nights | Arcane Odyssey |
|---|---|---|
| Masuk kuda-kuda | ≤ 0,1 dtk sejak klik | ±0,1–0,2 dtk |
| Bentuk | Lebar, badan menyamping, kaki depan terbuka keluar | Lebar, seluruh badan ikut berputar bersama dada |
| Selama combo | Kuda-kuda yang **sama** ditahan, juga di sela ayunan | Berganti kuda-kuda per ayunan, tanpa langkah jalan |
| Badan | Tetap maju ±secepat lari (diukur dari gerak tanah) | Tidak bisa dipastikan |
| Keluar | Langsung kembali berjalan ±0,1 dtk sesudah selesai | Sama |

## Yang Dipakai
- Kaki memang meluncur di tanah, tetapi tidak terlihat aneh karena posenya **diam dan lebar**. Yang aneh justru kaki berlari sementara badan atas memutar.
- Kapak kita dua tangan dan lebih berat, jadi badan dilambatkan sedikit (`CombatConfig.AttackWalk.Scale`).
- **Tidak ditiru:** badan atas yang hampir tidak bertenaga dan tanpa rendahan pinggul.
