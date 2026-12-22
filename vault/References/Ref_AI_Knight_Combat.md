# Reference: AI Ksatria Berkelompok & VFX Tangkisannya

> **Sumber:** 2 video kiriman user 2026-12-22, TikTok `@qspfx`, acuannya combat Deepwoken.
> **File:** `Videos/Ref_AI_Knight_Teamwork_qspfx.mp4` (**A**, 72 dtk, 2 ksatria, malam) dan `Videos/Ref_AI_Knight_Captain_qspfx.mp4` (**B**, 64 dtk, kapten + 3 ksatria, salju). Lembar frame di `Videos/Frames/`.
> **Terkait:** [[Entities_and_AI]] 3.1 & [[Dynamic_Algorithms]] 4.23 (algoritma kita) | [[Combat_Feel_Rules]] 4.7 & 5 (VFX & SFX-nya)
> **Wajib dilihat langsung** sebelum membuat AI musuh/guard/Crew AI, efek pukulan, tangkisan, atau hindaran.

## 1. Algoritma yang Dinyatakan Pembuatnya
Teks layar, diringkas. *Posture* = keseimbangan yang penuh bila terus ditekan.

| Video | Aturan |
|---|---|
| A | Ksatria saling bicara; yang tertekan akan disebut namanya oleh temannya |
| A | Bergantian bertarung dan menunggu posture pulih, lalu masuk lagi |
| A | Saat posture seseorang tinggi, temannya melindungi selama ia mundur |
| B | Posture terlalu tinggi → mundur, serahkan ke teman |
| B | Kapten menyuruh ksatrianya mundur bila posture mereka tinggi |
| B | Pemain yang terlalu dekat dengan yang mundur diserang temannya |
| B | Bandit hanya memakai naluri; ksatria memakai taktik |
| B | Kapten gugur → ksatria berhenti bertaktik, jadi bertahan |

## 2. Yang Terlihat di Gambar
### 2.1 Pergantian (video A)
![[Teamwork_Swap1_12.6s.jpg]]
- **Deskripsi gambar:** kotak per 0,2 dtk. 13,6 pemain memukul; 13,8 Werner mundur sambil minta ditutup; 14,2 Raymond datang dari kiri; 14,4–15,0 Raymond berputar ancang-ancang; 15,2 kena. Sesudahnya Werner terus terlihat berdiri di belakang.

| Pergantian | Minta | Teman menjawab | Serangan pertama pengganti | Jeda tanpa tekanan |
|---|---|---|---|---|
| Werner → Raymond | 13,8 | 14,8 | 15,2 | ±1,4 dtk |
| Raymond → Werner | 26,6 | 27,2 | 27,0 | ±0,4 dtk |
| Kapten → ksatria (B) | 17,8 | – | 19,0 | ±1,2 dtk |

- Istirahatnya lama: Werner ±13 dtk (13,8 → 26,8), Raymond ±8,5 dtk (26,6 → ±35).
- Pengganti sering muncul **dari samping**, bukan dari belakang temannya.
- Yang istirahat tetap menghadap pemain, tetap terlihat, dan tidak menyerang.

### 2.2 Menutup jalan pengejaran
![[Teamwork_Cover_34.6s.jpg]]
- **Deskripsi gambar:** 35,2 Werner minta diganti; 36,0 pemain (ungu, sedang dash) mengejar Werner; 37,0 sempat menyerangnya; 37,8 Raymond masuk dari samping; 39,4–39,6 Raymond memotong dari kanan dan menebas; 39,8 ditangkis pemain. Pemain lalu tetap mengejar Werner dan menghabisinya di 42,8.

Artinya: perlindungan **memperlambat**, bukan mengunci. Pemain yang nekat masih bisa menang. Ini terasa adil.

![[Captain_Intercept_38s.jpg]]
- **Deskripsi gambar:** 39,2 pemain dash mendekati barisan belakang; 39,4 satu ksatria sudah berdiri di depan kapten; 40,4 ia menyerang dengan lingkaran putih besar.

### 2.3 Irama & jarak
- Benturan ke benturan: tengahnya **0,83 dtk (A)** dan **0,85 dtk (B)**; separuh dari semua jeda antara ±0,63 dan 1,2–1,5 dtk.
- Hampir selalu hanya **satu** ksatria yang bertukar pukulan. Lainnya di pinggir layar, 2–3 badan jauhnya, menghadap pemain.
- Polanya bolak-balik: pemain memukul 1–3 kali → ksatria menangkis → ksatria membalas → pemain menangkis. AI menangkis lalu **langsung membalas**, jadi giliran berpindah jelas.
- Sebelum bertarung ada **dua peringatan** ("Sheathe that blade...", "Last chance..."), senjata masih diam. Pemain diberi kesempatan mundur.

### 2.4 Balon teks
![[Knights_Bubbles.jpg]]
- **Deskripsi gambar:** balon kelabu tembus pandang berhuruf gelap di atas kepala, maksimal 2 baris, tetap terbaca di malam & salju. Isi: permintaan ganti dan jawabannya **berpasangan**, memanggil nama.

Contoh pasangan: "Switch with me, Werner!" → "I've got him, Raymond!". Kapten memakai perintah, bukan permintaan. Kalimat kita dibuat sendiri.

## 3. VFX
![[Knights_Effects_30fps.jpg]]
- **Deskripsi gambar:** enam kejadian, dua baris per kejadian, kotak per 1/30 dtk: tangkisan pemain (48,0) · lingkaran serangan lewat (60,7) · hindaran ungu + mundur (26,1) · semburan merah (64,6) · tangkisan dari dekat (57,3) · tangkisan melawan kapten di salju (B 9,7).

| Kejadian | Yang tampil | Waktu |
|---|---|---|
| **Ayunan** | Sabit tembus pandang krem/putih, tepi terang, isinya nyaris bening | tertinggal ±0,3 dtk |
| **Bersiap menangkis** | Seluruh badan pemain berwarna **zaitun** | ±0,1–0,2 dtk sebelum kena |
| **Tangkis berhasil** | Badan jadi **hijau**; bola kilat kuning + cincin tipis + jarum cahaya; lalu serpihan ketupat naik & kotak kecil jatuh | kilat penuh dalam 1 frame, bersih ±0,35 dtk; hijau bertahan ±0,5–0,7 dtk |
| **Musuh menangkis** | Kilat + cincin kuning di **perisai musuh**, tanpa merah | sama |
| **Pukulan masuk** | **Dua** kumpulan kotak kuning: di badan korban dan di pedang penyerang, plus kotak merah kecil | ±0,3 dtk |
| **Hindaran (dash)** | Badan **ungu**, garis gerak tipis di lantai | ±0,4 dtk |
| **Serangan berputar** | Garis putih melilit badan saat ancang-ancang ±0,6 dtk → banyak cincin silang membesar saat dilepas | cincin penuh dalam 1–2 frame, pudar ±0,25 dtk |
| **Bintang putih 4 sudut** | Silang tajam + cincin kecil, sekejap | ±0,15 dtk; artinya tidak dijelaskan, muncul antara lain saat ksatria mulai mundur (26,6) |
| **Semburan merah besar** | Garis merah menyebar dari badan ksatria, lalu ia terhuyung | ±0,3 dtk; tampaknya posture pecah |
| **Gugur** | Badan larut jadi kotak-kotak putih yang naik | > 1 dtk |

Kilat kuning terukur: naik 0,07–0,10 dtk, turun ±0,17 dtk (tengah dari 46 + 57 kejadian).

**Kenapa terbaca:** satu warna = satu arti. Hijau berhasil, ungu menghindar, kuning logam bertemu, merah luka. Pemain tahu hasilnya tanpa melihat bar. Bentuknya kotak & ketupat sederhana, jadi murah.

**Kelemahannya:** di salju (B), kilat kuningnya menutup badan ksatria 2–4 frame. Di malam (A) bentuknya tetap terlihat. Jangan ditiru seterang B.

## 4. SFX (diukur dari video B, tanpa musik)
- Benturan logam: **60–85% tenaganya di 4–12 kHz**, pusat nada ±5–7 kHz, bagian < 250 Hz hanya 0–20%.
- Luruh 20 dB dalam ±280–480 ms (umumnya ±300): berdenting, tidak dipotong pendek.
- **Tangkisan dan pukulan masuk memakai suara berbeda.** Tangkisan (kedua pihak): bagian rendah 7–18%, pusat nada ±4,5–5,6 kHz, terasa berat. Pukulan masuk: bagian rendah hanya 1–5%, pusat nada ±6,5–7 kHz, tajam dan tipis. Jadi hasilnya bisa dibedakan dengan telinga saja. *(Kesimpulan dari pengukuran, bukan pernyataan pembuatnya.)*
- Video A tertutup suasana hujan, jadi hanya dipakai untuk waktu. Audio videonya **dilarang disalin** ke game.

## 5. Dipakai & Tidak
| | |
|---|---|
| **Sudah ada di desain kita** | Bergiliran, menutup teman, jepitan, balon teks, tekanan tersembunyi |
| **Dipakai untuk VFX & SFX** | Warna status, efek di dua tempat, beda suara tangkisan dan pukulan |
| **Hanya catatan pengamatan** | Jeda ganti, arah masuk, lama istirahat, peringatan sebelum bertarung. Algoritma kita tetap [[Entities_and_AI]] 3.1 (ditegaskan user 2026-12-22) |
| **Tidak dipakai (keputusan user)** | Posture bar, tangkisan, peran kapten |
| **Tidak dipakai (ramah anak)** | Kotak & semburan merah → serpihan tulang, kayu, atau debu |

Lembar lain: `Teamwork_Swap2_23.6s`, `Teamwork_Duel_45.6s`, `Teamwork_Finish_56.6s`, `Captain_Clash_3.0s`, `Captain_Duel_9.8s`, `Captain_FallBack_15s`, `Captain_Falls_49s`.
