# Ref — Cara Desainer Profesional Merancang Arena & Membuat Pemain Betah

> **Sumber:** artikel, slide, dan buku desainer level, dibaca 2026-12-24 atas permintaan user (daftar & tingkat kepercayaan di bagian 4). Tidak ada gambar.
> **Kata user:** *"riset secara mendalam tentang bagaimana profesional game designer ngedesign arena game dan ngebuat player engaged, nanti kamu tailor sesuai dengan pulau kita"*.
> **Terkait:** hasil yang sudah disesuaikan = [[Island_SOP]] 6 (aturan) & [[World_and_Enemies]] 2 "Alur Tipe 2". File ini hanya alasan dan sumbernya.

## 1. Yang Dikatakan Para Desainer
| # | Prinsip | Sumber |
|---|---|---|
| 1 | **Naik-turun, bukan ramai terus.** Pertarungan tanpa jeda melelahkan, sepi terlalu lama membosankan. Left 4 Dead: ancaman penuh sampai puncak, ditahan 3–5 detik, lalu reda 30–45 detik | S1, S2 |
| 2 | **Kesenangan pendek yang diulang di keadaan berbeda.** "30 detik seru" Halo sering disalahpahami: tempat, senjata, dan campuran musuhnya harus terus berganti | S3 |
| 3 | **Satu ide per level:** kenalkan dengan aman → kembangkan → putar balik → tutup dengan puas (Mario 3D). Versi lain: ajari, uji, beri kejutan | S4, S5 |
| 4 | **Arena pertarungan jarak dekat = lapang dan datar.** Dinding setinggi pinggang yang memotong combo sangat mengganggu. Hiasan ditaruh di luar area bertarung | S6, S7 |
| 5 | **Masalah pintu:** pemain cenderung bertarung dari ambang pintu. Obatnya pijakan aman tepat **di dalam** arena, bukan pintu yang lebih lebar | S8 |
| 6 | **Beri kesempatan merencanakan:** musuh terlihat lebih dulu, atau ada tempat tinggi untuk melihat arena sebelum turun | S9 |
| 7 | **Beberapa jalan masuk** dengan akibat berbeda, dan putaran supaya tidak buntu | S7, S10 |
| 8 | **Jenis musuh sedikit:** 1 = santai, 2 = saling melengkapi, 3 = rumit; lebih dari itu kacau. Musuh baru dikenalkan sendiri dulu | S6, S9 |
| 9 | **Segitiga (Zelda BotW):** bentuk mengerucut memberi pilihan lewat atas atau memutar, dan menutupi kejutan di baliknya. Tiga ukuran: besar = penunjuk arah, sedang = penutup pandangan, kecil = irama langkah | S11 |
| 10 | **Gravitasi (Zelda BotW):** benda dengan daya tarik berbeda disebar supaya tiap pemain tergoda ke arah berbeda. Versi awalnya terasa digiring; peta panas membaik setelah diganti begini | S11 |
| 11 | **Nantikan dulu, baru terjadi:** tanda (suara, gerak) mendahului bahaya. Peristiwa langka yang dramatis lebih diingat daripada yang selalu muncul | S2 |
| 12 | **Kerja sama lewat keadaan, bukan paksaan:** teman butuh ditolong, barang terbatas. Studi kecil (8 pemain): letak tantangan dan hadiah ikut menentukan seberapa sering pemain bekerja sama | S2, S12 |
| 13 | **Petunjuk halus dulu** (cahaya, bentuk, kontras), baru yang keras bila tes membuktikan pemain tersesat | S13 |
| 14 | **Ukuran memakai skala pemain,** dikunci saat layout polos. Mengubahnya setelah model jadi itu mahal | S14 |
| 15 | **Roblox:** utamakan HP dan main bersama; pembukaan singkat dan visual | S15 |

## 2. Yang Tidak Kita Ambil
| Kebiasaan umum | Alasan ditolak di game kita |
|---|---|
| Mengunci pemain di arena sampai musuh habis | Kapal, revive, dan teman yang datang belakangan harus tetap bisa masuk. Tujuan (Beacon, Gem) yang menarik pemain maju |
| Pelindung setinggi pinggang (±1–2 m) | Bisa dilompati, jadi tempat aman dari musuh jarak dekat. Aturan kita: `≤ 1` atau `≥ 8` stud ([[Island_SOP]] 2.1) |
| Reda 30–45 detik | Pulau kita jauh lebih singkat; dipakai 15–25 detik |
| Kerumunan 20–30 musuh | Server & HP; pemain solo harus tetap bisa menang |
| Mekanik yang wajib dua orang | Pemain solo akan buntu |

## 3. Pulau Kita Sekarang (diukur dari `Config/Plans`, 2026-12-24)
| Pulau Tipe 1 | Tempat datang → Beacon | Kelompok musuh |
|---|:---:|:---:|
| Three Palms | 69 stud (±4 dtk jalan) | 5 + 2 |
| Mossy Hollow | 64 (±4 dtk) | 6 + 2 |
| Old Campsite | 52 (±3 dtk) | 6 + 1 |
| Verdant Gorge | 83 (±5 dtk) | 6 |

- **Polanya sama di keempatnya:** satu pertarungan besar di Beacon, lalu memungut isi. Pas untuk Tipe 1 yang singkat, tetapi 14–20 musuh Tipe 2 yang ditaruh dengan cara ini hanya jadi satu kerumunan.
- **Musuh melihat menembus dinding dan lantai:** `LandBrain` hanya menghitung jarak mendatar (34–42 stud), tanpa garis pandang atau beda tinggi. Tidak masalah selama kelompok musuh berjauhan; hanya bangunan bertingkat yang semua lantainya akan terpancing bersamaan. Game ini tidak punya sistem menyelinap (user 2026-12-24).
- **Semua musuh lebih pelan dari jalan biasa** (9–14 lawan 16 stud/dtk). Pemain selalu bisa pergi, jadi tekanan harus datang dari tujuan, penembak, dan arah datang musuh.

## 4. Sumber & Tingkat Kepercayaan
**Dibaca langsung:**
- S1 [AI Systems of Left 4 Dead (Booth, Valve)](https://cdn.fastly.steamstatic.com/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf) · S2 [Replayable Cooperative Game Design (Valve, GDC 2009)](https://cdn.fastly.steamstatic.com/apps/valve/2009/GDC2009_ReplayableCooperativeGameDesign_Left4Dead.pdf)
- S3 [Half-Minute Halo, wawancara Jaime Griesemer](https://www.engadget.com/2011-07-14-half-minute-halo-an-interview-with-jaime-griesemer.html)
- S5 [Level Design Book: Pacing](https://book.leveldesignbook.com/process/preproduction/pacing) · S9 [Encounter](https://book.leveldesignbook.com/process/combat/encounter) · S13 [Wayfinding](https://book.leveldesignbook.com/process/blockout/wayfinding) · S14 [Metrics](https://book.leveldesignbook.com/process/blockout/metrics)
- S6 [Level design for melee combat systems](https://www.gamedeveloper.com/design/level-design-for-melee-combat-systems) · S7 [lanjutannya](https://www.gamedeveloper.com/design/incorporating-level-design-in-melee-combat-systems-) (sepertiga akhir hanya ringkasan)
- S8 [The Door Problem of Combat Design](https://www.gamedeveloper.com/design/the-door-problem-of-combat-design) · S10 [Engaging Level Design for Combat 3](https://www.gamedeveloper.com/design/engaging-level-design-for-combat---pt-3)
- S12 [Encouraging Player Cooperation through Level Layout](https://uu.diva-portal.org/smash/get/diva2:1875096/FULLTEXT01.pdf) (hanya abstrak & kesimpulan) · S15 [Roblox: Design for Roblox](https://create.roblox.com/docs/production/game-design/designing-for-roblox)

**Tangan kedua:** S4 [bedah empat babak ala Mario](https://www.gamedeveloper.com/design/lessons-from-suzy-cube-level-design-breakdown) · S11 [ringkasan terjemahan CEDEC 2017, Zelda BotW](https://gist.github.com/idbrii/e39fe96279aa1670319bfa521d907399)

**Dicari, tidak didapat:** cara Rare merancang pulau Sea of Thieves, isi ceramah arena DOOM, daftar lengkap "Ten Principles" Dan Taylor, dan bedah penempatan musuh Dark Souls. Jangan dikutip seolah sudah dibaca.
