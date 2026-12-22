# Reference: Serangan Elden Ring Nightreign (Animasi & VFX)

> **Sumber:** 9 video YouTube, dicari & ditonton per frame 2026-12-22 atas permintaan user. Tidak diunduh; daftar lengkap di bagian 7.
> **Lembar frame:** `Videos/Frames/NR_*.jpg` (hanya di PC user). Angka kuning = detik di video, garis hijau memisahkan serangan.
> **Terkait:** [[Combat_Feel_Rules]] 2.6 & 4.8 (aturan jadinya) | [[Animation_VFX_SFX_Workflow]] 2 | [[Ship_Components_and_Tools]] 6.2
> **Wajib dibuka setiap kali merancang animasi atau VFX tool:** cari tool-nya di bagian 1, buka lembarnya, baru buat ketukan (`BEAT`).
> **Ketelitian:** waktu dibaca dari kotak per 0,07–0,15 dtk, jadi selisihnya ±0,1 dtk. Nol = badan mulai bergerak.

## 1. Tool Kita → Serangan yang Dilihat *(AI)*
Kecocokannya usulan kita. Inspirasi yang sudah ditulis user di [[Ship_Components_and_Tools]] 6.2 tetap yang utama.

| Tool | Lihat | Yang diambil |
|---|---|---|
| Boarding Axe ✅ | Raider: heavy & charge | Bilah **menancap** sesudah kena, lalu dicabut |
| Boarding Pike ✅, Stormcleaver Halberd | Guardian: halberd light & charge | Putar badan penuh sebelum menebas; bidang ayunan mendatar |
| Dual Dagger ✅, Venom Dagger | Duchess: light, heavy, running heavy | Badan turun rendah dulu; salto dari satu pijakan |
| Captain's Greatsword ✅ | Wylder (video animasi), Ruins Greatsword | Pedang ditahan di atas kepala; tanah bereaksi belakangan |
| Broken Anchor | Raider charge, Ruins Greatsword | Dua kali tarik sebelum lepas; batu terangkat sesudah hantaman |
| Tidecaller Trident | Bolt of Gransax | Angkat → menyala saat digenggam → lempar → sisa tiang di titik jatuh |
| Emberbrand | Blasphemous Blade, Executor enhanced | Api tegak di bilah ±1 dtk → tebas → dinding api |
| Glacier Maul | Axe of Godrick, Ruins Greatsword, Undertaker | Cincin tanah 0,1 dtk sesudah kena; duri muncul 0,25 dtk kemudian |
| Stormcleaver (skill) | Heolstor turun, Lightning + Holy | Hening → tiang cahaya → jeda → ledakan |
| Soul Lantern Flail | Giant's Red Braid, Revenant | Ujung cambuk tertinggal ±0,15 dtk dari tangan; roh = kontur terang tembus pandang |
| Marksman Musket, Siege Crossbow | Ironeye: Single Shot & charge | Berlutut, bidik lama, **kilat tanda** ±0,5 dtk sebelum tembakan |
| Bow (Hunter's, Storm Petrel) | Ironeye: light, heavy, charge | Kuda-kuda makin rendah = makin kuat |
| Hunter's Mark (skill Musket) | Ironeye: Marking | Lewat cepat, tanda tertinggal di sasaran |
| Wraith Rifle: Phantom Line | **Morgott's Cursed Sword** | Garis menyala diam ±0,6 dtk, lalu **meledak sepanjang garisnya** |
| Siren Trident | Magic Cocktail, Bastard's Stars | Proyektil berubah warna selama hidupnya |
| War Horn | Winged Greathorn | Pose meniup ditahan; udara & lantai berubah warna, tanpa ledakan |
| Mermaid's Harp | Maris (gelombang) | Cahaya di kejauhan dulu, baru ombak datang |
| Storm Lantern | Golden Order Greatsword | Cincin cahaya mendatar melebar dari pemain |
| Reaksi musuh | Hit Reactions | Tingkat di bagian 4 |

## 2. Animasi per Jenis Senjata
| Serangan | Siap / ditahan | Kena | Sesudah kena | Kembali siaga |
|---|---|---|---|---|
| **Belati** light (Duchess) | – | 0,20–0,25 | tangan terus terbawa | ±1,05 |
| **Belati** heavy | merunduk 0,15–0,35 | 0,45 lalu 0,65 | dua sabetan | ±1,35 |
| **Belati** charge | jongkok diam 0,15–0,55 | 0,70 | meluncur jauh | ±1,9 |
| **Palu** light (Undertaker) | mundur 0,15–0,25 | 0,40 | badan berputar terbawa berat | ±1,6 |
| **Palu** charge | diangkat 0,4–0,8 | 1,00 | melangkah berputar, tahan ±0,5 | ±2,9 |
| **Halberd** light (Guardian) | tarik ke belakang 0,15–0,25 | 0,50 | tombak ditahan 0,3 | ±1,8 |
| **Halberd** charge | tahan 0,3–0,8 | 1,15 | putaran penuh | ±2,8 |
| **Kapak raksasa** light (Raider) | di atas kepala 0,15–0,45, lalu ditarik ke samping | 0,85 | ditahan rendah ±0,5 | ±2,5 |
| **Kapak raksasa** heavy | di atas kepala 0,25–0,75 | 0,95 | **menancap ±0,2**, dicabut dengan percikan | ±3,0 |
| **Kapak raksasa** charge | dua kali tarik: atas, lalu belakang | 1,65 | **menancap ±0,45**, dicabut | ±3,2 |
| **Busur** light / heavy / charge | berdiri / setengah jongkok / jongkok lebar | lepas 0,5 / 0,6 / ±1,7 | lengan tetap terbuka | ±1,8 / – / – |

![[NR_Anim_GreatAxe_Charge_Run.jpg]]
- **Deskripsi gambar:** Raider dari belakang. 261,1 kapak diangkat; 261,4–261,8 di atas kepala; 261,9–262,5 ditarik ke belakang badan; 262,7 menghantam; 262,8–263,1 menancap, badan membungkuk diam; 263,2–263,3 dicabut dengan percikan jingga. Bawah: versi lari.

![[NR_Anim_Dagger_Light_Heavy.jpg]]
- **Deskripsi gambar:** Duchess dari samping. Light: dari berdiri santai langsung merendah dan menyabet dalam 0,2 dtk. Heavy: kepala turun hampir sejajar lutut, lalu dua sabetan naik.

![[NR_Anim_Dagger_Charge_Flip.jpg]]
- **Deskripsi gambar:** atas: jongkok diam lalu menerjang. Tengah: lari → belati ditancapkan ke tanah (percikan 343,7) → salto di atasnya → mendarat 0,5 dtk kemudian. Bawah: menghindar mundur, selesai ±0,6 dtk.

![[NR_Anim_Hammer_Light_Charge.jpg]]
- **Deskripsi gambar:** Undertaker, palu bergagang panjang. Jubah putihnya selalu telat mengikuti badan, jadi arah putaran sangat terbaca.

![[NR_Anim_Hammer_Hex_Run.jpg]]
- **Deskripsi gambar:** Loathsome Hex: menarik badan 0,15 dtk, terbang ±1,5 dtk, menancap 78,7 dengan bintang merah muda bersudut banyak, **menempel ±0,5 dtk**, lalu salto mundur.

![[NR_Anim_Halberd_Light_Charge.jpg]]
- **Deskripsi gambar:** Guardian bertubuh besar dengan perisai. Light menyapu rendah dari kiri ke kanan. Charge: badan membelakangi lawan, tombak di atas bahu ditahan 0,5 dtk, lalu berputar penuh.

![[NR_Anim_Bow_Light_Heavy_Charge.jpg]]
- **Deskripsi gambar:** Ironeye dari samping, tiga tingkat kuda-kuda: tegak, setengah jongkok, jongkok sangat lebar dengan badan rebah ke belakang.

**Pola animasi yang berulang:**
1. **Pose ditahan, lalu gerak sangat cepat.** Ayunannya sendiri hanya 1–2 kotak (≤ 0,15 dtk) di semua senjata, termasuk yang paling berat. Berat terasa dari tahanannya.
2. **Badan bergerak mendahului senjata.** Kaki & pinggul dulu, bahu, lalu bilah.
3. **Senjata berat menancap** dan harus dicabut. Ini penanda berat paling jelas, dan sekaligus celah untuk lawan.
4. **Kuda-kuda = tingkat kekuatan.** Makin rendah makin kuat, terbaca tanpa efek apa pun.
5. **Kain & rambut telat ±0,1–0,2 dtk**, menunjukkan arah putaran.
6. **Tanpa efek besar di serangan biasa.** Hanya percikan kecil di titik bilah menyentuh tanah, dan jejak tipis hampir tak terlihat.

## 3. VFX per Serangan
### 3.1 Karakter
![[NR_Wylder_Stake_Guardian_Whirlwind.jpg]]
- **Deskripsi gambar:** tiga serangan. Baris 1–3 Stake, baris 4–6 Stake (Charged), baris 7–8 Whirlwind.

| Serangan | Urutan (detik sejak mulai) |
|---|---|
| **Onslaught Stake** | lengan memerah 0,35–0,6 → ditarik 0,7 → tinju 0,8 → bola putih kecil 0,9 → mekar jadi duri api 1,0–1,2 → bola jingga menyusut & menggelap sampai 1,9 |
| **Stake (Charged)** | badan ikut merah 0,3 → dua kuda-kuda → ledakan 1,8 → putih kuning 0,4 dtk → jingga → bara merah gelap, bersih ±1,0 dtk |
| **Whirlwind (Charged)** | sayap terangkat, badan rendah ditahan 0,35 → putar 0,9 → garis putih melingkar ±0,25 → debu tipis menggantung > 1 dtk |

![[NR_Guardian_Wings_Ironeye_SingleShot_Duchess_Restage.jpg]]
- **Deskripsi gambar:** Wings of Salvation: lompat dengan rumput putih terhempas, melayang ±2,2 dtk, menukik, tanah meledak putih lalu bongkah beterbangan. Single Shot: busur raksasa, berlutut, dua kilat putih. Restage: gema serangan berwarna toska di sekitar korban.

| Serangan | Urutan |
|---|---|
| **Wings of Salvation** | lompat → melayang 2,2 → menukik 0,3 → semburan putih 0,1 → bongkah batu & debu jingga 0,6 → bersih |
| **Single Shot** | busur ditancapkan → bidik diam ±1,2 → **kilat tanda di ujung panah** → 0,48 dtk → lepas: udara memelintir, garis melengkung ±0,6 → debu |
| **Marking** | merunduk 0,2 → melesat lewat, percikan merah di korban 0,2 kemudian |

![[NR_Raider_Totem_Revenant_Ghostflame.jpg]]
- **Deskripsi gambar:** Retaliate (tanpa efek menyala sama sekali), Totem Stela (retakan merah di badan, tinju ke tanah, tiang batu), Ghostflame (layar penuh putih).

| Serangan | Urutan |
|---|---|
| **Totem Stela** | retakan merah menyala di badan 1,5 dtk → kedua tangan ke atas 1,0 → hantam → cincin putih 0,15 → **0,35 dtk sesudah hantaman** tiang batu muncul → debu |
| **Ghostflame Explosion** | putih satu layar ±0,5 dtk. **Jangan ditiru** (batas kilat kita) |

![[NR_Executor_Deflect_Enhanced_Beast.jpg]]
- **Deskripsi gambar:** Deflect: kilat jingga dengan garis lensa mendatar, lantai ikut terang. Special (Enhanced): pedang emas, tiga tebasan dengan jejak emas yang meneteskan bara. Beast: badan meringkuk, awan bara, lalu siluet binatang keluar dari dalamnya.

| Serangan | Urutan |
|---|---|
| **Deflect** | kilat penuh 1 frame → garis lensa 0,13 → percikan jatuh sampai 0,6 |
| **Special (Enhanced)** | tahan diam ±0,7 → tebas 1 → 0,4 → tebas 2 & 3 → jejak hidup ±0,35, bara jatuh dari jejaknya |
| **Aspects of the Crucible: Beast** | meringkuk 0,5 → awan bara menutupi pergantian bentuk 0,3 → bentuk baru bergerak keluar 0,5 |

![[NR_Duchess_Finale_Beast_Slam.jpg]]
- **Deskripsi gambar:** Finale: jejak kain tembus pandang berputar, badan memudar jadi kabut. Binatang: cakaran bergaris putih tipis, dan bantingan yang membuat **kipas riak putih** di tanah.

![[NR_BeastCharge_BloodSong_Fire_Lightning.jpg]]
- **Deskripsi gambar:** ekor api binatang; Soulblood Song (pita merah mengorbit lalu duri merah menyebar); ledakan api campuran; petir + holy.

| Serangan | Urutan |
|---|---|
| **Soulblood Song** | pita merah mengorbit & membesar 1,35 → meledak jadi duri mendatar 0,15 → bertahan ±1 |
| **Ledakan campuran** | putih → biru → ungu → jingga → asap, total 1,2 dtk: **warnanya mendingin/berganti, bukan hanya memudar** |
| **Petir + Holy** | sambaran kecil beruntun, masing-masing ±0,25 → sambaran besar 0,1 → putih 0,35 → bara merah menyala di tanah > 1 dtk |

### 3.2 Senjata legendaris
Peta semua senjata: `NR_Weapons_Overview_1` sampai `_4`.

![[NR_Weapons_Flame_Moon_Ruins_Marika.jpg]]
- **Deskripsi gambar:** dua baris per senjata: Blasphemous Blade, Dark Moon Greatsword, Ruins Greatsword, Marika's Hammer.

| Senjata | Urutan |
|---|---|
| **Blasphemous Blade** | api melilit bilah tegak ±1,0 → tebas 0,15 → satu garis putih di tanah → 0,1 → dinding api jingga ±0,5, api merah gelap tertinggal di jalur ayunan |
| **Dark Moon Greatsword** | cahaya biru tegak di bilah ditahan > 1 dtk → gelombang melesat; lantai jadi biru sekejap |
| **Ruins Greatsword** | hantam (percikan kecil) → **0,25 dtk** → kilau ungu → duri batu naik dengan kilat ungu → **kilatnya mati, batunya tertinggal 1 dtk lalu rontok** |
| **Marika's Hammer** | jejak emas di palu → kena → tirai tiang emas 0,5 → ratusan percikan jatuh ±0,9 |

![[NR_Weapons_Quake_Stomp_Flurry.jpg]]
- **Deskripsi gambar:** Axe of Godrick (cincin tanah cokelat, bongkah, tanah retak), Axe of Godfrey (kaki diangkat dengan angin memuncak, lalu hentakan), Hand of Malenia (rentetan tebasan putih).

| Senjata | Urutan |
|---|---|
| **Axe of Godrick** | lompat kecil → hantam → **cincin cahaya cokelat 0,1** → melebar penuh 0,15 → debu & bongkah 0,4 → tanah pecah tertinggal |
| **Axe of Godfrey** | kaki terangkat **±1,7 dtk**, angin makin kuat → hentak → percikan + kubah angin 0,15 → badan menyala merah |
| **Hand of Malenia** | diam satu kaki ±0,3 → 8–10 busur putih dalam 1,2 dtk, tiap busur hidup ±0,2, percikan kecil di tanah → diam |

![[NR_Weapons_Bolt_Whip_TrailErupt_Horn.jpg]]
- **Deskripsi gambar:** Bolt of Gransax (tombak petir merah), Giant's Red Braid (cambuk api), Morgott's Cursed Sword (garis merah lalu meledak), Winged Greathorn (udara toska).

| Senjata | Urutan |
|---|---|
| **Bolt of Gransax** | angkat tangan → petir menyala saat digenggam 0,5 → tahan 0,6 → lempar ke bawah → tiang petir tegak menipis ±1,0 |
| **Giant's Red Braid** | lengkung api mengikuti tangan dengan tertinggal → penutup: dua tiang api di kiri-kanan pemain |
| **Morgott's Cursed Sword** | tebas → **garis merah diam ±0,6** → meledak sepanjang garis ±0,35 → percikan |
| **Winged Greathorn** | meniup, udara & lantai jadi toska, bulu gelap berputar; tidak ada ledakan |

### 3.3 Bos
![[NR_Boss_Explosions.jpg]]
- **Deskripsi gambar:** Gladius (barisan api), Maris (ombak dari cakrawala), Libra (tongkat meledak), Heolstor (jatuh sebagai tiang cahaya).

- **Gladius:** diam merunduk ±1,4 → api merambat lurus 0,45 → **seluruh garis meledak bersamaan** → asap cokelat gelap.
- **Maris:** satu titik terang di cakrawala > 1 dtk, lalu ombak putih melintas. Peringatannya tenang tetapi tidak mungkin terlewat.
- **Heolstor:** naik jadi titik kecil → langit kosong 0,3 → tiang tipis menancap + cincin → lantai menyala **0,6 dtk** → ledakan. Tiga peringatan berurutan sebelum bahaya.
- **Libra:** ledakannya menutup layar putih; pemain tidak bisa membaca apa pun. Contoh yang tidak ditiru.

## 4. Reaksi Korban
![[NR_Anim_Hit_Reactions.jpg]]
- **Deskripsi gambar:** Executor terkena tusukan ringan (1,4), pukulan sedang (137,4), dan pukulan berat (198,6).

| Tingkat | Yang terlihat |
|---|---|
| Ringan | Badan melipat ke arah pukulan 0,1–0,2 dtk, percikan **di titik kena**, langsung bisa bergerak |
| Sedang | Terdorong 1–2 langkah, lutut turun, pulih ±0,8–1,0 |
| Berat | Terlempar & berguling, tergeletak, mulai bangun ±3 dtk kemudian; debu dari sumber ledakan |

## 5. Cahaya yang Terukur
Rata-rata warna **lantai** di layar (0–255), sebelum → puncak. Ini terang di layar, bukan nilai lampu aslinya.

| Serangan | Merah lantai | Naik | Bertahan | Padam |
|---|---|---|---|---|
| Deflect | 89 → 177 (**2,0×**) | separuhnya sudah di frame pertama, puncak 0,07 | 0,13 | 0,20 |
| Stake (Charged) | 77 → 241 (**3,1×**) | 0,07 mulai, puncak 0,35 | 0,55 | ±0,9 |
| Blasphemous Blade | 80 → 155 (**1,9×**) | ikut tebasan | 0,6 | 1,2 |
| Dark Moon (gelombang) | biru 69 → 152 (**2,2×**) | ≤ 0,15 | ≤ 0,3 | 0,5 |

- **Serangan yang menyala membuat lantai ±2× lebih terang; yang terbesar ±3×.**
- Naik jauh lebih cepat daripada turun. Setelah puncak, warnanya bergeser dari pucat ke pekat.
- Cahaya bilah yang sedang ditahan **hampir tidak** menerangi lantai (Dark Moon: +0 sampai +25%). Lonjakannya disimpan untuk saat lepas.

## 6. Pola VFX yang Berulang
1. **Serangan biasa hampir tanpa efek**, jurus sangat terang. Bedanya harus jauh.
2. **Tanah menjawab belakangan:** cincin 0,1 dtk, duri/tiang 0,25–0,35 dtk sesudah hantaman.
3. **Cahaya mati duluan, benda tertinggal** (batu, retakan, bara, debu).
4. **Satu titik putih kecil mendahului ledakan besar** 1–2 frame.
5. **Warna berubah selama hidupnya:** putih → warna utama → versi gelapnya → asap.
6. **Jejak punya kehidupan kedua:** meneteskan bara, atau meledak belakangan.
7. **Bagian badan yang akan menyerang menyala lebih dulu** (lengan Wylder, retakan Raider, bilah).
8. **Bentuk per elemen beda:** api = gumpalan & lidah; petir = garis patah; holy = tiang & cincin; gravitasi = duri batu; angin = busur tipis.

**Tidak ditiru:** putih satu layar (Stake charged menutup sampai 53% layar, Ghostflame, Libra), darah, dan aset/simbol aslinya.

## 7. Sumber & Cara Menonton Lagi
| Video | Isi |
|---|---|
| [All Character Skills & Ultimate Arts](https://www.youtube.com/watch?v=jcNKbEdz3Vo) (Sykioh) | 8 karakter dasar + 14 Magic Cocktail |
| [All Legendary Weapons Changes](https://www.youtube.com/watch?v=RzGyg7WTSrs) (Garden of Eyes) | 24 senjata legendaris; daftar waktu di deskripsinya |
| [Coolest Nightlord Attacks](https://www.youtube.com/watch?v=lvirgcyI-MA) (Purehollow) | 8 bos |
| Animation References: [Raider](https://www.youtube.com/watch?v=Y_ECEhkVaso), [Duchess](https://www.youtube.com/watch?v=-UKPrpgUFZk), [Undertaker](https://www.youtube.com/watch?v=kdqxhk8UQd8), [Guardian](https://www.youtube.com/watch?v=gIAodW-Bcek), [Ironeye](https://www.youtube.com/watch?v=O_-VXD139TU), [Hit Reactions](https://www.youtube.com/watch?v=BG7-1GUqaig) | Tiap serangan, daftar waktu di deskripsinya |
| **Belum dibedah**, tersedia: [Wylder](https://www.youtube.com/watch?v=5ev_np9vvdk), [Executor](https://www.youtube.com/watch?v=55Z5Tu7wRSk), [Revenant](https://www.youtube.com/watch?v=71_uoDx2LCk), [Recluse](https://www.youtube.com/watch?v=OpHRLXHh6KA), [Scholar](https://www.youtube.com/watch?v=HXhddYGY6Yw) | Wylder = acuan pedang besar; Scholar belum dilihat sama sekali |

**Cara menonton per frame tanpa mengunduh:** buka videonya di browser bawaan → jeda → untuk tiap waktu: `video.currentTime = t`, tunggu `seeked`, `drawImage` ke satu `canvas` bertingkat di atas halaman → tangkapan layar. Satu lembar 80 frame ±4–10 dtk. Pakai langkah 1–2 dtk untuk peta, lalu 0,07–0,1 dtk untuk satu serangan. Hasil lompat kadang memicu iklan; tunggu sampai selesai.

**Batas:** suara tidak dipelajari. Belum semua serangan dibedah rapat; yang hanya ada di peta: sebagian senjata legendaris, sisa Magic Cocktail, dan sebagian besar gerak bos.
