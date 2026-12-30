# Animation, VFX & SFX Workflow — Cara Membuat Aksi yang Terasa Mantap

> **Status:** dipakai mulai 2026-12-20 (permintaan user), terus diperbaiki lewat **Log Gaya** di bagian 7.
> **Wajib dibaca** sebelum membuat animasi karakter/senjata, VFX serangan, atau SFX apa pun di dunia game.
> **Seperti apa hasil akhirnya (waktu, cahaya, warna, lapisan): [[Combat_Feel_Rules]]**, aturan baku kita. Baca dulu; file ini hanya cara mengerjakannya.
> **Masih tahap coba-coba** (user, 2026-12-20): animasi, VFX, SFX, dan model musuh organik (bukan kapal). Setiap selera baru user wajib masuk Log Gaya (bagian 7), supaya agen berikutnya tidak mulai dari nol atau meminta referensi lagi.
> Terkait: [[Asset_Pipeline]] C | [[Content_Workflow]] | [[Ship_Components_and_Tools]] 6.1 | bedah video sumbernya: [[Ref_Combat_VFX_and_SFX_Videos]] (untuk user)

## 0. Baca Ini Dulu (kesimpulan semua revisi user, 2026-12-23)
> Dibuat dari seluruh Log Gaya (bagian 7) dan changelog atas permintaan user, supaya revisinya tidak berulang. **Setiap sesi animasi mulai dari sini.** Rinciannya ada di bagian yang ditunjuk.

### 0.1 Kenapa revisinya dulu banyak
| Akar masalah | Contoh nyata | Pencegahnya |
|---|---|---|
| **Dinilai dari tempat yang salah:** boneka kotak, gambar kecil, satu sudut | Kaki jongkok, bilah greatsword menyamping, siku setinggi bahu | Avatar asli, besar, 5 sudut termasuk atas, lalu Play dari kamera pemain |
| **"Lulus alat" dianggap "bagus"** | Boarding Axe `v5` lolos semua angka, tetap ditolak | Alat hanya menyaring cacat yang sudah dikenal. Tanya dulu "orang ini terlihat normal?", baru lihat angka |
| **Banyak dikerjakan sekaligus** | 5 tool, `v1`–`v5`: satu salah gaya terulang di semuanya | Satu senjata per putaran |
| **Pose ditebak atau disalin** | Greatsword memakai pegangan kapak | Riset + Patokan Lolos (2, langkah 0c), lalu gambar pose disetujui user |
| **Perbaikan sempit** | Hantaman greatsword dibetulkan, kapak dengan cacat yang sama menunggu ditegur | Satu cacat ditemukan = periksa semua senjata & gerakan lain saat itu juga |
| **Kelemahan ditulis sebagai "keterbatasan"**, atau keputusan lama diganti lewat usulan | Bilah menyamping 47°; usulan satu tangan | Bereskan dulu, baru lapor. Keputusan user yang tercatat tidak diusulkan ulang |

### 0.2 Tiga titik cek user (keputusan user 2026-12-23)
1. **Kartu gerak** (3.1): teks saja, arah dan apa yang harus terbaca.
2. **Gambar pose** (3.2): pose diam + pose kena tiap pukulan. **Belum ada animasi yang dibuat sebelum ini disetujui.**
3. **Hasil jadi di game**, setelah lolos 0.4.

Di antara ketiganya agen bekerja sendiri, tidak bertanya. Bila titik 3 ditolak karena **arah atau pose**, berarti titik 1–2 kurang jelas: perbaiki kartunya, jangan menambal klipnya.

### 0.3 Pasti ditolak user
| Jangan | Yang benar | Penjaga |
|---|---|---|
| Kaki jongkok saat menyerang, **termasuk skill & charge** | Selalu tegak ([[Combat_Feel_Rules]] 2.10) | `pose_check` "tumpu" |
| Kaki berlari, bersilang, atau meluncur saat menyerang | Diam = terkunci; bergerak = langkah kecil & pelan | kode (serangan ber-`Walk`) |
| Pose diam yang siaga, siku terangkat | Santai: siku turun, berat senjata ditopang badan (2.7) | "siku", lalu mata |
| Senjata berat satu tangan | Selalu dua tangan, juga saat santai | "gagang", "lepas" |
| **Badan mengikuti senjata:** torso dimiringkan atau dipuntir supaya tangan sampai, senjata lurus & tertinggal di depan dada | Badan berputar dulu, senjata menyusul melengkung sampai ke **samping pinggul** ([[Combat_Feel_Rules]] 2.13) | "badan tidak memimpin", "torso condong" |
| **Kepala menoleh-noleh** (user 2026-12-29) | Kepala menatap depan ≤ 12°; torso bebas bergerak ([[Combat_Feel_Rules]] 2.13b) | `motion_check` "kepala" |
| Lengan & kaki yang harus menempel di badan | Pangkalnya boleh lepas sampai ±0,5 stud; torso yang dijaga (2.13) | "limb copot" |
| Senjata yang dipikul menyamping | Lurus ke belakang, sejajar punggung | "arah" |
| Hantaman dari atas kepala jatuh miring | Tegak lurus di tengah badan | "hantaman miring" (**daftarkan di `slam`**, `weapons.py`) |
| Punggung atau sisi datar bilah yang memukul | Mata bilah memimpin ayunan (2.8) | "bilah" |
| Senjata berputar-putar sesudah memukul | Pulang lewat jalan terpendek | "pulang" |
| Senjata atau lengan menembus badan | Bersih di setiap bingkai | "tembus" |
| **Pergelangan bergerak sama sekali** (user 2026-12-29) | Tangan lurus dengan lengan bawah, 0° di semua bingkai ([[Combat_Feel_Rules]] 2.7) | "pergelangan": gagal > 1° |
| Combo mengulang arah yang sama | Tiap pukulan beda arah dan menyambung (2.12). Dikecualikan user: Boarding Pike & Dual Dagger | kartu gerak |
| Lengan beku di atas jalan bawaan Roblox | Klip jalan & sprint sendiri per tool (2.11) | mata |
| Cahaya menyilaukan | Maks ±2× terang sekitarnya | ukur terang layar |

**Tidak perlu dikejar:** gerak super mulus atau dramatis. Beda arah + terbaca + tanpa cacat = selesai.

**Contoh patokan pilihan user:** **Cutlass Slash Dash** (tempo: ancang-ancang jelas → hentakan sangat cepat → jeda berat) dan **Captain's Greatsword** terbaru (dipikul santai, combo 3 pukulan, hantaman lurus). Jejerkan hasil baru dengan keduanya. Yang ditiru tempo dan kejelasannya, **bukan posenya**; kakinya tetap ikut aturan tegak.

### 0.4 Syarat sebelum lapor (ada satu "belum" = belum dikirim)
- [ ] `pose_check.py` LULUS di boneka & avatar; tiap baris **LIHAT** sudah dibuka gambarnya.
- [ ] Pose diam & pose kena dilihat di `pose_views.py` (5 sudut termasuk **atas**).
- [ ] Direkam di **Play dengan avatar asli**: diam, jalan, mundur, sprint, combo utuh, menyerang sambil jalan, skill.
- [ ] Tiap kalimat "Harus terbaca" di kartu gerak dijawab **ya** dari gambar.
- [ ] Dijejerkan dengan contoh patokan dan tidak kalah.
- [ ] 3 hal terjelek sudah ditulis **dan dibereskan**. Yang tersisa hanya hal yang memang tidak bisa dinilai agen (suara, HP).
- [ ] Cacat yang ditemukan sudah dicek juga di senjata lain.

### 0.5 Saat user merevisi
1. Bila ada tangkapan layar: periksa **pose persis itu, dari sudut itu**, sebelum yang lain.
2. Cari kenapa lolos, lalu perbaiki **penyaringnya** (alat atau 0.4), bukan hanya klipnya.
3. Periksa cacat yang sama di semua senjata.
4. Catat di Log Gaya (7). Bila berlaku umum, tambahkan baris di 0.3. **Aturan lama yang bertentangan dihapus saat itu juga**, supaya tidak ada dua aturan yang bentrok.

## 1. Prinsip
1. **Animasi dan SFX tidak boleh gagal** (keputusan user): aksi harus sudah enak dilihat dan didengar saat semua partikel dimatikan. **VFX juga wajib terasa dan menerangi sekitarnya** (user, 2026-12-22), tetap dalam batas [[Combat_Feel_Rules]] 3.5 & 7.
2. **Satu sumber waktu.** Semua momen ditulis sekali di `BEAT`. Animasi, VFX, SFX, dan damage memakai angka yang sama.
3. **Agen tidak bisa mendengar, jadi suara diukur, bukan ditebak.** Telinga user adalah penilai terakhir.
4. **Suara = lapisan rekaman, bukan satu suara jadi.** Suara dari rumus (sinus + derau) dilarang untuk aksi: user menilainya terlalu kelihatan buatan.
5. **Kontras membuat kuat:** diam sebelum cepat, pelan sebelum keras, gelap sesudah terang.

## 2. Alur Kerja
| # | Langkah | Hasil | Berhenti? |
|---|---|---|---|
| 0 | **Lihat referensinya langsung** (user, 2026-12-22): buka catatan `Ref_*` terkait, lembar frame di `References/Videos/Frames/`, dan gambarnya. **Tool apa pun:** catatan `Ref_*` senjatanya (belum ada = buat lewat langkah 0c), dan waktu di [[Combat_Feel_Rules]] 2.1 & 2.6 sebagai awal `BEAT`. VFX → [[Ref_VFX_13_Layers]]; pukulan & AI → [[Ref_AI_Knight_Combat]] | Sebutkan ke user: referensi mana, apa yang diambil | — |
| 0b | **Buka video ekspektasi** user: [[Ref_Expectation_Slash]] (patokan mutu, bukan gerakan yang ditiru) | Kartu nilai bagian 3-nya dipakai di langkah 6b | — |
| 0c | **Riset senjata yang sama di game lain** (wajib, user 2026-12-23): game Roblox yang animasinya serius (100 Crimson Nights, Arcane Odyssey, Deepwoken) + game lain bila perlu; **bukan** Dead Rails, Elden Ring, atau Nightreign. Tonton per frame: diam, jalan, serang | `Ref_*` berisi tabel perbandingan + **Patokan Lolos** (contoh: [[Ref_Greatsword_Carry]] 3) | Tidak boleh merancang sebelum patokannya ada |
| 1 | **Interview**, hanya bila ada yang belum jelas (maks 4 pertanyaan): bentuk aksi, keramaian VFX, karakter suara, momen yang paling besar | Brief singkat | Tunggu jawaban bila bertanya |
| 2 | **Kartu gerak** (3.1) dari baris tabel senjata user, lalu **lembar ketukan** (bagian 3) | Kartu gerak + `BEAT` | **Titik cek 1: kartu gerak** |
| 2b | **Gambar pose** (3.2): pose diam + pose kena tiap pukulan, di badan avatar | Satu lembar gambar | **Titik cek 2: pose** |
| 3 | **Animasi di Blender** (2.2): mulai dari satu serangan, tanpa SFX dan VFX jadi | `blend/<Klip>.blend` + video 3 kamera | — |
| 3b | **Nilai sendiri dulu** (2.1) + kartu nilai [[Ref_Expectation_Slash]] 3, ulangi sampai bersih | Video lama vs baru | — |
| 3c | `.blend` tersedia bila user ingin memutar & mengubahnya di Blender | — | Tidak ditunggu |
| 4 | **SFX per lapisan** di ElevenLabs / Creator Store, lalu ukur tiap variasi | `audio/<domain>/raw/` | — |
| 5 | **Campur** lewat resep, ukur, perbaiki sampai semua lulus (bagian 5.4) | `.wav` per momen | — |
| 6 | **Tempel suara ke video**: 2x kecepatan asli + 1x gerak lambat | `animations/previews/<Nama>_v<n>.mp4` | Tidak ditunggu; dikirim bersama hasil jadi |
| 7 | **Catat revisi** di Log Gaya, ulangi langkah yang perlu saja | Baris baru di bagian 7 | — |
| 8 | **Pasang di Roblox** (bagian 6), baru VFX asli dibuat dan dinilai dengan kartu nilai baris 7–9 | Aksi jalan di game, lolos 0.4 | **Titik cek 3: hasil jadi** |

**Satu senjata per putaran, dan satu serangan dibersihkan dulu sampai lolos 0.4 sebelum serangan berikutnya.** Lima tool sekaligus (`v1`–`v5`) membuat satu kesalahan gaya terulang di semua tool. Titik cek user ada tiga (0.2); aturan lama "tiap serangan ditunggu persetujuannya" tidak dipakai lagi.

### 2.1 Putaran "Nilai Sendiri Dulu" (wajib, permintaan user 2026-12-22)
> *"next time setiap kamu test kamu liat dulu ini jelek atau ga baru improve terus menerus"*. Berlaku untuk **semua desain**: animasi, VFX, model, UI, pulau.
1. **Rekam yang dilihat pemain**, dari kamera belakang dan samping: diam, jalan, mundur, lompat, serang diam, serang sambil jalan, jurus kena banyak musuh, siang dan malam. "Kode jalan" dan "0 error" bukan penilaian.
2. **Lihat gambarnya berdampingan dengan referensi**, lalu tulis minimal 3 hal yang paling jelek. Pertanyaannya: siluetnya terbaca? sikunya santai? beratnya terasa? ada yang menembus, meluncur, tersentak, atau menyilaukan?
3. **Perbaiki yang paling jelek, rekam lagi.** Ulangi sampai putaran terakhir tidak menemukan apa-apa lagi.
4. **Lapor ke user:** apa yang tadinya jelek, apa yang sudah diperbaiki, dan apa yang belum bisa dinilai (suara, HP).

5. **Pertanyaan penutup: "kalau dilihat pemain, apakah ini terlihat normal?"** (user, 2026-12-23). Dijawab dari **Play dengan avatar asli dan kamera pemain**, bukan dari Blender saja, lalu dicocokkan dengan Patokan Lolos. Ada satu "tidak" = belum layak produksi, perbaiki lagi.
6. **Lihat avatar asli, BESAR, dari samping** (sejak 2026-12-23): rekam `CFrame` semua bagian di Play, lalu jejerkan klon avatar 6–8 pose per baris di depan kamera. Boneka kotak atau bingkai kecil dari belakang pernah meloloskan pose jongkok. Klon: cocokkan bagian lewat Attribute nomor, bukan urutan `GetDescendants`.

**Alat (cepat, ±1 menit per putaran):**
- **`pose_check.py` dulu, baru mata.** Setiap klip diperiksa di **dua badan**: boneka dan avatar user (`rig_avatar.json`), karena boneka saja pernah meloloskan cacat yang terlihat di game. Mengukur setiap bingkai: putaran liar saat pulang, tangan kiri lepas dari / melewati ujung gagang, senjata/lengan menembus (stud), arah mata bilah terhadap ayunan, siku terangkat & pose goyah saat diam, sendi menyentak, ujung di bawah tanah. Semua klip wajib LULUS sebelum diunggah.
- **Lalu tetap lihat lembar posenya.** Contoh 2026-12-22: tusukan pike LULUS, tetapi tombaknya terangkat tegak karena terdorong keluar dari dada. Tanda `POSE ASALNYA SALAH` dari `tool_clips.py` = pose rancangan harus ditulis ulang, jangan diserahkan ke penyelesai.
- `animations/source/pose_sheet.py <png> <Tool> <yaw> <Klip>:t1,t2,...`: pose dengan model asli, tanpa mengunggah apa pun. Nilai di sini dulu, baru unggah.
- Rekam dengan `video_capture`, lalu susun lembar bingkai dengan `ffmpeg` (`fps=…,tile=…`). Terang layar: rata-rata abu-abu per bingkai (`-pix_fmt gray`).
- Gambar 3D hitam = jendela Studio sedang diminimalkan. Arah serangan ikut kamera, jadi kamera uji ditaruh di belakang badan. Nyalakan `No Cooldown` di panel DEV.

7. **Kapan cukup?** Tujuan user: combo tidak monoton dan gerakannya terbaca ([[Combat_Feel_Rules]] 2.12). Dahulukan arah pukulan, sambungan, dan siluet, lalu cacat. Bila semua itu beres, berhenti; jangan menghabiskan putaran untuk menghaluskan gerak.
8. **Tes siluet:** lihat bingkai ancang-ancang, kena, dan akhir tiap pukulan sebagai boneka polos dari serong depan dan samping. Arah pukulannya harus bisa disebut tanpa melihat nama klip. Ini tambahan, bukan pengganti poin 6 (avatar asli).

### 2.2 Panggung Blender (dipakai mulai 2026-12-23, permintaan user)
> *"aku mau bisa mengakses preview itu juga di dalam blender sebelum di import ke roblox studio"*. Folder: `code/assets/animations/stage/`. Dipakai untuk semua serangan tool batch 1.

| Perintah (dari `code/assets/animations/`) | Hasil |
|---|---|
| `bash stage/run.sh --check <Klip>` | Hanya dua pemeriksa, tanpa gambar. Untuk mencoba 3–4 varian bersamaan |
| `bash stage/run.sh --quick <Klip>` | Lembar 3 kamera + dua pemeriksa, ±15 dtk. Untuk iterasi |
| `bash stage/run.sh <Klip>` | Sama + video `previews/<Klip>_blender.mp4`, ±25 dtk |
| `bash stage/run.sh --export <Klip>` | **Sesudah user mengubah `.blend`**: ekspor + periksa, tanpa membuat ulang |
| `bash stage/run.sh --blend <Klip lama>` | Klip `.json` lama dibuka di Blender |
| `python stage/sketch.py <Klip> <lembar.jpg> PSD 3` | **Lembar pose tanpa Blender**, ±1 dtk, 3 kamera. Pakai ini untuk iterasi, render hanya untuk calon akhir |
| `python stage/chain.py <keluaran.json> <Klip:CancelAt[:FadeIn]> …` | Meniru sambungan combo seperti di game; lihat hasilnya dengan `sketch.py` |
| `blender --background --python stage/relegs.py …` | Hanya mengganti kaki & pinggul klip yang sudah ada; badan atas tetap |

- **Memori (2026-12-23, PC user sempat mati):** satu render membuka 3 Blender (±2 GB RAM + memori kartu grafis). **Maks 1 render sekaligus** di seluruh sesi & agen, lewat antrean yang mengecek RAM bebas ≥ 6 GB, prioritas rendah. Agen paralel hanya aman bila antreannya dipakai bersama.

- **Folder per archetype:** `stage/clips/<Archetype>/<Klip>.py` dan `blend/<Archetype>/<Klip>.blend`. Perintah di atas tetap memakai nama klip saja; foldernya dicari sendiri.
- **Rancangan** = `stage/clips/<Archetype>/<Klip>.py`: pose kunci pinggul, dada, kepala, kaki, senjata **dengan waktu sendiri-sendiri** (pinggul mulai & berhenti duluan, senjata terakhir). Di antaranya memakai kurva Bezier asli Blender, bukan garis lurus per pose.
- **Kaki terkunci** ([[Combat_Feel_Rules]] 2.10, letak kaki siap pakai di `stage/stance.py`): kuda-kuda **tegak** tercapai ≤ 0,15 dtk, lalu diam. **Skill (`Walk = false`) tidak ditegakkan kode**, jadi jongkok di klipnya tampil apa adanya. Kaki yang banyak melangkah terlihat aneh karena badan juga digeser pemain.
- **Limb lepas & badan memimpin** (user 2026-12-24, wajib untuk klip baru; contoh `BoardingAxeSwing1_v8.py`): tulis putaran `HIPS`/`CHEST` dulu, lalu busur senjata dengan `arc(k, [...])` (`stage/arc.py`), jalan pulang dengan `k.glide(f, tangan)`, tutup dengan `k.loose(END, home=END)`. Letak tangan, siku, dan geseran bahu dicari `stage/led.py` tanpa mengubah arah senjata; `ANCHOR` = pose tersulit. Pose diam baru: `HOME = '<Klip Idle>'`. Kuda-kudanya `tall_*` di `stance.py`. Akhir ayunan yang terlalu menunduk (> 28°) mendorong pangkal gagang ke dada atau dagu.
- **Kaki ditulis di dunia**, jadi benar-benar melangkah dan menapak saat badan melaju (`k.travel` = `Motion` di Config, tidak diekspor).
- **Dada mendahului senjata hanya selama ayunan.** Di pose akhir senjata sudah melewati dada (dada ±64°, kapak ±84–90°). Aturan lama "dada ±95°, kapak ±45°" dihapus: itulah yang membuat kapak terlihat kaku.
- **Asisten pose** (`relax.py`) menggeser tangan, siku, dan sudut senjata sesedikit mungkin, **hanya di pose kunci**, jadi kurvanya tetap bisa diubah tangan.
- **Editan user aman:** `run.sh` berhenti bila `.blend` lebih baru dari ekspornya. `FORCE=1` menimpanya; jangan dipakai tanpa bertanya.
- **Nama `_v<n>` selama belum disetujui**, supaya klip yang dipakai game tidak tertimpa.
- **Koleksi `VFX_PREVIEW`** (jejak tebasan) hanya gambaran. VFX sebenarnya tetap native Roblox.
- **Mencoba beberapa angka sekaligus:** salin klip ke nama sementara dan jalankan bersamaan; jangan menebak satu per satu.
- **Klip combo:** `START = ('<klip sebelumnya>', <CancelAt>)` membuat klip mulai dari pose akhir pukulan sebelumnya; `k.keep(f)` menahan senjata di situ selama badan mengumpul tenaga. Pukulan sebelumnya berubah = klip sesudahnya wajib dibuat ulang.
- **Klip yang diulang dari `Idle`** (tombak, dagger): kuda-kuda tercapai ≤ 4 bingkai dan `FadeIn` ±0,12, supaya badan tidak terangkat di sela pukulan.
- **Tombak:** dada menyamping 60–85° dari arah tusukan. Dada menghadap depan = pangkal batang masuk badan.
- **Dua belati** (`DualDagger` saja): kendali kedua lewat `k.left`, `k.flip`, `k.knee`. Arah kedua bilah ditulis dengan `plane(kiri, tengah, kanan)`; kalau tidak, belati berputar ±360° saat pulang. Jarak bahu–tangan ≤ 1,5 stud supaya siku tidak tersentak. `motion_check` baru membaca tangan kanan.
- **Senjata yang dibidik:** klip tembak punya satu pose siap dengan pinggul seperti `Idle` (Blunderbuss: detik 1,2), sumber klip `Aim` (`AIM_AT` di `tool_clips.py`).
- **Hantaman ke tanah:** `GROUND = .4` mengizinkan mata bilah menancap sedalam itu.
- **Lengan R15 setebal 1 stud:** tangan kiri minimal 1 stud di depan dada. Di ayunan mendatar, senjata selalu ±50° dari arah dada; kalau sejajar, lengan kiri pasti masuk badan.
- **Hasil asisten pose dicetak dalam satuan rancangan** (`tangan (…) arah (…)`). Geseran > 0,5 stud = salin angkanya ke rancangan, jangan dibiarkan digeser alat.
- **Jebakan:** lihat ketiga kamera. Siku yang melompat hanya tampak dari kamera pemain. Bidang ayunan dilandaikan supaya busurnya lebar = hantamannya hilang tenaga (sudah dicoba, ditolak).

## 3. Lembar Ketukan
Susunan dasar semua serangan: **Ancang-ancang → Hentakan → Kena → Jeda → Pulih**.

| Bagian | Lama wajar | Yang dirasakan pemain |
|---|---|---|
| Ancang-ancang | 0,2–0,8 dtk | Bersiap; badan bergerak **berlawanan** arah serangan |
| Hentakan | 0,05–0,2 dtk | Secepat mungkin; tubuh memanjang ke arah serangan |
| Kena | 1 frame | Suara paling keras, kilat maks 3–5 frame |
| Jeda kena (*hitstop*) | 0,08 dtk; beruntun 0,03–0,04 | Semua diam, pukulan terasa berat. Sama untuk semua berat senjata ([[Combat_Feel_Rules]] 2.2) |
| Pulih | 0,3–0,6 dtk | Badan lewat sedikit, melambat, baru kembali siaga |

**Contoh jadi: `CutlassLunge` v2** (detik): `ChargeStart 0,20` → `Charged 0,85` → `Release 0,95` → `Hit 1,08` / `Hit2 1,15` / `Hit3 1,22` → `DashEnd 1,32` → `Recover 1,48` → `Rise 1,85` → `End 2,35`. Jarak 28 stud.

**Serangan yang menembus banyak musuh:** tanpa jeda kena di tengah jalan karena memutus lajunya. Beratnya datang dari sabetan beruntun yang makin tinggi nadanya dan makin keras, getar kamera yang makin besar, dan jeda membungkuk di akhir.

Di game, lama menahan ditentukan pemain. Cukup **satu klip utuh**: kode membekukannya di pose `Charged` selama tombol ditahan, lalu melanjutkannya saat dilepas (tidak ada sambungan antar klip yang bisa tersendat).

### 3.1 Kartu Gerak (dikirim ke user sebelum membuat animasi)
> Mulai 2026-12-23. User cukup mengisi tabel senjata ([[Content_Workflow]] 4.5); **agen** yang menyusun kartunya. AI lain (Gemini) tidak dipakai lagi untuk menulis prompt atau sudut sendi (keputusan user).

Kartu berisi gerak dalam kata-kata, **tanpa sudut sendi**. Revisi di sini hanya mengganti satu kalimat; revisi sesudah klip jadi berarti membuat ulang.

| Kolom | Isi |
|---|---|
| Pukulan | 1, 2, 3, atau nama skill |
| Arah | dari mana ke mana |
| Mulai dari | pose akhir pukulan sebelumnya |
| Berakhir di | letak senjata & badan |
| **Harus terbaca** | satu kalimat yang bisa dijawab ya/tidak dari gambar |
| Kena (dtk) | dari [[Combat_Feel_Rules]] 2.1 & 2.6 |

Tulis juga archetype-nya ([[Ship_Components_and_Tools]] 6.3) dan apa yang khas dari senjata ini. Contoh archetype Blade *(AI)*:

| Pukulan | Arah | Mulai dari | Berakhir di | Harus terbaca |
|---|---|---|---|---|
| 1 | kanan → kiri | siaga | pedang di sisi kiri, dada menghadap kiri | "Menebas mendatar ke kiri" |
| 2 | kiri → kanan bawah | akhir pukulan 1 | pedang rendah di kanan, badan agak turun | "Membalik tebasan ke kanan" |
| 3 | bawah → atas | akhir pukulan 2 | pedang tinggi, badan tegak memanjang | "Mengayun ke atas, ini penutupnya" |

Kalimat **Harus terbaca** dipakai lagi sebagai soal lulus/gagal di tes siluet (2.1 nomor 8).

### 3.2 Gambar Pose (titik cek 2, sebelum animasi)
> Keputusan user 2026-12-23. Pose yang salah ketahuan saat masih berupa gambar.

1. Buat **hanya pose kuncinya**: diam, lalu kena tiap pukulan & skill (+ ancang-ancang bila arahnya belum tertebak).
2. Gambar di badan avatar: `python source/pose_views.py <keluaran.png> <piksel> <Klip>@<detik> …`, satu baris per pose, 5 sudut.
3. Nilai sendiri dulu dengan tabel 0.3 dan Patokan Lolos senjatanya; perbaiki sampai bersih.
4. Kirim satu lembar ke user. Di bawah tiap pose tulis kalimat "Harus terbaca"-nya.

## 4. Animasi
- **Kontrak genggaman (semua senjata):** gagang/bilah memanjang ke **-Z** tangan kanan, sisi tajam ke **-Y**. Letak model terhadap tangan = `Grip` di `Config/Moves/<Tool>`; skrip Blender membacanya dari sana. Cek ini **saat modelnya baru jadi**, sebelum animasi: salah hadap di model terlihat seperti animasi yang rusak.
- **Senjata makin cepat sampai titik kena, baru mengerem sesudahnya.** Melambat tepat sebelum kena membuat pukulan terasa lembek.
- **Rig:** R15 bawaan, ukuran & sendi di `code/assets/animations/source/r15.py` (dibaca dari Studio). Sendinya `AnimationConstraint`, bukan `Motor6D`; kode dilarang menyentuh `C0`/`C1`.
- **Tulis pose, bukan sudut tiap sendi.** Tentukan letak pinggul, tangan, arah bilah, dan telapak kaki; IK menghitung sisanya. Hasilnya bisa diubah dengan satu angka.
- **Urutan tenaga:** pinggul → dada → bahu → tangan. Pinggul dan dada berputar **tipis** ke belakang saat mengisi, lalu berbalik (contoh Cutlass: pinggul ±10°, dada ±17°; [[Combat_Feel_Rules]] 2.13b).
- **Kepala tetap menatap sasaran** walau badan berputar.
- **Tangan kosong ikut bekerja:** ikut memegang gagang saat mengisi, terlempar ke belakang saat menebas.
- **Tebasan = busur penuh:** belakang bahu → lewat atas kepala → depan → sisi seberang. Arah bilah ditulis per pose, dan di antara pose tebasan kecepatannya rata supaya tidak tersendat.
- **Animasi diam di tempat;** perpindahan badan dilakukan kode supaya server tetap memegang kendali.
- **Serangan baru: panggung Blender (2.2).** Cara lama di bawah masih dipakai untuk `Idle`, `Walk`, `Air`, dan langkah samping.
- **Cara lama:** tulis pose di `tool_clips.py` (memakai `pose_kit.py`: IK pasti, siku & lutut tidak bisa terbalik, siklus langkah `gait` siap pakai). Satu tool = `IDLE` + serangan; `Idle`, `Walk`, `Air` dibuat otomatis. Pinggul mendahului senjata lewat `LEAD`. **Arah senjata ditulis `cut(arah, tujuan)`**, bukan sudut putar manual, jadi mata bilah selalu menghadap ayunan. `pose_fix.py` lalu mengeluarkan senjata & lengan dari badan di tiap bingkai. Klip lama dari `<tool>_moves.py` dibersihkan dengan `fix_clips.py`. Bentuk senjata baru dibaca otomatis dari `.glb`; daftarkan sisi tajamnya di `weapons.py` (`edge`).
- **Pemeriksaan skrip:** meleset IK ≤ 0,2 stud, telapak tidak tembus tanah > 0,15 stud, tidak ada sendi yang berputar > 60° per frame selain saat hentakan.
- **Cek mata:** susun 12–24 frame jadi satu lembar. Siluet tiap momen harus terbaca tanpa VFX.


### 4.1 Hasil riset Gemini (2026-12-23): yang dipakai & yang tidak
**Dipakai:** kontrak genggaman, kerangka per kelompok, kalimat "Harus terbaca", tes siluet, percepatan sampai kena.
**Sudah kita punya:** sambungan pose (`START`), larangan `C0`/`C1`, siku & lutut tidak bisa terbalik, tangkapan beberapa sudut.

| Tidak dipakai | Alasan |
|---|---|
| Tabel sudut sendi | Diuji di rig kita: Cleave Down-nya mendarat 24° ke kiri lalu 41° (batas 8°), kepala kapak 0,4 stud di bawah tanah, dan tangan kiri 3–4 stud dari gagang, padahal kapak wajib dua tangan |
| Pagar sudut per sumbu (X/Y/Z) | Pembacaan sudut Euler bisa melompat 180° untuk pose yang sama. Kita mengukur dari letak & arah bagian badan |
| Menulis `KeyframeSequence` langsung di Studio, marker `Hit` | Kita sudah punya panggung Blender dan `BEAT` / Config sebagai satu sumber waktu |
| Jeda kena 1–2 frame, kena di 0,12–0,18 dtk | Patokan kita [[Combat_Feel_Rules]] 2.1 & 2.2 |
| Hanya menguji di boneka abu-abu | Pernah meloloskan pose jelek; avatar asli tetap wajib |

**Layak dicoba, belum diuji *(AI)*:** alat Studio `generate_animation` untuk gerak yang tidak butuh waktu persis, misalnya musuh tersentak ([[Combat_Feel_Rules]] 2.3). Tidak untuk serangan: menurut riset itu, hasilnya lemah untuk ayunan alat dan minimal 1 dtk per aksi.

**Pergelangan (user 2026-12-29):** tidak dianimasikan lagi, 0° di semua klip senjata. Batas lama (40° / LIHAT > 100°) tidak berlaku.

## 5. SFX
### 5.1 Lapisan
| Lapisan | Tugas | Wilayah nada | Waktu |
|---|---|---|---|
| **Transient** | "Klik" pertama yang tajam | 2–10 kHz | 0–15 ms |
| **Mechanism** | Bahan yang bergerak: kain, kulit, gesekan bilah | 0,4–5 kHz | sebelum / bersamaan |
| **Body** | Isi hantaman | 150–1.500 Hz | 0–150 ms |
| **Sub** | Berat; pelan saja, speaker HP tidak memutarnya | 55–150 Hz | 0–120 ms |
| **Tail** | Sisa: pasir, serpihan, gema pendek | bebas, −15 dB | setelah 70 ms |

Dua lapisan tidak boleh berebut wilayah nada yang sama. Kalau bertabrakan, potong salah satunya dengan filter.

### 5.2 Prompt
**Untuk merancang** (isi bagian dalam kurung siku):
```
Design a layered sound effect for: [aksi, bahan, ukuran, tempat].
Beats in seconds: [tempel BEAT]. Biggest moment: [momen].
Style: [contoh: sharp, fast, dry; no ringing brass; no magic].
Break it into transient, mechanism, body, sub and tail. For each layer give the real-world
source, frequency range, texture, start time, length and level in dB relative to the body.
Then write one short generation prompt per layer: one sound, one sentence, physical source
first, close-mic, dry, no music, no visual words.
```
**Untuk ElevenLabs** (`eleven_text_to_sound_v3`): `[benda nyata] [gerakannya], [tekstur], single, short, dry, close-mic foley recording`

| Dipakai di Cutlass | Prompt | Hasil ukur |
|---|---|---|
| Desiran bilah | `Thin sword blade cutting fast through air, single sharp airy swish, quick, dry, close-mic recording` | Bagus: 70% tenaga di atas 6 kHz, panjang 0,2 dtk |
| Badan menerjang | `Person lunging forward fast, heavy coat cloth flap and rush of air, single short burst, dry foley recording` | Bagus: hentakan 50 ms di 400–2.000 Hz |
| Injakan | `Leather boot pushing off hard on sandy ground, single gritty scuff, short, dry foley recording` | Pelan (−25 dB), perlu dinaikkan |
| Menahan | `Steel blade sliding slowly along a leather strap, gritty rising scrape, close-mic foley recording` | Bagus, panjang 2,8 dtk; pakai potongan awalnya |
| Sabetan | `Cutlass sword slashing hard through a thick leather and canvas training dummy, single dry crisp slicing impact, instant attack, no ring, close-mic foley recording` | Bagus & tajam (2,5–12 kHz), tetapi ada desiran 60 ms di depannya (potong) dan tanpa isi nada rendah (lapis dengan versi 0,4× nadanya + kain rendah) |
| Logam | `Short dull steel blade clink, muted quickly by hand, single tap, dry close-mic recording` | 1 dari 4 cukup keras (`Clink2`); sisanya hampir hening |

- **Satu suara per prompt.** Beberapa suara sekaligus akan tercampur jadi kabur.
- **Hindari:** kata gambar (`epic`, `cinematic`, `glowing`), `brass`, dan `faint`/`tiny` (hasilnya hening; kecilkan lewat volume).

### 5.3 Supaya tidak terdengar buatan
- Pakai kata **rekaman** (`foley`, `close-mic`, `dry`) dan sebut benda nyatanya.
- Potong heningnya sampai suara mulai ≤ 5 ms setelah dipicu.
- Turunkan nada satu rekaman untuk mendapat *body*, jangan tambahkan gelombang sinus.
- Buat **3 variasi** per momen dari rekaman yang berbeda, lalu acak `PlaybackSpeed` 0,94–1,06 di game.
- **Redam lapisan lain tepat saat kena** (±8 dB, pulih dalam ±0,1 dtk) supaya hantaman bersih.
- **Sumber terbaik untuk lapisan utama:** rekaman Pro Sound Effects di Creator Store (gratis untuk game Roblox; cari pembuat `ProSoundEffects`). Hindari unggahan acak bernama game lain (mis. Warframe): kemungkinan bukan milik pengunggahnya. Rekaman Creator Store hanya bisa dilapis di dalam Roblox, tidak bisa diunduh ke skrip campur.

### 5.4 Pemeriksaan (skrip `cutlass_mix.py` mencetak LULUS/GAGAL)
- [ ] Hantaman mencapai puncak < 15 ms dan luruh 20 dB dalam 60–260 ms.
- [ ] Hantaman ≥ 3 dB lebih keras dari desiran.
- [ ] Untuk gaya tajam: titik berat nada desiran > 3 kHz.
- [ ] Suara kena menempel di gambar, selisih ≤ 1 frame (16 ms).
- [ ] Kena beruntun: tiap sabetan ≥ 6 dB di atas suara tepat sebelumnya, supaya tidak menyatu.
- [ ] Puncak ≤ −1 dBFS.

Lulus ukuran berarti rapi secara teknis, **bukan** berarti enak. Tetap minta user mendengarkan.

### 5.5 ElevenLabs: kuota & lisensi
- Paket gratis: 10.000 kredit per bulan; satu prompt = 4 variasi = 200 kredit. Ada batas per menit: **kirim maksimal 3 prompt, tunggu, baru lanjut.**
- **Paket gratis tidak boleh untuk pemakaian komersial** menurut pusat bantuannya ([sumber](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform)). Keputusan user 2026-12-20: gratis dulu untuk mencari gaya. **Sebelum rilis, semua suara dari paket gratis (termasuk suara UI) dibuat ulang dengan paket berbayar atau diganti.**

## 6. VFX & Pemasangan di Roblox
**Urutan satu hantaman:** kilat putih 2–5 frame → warna utama mengembang → cincin / percikan keluar → asap atau debu gelap yang paling lama hilang.

- **Cahaya & anggaran:** tingkat lampu L0–L4, jumlah partikel, dan jarak ada di [[Combat_Feel_Rules]] 3 (menggantikan aturan lama "tanpa `PointLight`"). Tetap berlaku: `Emit(n)` sekali (bukan `Rate`), maks 1 `Trail`, tekstur ≤ 256 px.
- **Kamera *(AI)*:** getar ≤ 0,3 stud selama ±0,25 dtk dan `FieldOfView` +6, hanya untuk pelaku; tebasan biasa tanpa getar. Tanpa kilat satu layar penuh (mata anak-anak). Pengecualian hanya showcase Magic Lab (bagian 9).
- **Animasi ke Roblox:** `source/to_rbxmx.py <json> <out.rbxmx>` → unggah lewat Open Cloud (`assetType: Animation`, `contentType: model/x-rbxm`; `model/x-rbxmx` ditolak walau filenya `.rbxmx`). Terbukti sama persis dengan pratinjau Blender.
- **Waktu dari simulasi, bukan penanda klip:** posisi klip, suara, dan efek dihitung dari Attribute `SkillPhase` + `SkillStartAt`, jadi semuanya tetap serempak walau ada koreksi server.
- **Muat klip & suara saat senjatanya mulai dipegang;** tanpa itu animasi pertama terlambat ±0,4 dtk.
- **Yang menentukan kena adalah server.** Klien memutar animasi, desiran, dan debu saat itu juga; suara & percikan hantaman menunggu kabar dari server.
- **Suara 3D:** `AudioPlayer` → `Wire` → `AudioEmitter` (pakai `Client/SpatialAudio`). Angka di `Config`.

## 7. Log Gaya User (tambah baris tiap ada revisi)
> Cara isi: tulis ucapan user apa adanya, ubah jadi aturan, lalu perbaiki bagian 3–6 bila aturannya berlaku umum.

| Tanggal | Aset | Kata user | Aturan yang dipakai |
|---|---|---|---|
| 2026-12-13 | SFX UI | Klik mekanis kering dan pendek, hover sangat pelan, tanpa kuningan nyaring | Kering, pendek, condong kayu; nada tinggi logam diredam |
| 2026-12-20 | Umum | SFX buatan agen "terlalu kelihatan artificialnya" | Dilarang suara dari rumus; pakai rekaman berlapis |
| 2026-12-20 | Umum | Efek di video "mungkin terlalu lebay" dan bisa bikin lag, "tapi sfx dan animasi tidak boleh gagal" | VFX ringan, animasi & SFX diutamakan |
| 2026-12-20 | Cutlass Lunge | "sword lunge dash aja seperti sea of thieves waktu ngecharge cutlassnya" | Tahan → terjang lurus → pulih terhuyung; satu tusukan, tanpa ledakan |
| 2026-12-20 | Cutlass Lunge | Baja + percikan digabung baja polos, "hilangin efek cipratan airnya" | Trail tipis, debu, percikan logam; tanpa air dan sihir |
| 2026-12-20 | Cutlass Lunge | Suara "tajam & cepat" | Desiran > 3 kHz, hantaman kering < 0,3 dtk |
| 2026-12-20 | Cutlass Lunge `v1` → `v2` | "gaya tebasannya seperti video ini" (sword dash Sea of Thieves), "instead of tusuk lebih ke slash dash dan target aoe lurus kedepan bisa nembus beberapa musuh sekaligus dan lebih panjang lagi" | Tusukan ditolak. Pedang ditahan dua tangan di atas bahu → tebasan diagonal kanan atas ke kiri bawah sambil melesat → membungkuk sebentar; menembus semua musuh di jalurnya; jarak 16 → 28 stud *(AI)* |
| 2026-12-20 | Cutlass Lunge `v2` | "oke sudah cocok" | **Gaya ini jadi patokan serangan jarak dekat berikutnya:** ancang-ancang jelas, hentakan sangat cepat, sabetan beruntun makin tinggi, jeda berat di akhir |
| 2026-12-20 | Arcane Staff (showcase) | "sekeren2nya dan selebay2nya persis efeknya dan sfxnya sama dengan video"; "buat showcase kemampuanmu doang" | Untuk showcase boleh sangat ramai (bagian 9). **Tidak mengubah** aturan VFX ringan di game |
| 2026-12-20 | Arcane Staff (interview) | 1 item 5 jurus; SFX kupu-kupu "gelap & berat"; kilat layar "persis seperti video"; dipasang di Place Design | Sihir gelap = ledakan bernada rendah + sayap + api, bukan denting manis. Petir = retakan tajam + dengung Tesla |
| 2026-12-22 | Umum | "design ketiga komponen kita akan mengikuti secara baku" Elden Ring & Nightreign, "terutama bagian vfxnya yang setiap efek terasa dan memberikan lighting" | **Acuannya dicabut 2026-12-23**, aturannya tetap. [[Combat_Feel_Rules]] jadi aturan baku. Efek menyala wajib membawa lampu; VFX bukan lagi sekadar pendukung, tetapi tetap tidak menutupi musuh dan ringan di HP |
| 2026-12-22 | Umum | "setiap design vfx, sfx, dan sesuatu harus lihat referensinya secara langsung" + 3 video (VFX 13 lapisan, AI ksatria) | Langkah 0 di bagian 2. VFX L2 ke atas dibuat bervolume dan berlapis ([[Combat_Feel_Rules]] 4.6), satu warna satu arti (4.7) |
| 2026-12-22 | Semua tool | "cari video serangan2 pada elden ring nightreign dan pelajari animasi serta visual efek tiap serangannya" untuk "digunakan setiap kali mendesign vfx dan animasi tools" | Polanya jadi [[Combat_Feel_Rules]] 2.6 & 4.8. **Acuannya dicabut 2026-12-23** |
| 2026-12-22 | Model 5 tool (batch 1) | "terlalu cartoony, kalo bisa agak lebih realistis dikit dan ukuran senjata dipanjangin" | Senjata memakai proporsi asli: ramping, panjang, segi halus, logam & kulit usang berwarna redup, tanpa hiasan gemuk. Tekstur tetap lembut |
| 2026-12-22 | 5 tool batch 1 | "coba animasinya diperbaiki lagi" (sesudah referensi Nightreign ditambahkan) | Pola: **ditarik → ditahan → sapuan ≤ 0,15 dtk → berat menahan badan**; kuda-kuda lebar dan rendah; kapak menancap lalu dicabut; pike menusuk satu tangan dengan badan penuh |
| 2026-12-22 | 5 tool batch 1 | "awkward juga waktu idle megang senjatanya" | Berdiri santai, senjata ditaruh sesuai beratnya ([[Combat_Feel_Rules]] 2.7). Pose siaga dengan siku terangkat **ditolak** |
| 2026-12-22 | 5 tool batch 1 | "waktu jalan sambil megang senjatanya juga jelek bgt animasi jalannya" | Setiap tool punya klip jalan seluruh badan; lengan beku di atas jalan bawaan **ditolak** (2.7) |
| 2026-12-22 | VFX tool | "vfx lightingnya terlalu terang" | Lampu, cap cahaya, partikel, dan jejak diredupkan; maks ±2× terang sekitarnya, kilat berdekatan digabung ([[Combat_Feel_Rules]] 3) |
| 2026-12-22 | Cara kerja | "setiap kamu test kamu liat dulu ini jelek atau ga baru improve terus menerus" | Putaran "Nilai Sendiri Dulu" (2.1), berlaku untuk semua desain |
| 2026-12-22 | Boarding Axe `v2` | "gaya animasi axe kedua itu juga agak cacat. harusnya arah senjatanya juga ikut kerotate" | Ayunan balik memutar gagang dulu; memukul dengan duri/punggung kapak **ditolak** ([[Combat_Feel_Rules]] 2.8) |
| 2026-12-22 | 5 tool `v2` | "ini overall masih cacat sih animasinya, masi ada yang nembus2 dan banyak anomali" | Tembus badan diukur di setiap bingkai (`pose_check.py`), tidak lagi dikira-kira dari beberapa gambar |
| 2026-12-22 | Pose diam kapak `v3` | "yang ini kenapa masih belum ke fix???" (siku setinggi bahu, bilah menggantung ke punggung) | Agen memperbaiki ayunannya, padahal tangkapan layar user menunjukkan pose **diam**. **Tangkapan layar dari user = pose/bagian persis itu yang diperiksa dulu**, dari sudut yang sama, sebelum hal lain. Siku & goyah kini diukur |
| 2026-12-22 | Captain's Greatsword `v2` | "greatsword juga rusak animasi serangannya cuman 1 jenis doang gaada followup swing" | Combo 3 pukulan; setiap senjata jarak dekat wajib punya ayunan lanjutan yang berbeda arah |
| 2026-12-23 | Semua tool batch 1 `v4` | "senjata berat mulai sekarang harus dicarry 2hand. restan senjatanya masih cacat dan awkward" | Kapak, greatsword, tombak selalu dua tangan ([[Combat_Feel_Rules]] 2.7). Penyebab lolos: diuji di boneka, bukan avatar user. Kini diuji di keduanya dan **direkam di game** |
| 2026-12-23 | Boarding Axe `v4` | "ketika dia selesai animasi: gerak tangannya juga cacat masih twirling2 gajelas" | Pulang lewat jalan terpendek, diukur (2.8) |
| 2026-12-23 | Kontrol senjata | "posisi kamera kita shiftlock jadi arah karakter kita bergerak sesuai mouse"; ranged "harus megang tombol tambahan" | [[Combat_Feel_Rules]] 2.9 |
| 2026-12-23 | Alur animasi | "workflow kita tentang animasi sangat jelek banget, semuanya masih cacat"; "jangan menggunakan video mocap dariku tapi lebih ke blendernya yang jelek" | Animasi dirancang & ditonton di Blender dulu (2.2), satu serangan per persetujuan |
| 2026-12-23 | Semua tool | "agak aneh terutama pada strike pertama saat jalan"; "dikunci aja, dan kayaknya berlaku untuk semua animasi ketika menyerang"; "agak slow dikit aja jalannya" | Kaki terkunci di satu kuda-kuda selama menyerang, badan melambat ke 75% ([[Combat_Feel_Rules]] 2.10, [[Ref_Locked_Leg_Attacks]]) |
| 2026-12-23 | Captain's Greatsword, diam | "waktu megangnya masi cacat, harusnya jangan disamain axe"; "jangan langsung menebak bagusnya gimana, riset game lain"; "apakah ini jika dilihat oleh player itu terlihat normal?" | Dipikul di bahu kanan, dua tangan ([[Ref_Greatsword_Carry]]). Riset & patokan jadi langkah wajib (2, 0c); pose tidak disalin antar senjata |
| 2026-12-23 | Semua tool, menyerang sambil bergerak | "daripada di lock mendingan dibuat langkah kecil yang mempertahankan kuda-kuda" | Kaki beku yang meluncur diganti langkah kecil di atas kuda-kuda yang sama; diam tetap terkunci ([[Combat_Feel_Rules]] 2.10) |
| 2026-12-23 | Semua tool, langkah serangan | "langkahnya terlalu cepat dan banyak", "kurang lambat"; "kakinya menekuk banget kayak konyol jadi seperti orang yang ingin berak. kenapa yang ini masih lolos produksi?" | Kuda-kuda ditegakkan, langkah lebih sedikit & pelan (2.10). **Kenapa lolos:** dinilai dari boneka kotak kecil dan hanya *sentakan* lutut yang diukur, bukan *dalamnya* tekukan. Sekarang wajib lihat avatar asli besar dari samping, dan tekukan lutut masuk `pose_check.py` |
| 2026-12-23 | Umum | Video tebasan TikTok: "ini adalah ekspektasiku", "bukan berarti semua gerakan mengikuti ini" | [[Ref_Expectation_Slash]] = patokan mutu + kartu nilai |
| 2026-12-23 | Jalan & sprint | "cara jalan saat ini masih 2/10. bagian wrist karakter juga kenapa tiba tiba jadi lemes pada saat berjalan" | Tangan selalu menyambung lengan bawah; besar gerak disamakan dengan animasi asli Roblox yang diukur; pergelangan diperiksa alat |
| 2026-12-23 | Umum | "discard semua referensi dari elden ring nightreign dan elden ring", lalu "Simpan aturannya" | Kedua game **bukan acuan lagi**: jangan dicari, dibuka, atau disebut sebagai contoh. Aturan & angka di [[Combat_Feel_Rules]] tetap berlaku sebagai patokan kita sendiri |
| 2026-12-23 | Captain's Greatsword, diam `v7` | "harusnya kamu harus terus menilai seperti ini", "itu jadi masalah dan ga relax", "gausah ada 2 pose. cukup pose relax aja"; "two handed bukan one handed, jangan diubah2" | Satu pose saja, santai, **tetap dua tangan**. Lolos patokan angka (celah 0,32 ≤ 0,4) tidak berarti terlihat santai: tanya dulu "orang ini sedang rileks?" dari tangkapan layar. **Keputusan lama user tidak boleh diganti lewat usulan agen**; aturan "senjata berat = dua tangan" berlaku juga untuk pose santai |
| 2026-12-23 | Captain's Greatsword, diam `v8` | "arah pedangnya terlalu menyamping, kalo secara realistis pasti gaenak", "bilahnya agak dibelakang agak sejajar dengan arah punggung"; "lengannya agak di detached dari badannya jadi ga ngerusak torso" | Bilah lurus ke belakang (≤ 15°), badan yang menyerong, bahu digeser sedikit. Penyebab lolos: tidak pernah dilihat **dari atas**, dan cacatnya malah ditulis sebagai "batas badan kotak". Kini `pose_check.py` mengukur arahnya dan **`pose_views.py` (5 sudut termasuk atas) wajib dilihat sebelum lapor**. Kelemahan yang terlihat = dibereskan dulu, bukan dilaporkan sebagai keterbatasan |
| 2026-12-23 | Captain's Greatsword, pukulan ke-3 & Lion Leap `v8` | "waktu ground slam, si pedang malah miring, ga realistis, ga sesuai dengan orang waktu ngayun kebawah" | Bilah mendarat 28° ke kanan, dada terpuntir 57°, dan ayunannya lewat samping. Dibuat ulang (`v9`) di bidang tegak. Penyebab lolos: hantaman hanya diukur dari tembus & kecepatannya, tidak dari **arah jatuhnya**. Kini ada pemeriksanya |
| 2026-12-23 | Boarding Axe, pukulan ke-3 `v7` & Cleave Down `v6` | "Luruskan kapak" | Cacat yang sama (34° & 28° ke kanan, dada 57–62°). Dibuat ulang tegak lurus (≤ 2°, dada 20°). Tangan kiri avatar sempat renggang karena harus menyeberang dada: bahu kiri digeser sedikit ke dalam |
| 2026-12-23 | Semua serangan | "goal utamaku dari animasi sih biar ga bland aja", "ada kelanjutan seperti dari kanan ke kiri trus ke kanan dan swing keatas baru restart dari awal", "ga harus crazily good animasi smooth dan dramatis keren tapi yang penting user tau itu karakternya lagi ngapain" | Tujuan utama = arah berlanjut + terbaca ([[Combat_Feel_Rules]] 2.12). Kerangka combo dipakai ulang per kelompok, disesuaikan per senjata. Kartu gerak disetujui dulu (3.1). Gemini tidak dipakai lagi di alur ini |
| 2026-12-23 | Semua animasi | "bisa menemukan kesimpulannya dan memberikan instruksi di dalam vault agar konsisten"; interview: kaki skill "Selalu tegak"; persetujuan "Kartu, pose, hasil"; patokan = Cutlass Slash Dash & Greatsword terbaru | Bagian 0. Aturan "charge = jongkok lebar" **dihapus**. Tekukan lutut saat menyerang kini diperiksa: serangan biasa lulus, **7 skill terpasang gagal** (belum diperbaiki) |
| 2026-12-24 | Boarding Axe `v7`, akhir pukulan 1 | "masih terlalu kaku", "detach limb kaki dan tangan jadi ga harus nempel banget ama badan, agar si torso tetap terjaga proporsinya"; "arah swing axe ini senjatanya benar2 kaku, benar2 lurus", "weapon harus bergerak sesuai gerakan badan player bukan sebaliknya" | Diukur: dada 98° ke kiri, kapak baru 21°, torso miring 27°. Dirancang ulang: badan memimpin, busur melengkung sampai samping pinggul, lengan & kaki lepas ([[Combat_Feel_Rules]] 2.13). **Kenapa lolos:** aturan lama kita sendiri menyuruh dada jauh melewati senjata, dan miringnya torso tidak pernah diukur. Greatsword punya cacat yang sama (tertinggal ±70°), belum diperbaiki |
| 2026-12-28 | Animasi Skeleton (pose kunci) | "gak harus bener2 keren dan bergaya, sederhana aja tapi tetap smooth dan gak aneh atau kaku"; pose diterima; "habis mati itu perlahan menghilang jadi kabut dan kabutnya menghilang juga" | Musuh biasa: satu ancang-ancang jelas, satu ayunan, tanpa gaya berlebih. The Fog larut jadi kabut; faksi lain punya cara menghilang sendiri |
| 2026-12-29 | Semua senjata pemain | "masi sangat clunky dan berat", "lebih cepat dan swingnya ga lebar", "senjata juga jangan aoe", "ada yang kepanjangan jadi memungkinkan untuk wide sweep dan itu agak jelek" | Ayunan ±90° berhenti di depan badan, jeda pendek, satu sasaran, senjata dipendekkan ([[Combat_Feel_Rules]] 2.14). Kartu gerak Cutlass & Flintlock disetujui |
| 2026-12-29 | Cutlass, combo `v1` | "kepalanya jangan terlalu banyak bergerak dan torsonya juga. Intinya gitu kalau mau buat animasi" | Diukur: kepala menoleh 52–70°, dada 69–91° per pukulan. Dibuat ulang: kepala 8°, dada 26–35°. Berlaku untuk **semua** animasi ([[Combat_Feel_Rules]] 2.13b). Penyebab lolos: gerak kepala & torso tidak pernah diukur |
| 2026-12-29 | Cutlass, combo `v2` | "swingan cutlass gapapa agak dilebarin tapi yang penting ga terlalu wide. Torso juga boleh ada pergerakan dikit ga benar2 kaku" | `v3`: busur cepat 94–107°, torso 37–48°, kepala tetap diam |
| 2026-12-29 | Flintlock, pose tembak `v1` | Gambar prajurit membidik satu tangan: "animasi stance waktu nembaknya begini, tapi tangan yang ga megang tembakannya di santaiin aja badannya extra miring" | Stance duelis: badan menyamping ±60°, bahu kanan ke sasaran, lengan lurus, kaki terbuka depan-belakang, tangan kiri menggantung, kepala tetap ke sasaran. **Pengecualian 2.13b:** badan memang berputar saat masuk & keluar pose ini, tetapi diam selama menembak |
| 2026-12-29 | Flintlock terpasang | "jalan sambil aimnya itu dijadii 20%", "ngestuck masih make animasinya aim", laras tembus pandang, "masi gede damagenya" | Jalan bidik 20% + langkah kecil; klip bidik dihentikan saat ganti tool; laras ditutup hitam; damage 8–12; Ricochet Shot. **Pelajaran: periksa laras dari depan, dan ganti tool saat tombol bidik ditahan** |
| 2026-12-29 | Boarding Axe & animasi berikutnya | Kartu gerak: "Setuju, lanjut"; "ambil animasi kebanyakan dari game namanya the forge roblox buat referensi animasi tambahan juga" | The Forge jadi acuan tambahan ([[Ref_Axe_Two_Handed]]): tempo & bentuk gerak ditiru, klip aslinya tidak disalin. Pose kunci `BoardingAxePoses_v1` disetujui user ("Setuju, animasikan"). **Pelajaran:** gagang bersih di boneka tetapi masuk dada avatar 0,37 stud; `MARGIN` di `led.py` menjaganya |
| 2026-12-29 | Boarding Axe terpasang | "tangan tidak usah benar2 memegang senjata, jadi cuman ngikutin handlenya aja", "ngetwist2", "geter2 banget senjatanya waktu jalan", "basic attack ... tidak memberikan stagger" | Senjata bersendi sendiri, tangan hanya menyusul titik di gagang (`soft_hands.py`); kapak ditenangkan terhadap dunia saat jalan & sprint; stagger hanya dari skill. **Pelajaran: alat lama tidak mengukur puntiran pergelangan (sampai 167°), dan senjata yang mengangguk 2x per langkah terbaca sebagai getaran** |
| 2026-12-29 | Semua senjata | Video: "masih stuttering dan ini terjadi di semua weapon" | Badan berebut arah dengan kamera (kode, bukan klip), rem mendadak di awal serangan, kapak bergoyang saat ditahan. **Pelajaran: cacat di semua senjata = cari di kode bersama dulu; tes selalu sambil memutar kamera; senjata yang ditahan harus benar-benar diam (`SETTLE` di `soft_hands.py`)** |
| 2026-12-29 | Semua senjata (56 klip) | "ubah agar kita tidak memakai atau menganimasikan wrist ketika melakukan sesuatu"; "hapus restrictionku tentang pergerakan animasi torso yang terbatas" | Diukur: pergelangan dulu sampai 173°. Semua klip dihitung ulang `no_wrist.py`: pergelangan 0°, torso ikut membawa ayunan (Cutlass 37–48° → 53–69°), kepala tetap ≤ 8°. IK tangan di game juga tidak memutar pergelangan |
| 2026-12-29 | Boarding Axe & Cutlass | "model senjatanya ternyata terlalu pendek, aku batal pernyataan aku yang model senjata terlalu panjang"; "batalin juga pernyataanku tentang wide swing tidak diperbolehkan tapi tetap single target kalo basic attack" | Axe kembali 4,9 stud, Cutlass 4,3; ayunan melebar (Axe 146° / 103° / 104°, Cutlass 120° / 129° / 92°). **Pelajaran:** (1) memanjangkan senjata dua tangan = tambah panjang di DEPAN tangan; sisa gagang di belakang tangan kanan tetap ±1,14 stud, kalau lebih pangkalnya menekan dada. (2) Melebarkan ayunan dua tangan lewat torso yang membawa senjata (`WIDE` di `no_wrist.py`), bukan lengan yang menjangkau |
| 2026-12-29 | VFX Cleave Down | "tambahin juga vfx shockwave yang agak keren" | Mahkota cahaya bergerigi yang melebar pas sampai radius damage, pecahan tanah, debu kartun, retakan. **Pelajaran:** (1) Beam polos = tampak seperti stiker, pakai tekstur berduri & condong keluar. (2) Tekstur baru siap saat pertama digambar, jadi digambar dulu sangat kecil di depan kamera. (3) `SpreadAngle` 360° dari `Front` condong ke satu arah: pecah jadi 4 sisi. (4) Partikel mendatar: `EmissionDirection = Top`, dan tergambar ±1,6x `Size`. Menunggu penilaian user |
| 2026-12-30 | VFX Boarding Pike | "overhaul vfx pike juga biar lebih tebel efek2nya" | Kerucut goresan angin di mata tombak, cincin, sabit dua lapis, debu gumpal, gelombang kejut. **Pelajaran:** tekstur pendar bulat yang ditarik memanjang di Beam tidak terlihat; pakai tekstur goresan yang sudah mengerucut |
| 2026-12-30 | VFX Cutlass | "overhaul vfx cutlass" | Sabit berlapis di jalur bilah, sayatan searah tebasan, Slash Dash berlampu + garis angin + debu. **Pelajaran:** (1) Beam membaca sumbu Y gambar sebagai panjangnya. (2) Satu Beam maks ±65° busur, lebih dari itu terpelintir; gambar dibagi lewat `TextureLength = 1/n` + `SetTextureOffset`. (3) `VelocityParallel` meluruskan sumbu X gambar: goresan tegak perlu `Rotation` 90; `Squash` positif = lebih langsing. (4) Kecondongan sabit dihitung terhadap kamera belakang, bukan ditebak. (5) Trail pada bilah yang melompat di klip = bidang bersudut; nyalakan sesudahnya. **Diganti user**, lihat baris berikutnya |
| 2026-12-30 | VFX Cutlass | "ganti, setarakan aja ama vfx daggernya" | Pukulan biasa = jejak bertekstur tipis 0,13 dtk tanpa sabit tambahan; jurus = satu sabit singkat + lampu L2. **Pelajaran:** senjata sejenis harus setara; lihat VFX senjata sejenis yang sudah ada dan samakan tebalnya dulu, jangan membuat gaya baru |
| 2026-12-30 | Semua tool, jalan & sprint menyerong | "kepala kita geleng2 ke kiri dan ke kanan, dijinakkin" | Klip yang mengganti dada wajib mengganti leher juga; ukur putaran kepala dengan klip **digabung** (sprint + serong), bukan satu per satu |

**Versi yang dikirim**
| Aset | Versi | Status |
|---|---|---|
| Cutlass Lunge | `v1` (2026-12-20), tusukan lurus | Diganti `v2`; videonya hanya ada di riwayat Git |
| Cutlass Lunge | `v2` (2026-12-20), slash dash menembus 3 boneka, sabetan dari rekaman asli | **Disetujui user 2026-12-20**; terpasang di Main Game, rasanya di game menunggu penilaian |
| Arcane Staff (5 jurus) | `v1` (2026-12-20), hanya di Magic Lab | Menunggu penilaian user |
| 5 tool batch 1 | `v1` (2026-12-22) | Ditolak: idle, jalan, terang |
| 5 tool batch 1 | `v2` (2026-12-22), gaya Nightreign | Ditolak: mata bilah kapak terbalik, menembus badan, greatsword tanpa combo |
| 5 tool batch 1 | `v4` (2026-12-22), bebas tembus, combo greatsword, siku turun saat diam | Ditolak: canggung, kapak berputar setelah memukul, senjata berat harus dua tangan |
| 5 tool batch 1 | `v5` (2026-12-23), senjata berat dua tangan, pulang lurus, langkah samping | Ditolak: "semuanya masih cacat" |
| Boarding Axe (3 pukulan + Cleave Down, diam, jalan, sprint, udara) | 2026-12-29, rev 2: tangan mengikuti gagang | **Terpasang & lolos tes Play**, menunggu penilaian user |
| Boarding Pike, Blunderbuss (semua serangan: `v6`), Dual Dagger (`v7` = `v6` + ujung disambung ke pose diam baru) | 2026-12-23, panggung Blender + kaki terkunci | **Terpasang**, menunggu penilaian user |
| Captain's Greatsword (diam, jalan, udara, semua serangan) | `v7` (2026-12-23), dipikul di bahu kanan; serangan berangkat dari & pulang ke bahu | Ditolak: terbaca siaga, tidak santai |
| Captain's Greatsword (diam, jalan, sprint, udara, semua serangan) | `v8` (2026-12-23), dua tangan, bilah rebah ±22° & lurus ke belakang (revisi 2); tebasannya = `v7`, hanya ujung klip dibaurkan (`rejoin.py`) | **Terpasang**, menunggu penilaian user |
| Captain's Greatsword (pukulan ke-3, Lion Leap, Sweep) | `v9` (2026-12-23), dari `stage/`: hantaman tegak lurus, bahu maju (`k.shoulder`), pulang ke bahu lewat atas (`k.over`), arah pose dikunci (`EXACT`) | **Terpasang**, menunggu penilaian user |

## 8. File
- **Data senjata: `source/weapons.py`** (satu tempat untuk semua skrip). Archetype, jumlah tangan, dan genggaman dibaca dari `ArchetypesConfig`, `ToolsConfig`, dan `Config/Moves`; yang ditulis di sana hanya bentuk model (`SHAPE`: sisi tajam, garis jejak, pelindung tangan, klip hantaman). `python weapons.py` = daftar + cek salah folder. **Senjata baru: isi `Archetype` di `ToolsConfig`, lalu tambah barisnya di `SHAPE`.**
- **Senjata yang dipikul:** `source/carry_fit.py <Tool> [benih] [keluaran]` mencari pose yang muat di boneka **dan** avatar → `carry.json` → `tool_clips.py`. Di klip serangan, jalan pulangnya memakai `k.carry(...)`. `pose_check` memeriksa `pelindung` (pelindung tangan ke belakang bahu) dan `melayang` (bilah > 0,4 stud dari bahu). Mencoba arah lain: `AIM=-150,24 ELBOW=45 python carry_fit.py …`. Lalu `aim_clear.py <Klip>`: apakah senjata menutupi tengah layar dari kamera pemain. Pose diam berubah = `rejoin.py <Tool>`. Senjata baru: isi `AIM`, `TURN`, `guard` di `weapons.py`.
- **Senjata api baru:** bentuk & bahan bersama di `models/source/gun_kit.py` (contoh `flintlock.py`); pose satu tangan memakai `stage/one_hand.py`.
- **Tanpa pergelangan (langkah terakhir untuk SEMUA klip):** `source/no_wrist.py <folder klip asal> <Tool> ...` → `grip_tracks.py` setelah unggah. Satu tangan: lengan & torso dicari ulang supaya senjata tetap di jalurnya. Dua tangan: memanggil `soft_hands.run` (tangan lurus menyusul gagang). **Folder asal wajib klip mentah, jangan hasil `no_wrist` sendiri** (`locked: true` di JSON = sudah lewat); klip mentah terakhir ada di Git commit `b02760f`, kecuali Cutlass `Slash1`–`3` (bangun lagi dengan `stage/build.py`) dan Cutlass `Walk` & `Sprint` (`tool_clips.py`). `LIVE` = daftar klip terpasang. Di JSON, `Weapon` / `WeaponLeft` = letak senjata, jangan membaca arah bilah dari tangan.
- **Panggung Blender:** `animations/stage/` = `rig.py` (badan, kendali, IK), `build.py` (kunci, panggung, ekspor), `relax.py` (asisten pose), `motion_check.py` (ukur rasa), `stance.py` (kuda-kuda), `relegs.py` (ganti kaki saja), `sketch.py` & `chain.py` (tanpa Blender), `run.sh`, `clips/`. Hasil: `blend/`, `previews/`. Penyimpan klip bersama: `source/clip_io.py`.
- **Tool batch 1:** `animations/source/tool_clips.py` (idle, jalan, serangan biasa, Cleave Down, Lion Leap, Sweep) + `pose_kit.py` + `pose_fix.py` (penyelesai) + `pose_check.py` (pemeriksa) + `pose_sheet.py` (gambar); jurus lain di `<tool>_moves.py` lalu `fix_clips.py`. Cepat: `bash run.sh <Tool|Klip>`. Gambar di badan avatar: `RIG=avatar python pose_sheet.py …`. Setelah unggah: isi `clip_ids.json` → `python grip_tracks.py` (menulis `Config/GripTracks`). Bila letak genggaman berubah, ubah `Grip` di `Config/Moves/<Tool>` saja.
- Animasi: `code/assets/animations/source/{r15,cutlass_lunge,cutlass_lunge_preview}.py` → `CutlassLunge.json`, `previews/`; `to_rbxmx.py` → `CutlassSlashDash.rbxmx` (aset `87117302718461`; klip di `clip_ids.json` bernama `CutlassSlashDash`).
- Suara: `code/assets/audio/weapon/source/cutlass_mix.py` (resep) → `Cutlass{Charge,Lunge1–3,Hit1–3}.wav`; bahan mentah di `raw/`. Canvas: <https://elevenlabs.io/app/flows/YjStj1FfsG5uAWv1fUvE>.
- `ffmpeg`: pakai yang sudah ada di `%LOCALAPPDATA%\hermes\tools\ffmpeg-9.0.1-win32-x64\bin\`, beri lewat variabel `FFMPEG`.
- Magic Lab: `code/src/magiclab/` (kode), `animations/source/{animate,magic_moves}.py`, `audio/magic/source/magic_mix.py`, `vfx/source/magic_textures.py`. Alat bersama: `animate.py` (pose → klip), `audio/mixkit.py` (potong, campur, ukur).

## 9. VFX Besar: Resep dari Magic Lab
> Showcase **Arcane Staff** di Magic Lab (`magiclab.project.json`, [[Rojo_and_MCP_Workflow]] 5; tekan Play). Dua video contohnya sudah dibedah di sini, jadi tidak perlu dilampirkan lagi. **Dilarang dipindah ke Main Game** sebelum user meminta; versi gamenya wajib diringankan ikut bagian 6.

### 9.1 Meniru sebuah video
0. Simpan videonya di `References/Videos/` dan lembar framenya di `Videos/Frames/`. Lembar: `ffmpeg -ss <mulai> -t <lama> -copyts -i <video> -vf "fps=15,scale=176:-2,drawtext=text='%{pts\:flt}':fontsize=18:fontcolor=yellow:box=1:boxcolor=black,tile=11x5" -frames:v 1 <lembar>.jpg` (di Windows tambahkan `fontfile=`). Mulai dari 1 fps untuk seluruh video, lalu 5–30 fps di momen penting.
1. Potong frame tiap 0,05–0,1 dtk di sekitar hantaman, tulis **urutan kejadian + detiknya**, jadikan `Beat`.
2. Dari audionya ambil **kurva keras-pelan dan spektrumnya saja**; suaranya dibuat sendiri (dilarang menyalin audio video).
3. Bangun, rekam di Studio, jejerkan frame dengan **detik yang sama**. Perbaiki yang paling beda dulu: warna → ukuran → lama hidup → jumlah.

### 9.2 Ketukan tiap jurus (detik; angka asli di `MagicConfig`)
| Jurus | Urutan |
|---|---|
| **Butterfly Burst** | Serpihan terhisap → kilat bintang 0,35 → pusaran asap menyempit → ledakan 1,05: merah-hitam, cincin, kupu-kupu |
| **Cursed Orb** | Bintang 0,35 → bola energi & cincin ganda 0,45 → kolom asap hitam naik 0,85 |
| **Crimson Dive** | Lompat → kipas cahaya merah 0,5 → menukik 0,6 (sapuan kuas merah-putih, kamera dari atas) → kena 1,1 → ledakan 1,3 → **layar gelap** 1,5: tinggal cincin merah & kupu-kupu → terang 2,1 |
| **Cursed Pillar** | Garis hitam-merah tegak 0,35 → pilar api kartun 0,5 → larut jadi kupu-kupu 2,4 |
| **Thunder Sphere** | Langit gelap, bola membesar 0–3,35 → kilat hitam-putih ±0,45 dtk → cincin menyusut 3,83 → dilempar, mendarat 4,65 → kelebihan muatan → meledak 6,72 → susulan 7,15 |

### 9.3 Resep efek
| Efek | Cara |
|---|---|
| Asap kartun | Flipbook `SmokePuff`/`SmokeA`; **hitam besar di belakang, merah di depan**, `LightEmission` 0, gumpalan kecil banyak (`Palette.cloud`) |
| Debu lembut | Partikel `Mist` warna pasir di belakang asap kartun |
| Sapuan kuas | 3 `Beam` bertekstur `BrushStreak`: merah lebar, merah terang, putih tipis; nyaris tidak menyala |
| Petir liar | 8 titik zig-zag, 2 `Beam` per ruas (warna + inti putih), diacak ulang tiap 0,045 dtk |
| Bola energi | Isi = `Part` Ball Neon biru + kulit = **satu** partikel flipbook berumur panjang + cahaya di belakangnya |
| Layar gelap | `Part` hitam tepat di depan kamera; partikel ber-`ZOffset` besar tampil menyala di depannya |
| Kilat anime | Urutan gambar satu layar hitam-putih (`View.screen`), 0,03–0,1 dtk per gambar |
| Puing | Ukuran acak condong kecil: banyak serpihan, sedikit bongkah |

Tekstur putih/abu-abu + alpha di `code/assets/vfx/`, warnanya dari `ParticleEmitter.Color`, jadi satu gambar dipakai banyak jurus.

### 9.4 Jebakan
- **Merah jadi pucat di siang hari** bila `LightEmission` 1. Merah pakai 0,25–0,6; nyala penuh hanya untuk petir di langit gelap.
- **`PreloadAsync` tidak cukup.** Tekstur baru benar-benar termuat setelah digambar cukup besar. `Fx.warmUp` menampilkannya hampir bening (ukuran 12) di awal; ukuran mungil hanya memuat versi buram, dan flipbook tampil kotak-kotak. Gambar `ScreenGui` juga perlu dipancing.
- **Beberapa partikel flipbook bertumpuk = polanya rata jadi putih.** Untuk benda berpola pakai `Emit(1)` berumur panjang, lalu ubah `Size` tiap frame.
- **Partikel tampil lebih lebar dari `Part`** dengan angka yang sama; cocokkan lewat tangkapan layar.
- `Neon` berbentuk bola besar tampak bersegi; jangan dipakai untuk kubah kejut.
- Saat merekam, tampilan 3D Studio dua kali kosong (abu-abu, tombol tetap tampak), sekali sebelum jurus apa pun dipakai. Penyebab belum diketahui; ulangi Play.

### 9.5 SFX sihir
- **Satu file utuh per jurus**, ketukannya dibaca dari `MagicConfig`, jadi selalu serempak dengan gambar.
- Susunan ledakan: hisapan naik → **hening ±60 ms** → retakan + ledakan + dentum → ekor api/sayap. Potong rekaman tepat di puncaknya; desiran sebelum puncak membuat suara terasa mendahului gambar.
- **Cek speaker kecil:** buang nada < 250 Hz; kerasnya tidak boleh turun > 8 dB. Versi pertama 86% bass dan hampir hilang di HP. Obatnya lapisan nada tengah yang dijenuhkan (`body()`).
- Prompt yang berhasil:

| Lapisan | Prompt |
|---|---|
| Sambaran | `Lightning bolt striking a tree very close by, violent sharp electric crack followed instantly by a deep thunder boom, single strike, outdoor field recording` |
| Dengung listrik | `Large Tesla coil arcing continuously, loud crackling high voltage electric buzz with random snaps, close-mic recording` |
| Ledakan | `Massive dynamite explosion in a quarry, instant hard blast, very deep low boom, rocks and debris falling after, field recording` |
| Hisapan | `Air being sucked hard into a large pipe, low rushing suction rising in force for two seconds then cutting off abruptly, field recording` |
| Api | `Huge propane flame jet igniting with a heavy whoomp and roaring steadily for three seconds, deep turbulent fire roar, close recording` |
| Sayap | `Flock of small pigeons taking off at once, many soft wings flapping fast and moving away, close-mic recording` |
| Dentum | `Deep orchestral bass drum hit once very hard in a large empty hall, huge low boom, long natural decay, recording` |
| Desing | `Heavy thick canvas sail whipped through the air very fast, single low powerful whoosh, quick, dry close-mic foley recording` |

### 9.6 VFX bervolume & berlapis *(AI, belum diuji)*
Cara membuat aturan [[Combat_Feel_Rules]] 4.6 di Roblox. Video acuannya tidak memperlihatkan caranya, jadi ini usulan; uji satu efek dulu di Magic Lab.

| Lapisan | Cara |
|---|---|
| Cahaya lantai | Partikel mendatar (`VelocityPerpendicular`) + `PointLight` dari kolam lampu |
| Bayangan lantai | Partikel mendatar gelap, `LightEmission` 0, umur paling panjang |
| Debu bergumpal | 6–10 `MeshPart` gumpalan bersegi (2 nada) melingkar, atau flipbook `SmokePuff` bila L2 |
| Duri / tiang / cincin | `MeshPart` dari Blender, ±100–400 segitiga, tumbuh lewat `TweenService` pada `Size` |
| Terkikis | 3–4 mesh tahap (utuh → berlubang → pulau) yang ditukar cepat; tiap tahap ±0,08–0,12 dtk |
| Garis tajam & serpihan | `ParticleEmitter` `Emit(n)`, `VelocityParallel` |

- Semua `MeshPart`: `Anchored`, tanpa tabrakan, tanpa `CastShadow`, dari kolam yang dipakai ulang, `Transparency` 1 saat menganggur.
- Tiap lapisan punya baris sendiri di Config: `delay`, `grow`, `hold`, `erode`. Awal: 0 / 0,1–0,25 / 0,1–0,35 / 0,2–0,4 dtk; debu mulai +0,1.
- **Perlu persetujuan user:** `MeshPart` untuk VFX adalah tambahan di luar daftar VFX native di `AGENTS.md` 3 (`ParticleEmitter`, `Beam`, `Trail`, `TweenService`).
