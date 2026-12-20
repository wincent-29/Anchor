# Reference: Video VFX & SFX Serangan

> **Sumber:** 4 video kiriman user (2026-12-20), tidak disimpan di repo. TikTok: `@lokio289` (15.41.23, 33 dtk), video kedua tanpa nama akun (15.46.23, 24 dtk), `@oddblockstudios` (15.55.18, 49 dtk). Keempat: `videoplayback.mp4`, sword dash Sea of Thieves (61 dtk)
> **Tanggal:** `2026-12-20`
> **Terkait:** [[Animation_VFX_SFX_Workflow]] (aturan jadinya ada di sana) | [[Ship_Components_and_Tools]]
> **Catatan user:** bukan sesuatu yang mutlak ditiru, tetapi bahan untuk menemukan workflow terbaik.

## 1. Video 1 — SFX Dirancang Claude untuk VFX Petir
**Isi:** VFX petir buatan `velcrawl`, suaranya dirancang lewat skill pribadi pembuatnya bernama `/sfx-designer`.

**Langkah yang tampil di layar:** cek alat & ambil video → pelajari gambar per frame → interview & tulis brief → konsep & lembar ketukan → pilih & ukur sumber suara → buat resep, render, ukur, perbaiki → tempel suara ke video.

**Interview-nya:** Claude menceritakan ulang video per detik, lalu bertanya gaya petir, di mana suara dipakai (menentukan kerasnya), momen mana yang terbesar, dan bagaimana akhirnya. Setiap pertanyaan punya saran.

**Di balik layar:** tiap lapisan adalah data: nama, peran, bus, waktu mulai (`at: 5.49`), volume, sumber rekaman (`freesound/…mp3`, potongan mulai 1,59 sepanjang 2,6 dtk), lalu rantai filter (`highshelf 3000 Hz +7 dB`, `highpass 90 Hz`, `lowpass`). Angka akhirnya: −10,14 LUFS, puncak −1 dB, 11/11 pemeriksaan lulus, 65 lapisan. Kalimat kuncinya: Claude tidak bisa mendengar, jadi ia mengukur.

**Ketukan (detik dalam klip):** 0,93 mulai → 1,9–5,2 bola petir membesar → 5,47 hantaman pertama dengan bingkai hitam-putih → 6,5 cincin mengerut jadi bola → 8,53 ledakan utama → 9,0 susulan → hilang.

**Analisis:**
- Ada **hampir hening** tepat sebelum ledakan utama: gambar menggelap sesaat, lalu meledak.
- Urutan skala jelas: kecil → sedang → mengerut → terbesar. Yang terbesar hanya satu.
- Spektrumnya terisi penuh dari 40 Hz sampai 11 kHz pada tiap hantaman; itulah rasa "mahal"-nya.

## 2. Video 2 — Skill "Cursed Butterfly" di Roblox
**Isi:** karakter kelabu polos di peta desa Jepang memakai empat aksi. Menurut user, ini contoh hasil yang bisa didapat dari Claude.

| Aksi | Ketukan (detik video) | Yang membuatnya enak |
|---|---|---|
| Lompat ganda | 2,2–2,6 | Cincin angin putih di bawah kaki, hilang < 0,4 dtk |
| Pukulan udara | 4,7 kilat → 5,4 ledakan → 5,9 bersih | Dua tahap: tanda kecil dulu, ledakan belakangan |
| Hantaman tanah | 6,6–7,4 jongkok diam → 7,4 bintang 1 frame → 7,5–8,0 ledakan → asap hitam sampai 9 | **0,8 dtk diam** membuat ledakannya terasa besar |
| Dash | 9,6–10,0 merunduk → 10,1 kilat → 10,25–10,55 melesat dengan jejak merah-putih → 10,67 bintang 4 sudut → 10,9 ledakan → cincin → gelap | Alur yang sama dengan Cutlass Lunge |

**Pola warna:** putih (inti) → merah / merah muda → hitam. Terang lebih dulu, gelap tinggal paling lama. Kupu-kupu kecil menjadi ciri khas yang selalu muncul.

**Animasi:** karakternya tanpa tekstur, tetapi posenya tetap terbaca: jongkok dalam, badan memanjang, satu tangan di depan.

**Audio:** didominasi musik (ketukan bas tiap ±0,66 dtk), jadi SFX aslinya tidak bisa dipisahkan dan tidak dijadikan acuan.

**Tidak dipakai:** warna merah-hitam dan tema kutukan (keluar dari Pirate Murni), ledakan yang menutup layar, jumlah partikelnya.

## 3. Video 3 — Metode Sound Design Game Roblox
**Isi:** pembuat game memperlihatkan cara timnya membuat suara dengan Claude, OpenRouter, dan Roblox. *(Narasinya belum ditranskrip; catatan ini dari gambar, teks layar, dan pengukuran suaranya.)*

**Teks prompt yang tampil (intinya):** minta rancangan suara berlapis untuk benda yang dijelaskan; pecah menjadi transient, mechanism, body, sub, dan tail; tiap lapisan diberi sumber, rentang nada, tekstur, dan waktu; lalu satu prompt siap tempel per lapisan beserta saran volume. Versi kita: [[Animation_VFX_SFX_Workflow]] 5.2.

**Yang terlihat di layar Claude-nya:**
- Ada **juri** yang memberi nilai 1–10 untuk tiap suara dan catatan (contoh: hantaman terlalu keruh, suara isi ulang terlalu pelan). Suara diperbaiki per putaran sampai 6–8 dari 10. Halaman model audio di OpenRouter menunjukkan jurinya kemungkinan model AI yang bisa mendengar.
- Dibuat file banding: **suara lama, jeda, suara baru**.
- Suara barunya adalah **lapisan rekaman asli Pro Sound Effects**, bukan suara buatan AI.
- Suara lama dicadangkan dulu, lalu tes Play.

**Ukuran suara senjatanya (28–40 dtk):** luruh 20 dB dalam 190–260 ms, selisih puncak dan rata-rata 17–20 dB (sangat tajam), tenaga tersebar 100 Hz–6 kHz, hampir tanpa sub.

## 4. Video 4 — Sword Dash Sea of Thieves (gaya tebasan Cutlass)
**Isi:** video pendek berisi tiga varian sword dash (`videoplayback.mp4`, 61 dtk, kiriman user 2026-12-20). Ini acuan gaya gerak Cutlass.

| Tahap | Waktu (varian di atas batu, 42,6–43,6) | Pose |
|---|---|---|
| Menahan | sampai 42,87 | Berdiri agak tegak, pedang **dua tangan setinggi mata**, bilah mendatar melewati kepala ke sisi seberang |
| Lepas | 42,9–43,1 | Badan melompat maju, bilah masih di atas kepala |
| Menebas | 43,1–43,4 | Bilah berputar lewat atas lalu turun diagonal ke sisi seberang; badan melipat ke depan |
| Pulih | dash biasa: ±4,4–5,3 | Membungkuk dalam, pedang rendah, diam ±0,9 dtk, baru berdiri |

**Analisis:**
- Sapuan pedangnya hanya ±0,1–0,2 dtk; sisanya pose yang ditahan. Itu sebabnya terbaca jelas.
- Jejaknya satu baji putih tembus pandang tipis, tanpa kilat atau ledakan. Cocok dengan VFX ringan kita.
- Jeda membungkuk adalah harga skill-nya: kuat, tetapi pemain terbuka sesudahnya.

**Yang diubah untuk game kita:** menembus beberapa musuh dan lebih jauh (permintaan user); membungkuknya dipendekkan jadi ±0,5 dtk *(AI)*.

## 5. Yang Diambil
- [x] Interview singkat, lembar ketukan, resep berbentuk data, ukur lalu perbaiki (video 1).
- [x] Diam sebelum hantaman, kilat sangat singkat, terang lalu gelap (video 1 & 2).
- [x] Lima lapisan dan rekaman asli sebagai lapisan utama (video 3).
- [ ] **Juri AI yang bisa mendengar** (video 3): menutup kelemahan terbesar agen. Butuh akun & API key OpenRouter milik user dan ada biayanya. *Menunggu keputusan user.*
- [x] Gaya gerak sword dash: tahan di atas bahu, tebasan diagonal, membungkuk (video 4).

## 6. Hasil Jadinya (2026-12-20)
- **Cutlass Slash Dash `v2` disetujui user** ("oke sudah cocok") dan terpasang di Main Game sebagai Active Skill Cutlass Tier 3. Rasa dan suaranya di dalam game belum dinilai user.
- Dari video 4: pose menahan, tebasan diagonal, jeda membungkuk. Dari video 1–3: lembar ketukan, suara berlapis yang diukur, VFX ringan.
- Angka & cooldown: [[Ship_Components_and_Tools]] 6.1. Riwayat revisi & patokan gaya: [[Animation_VFX_SFX_Workflow]] 7. Cara kerja kodenya: [[System_Notes]] (cari "Slash Dash").
