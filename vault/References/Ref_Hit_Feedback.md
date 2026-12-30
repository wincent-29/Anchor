# Reference: Hit Feedback (rasa saat pukulan masuk & saat terluka)

> **Sumber:** video & tulisan di tabel bawah (ditonton per bingkai tanpa suara, jadi **suara game lain belum diriset**)  
> **Tanggal:** `2026-12-30`  
> **Terkait:** [[Combat_Feel_Rules]] 2.2 & 4 · [[Ref_Roblox_Fast_Melee]] · [[Ref_AI_Knight_Combat]]

## 1. Yang Terlihat di Game Lain
| Game | Saat musuh kena | Saat pemain kena | Bagian video |
| :--- | :--- | :--- | :--- |
| [The Forge](https://www.youtube.com/watch?v=kQ1xDGBplJI) | Seluruh badan musuh merah-jingga ±0,15 dtk, bintang percikan emas, angka kecil, tanpa jeda yang terlihat | Efek & angka lebih besar, badan merah | 5:28–5:29 |
| [Sea of Thieves](https://www.youtube.com/watch?v=eAA_h45o3eM) | Skeleton tanaman merontokkan **daun** + kepulan debu (bahan musuh yang bicara) | Sebagian **tepi layar** merah-jingga ±0,6 dtk | 0:07–0:09, 0:37–0:42 |
| [Monster Hunter World](https://www.youtube.com/watch?v=1BBx0bcXvs0) | Kilat besar, kabur zoom, pedang tertahan di badan | - | 0:09–0:10 |
| [Hades 2](https://www.youtube.com/watch?v=xQCr68IRq14) | Musuh besar bergaris tepi kuning (dugaan: berzirah) | - | 6:35–6:37 |
| [Arcane Odyssey](https://www.youtube.com/watch?v=QZUrF8ORnxY) | Angka & badan merah | - | 2:00 |

Tulisan: [Sakurai](https://sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/) (jeda naik mengikuti damage tapi dibatasi; korban bergetar kiri-kanan; dikecilkan saat bertarung ramai), [N-hance](https://nhancestudio.com/articles/hit-flash-and-hit-reactions) (musuh besar jangan tersentak tiap pukulan), [MH Rise Sunbreak](https://www.dexerto.com/guides/how-to-reduce-particle-effects-monster-hunter-rise-sunbreak-switch-pc-1812732/) (efek pukulan pemain lain punya setelan redup sendiri).

## 2. Keputusan User (2026-12-30): Pendekatan D "Campuran"
Pukulan biasa ringan tanpa jeda; pukulan terakhir, skill, dan kill diberi jeda & getar.
- **Kilat badan sama untuk semua musuh** (putih-jingga). Yang dibedakan per jenis hanya **serpihan & suara**: Skeleton = tulang, Drowned = air + rumput laut, Pirate = kain + debu, berzirah = tambah percik & denting.
- **Merah hanya untuk pihak kita:** pemain (tepi layar dari arah serangan + suara + getar), kru AI & guard (kilat merah + bar berdenyut).
- Pukulan kawan lebih redup & pelan, tanpa angka dan getar.

## 3. Pemakaian
Kode & angka: [[System_Notes]] "Hit feedback", `Config/HitFeedbackConfig`. Baru Cutlass & Slash Dash; senjata lain menyusul setelah user menilai.
