# Ref — Jalan, Sprint, & Langkah Kecil Saat Menyerang

> **Sumber:** dicari & ditonton per frame 2026-12-23 atas permintaan user, tidak diunduh (daftar di bagian 5). Lembar frame hanya ada di PC user (`Videos/Frames/`).
> **Kata user:** *"buat animasi jalan custom dan sprinting dan langkah waktu kita melakukan gerakan menyerang ... berupa tiny steps. Buat sebagus2nya"*.
> **Status:** langkah kecil saat menyerang **terpasang**. Jalan & sprint baru: pendekatannya **menunggu persetujuan user**, belum ada klip atau kode.
> **Terkait:** [[Combat_Feel_Rules]] 2.7 & 2.10 | [[Ref_Locked_Leg_Attacks]] | [[Ref_Greatsword_Carry]] | [[Animation_VFX_SFX_Workflow]] 2

Waktu di bawah dibaca dari lembar frame, jadi ketelitiannya ±0,05–0,1 dtk.

## 1. Yang Terlihat
![[ER_Heavy_2H_Walk.jpg]]
- **Deskripsi gambar:** Elden Ring, greatsword dua tangan di bahu, dari samping, tiap 0,12 dtk. Badan hampir tegak, langkah panjang, lutut belakang menekuk. Pedang tetap di bahu. Satu langkah ±0,6 dtk.

![[ER_Heavy_2H_Run_Sprint.jpg]]
- **Deskripsi gambar:** dua baris pertama lari, dua baris berikutnya sprint dari samping, dua terakhir sprint dari belakang. Sprint lebih condong dan rentang kakinya lebih lebar; ada saat kedua kaki di udara. Pedang tidak pindah dari bahu.

![[R15_Arczi_Walk_Sprint.jpg]]
- **Deskripsi gambar:** karakter **R15 Roblox**. Baris 1 jalan dari belakang: bahu dan pinggul berputar berlawanan, lengan menjauh dari badan. Baris 2, 3, 5 sprint: badan condong jauh, paha depan naik tinggi, kaki belakang terentang lurus, siku menekuk. Baris 4 mulai sprint: **badan condong duluan**, kaki menyusul.

![[ER_Axe_2H_Attack_Steps.jpg]]
- **Deskripsi gambar:** Elden Ring, kapak dua tangan, tiap 0,1 dtk. Kaki mendekat saat ancang-ancang (906,1–906,3), **satu langkah lebar mendarat bersamaan dengan pukulan** (906,4), diam (906,5–906,7), lalu kaki ditarik pulang (907,0–907,3). Di pukulan kedua, kaki belakang maju melewati kaki depan (909,1–909,6).

![[R6_Joggor_Greataxe_Steps.jpg]]
- **Deskripsi gambar:** animator Roblox (joggor), senjata raksasa, R6, tiap 0,12 dtk. Kaki berganti pijakan **di sela** ayunan; saat senjata menghantam, kaki diam dan lebar.

![[GoT_Run_Sprint_Attack_Steps.jpg]]
- **Deskripsi gambar:** Ghost of Tsushima, pedang terhunus. Sprint sangat condong, pedang tertinggal rendah di belakang badan. Tiga baris terakhir: tebasan beruntun, tiap tebasan disertai satu langkah pendek.

![[AO_Packs_Walk_Run.jpg]]
- **Deskripsi gambar:** Arcane Odyssey, tiga gaya berjalan dan berlari dari depan. Bedanya terutama di badan atas dan lebar kaki; siluetnya langsung dikenali dari jauh.

## 2. Kesimpulan
| | Jalan | Sprint | Menyerang |
|---|---|---|---|
| Badan | Hampir tegak | Condong jelas, condong duluan sebelum kaki | Rendah, kuda-kuda lebar |
| Kaki | Selalu ada yang menapak | Ada saat melayang; paha depan tinggi, kaki belakang lurus | **Satu langkah per ayunan**, mendarat saat kena |
| Senjata berat | Di bahu | Tetap di bahu | – |
| Senjata ringan | Rendah di samping | Tertinggal rendah di belakang | – |

- **Langkah serangan bukan langkah jalan.** Kaki bergerak saat ancang-ancang dan di sela ayunan, lalu diam saat senjata menghantam. Itu sebabnya terlihat bertenaga, bukan seperti orang berlari sambil memutar badan.

## 3. Langkah Kecil Saat Menyerang (terpasang 2026-12-23, menunggu penilaian user)
- **Maksud user:** hanya untuk menyerang **sambil bergerak**. Kaki yang tadinya beku dan meluncur diganti langkah kecil yang mempertahankan kuda-kuda. Menyerang sambil diam tidak berubah (kaki terkunci). Usulan agen "satu langkah per ayunan saat diam" **ditolak user**.
- **Hasil:** ±6 langkah pendek/dtk (1,4 stud), laju 55%, semua arah, semua tool. Aturannya: [[Combat_Feel_Rules]] 2.10.

## 4. Patokan Lolos (semua wajib ya)
1. Dari kamera pemain, jalan, sprint, dan langkah serangan **langsung bisa dibedakan** dari siluetnya.
2. Telapak yang menapak tidak meluncur > 0,3 stud (jalan) dan > 0,5 stud (sprint), diukur di semua bingkai.
3. Jalan: pinggul turun saat menapak dan naik saat kaki berpapasan; bahu berlawanan dengan pinggul.
4. Sprint: badan condong ±20–25°, ada saat melayang, kepala tetap menatap depan.
5. Senjata tetap di tempat bawanya, bergoyang sedikit terlambat, tidak menembus apa pun di boneka **dan** avatar user.
6. Menyerang sambil bergerak: kuda-kuda tetap lebar, tidak ada kaki bersilang, lutut tidak menyentak > 40° per bingkai, **dan tidak menekuk dalam** (rata-rata ≤ 60°; badan tidak terlihat jongkok).
7. Mulai, berhenti, dan jalan ↔ sprint membaur ≤ 0,2 dtk tanpa sentakan.
8. Combo tetap tersambung seperti sekarang; waktu dan damage tidak berubah.

## 5. Sumber
| Video | Dipakai untuk |
|---|---|
| Elden Ring: [Heavy](https://www.youtube.com/watch?v=UBxqHGD4NGY) & [Light Weapon Movements](https://www.youtube.com/watch?v=aRRBR4JKEBA) | Jalan, lari, sprint per berat senjata; daftar detik di deskripsinya |
| Elden Ring: [Axe Attacks](https://www.youtube.com/watch?v=GxKXHkTH7ZU), [Greatsword Attacks](https://www.youtube.com/watch?v=V6O_sMDWxDQ) | Langkah serangan (Axe dibedah; Greatsword baru sekilas) |
| [Ghost of Tsushima](https://www.youtube.com/watch?v=x349AuiCrCA) | Sprint & langkah tebasan pedang |
| Roblox: [Movement System, Arczi](https://www.youtube.com/watch?v=Z4DXHUX37aA) | Jalan & sprint R15 (acuan utama bentuk R15) |
| Roblox: [Weapon Animations, joggor](https://www.youtube.com/watch?v=soA4M7Xx4LA) | Langkah di sela ayunan senjata berat |
| Roblox: [Arcane Odyssey, semua pack](https://www.youtube.com/watch?v=6GR8G8uV11o), [Fighter Pack](https://www.youtube.com/watch?v=zAvS-U6fz_g) | Gaya jalan yang berbeda (Fighter baru sekilas) |
| Roblox: [Deepwoken](https://www.youtube.com/watch?v=zmKZXBS4AWc), [100 Crimson Nights](https://www.youtube.com/watch?v=FxRUez6s-sA), [Greatsword Knight R15](https://www.youtube.com/watch?v=0wfUYRKAWNk), [RPG Pack R15](https://www.youtube.com/watch?v=GUCNJ5P5bqY) | Ditonton sekilas; karakternya terlalu kecil, gelap, atau kakinya terpotong untuk diukur |

## 6. Animasi Asli Roblox & Video Saran (2026-12-23)
- **Video kiriman user:** `Luxite7_Claude_R15_Animation.mp4` (TikTok, 94 dtk, hanya di PC user). Orang berbicara ke kamera menjawab "cara terbaik membuat animasi R6/R15 dengan Claude"; **tidak ada contoh gerak**. Suaranya ditranskrip alat bawaan Windows yang hasilnya kasar, jadi intinya saja: ikuti **12 prinsip animasi**, dan pakai **paket animasi yang sudah jadi sebagai acuan yang dibongkar** (bagaimana tiap bagian badan bergerak terhadap yang lain).
- **Dipraktikkan:** 14 klip jalan/lari resmi Roblox dibaca dari Studio dan diukur per bingkai.

| | Resmi Roblox | Kita dulu | Kita sekarang |
|---|---|---|---|
| Pergelangan saat jalan | 0–29° | 62–77° | 0–9° (dagger ±31°) |
| Pinggul naik-turun saat jalan | 0,11–0,66 stud | 0,08 | 0,38 |
| Siku saat jalan | 1–82°, beda tiap gaya | 35–78° | 12–52° |
| Lutut terbesar saat jalan | 0–120° (Pirate lurus terus) | 87° | 104° |
