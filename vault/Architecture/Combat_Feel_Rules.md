# Combat Feel Rules — Aturan Baku Animasi, VFX, & SFX (acuan Elden Ring + Nightreign)

> **Status:** aturan baku sejak 2026-12-22 (permintaan user: ketiganya mengikuti Elden Ring & Nightreign, terutama VFX yang terasa dan menerangi sekitarnya).
> **Wajib dibaca** sebelum membuat animasi, VFX, atau SFX apa pun. File ini = **seperti apa hasilnya**. Cara mengerjakannya: [[Animation_VFX_SFX_Workflow]]. Bila bertentangan, urutannya: Log Gaya user → file ini → bagian lain workflow.
> **Tanda sumber:** `[D]` data game yang diekstrak komunitas · `[R]` pernyataan resmi FromSoftware / Bandai Namco · `[K]` pengamatan komunitas · *(AI)* = usulan kita, belum diuji dan boleh diubah. Daftar sumber: bagian 9.
> **Lihat gambarnya langsung** sebelum membuat: [[Ref_Nightreign_Attacks]] (**setiap animasi & VFX tool**), [[Ref_VFX_13_Layers]] (semua VFX), dan [[Ref_AI_Knight_Combat]] (pukulan, tangkisan, hindaran, AI). Tanda `[V]` = diukur dari video-video itu.
> Yang ditiru adalah **cara kerjanya**. Aset, suara, dan simbol dari game mereka dilarang dipakai.

## 1. Sepuluh Aturan Inti
1. **Satu timeline memicu semuanya.** Hitbox, desiran, efek, jejak bilah, getar kamera, dan izin gerak menempel di timeline animasi yang sama `[D]`. Di kita: `BEAT`.
2. **Animasi jadi dulu**, baru efek dan suara menyusul `[R]`.
3. **Setiap efek yang menyala wajib menerangi sekitarnya** dengan lampu sungguhan, bukan sekadar partikel terang (bagian 3).
4. **Bentuk inti harus tetap terlihat.** Glow yang menutupi bentuknya dianggap gagal `[R]`.
5. **Tidak lebay, tanpa warna primer murni.** Bos boleh lebih besar, tetapi saturasinya justru ditahan `[R]`.
6. **Berat = lama pulih + reaksi korban + dorongan + getar**, bukan jeda kena yang lebih lama `[D]`.
7. **Pose dulu, cahaya kemudian.** Bahaya harus terbaca dari siluet sebelum efeknya menyala.
8. **Suara kena dipilih dari jenis serangan × kekuatan × bahan sasaran**, bukan satu suara per senjata `[D]`.
9. **Kenyamanan main menang atas tampilan.** Api Godrick dikecilkan karena menutupi pandangan dan berat `[R]`.
10. **Makin besar jurusnya, makin lengkap lapisannya.** Pukulan biasa tetap sederhana supaya jurus besar terasa besar.

## 2. Animasi
### 2.1 Waktu serangan
Data asli Elden Ring, serangan ringan pertama satu tangan `[D]`. Dihitung dari awal animasi; 1 frame = 1/30 dtk.

| Senjata | Mulai kena | Lama kena | Boleh menghindar | Boleh jalan | Versi charge mulai kena |
|---|---|---|---|---|---|
| Belati | 0,33 | 0,07 | 0,57 | 0,73 | 0,90 |
| Pedang lurus | 0,43 | 0,10 | 0,80 | 0,97 | 1,17 |
| Pedang lengkung (padanan Cutlass) | 0,47 | 0,10 | 0,73 | 0,93 | 1,17 |
| Pedang besar | 0,50 | 0,10 | 0,97 | 1,40 | 1,33 |
| Pedang raksasa | 0,57 | 0,13 | 1,17 | 1,83 | 1,43 |

**Yang dipelajari:** ancang-ancang hampir sama untuk semua senjata; pembedanya **lama pulih**.

**Patokan game kita *(AI)*:**
| | Ringan (Cutlass) | Sedang | Berat (jangkar, palu) |
|---|---|---|---|
| Ancang-ancang | 0,33–0,47 | 0,50–0,60 | 0,60–0,85 |
| Hitbox aktif | 0,07–0,10 | 0,10–0,13 | 0,10–0,15 |
| Boleh menghindar | 0,55–0,80 | 0,95–1,05 | 1,15–1,50 |
| Dorongan ke korban | 1× | 1,1× | 1,7× |
| Tidak bisa dipatahkan | – | – | dari ±40% ancang-ancang sampai sesaat setelah kena |

- **Kendali kembali bertahap:** serangan berikutnya → menghindar → menangkis → jalan. Sisa ayunan tetap diputar sambil membaur ke pose siaga.
- **Tombol yang ditekan lebih awal diingat**, mulai ±0,07 dtk sebelum kena. Senjata berat mengingat lebih lama supaya tetap terasa responsif.
- **Berhenti membidik sebelum kena:** putaran ke arah sasaran dikunci 0,10–0,23 dtk sebelum hitbox aktif. Inilah yang membuat serangan bisa dihindari.

### 2.2 Jeda kena (*hitstop*)
| Kasus | Lama `[D]` |
|---|---|
| Pukulan utama, **semua berat senjata** | 0,08 dtk |
| Serangan beruntun / dua senjata | 0,03–0,04 dtk |
| Critical (tusukan panjang) | 0; beratnya dari pose yang ditahan + getar kamera |

Slash Dash tetap tanpa jeda di tengah jalan (gaya yang sudah disetujui user).

### 2.3 Reaksi korban
Siapkan klip bertingkat: **tersentak pendek → sedang → panjang → tersungkur → terlempar**. Di Elden Ring, waktu sampai bisa menghindar ±0,3 / 0,8 / 1,2 / 1,8 / 2,8 dtk `[D]`. Musuh kecil naik satu tingkat; bos hanya bereaksi saat keseimbangannya pecah.

### 2.4 Musuh & bos
- **Susunan:** pose pembuka yang siluetnya khas → tahan (boleh lama) → **tanda terakhir** (gerak cepat, bunyi, atau kilau) → tebas → pose akhir yang ditahan.
- **Minimal 0,45 dtk dari tanda terakhir sampai kena *(AI)*.** Analisis Dark Souls 3 menyebut 0,34 dtk; kita tambah untuk ping dan layar sentuh.
- **Hitbox bos ≤ 0,3 dtk** per tebasan *(AI)*, supaya menghindar tepat waktu selalu berhasil.
- **Kesan "keren yang garang" dan selalu berniat membunuh** `[R]`: mata bilah mengarah ke pemain, badan memakai semua anggota geraknya, bos berwibawa bergerak lebih sedikit tapi lebih tegas.

### 2.5 Kerja sama (Nightreign)
- Tiap jurus pamungkas **mengubah siluet atau meninggalkan benda besar** (batu nisan, simbol, benang), jadi kawan paham tanpa UI `[D]`.
- Aksi tim yang besar tidak bisa dipatahkan setelah dimulai; patch resmi bergerak ke arah ini `[R]`.
- Menolong kawan memakai **aksi yang paling sering dilakukan** (memukul) `[R]`. Ini hanya bahan ide untuk revive kita, bukan perubahan desain.

### 2.6 Yang terlihat di Nightreign `[V]`
Acuan: [[Ref_Nightreign_Attacks]] 2. Waktu per senjata ada di tabelnya; angka 2.1 tetap patokan awal kita.
- **Tahan pose, lalu ayun ≤ 0,15 dtk**, juga untuk senjata terberat. Yang membedakan berat adalah lama menahan (belati ±0; halberd & palu 0,3–0,5; kapak raksasa 0,5–1,4), bukan ayunan yang lambat.
- **Senjata berat menancap** 0,2–0,45 dtk sesudah kena, lalu dicabut dengan percikan kedua.
- **Kuda-kuda = tingkat kekuatan:** ringan berdiri, sedang setengah jongkok, charge jongkok lebar.
- **Badan mendahului senjata**, kain/tali mengikuti ±0,1–0,2 dtk terlambat.
- **Penembak:** kilat kecil di ujung senjata ±0,5 dtk sebelum tembakan besar lepas. Cocok dengan batas 0,45 dtk di 2.4.

### 2.7 Berdiri & melangkah sambil memegang tool (wajib, revisi user 2026-12-22)
> **Pose memegang tidak boleh disalin antar senjata, dan tidak boleh ditebak** (user, 2026-12-23: *"harusnya jangan disamain axe"*, *"jangan langsung menebak bagusnya gimana, riset game lain"*). Lihat dulu cara 3+ game memegang senjata yang sama, tulis patokan lolos, baru rancang ([[Animation_VFX_SFX_Workflow]] 2, langkah 0c). Contoh: [[Ref_Greatsword_Carry]].

User menolak versi pertama: *"awkward juga waktu idle megang senjatanya"*, *"waktu jalan sambil megang senjatanya juga jelek bgt"*. Penyebabnya siku terangkat terus dan lengan beku saat kaki berayun.
- **Berdiri = santai, bukan siaga.** Siku turun dekat badan, bahu rileks, kaki sedikit terbuka, dada naik-turun pelan (±1°). Pose siaga hanya muncul saat menyerang.
- **Siku menentukan benar tidaknya genggaman** (revisi user 2026-12-22, tangkapan layar kapak: *"yang ini kenapa masih belum ke fix???"*). Lengan atas maks 60° dari badan saat diam & jalan. Siku setinggi bahu berarti **senjata terpuntir di genggaman**: putar gagangnya, jangan memaksa sikunya.
- **Senjata berat = selalu dua tangan** (keputusan user 2026-12-23: *"senjata berat mulai sekarang harus dicarry 2hand"*): diam, jalan, dan menyerang. Berlaku untuk kapak, greatsword, tombak, dan semua senjata berat berikutnya. Memikul dengan **satu** tangan tidak dipakai lagi.
- **Tangan kiri benar-benar di gagang**, bukan di ujung atau di udara; jarak kedua tangan ±1 stud. Di game dijaga `GripSimulation` untuk semua ukuran avatar.
- **Letak senjata mengikuti beratnya:** belati menggantung di samping paha, simetris; kapak di depan dada, miring ke kanan atas; **pedang besar bersandar di bahu kanan dengan dua tangan**, ujung ke belakang atas ±33°, pelindung tangan di depan bahu; tombak & senapan menyilang rendah di depan perut dengan dua tangan.
- **Setiap tool wajib punya klip jalan sendiri** (`Walk`), seluruh badan: kaki kanan maju bersama tangan kiri, pinggul dan dada berputar berlawanan, badan condong ±13°, senjata ikut bergoyang sedikit **terlambat**. Dilarang menempelkan pose lengan diam di atas jalan bawaan Roblox.
- **Kecepatan klip = kecepatan badan** (kaki tidak meluncur), dan diputar terbalik saat mundur.
- **Menyerang sambil berjalan:** kaki terkunci di kuda-kuda serangan (2.10). Aturan lama "kaki tetap melangkah" **ditolak user**.
- Melompat, berenang, duduk: hanya lengan (`Air`), kaki memakai gerakan bawaan.

### 2.8 Bersih dari cacat (wajib, revisi user 2026-12-22)
Kata user: *"harusnya arah senjatanya juga ikut kerotate"*, *"masih ada yang nembus2 dan banyak anomali"*, *"greatsword cuma 1 jenis doang, gaada followup swing"*. Saat diukur, 23 dari 25 klip memang cacat walau gambarnya sekilas terlihat wajar.
- **Mata bilah selalu di depan ayunan.** Ayunan balik = senjata diputar dulu di genggaman. Kapak hanya tajam di satu sisi: maks 35° dari arah gerak saat tercepat. Punggung atau sisi datar yang memukul = **ditolak**.
- **Tidak ada yang menembus.** Senjata tidak masuk badan, kepala, kaki, atau lengan; lengan tidak masuk badan. Berlaku di **setiap bingkai**, termasuk saat kembali ke pose diam.
- **Setiap senjata jarak dekat punya combo minimal 2 ayunan yang berbeda arah**, dan senjata berat 3 (sapuan, sapuan balik, hantaman penutup). Pukulan terakhir paling lambat, paling sakit, dan tampak paling berat.
- **Awal & akhir serangan = pose diam yang persis sama**, supaya tidak ada lompatan saat klip berganti.
- **Kembali ke pose diam lewat jalan terpendek** (revisi user 2026-12-23: *"masih twirling2 gajelas"*). Senjata tidak boleh berputar di genggaman setelah memukul; dulu kapak berputar 565–779° padahal cukup 170°.
- **Pola pose yang aman:** dada yang berputar, tangan tetap di depan dada. Pommel panjang dilewatkan dengan menegakkan senjata dulu. Tangan kiri senjata berat tetap memegang; hanya tombak yang melepasnya sesaat di puncak tusukan.

### 2.9 Arah badan & kamera (keputusan user 2026-12-23)
- **Senjata jarak dekat (termasuk Cutlass): shiftlock otomatis** selama dipegang; badan menghadap kamera. **Senjata api: hanya selama membidik**; menembak tanpa membidik tetap bisa. Shovel tidak mengunci.

| | PC | HP | Gamepad *(AI)* |
|---|---|---|---|
| Jarak dekat | otomatis | otomatis, geser layar untuk menoleh | otomatis |
| Senjata api | tahan klik kanan | tombol `Aim`, ketuk nyala/mati *(AI)* | tahan `L1` |

- Selama terkunci: kamera di atas bahu kanan, bidikan di tengah layar; membidik juga memajukan kamera *(AI)*. Lepas sendiri saat panel/Map terbuka, duduk, berenang, memanjat, tumbang, atau membawa treasure. PC: tahan `Left Alt` untuk kursor *(AI)*.
- **Bergerak ke samping & serong punya klip kaki sendiri**; dada tetap menghadap bidikan.

### 2.10 Kuda-kuda ditahan selama menyerang, langkah kecil bila bergerak (wajib, keputusan user 2026-12-23)
Berlaku untuk **semua serangan semua tool**, seperti [[Ref_Locked_Leg_Attacks]]. Kata user: *"kakinya juga ikut diam agar tidak aneh"*, *"kasi agak slow dikit aja jalannya ketika menyerang"*.
- **Satu kuda-kuda yang mantap dan TEGAK**, tercapai ≤ 0,15 dtk sejak klik, ditahan sampai pukulan selesai. Pinggul ikut berputar bersama dada. Tanpa kaki bersilang atau lutut memompa. **Lutut tidak boleh menekuk dalam** (revisi user 2026-12-23: *"kakinya menekuk banget kayak konyol, seperti orang yang ingin berak"*). Klip lama jongkok terlalu dalam, jadi ditegakkan kode (`CombatConfig.AttackWalk.Stance`); klip baru dirancang tegak sejak awal.
- **Diam = kaki terkunci penuh. Bergerak = langkah kecil bergantian yang mempertahankan kuda-kuda** (revisi user 2026-12-23: *"daripada di lock mendingan dibuat langkah kecil yang mempertahankan kuda-kuda"*). Telapak menapak diam di tanah, jadi tidak meluncur; kaki tidak bersilang ke arah mana pun. Bukan klip: dihitung `AttackStepSimulation`, jadi berlaku otomatis untuk tool baru. Angka: `CombatConfig.AttackWalk.Steps`.
- **Sedikit langkah, pelan** (revisi user 2026-12-23: *"langkahnya terlalu cepat dan banyak"*, *"kurang lambat"*): ±4 langkah/dtk (dulu 6), laju 24% dari jalan biasa *(AI)* (`AttackWalk.Scale` & `Steps.CycleTime`). Per gerak: `WalkScale`. Patokan: `2 × Along = laju × CycleTime × GroundShare`, supaya telapak tidak meluncur.
- **Kaki bebas lagi 0,15 dtk sesudah `CancelAt`** (`AttackWalk.LegsDelay`, atau `LegsFreeAt` per gerak), supaya combo tidak diselingi langkah: bila pemain masih berjalan, kaki membaur ke langkah dan kecepatannya kembali penuh, sementara badan atas menyelesaikan klip.
- **Isi ulang senapan bukan serangan:** kaki hanya terkunci saat menembak, lalu boleh melangkah selama mengisi *(AI)*.
- **Jurus yang berlari/melompat** boleh menggerakkan kaki selama lari/lompatnya, tetapi mulai dan mendarat di kuda-kuda terkunci.
- Pukulan combo berikutnya mulai dari kuda-kuda akhir pukulan sebelumnya, jadi kaki tidak bolak-balik berdiri.

### 2.11 Jalan & sprint (keputusan user 2026-12-23)
Acuan: [[Ref_Locomotion_and_Attack_Steps]]. Berlaku untuk tangan kosong dan semua tool; klip: `tool_clips.py <Tool>Walk/Sprint`, siklus kaki `GAIT` di `pose_kit.py`.
- **Jalan:** hampir tegak, langkah rendah, pinggul nyaris tidak turun. **Sprint:** condong ±25°, ada saat melayang, paha depan naik, kaki belakang lurus. Dari siluet saja keduanya harus langsung terbeda.
- **Pergelangan menyambung lengan bawah** (user: *"bagian wrist karakter juga kenapa tiba tiba jadi lemes"*). Lengan yang mengayun dibuat dari **sendi** (`arm()`: bahu → siku → tangan), **dilarang** mengatur arah tangan terhadap dunia: pergelangan lalu menanggung seluruh selisihnya. Batas `pose_check.py`: 40° (animasi asli Roblox 0–42°, versi lama kita 77°).
- **Pose diam dagger:** lengan menggantung agak menjauh, siku lembut, bilah meneruskan lengan ke depan-bawah (Nightreign Duchess, Elden Ring, Deepwoken); pergelangan ≤ 40° juga berlaku saat diam. **Mengubah pose diam = jalankan `rejoin.py`**, karena serangan berawal & berakhir di sana.
- **Besaran gerak diukur dari animasi asli Roblox**, bukan ditebak: pinggul naik-turun ±0,2 stud (dulu ±0,05, terlihat melayang), badan miring ke kaki tumpu, siku menyusul bahu, dada mengangguk saat mendarat. Alat: `pro_clips.py` + `pose_curves.py`.
- **Senjata dua tangan turun sesaat setelah kaki mendarat** (`SETTLE`, 1–3,4°) supaya beratnya terasa.
- **Lutut diukur** `pose_check.py`: jalan rata-rata ≤ 62° & terbesar ≤ 105°; sprint ≤ 75° & ≤ 130°; pinggul turun ≤ 0,35 / 0,4 stud.
- **Senjata tetap di tempat bawanya**, sama dengan pose diam (greatsword di bahu, kapak & senapan di depan dada, tombak sejajar pinggang dengan mata tidak menunduk ke tanah, dagger mengayun berlawanan kaki).
- **Kontrol:** tahan `Shift` / `L3` / tombol `Run` di HP; 26 stud/dtk, tanpa stamina *(AI)*; hanya ke depan & serong. Menyerang, membidik, memanggul treasure, berenang, dan tumbang menghentikannya. Angka: `MovementConfig`.

## 3. Cahaya Efek (prioritas user)
> **Revisi user 2026-12-22: *"vfx lightingnya terlalu terang"*.** Efek harus *menerangi*, bukan *menyilaukan*. Patokan terukur: rata-rata terang layar saat jurus **maks ±2× keadaan sebelumnya**, serangan biasa **nyaris tidak berubah**, dan kembali normal ≤ 0,3 dtk.
### 3.1 Cara kerja di Elden Ring
- Lampu adalah **komponen resmi di dalam efek**, sejajar dengan partikelnya. Warna, terang, dan jangkauannya bisa dianimasikan; ada kedip, goyangan posisi, bayangan, dan waktu padam setelah efek selesai `[D]`.
- Kekuatan lampu **dijaga tetap sama** di tempat gelap maupun terang `[R]`, dan lampu dunia **disetel terpisah untuk siang dan malam** `[R]`.
- Penyatuan warna aditif **hampir ditinggalkan** karena detailnya hilang jadi putih. Mereka memakai tembus pandang biasa lalu menaikkan terang warnanya `[R]`.
- Dari jauh, **glow dan lampu dibuang lebih dulu** `[R]`.
- **Terukur di layar `[V]`:** lantai jadi ±2× lebih terang saat serangan menyala, ±3× untuk yang terbesar. Tangkisan: puncak 0,07 dtk, padam 0,20. Bilah yang sedang ditahan hampir tidak menerangi lantai; lonjakannya disimpan untuk saat lepas.
- Nilai lampu jurus aslinya tidak dipublikasikan. **Semua angka lampu di bawah usulan kita *(AI)*.**

### 3.2 Tingkat cahaya *(AI)*
| Tingkat | Dipakai untuk | `Range` (stud) | `Brightness` | Lama hidup |
|---|---|---|---|---|
| **L0** | Debu, asap, air, kain, darah pengganti | tanpa lampu; `LightInfluence` 1 supaya **ikut terkena** cahaya efek lain | – | – |
| **L1** | Percikan logam, tangkisan, pukulan kena | 6 | 0,35 | 0,1 |
| **L2** | Jurus pemain, tembakan flintlock, bilah menyala | 13 | 0,8 | 0,25 |
| **L3** | Meriam, ledakan, serangan besar musuh | 22 | 1,2 | 0,45 |
| **L4** | Bos, jurus pamungkas, Beacon menyala | 45 | 2,5 | 1 |

Batas `Range` di Roblox = 120 (diukur di Studio). `Brightness` tinggi **tidak** memperluas jangkauan.

**Terang datang dari 4 sumber, redupkan semuanya:** lampu, cap cahaya di tanah (`Glow.Transparency` 0,8), partikel (`LightEmission` ≤ 0,35), dan jejak bilah (serangan biasa transparan ≥ 0,8). Angkanya di `VfxConfig`.
**Kilat berdekatan digabung** (`VfxConfig.Merge`): memukul 4 musuh = 1 lampu, bukan 9.
**Kilau/garis `Squash` 2,6 memanjang ±3,6×:** `Size` 1,5 sudah ±5 stud. Jangan lebih besar dari badan.

### 3.3 Bentuk lampu
- **Kurva:** menyala ≤ 0,03 dtk → puncak ±0,05 dtk → padam melengkung (cepat dulu, lalu pelan). **Dilarang padam mendadak**; sisa redup 10–20% ikut hidup selama bara/sisa efek masih ada.
- **Saat menahan (charge):** lampu tumbuh pelan 0 → 40% dari puncak, meredup sekejap ±0,06 dtk, lalu melonjak saat dilepas.
- **Warna:** ±40% lebih pucat dari warna efeknya (perbandingan di contoh obor pustaka `fxr`). Lampu berwarna pekat membuat dunia tampak kotor.
- **Letak:** `PointLight` di Part kecil tak terlihat (dibuang saat padam, lihat [[System_Notes]] 5), sedikit **di atas inti** dan ≥ 1 stud dari permukaan supaya lantai dan dinding ikut terang. Moncong meriam: `SpotLight` searah tembakan.
- **Kedip api:** acak, turun paling jauh ke 70%, bukan berkedip mati-nyala. Listrik boleh sampai 30%, tetap ikut batas bagian 7.
- **`Shadows`:** mati, kecuali L4 dan obor utama.
- **Proyektil menyala membawa lampunya sendiri**, jadi laut, dek, dan tebing yang dilewati ikut terang.

### 3.4 Supaya terasa di siang hari
Main Game sekarang siang terang (`ClockTime` 15,6, `Brightness` 2,6, gaya `Soft`), jadi lampu saja mudah tenggelam. Urutannya *(AI)*:
1. **Kontras:** taruh asap/debu gelap di belakang inti yang terang.
2. **Cap cahaya di permukaan:** satu partikel lembut mendatar (`VelocityPerpendicular`) sewarna lampu di tanah, dek, atau air. Tetap terlihat saat lampunya kalah oleh matahari, dan murah untuk HP.
3. **Pengali siang:** `Brightness` lampu efek × 1,2 saat siang (`DayBrightness`), × 1 saat malam, kabut tebal, dan gua.
4. **Hanya L4:** gelapkan dunia sedikit (`ExposureCompensation` −0,3 sampai −0,5, turun dan naik ≥ 0,25 dtk), jadi efeknya satu-satunya yang terang.

### 3.5 Anggaran *(AI)*
| | PC | HP |
|---|---|---|
| Lampu efek menyala bersamaan | 8 | 4 |
| Partikel per efek L1 / L2 / L3 / L4 | 12 / 40 / 80 / 150 | setengahnya |
| Emitter per efek L1 / L2 / L3 / L4 | 2 / 4 / 6 / 8 | sama |

- Lampu diambil dari **satu kolam bersama**. Kalau penuh, yang tingkatnya terendah lalu terjauh dimatikan dulu. Urutan penting: bahaya musuh → jurus sendiri → jurus kawan → hiasan.
- **Jarak:** L1 hilang > 60 stud, L2 > 120, L3 > 300. Penanda besar (Beacon, meriam di laut) boleh terlihat lebih jauh lewat partikel, tanpa lampu.
- `Bloom` cukup yang sudah ada; efek dilarang mengubah `Threshold` dunia.

## 4. VFX
### 4.1 Lapisan wajib
| Lapisan | Isi | L1 | L2 | L3–L4 |
|---|---|---|---|---|
| **Inti** | Bentuk jelas; pusat gelap atau padat dengan tepi menyala | ✔ | ✔ | ✔ |
| **Badan** | Api, kilat, atau semburan yang memberi volume | | ✔ | ✔ |
| **Serpihan** | Sedikit, kecil, cepat, memanjang searah gerak | ✔ | ✔ | ✔ |
| **Cahaya** | Lampu bagian 3 + cap cahaya di permukaan | ✔ | ✔ | ✔ |
| **Reaksi permukaan** | Air muncrat, pasir terangkat, kayu pecah, batu berdebu | | ✔ | ✔ |
| **Sisa** | Bara, retakan (`DamageMark`), asap, genangan; hidup paling lama | | ringan | ✔ |

### 4.2 Fase
**Kumpul** (partikel terhisap masuk, cahaya tumbuh) → **Tahan** (hening sesaat) → **Lepas** → **Kena** (paling terang, 1–3 frame) → **Sisa** → **Pudar**. Di jurus Glintstone Pebble, 64% durasinya terjadi sebelum proyektil lepas `[D]`: **persiapan yang panjang membuat ledakannya terasa.**

### 4.3 Bahan & warna
- **`LightEmission` 0,2–0,6**, terangnya dinaikkan lewat `Brightness`. Nilai 1 hanya untuk inti kilat ≤ 0,1 dtk dan petir di langit gelap (terbukti juga di Magic Lab: merah jadi pucat).
- **Larut, bukan sekadar memudar:** pakai flipbook yang terkikis atau `Size` mengecil bersama `Transparency`.
- **Satu keluarga efek = satu warna + satu bentuk + satu gerak.** Versi yang lebih kuat **mengembangkan motif yang sama**, seperti Comet Azur dari Glintstone Pebble `[R]`.
- **Palet awal *(AI)*** (tidak ada warna primer murni):

| Keluarga | Inti → tepi | Bentuk & gerak |
|---|---|---|
| Baja & percikan | putih gading → jingga pudar | garis tipis, cepat, jatuh |
| Mesiu & meriam | kuning pucat → jingga → asap cokelat tua | semburan searah, asap menggulung |
| Laut & badai | putih busa → hijau toska kelabu | gelembung lambat, lengkung ombak |
| Petir | putih → emas pucat | zig-zag, patah-patah |
| Kutukan / arwah (late game) | hitam → hijau pucat | menjalar rendah, melilit |
| Beacon & penyembuhan | putih hangat → emas | naik pelan, tenang |

- Warna tier tool (putih, biru, ungu, emas) khusus penanda barang; jangan dipakai sebagai warna bahaya.
- **Ramah anak:** pukulan ke makhluk hidup = percikan, debu, serpihan tulang/kayu. Tanpa darah.

### 4.4 Jejak bilah & getar kamera
- Jejak hanya hidup saat hitbox aktif, mati ≤ 0,15 dtk sesudahnya. Tebasan biasa tipis dan netral; jurus memakai jejak berwarna + lampu L2 yang mengikuti bilah.
- **Getar kamera bukan untuk semua pukulan** `[D]`: belati 0 dari 26 serangan dan pedang lurus 1 dari 28, sedangkan senjata raksasa selalu. Di kita: tebasan biasa tanpa getar; jurus, senjata berat, dan ledakan pakai getar.
- Getar mulai **0,07–0,10 dtk sesudah** hitbox aktif `[D]`, setelah suara dan kilatnya.

### 4.5 Bahaya di area
- Beri tanda lewat **tiga jalur sekaligus**, seperti Night's Tide: api di dunia, cincin di peta, dan warna bar HP berubah `[D]`. Berlaku untuk badai, kabut, dan zona terlarang kita.
- **Tepi area selalu terlihat.** Gambar boleh lebih kecil dari hitbox hanya bila batasnya jelas.
- **Tema laut:** contoh terbaik Maris, dengan gelembung besar turun pelan sebagai peringatan, ombak, dan ubur-ubur `[D]`. Di kita, ubur-ubur atau gelembung bisa sekaligus membawa cahaya *(AI)*.
- **Efek kawan lebih tenang daripada bahaya musuh:** transparansi +0,3 dan lampu turun satu tingkat *(AI)*.

### 4.6 Punya volume, bukan stiker `[V]`
Acuan: [[Ref_VFX_13_Layers]]. Berlaku untuk efek L2 ke atas; L1 tetap sederhana.
- **Uji putar kamera:** efek dilihat dari depan, samping (90°), dan atas. Bila dari samping jadi garis tipis, efeknya gagal.
- **Bentuk inti = benda bervolume** (duri, tiang, cincin, gumpalan). Flipbook datar hanya untuk isian: asap, kilat, percikan.
- **Susun dari lantai ke atas:** cahaya lantai → **bayangan lantai** → debu → bentuk utama → garis tajam → tiang/arah vertikal → serpihan. L2 cukup 4–5 lapisan, L3–L4 7–13 *(AI)*.
- **Bayangan lantai** adalah lapisan sendiri: bercak gelap di bawah gumpalan debu, padam paling akhir.
- **Tumbuh ≤ 0,3 dtk, lalu terkikis** (berlubang, pecah jadi pulau), bukan memudar serempak. Tiap lapisan mulai dan habis di waktu berbeda.
- **Tidak simetris:** panjang duri tidak rata, ada celah. **Tengahnya kosong** supaya karakter tetap terlihat.
- **Satu keluarga warna + satu abu gelap.** Kekayaan datang dari bentuk.

### 4.7 Satu warna, satu arti `[V]`
Acuan: [[Ref_AI_Knight_Combat]] 3. Hasil sebuah aksi terbaca tanpa bar dan tanpa teks.
- **Pukulan masuk muncul di dua tempat:** badan korban **dan** senjata penyerang. Serpihan kotak/ketupat sederhana, bersih ±0,3 dtk.
- **Kilat benturan:** naik ≤ 0,1 dtk, turun ±0,17 dtk, lalu cincin tipis dan serpihan.
- **Warna badan sekejap** menandai status (video: ungu = menghindar, hijau = berhasil). Untuk kita *(AI)*: hanya untuk menghindar dan musuh yang mundur, tipis, ≤ 0,4 dtk. Warnanya tidak boleh sama dengan warna tier.
- **Serangan besar musuh:** garis putih melilit badan selama ancang-ancang, lalu cincin membesar saat dilepas. Ini tanda bahaya yang jelas dan murah.
- **Jangan seterang video siangnya:** di salju, kilatnya menutup badan musuh 2–4 frame. Batas bagian 7 tetap berlaku.
- Merah/darah di video diganti serpihan tulang, kayu, atau debu.

### 4.8 Pola serangan Nightreign `[V]`
Acuan: [[Ref_Nightreign_Attacks]] 3 & 6.
- **Serangan biasa hampir tanpa efek** (percikan kecil di titik kena, jejak tipis). Cahaya besar hanya untuk jurus.
- **Yang akan menyerang menyala dulu:** lengan, retakan di badan, atau bilahnya.
- **Tanah menjawab belakangan:** cincin +0,1 dtk, duri/tiang/batu +0,25–0,35 dtk sesudah hantaman.
- **Cahaya mati duluan, benda tertinggal** ≥ 1 dtk (batu, retakan, bara).
- **Warna berubah selama hidupnya:** putih kecil 1–2 frame → warna utama → versi gelapnya → asap.
- **Jejak bilah jurus** boleh meneteskan bara atau meledak ±0,6 dtk kemudian.
- **Jurus area memberi peringatan bertahap:** tanda jauh → hening → garis/tiang di tempat jatuh → ±0,6 dtk → ledakan.
- **Jangan tiru** putih satu layar (terukur sampai 53% layar); batas bagian 7 menang.

## 5. SFX
> FromSoftware belum pernah menjelaskan cara membuat SFX-nya di sumber yang ditemukan. Yang pasti hanya **sistemnya** (dari data game). Lapisan dan ukuran suara tetap memakai [[Animation_VFX_SFX_Workflow]] 5.

- **Pemicu:** animasi (desiran, langkah), efek (muncul/meledak), dan status dengan **tiga slot: mulai, selama, selesai** `[D]`. Pakai pola tiga slot untuk terbakar, racun, buff, dan aura.
- **Satu suara per ledakan partikel**, bukan per partikel `[D]`.
- **Suara kena dirakit:** `Impact[jenis][kekuatan]` + `Surface[bahan sasaran]` + `Element` bila ada. Menangkis mengganti lapisan bahannya dengan bahan penangkis `[D]`. Bahan awal: kayu, logam, batu, pasir, air, tulang.
- **Benturan logam `[V]`:** 60–85% tenaga di 4–12 kHz, berdenting ±0,3 dtk. **Benturan yang tertahan** (perisai, armor) lebih berat: bagian < 250 Hz 7–18%, pusat nada ±5 kHz. **Pukulan masuk** lebih tipis dan tajam: 1–5%, ±6,5–7 kHz. Pemain harus bisa membedakannya dengan mata tertutup. Tetap lulus cek speaker kecil.
- **Langkah kaki ikut permukaan** `[D]`: kayu dek, pasir, batu, air dangkal.
- **Jurus:** charge naik → hening ±0,06 dtk → lepas → suara yang menempel di proyektil → kena → sisa. Satu warna nada khas per keluarga dari awal sampai akhir.
- **Suara khusus untuk momen langka** (tangkis tepat, keseimbangan musuh pecah, critical): nadanya tidak dipakai suara lain dan **harus jelas**; tanda guard counter Elden Ring dikritik terlalu halus `[K]`.
- **Serangan berbahaya punya tanda suara khas.** Ada pemain yang mengalahkan bos dengan mata tertutup `[K]`: ini ujian yang bagus untuk bos kita.
- **Variasi:** ≥ 3 per suara yang sering terdengar. Acak per lapisan, jadi 4 × 3 × 4 file sudah memberi 48 kombinasi.
- **Peredaman (*ducking*):** `AudioCompressor` dengan `Wire` ke pin `Sidechain`. Hanya L3–L4 dan tanda bahaya yang boleh meredam; turun cepat, pulih ±0,2 dtk *(AI)*. Prioritas: bahaya untukku → hasil pukulanku → bos → kawan tumbang → ayunanku → pemain lain → ambience & musik.
- **Meriam jauh:** nada tinggi dikurangi, ekor lebih panjang, bukan sekadar lebih pelan.
- **Musik:** jelajah dan tempur berjalan bersamaan, hanya volumenya yang bertukar `[D]`. Bos: intro → loop → fase memanas `[D]`.

## 6. Tabel Serempak
Nol = hitbox mulai aktif. Selaraskan ke hitbox lokal; percikan dan suara kena tetap menunggu kabar server.

| Kejadian | Ringan | Berat |
|---|---|---|
| Bidikan dikunci | −0,10 | −0,23 |
| Desiran senjata `[D]` | −0,03 | −0,10 |
| Jejak bilah menyala | 0 | 0 |
| Suara kena, kilat, lampu, jeda kena | saat kena | saat kena |
| Getar kamera `[D]` | – | +0,10 |
| Debu & reaksi permukaan | +0,03 | +0,10 |
| Sisa (bara, asap, retakan) | +0,10 | +0,15 |

Suara boleh telat sedikit, tetapi **jangan pernah mendahului** gambar: manusia menyadari suara yang terlalu cepat mulai ±45 ms, yang terlambat ±125 ms (standar TV, bukan game).

## 7. Batas Keras
- **Kilat:** maks 3 kali per detik bila menutupi ≥ 20% layar; merah pekat lebih ketat lagi (pedoman aksesibilitas Xbox). Tanpa kilat putih satu layar penuh.
- **Bos tidak boleh tertutup efeknya sendiri.** Bos terakhir Shadow of the Erdtree dikeluhkan menyilaukan `[K]`, dan patch 1.14 memperbaiki keterlihatan sebagian efek serangannya `[R]`. Badan dan senjata bos tetap terbaca di setiap frame serangan.
- **Tumpukan pemain:** cek dengan jurus dari 4 pemain sekaligus; jika musuhnya hilang, turunkan efek kawan.

## 8. Pemeriksaan Sebelum Dikirim ke User
> Cara memeriksanya: putaran **"Nilai Sendiri Dulu"** di [[Animation_VFX_SFX_Workflow]] 2.1. Kotak di bawah dicentang dari gambar yang benar-benar dilihat, bukan dari kode.
- [ ] `pose_check.py` **semua klip LULUS**, dan lembar posenya tetap dilihat (angka bisa lulus padahal posenya aneh).
- [ ] Setiap ayunan combo dicek arah mata bilahnya, dan combo diputar utuh dari pukulan pertama sampai terakhir.
- [ ] **Berdiri, jalan, mundur, lompat, dan menyerang sambil jalan** sudah direkam dan dilihat dari belakang & samping (2.7).
- [ ] Terang layar diukur saat serangan biasa dan jurus **kena 4 musuh sekaligus** (bagian 3).
- [ ] Partikel dimatikan: serangannya masih terbaca dan terasa berat.
- [ ] Partikel dimatikan, lampu dinyalakan: lantai, dinding, dan badan di sekitarnya berubah warna.
- [ ] Referensi terkait sudah **dilihat gambarnya** di sesi ini, dan disebutkan ke user.
- [ ] L2 ke atas: tangkapan dari **depan, samping, dan atas**; bentuknya tetap berisi (4.6).
- [ ] Tangkapan layar **siang dan malam**: cahaya terlihat di keduanya.
- [ ] Bentuk inti terlihat di frame paling terang, tidak jadi gumpalan putih.
- [ ] Lampu padam halus; tidak ada lampu tertinggal setelah efek selesai.
- [ ] Urutan kejadian cocok dengan bagian 6 (selisih ≤ 1 frame 30 fps).
- [ ] Batas bagian 3.5 dan 7 terpenuhi; dicoba di kualitas grafis terendah.
- [ ] Didengar dengan mata tertutup: aksi dan bahayanya bisa ditebak.

### Efek yang sudah ada vs aturan ini (dicek dari kode, 2026-12-22)
| Efek | Kekurangan |
|---|---|
| Tembakan & hantaman meriam (`CannonballController`) | Tanpa lampu (harus L3) |
| Pukulan kena (`CombatFeedbackController`) | Semua bahan sama |
| Slash Dash (`SkillRig`) | Tanpa lampu (L2). Gerak dan suaranya sudah disetujui user, **jangan diubah** |
| Beacon (`BeaconEffect`) | Sudah berlampu; kurva dan tingkatnya belum dicocokkan |

Sudah ada: kolam lampu (`Vfx/LightPool`), tingkat L1–L4 & pengali siang (`VfxConfig`), dipakai semua tool batch 1. Belum ada: tabel suara per bahan.

## 9. Sumber & Batas Riset
| Topik | Sumber |
|---|---|
| Cara kerja tim efek (resmi, dibaca langsung) | [CGWORLD vol. 286](https://cgworld.jp/article/202206-cgw286-eldenring03.html) |
| Waktu serangan & jeda kena (sebagian dihitung ulang dari data) | [ER Frame Data Explorer](https://er-frame-data.nyasu.business/) |
| Susunan efek & lampu | [fxr](https://github.com/EvenTorset/fxr), [PointLight](https://fxr-js-docs.evto.cc/classes/PointLight.html), [contoh obor](https://raw.githubusercontent.com/EvenTorset/fxr/main/examples/torch_fire.js) |
| Sistem suara | [Yonder](https://ndahn.github.io/yonder/wwise/events/), [Paramdex AtkParam](https://raw.githubusercontent.com/soulsmods/Paramdex/master/ER/Defs/AtkParam.xml) |
| Gerak musuh (resmi) | [Denfaminicogamer, CEDEC+KYUSHU 2022](https://news.denfaminicogamer.jp/kikakuthetower/221205a) |
| Batas waktu reaksi | [Anatomi serangan Dark Souls 3](https://www.gamedeveloper.com/game-platforms/anatomy-of-an-enemy-attack-in-dark-souls-3) |
| Reaksi korban | [Damage Level](https://eldenring.wiki.gg/wiki/Damage_Level) |
| Nightreign | [Wawancara Ishizaki](https://blog.playstation.com/2025/05/07/elden-ring-nightreign-interview-reimagined-game-design-anchored-by-in-depth-combat/), [Night's Tide](https://eldenring.wiki.gg/wiki/Night%27s_Tide), [Ultimate Art](https://eldenring.wiki.gg/wiki/Nightreign:Ultimate_Art), [Maris](https://eldenring.wiki.gg/wiki/Nightreign:Maris,_Fathom_of_Night), [catatan patch](https://eldenring.wiki.gg/wiki/Nightreign:Patch_Notes) |
| Keterlihatan & kilat | [Patch 1.14](https://en.bandainamcoent.eu/elden-ring/news/elden-ring-patch-notes-version-114), [XAG 118](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/118) |
| Suara vs gambar | [ITU-R BT.1359](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1359-1-199811-I!!PDF-E.pdf) |
| VFX berlapis & AI ksatria `[V]` | [[Ref_VFX_13_Layers]], [[Ref_AI_Knight_Combat]] (video kiriman user) |
| Serangan Nightreign `[V]` | [[Ref_Nightreign_Attacks]] (9 video, daftar di bagian 7-nya) |
| Roblox | [Lampu](https://create.roblox.com/docs/effects/light-sources), [Partikel](https://create.roblox.com/docs/effects/particle-emitters), [Performa](https://create.roblox.com/docs/performance-optimization/improve), [AudioCompressor](https://create.roblox.com/docs/reference/engine/classes/AudioCompressor) |

**Tidak ditemukan sumbernya, jangan dikarang:** nilai lampu jurus asli, waktu serangan bos, bentuk suara tiap jurus, durasi jejak bilah, dan warna/waktu jurus Nightreign. Waktu dan terang di layar dari video permainan sudah dibedah di [[Ref_Nightreign_Attacks]]; angka di sana dibaca dari frame (±0,1 dtk), bukan dari data game. Serangan yang belum ada: tonton videonya dengan cara di bagian 7 catatan itu.
