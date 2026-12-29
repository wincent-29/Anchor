# Reference: Memegang, Menembak, & Sebaran Peluru Blunderbuss

> **Sumber:** video YouTube, dilihat bingkai demi bingkai 2026-12-30. Videonya tidak disimpan; lembar bingkainya hanya di PC user (`Videos/Frames/`, tidak di-commit).
> **Terkait Design:** [[Combat_Feel_Rules]] 2.7, 2.14, 3, 4 / [[Ship_Components_and_Tools]] 6 (archetype Long Gun) / [[Ref_Flintlock_Pistol]]
> **Kata user:** *"untuk blunderbuss kasi vfx peluru menyebar"*. Yang diambil cara kerjanya; klip, tekstur, dan suaranya tidak disalin.

## 1. Yang Terlihat
| Sumber | Video | Temuan |
|---|---|---|
| The Wild West (Roblox) | https://www.youtube.com/watch?v=OuvkY-exzfc (3,7–5,4 & 5,6–18 dtk) | **Diam:** dua tangan, menyilang rendah di depan perut, moncong ke kiri atas, siku turun. **Tembak:** laras naik ±20° dalam 1–2 bingkai, kembali rata ±0,3 dtk. **Isi ulang:** senapan miring di depan badan, tangan kiri di moncong, muka terlihat. **Jangan ditiru:** asap putih pekat menutup sasaran > 1,5 dtk |
| Guts & Blackpowder (Roblox) | https://www.youtube.com/watch?v=6lIp3WXjYFw (11–45 dtk) | **Diam:** sama, menyilang di depan dada. **Bidik:** popor di bahu kanan, laras mendatar, tangan kiri jauh di depan, badan sedikit menyerong |
| Animasi penggemar G&B | https://www.youtube.com/watch?v=iJtfqdtYg8A | Isi ulang: senapan ditegakkan, tangan ke moncong. Lengannya sempat menutupi dagu (jangan ditiru) |
| Contoh VFX Unreal Engine 5, "Blunderbuss Shot" & "Shot Pattern" | https://www.youtube.com/watch?v=Ma_Jw3VXzX8 (40,0–40,5 & 67,5–68,5 dtk) | **Patokan sebaran:** kilat 40,10–40,13 → butir jadi garis tipis 40,17, sudah keluar dari asap → menyebar sampai 40,37 → habis 40,43. Di tanah, tiap butir punya kepulan sendiri, tidak serempak |
| Deepwoken | https://www.youtube.com/watch?v=65DAdMPWZVI (84–90 dtk) | Efeknya tertutup sihir pemain, tidak bisa dijadikan acuan |
| Dead Rails (shotgun) | https://www.youtube.com/watch?v=H9IKSoEAFPk (68–84 dtk) | Bekas butir di tembok tersebar tidak rata. Kameranya orang pertama |

**The Forge tidak dipakai:** pencarian tidak menemukan senjata api di game itu.

![[Blunderbuss_UE5_Pellets.jpg]]
**Deskripsi gambar:** 16 bingkai (jarak 1/30 dtk) dari samping. Baris 1: moncong menyala, tanah ikut terang. Baris 2: belasan garis tipis pucat keluar dari gumpalan asap dan melebar. Baris 3–4: garisnya makin jarang lalu habis; asap tertinggal.

![[Blunderbuss_WildWest_Fire.jpg]]
**Deskripsi gambar:** 30 bingkai dari atas bahu. Laras mendatar, lalu terangkat bersama kilat putih, lalu turun lagi; asap putih menutupi boneka sasaran.

![[Blunderbuss_WildWest_Reload.jpg]]
**Deskripsi gambar:** karakter bertopi datar memegang senapan menyilang di depan perut, lalu mengisi dari moncong dengan tangan kiri memakai tongkat.

![[Blunderbuss_GutsBlackpowder_Hold.jpg]]
**Deskripsi gambar:** prajurit bertopi bulu. Atas: senapan menyilang di depan dada. Tengah & bawah: membidik dengan popor di bahu, tangan kiri di bawah laras.

## 2. Patokan Lolos (semua wajib ya)
1. **Diam:** dua tangan, menyilang rendah di depan perut, moncong ke kiri atas, siku turun. Terlihat santai, bukan membidik.
2. **Jalan & sprint:** senapan tetap di tempat bawanya dan tenang; siku kiri & kanan ≤ 60° dari badan, juga saat sprint.
3. **Bidik:** popor di depan bahu kanan, laras lurus ke sasaran, tangan kiri di kayu depan. Langsung terbeda dari Flintlock (satu tangan, lengan lurus).
4. **Tembak:** laras naik ±20° dalam ≤ 2 bingkai, bahu kanan terdorong ke belakang, kembali rata ±0,3 dtk.
5. **Isi ulang:** tangan kiri di moncong, muka tidak tertutup.
6. **Powder Kick:** tegak dari awal sampai akhir. Terbaca "ledakannya mendorong dia mundur", bukan "dia melompat".
7. **Butir terlihat sebagai butir:** bisa dihitung ±10 garis terpisah dari kamera pemain, bukan satu kepulan.
8. **Sebaran = kerucut damage:** butir terluar tepat di tepi kerucut dan berhenti di ujung jangkauannya.
9. Butir berhenti di benda pertama yang disentuhnya, dengan percikan kecil di situ, juga di layar pemain lain.
10. Asap tidak menutupi sasaran: tembus pandang, menipis ≤ 0,6 dtk di garis bidik.
11. Terang layar: tembakan biasa nyaris tidak berubah, jurus ≤ 2×.
