# Brief agen: pose kunci musuh
Proyek: `C:/Users/wince/Documents/RobloxGame`. Bahasa Indonesia. Tugasmu **pose kunci diam** (gambar), BUKAN klip animasi, dan belum dipasang ke Studio.

**Ketentuan user:** gerak sederhana saja, tidak perlu keren atau bergaya, tetapi mulus, tidak aneh, dan tidak kaku. "Orang ini terlihat normal?" adalah pertanyaan utamanya.

## Baca dulu
- `code/assets/animations/enemies/kit.py` (dokumen di atasnya = cara menulis pose). Contoh: `poses/Skeleton.py` (hanya uji alat, bukan contoh mutu).
- `vault/Architecture/Animation_VFX_SFX_Workflow.md` bagian 0.3 saja, dan `vault/Architecture/Combat_Feel_Rules.md` 2.7, 2.8, 2.10, 2.13 (cari judulnya, jangan baca utuh).
- Kartu gerak: `vault/Content_Lists/World_and_Enemies.md`, judul "Animasi Skeleton".
- Gambar model: `code/assets/models/previews/Skeletons_ingame.jpg`.

## Cara kerja
1. Tulis `poses/<EnemyId>.py` → `POSES = dict(...)`. Impor `from kit import P`.
2. `python code/assets/animations/enemies/kit.py <folder scratchpad>/<nama>.png <EnemyId> [Pose ...]` (±3–10 dtk; Blender sudah antre otomatis satu per satu; jangan menjalankan Blender dengan cara lain).
3. **Buka gambarnya dengan Read dan nilai jujur.** Tulis 3 hal terjelek, perbaiki, ulangi sampai bersih. Lolos angka bukan berarti bagus. Lihat kelima kolom, termasuk atas & belakang.
4. Baris `PERIKSA` dan `tembus` wajib bersih. `LIHAT` = buka gambarnya, boleh lolos bila tampak wajar. Angka tembus kecil (sampai ±20 segitiga) di senjata>lengan sendiri atau lengan>kain yang tidak terlihat di gambar boleh, sebutkan di laporan.

## Aturan
- Serangan selalu TEGAK: lutut tumpu ringan, pinggul tidak turun. Kuda-kuda sama dari ancang-ancang sampai akhir satu serangan (letak telapak tidak berpindah), kaki tidak bersilang.
- Badan memimpin: pinggul lalu dada berputar ke belakang saat ancang-ancang, melewati ke depan saat kena. Akhir tebasan: bilah terbawa ke samping badan, melewati arah dada.
- Mata bilah menghadap arah ayunan (`edge`). Kepala tetap menatap sasaran (`head` yaw ±0).
- `Idle` santai (`calm=True`): siku turun, tangan kosong menggantung wajar, kaki sedikit terbuka dan tidak simetris kaku. Senjata berat & senapan: dua tangan (`grip`).
- Hantaman jatuh tegak lurus di tengah badan (`slam=True`), kedua tangan di garis tengah.
- Pose tiap serangan: `<Nama>_Windup`, `<Nama>_Hit`, `<Nama>_End`. Serangan berikutnya harus wajar dimulai dari `_End` sebelumnya.
- Setiap pose diberi `note='...'` singkat: apa yang harus terbaca.
- Hanya sentuh berkas pose milikmu. Jangan ubah `kit.py`, `render.py`, vault, kode game, Studio, atau git; bila alatnya kurang, laporkan.
- Jangan menulis komentar panjang; berkas pose rapi dan pendek.

## Laporan akhir (singkat)
Berkas yang dibuat, path gambar terakhir, hasil `PERIKSA`/`tembus` yang tersisa beserta alasannya, dan hal yang menurutmu masih lemah. Jujur; jangan menulis "sempurna".
