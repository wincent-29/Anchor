# Map & Exploration

> [!NOTE]
> **Status:** Planned (Blueprint — Belum Ada Implementasi di `code/src/`)  
> Terkait: [[00_Start_Here]] | [[Core_Loop_and_Progression]] | [[Ship_and_Fortress]] | [[Entities_and_AI]] | [[World_and_Enemies]]

## 1. Struktur Grid Hexagonal (Pointy-Top)
- Dunia lautan berbentuk grid **hexagonal pointy-top** tersusun dalam cincin konsentris dari pusat keluar.
- **Tipe Sel Grid:** `[F]` Fortress | `[I]` Pulau | `[~]` Lautan Kosong.
- **Jumlah Sel per Layer:**
  - **Layer 1 (Pusat):** `1` grid (selalu Fortress `[F]`).
  - **Layer 2:** `6` grid mengelilingi Layer 1 (contoh: 4 pulau, 2 kosong).
  - **Layer 3:** `12` grid mengelilingi Layer 2 (contoh: 6 pulau, 6 kosong).
  - **Layer `N` (`N ≥ 2`):** `6 × (N - 1)` grid per cincin.

```text
Struktur Layer (3 Layer):        Contoh Hasil Generate:
      [3]   [3]   [3]                  [I]   [I]   [~]
   [3]   [2]   [2]   [3]            [~]   [I]   [I]   [I]
[3]   [2]   [1]   [2]   [3]      [I]   [~]   [F]   [I]   [~]
   [3]   [2]   [2]   [3]            [~]   [I]   [~]   [~]
      [3]   [3]   [3]                  [I]   [~]   [I]
```

## 2. Algoritma Map Generation
1. Tentukan total jumlah layer berdasarkan **Game Mode** yang dipilih ([[World_and_Enemies]]): **Easy = 3 Layer**, **Medium = 3 Layer**, **Hard = 4 Layer**, **Extreme = 4 Layer**.
2. Tentukan kuota `[I]` (pulau) dan `[~]` (lautan kosong) per layer sesuai Game Mode, lalu acak posisinya dalam cincin masing-masing.
3. **Smart Prefab Placement:** Isi setiap grid `[I]` dari daftar prefab pulau secara terkontrol — hindari menempatkan prefab pulau yang identik bersebelahan dan sesuaikan tingkat kesulitan/kualitas dengan nomor layer (makin luar makin bagus & berbahaya).

## 3. Sistem 2 Jenis Kabut & Progresi Layer
| Jenis Kabut | Lokasi | Fungsi & Kondisi Hilang |
| :--- | :--- | :--- |
| **Exploration Fog** (Kabut Jarak Pandang) | Di dalam layer yang sudah terbuka (misal Layer 2 setelah Fort Beacon nyala) | Membatasi jarak pandang agar lautan terasa luas. **Hilang di sekitar pulau** setelah Beacon pulau tersebut dinyalakan. |
| **Boundary Fog** (Kabut Tebal / Border) | Menutupi layer luar yang masih terkunci (misal Layer 3 saat membersihkan Layer 2) | Berfungsi sebagai batas keras (*world border* ala *99 Nights in the Forest*). **Terbuka** setelah seluruh Beacon di layer sebelumnya selesai dinyalakan. |

- **Alur Progresi:**
  1. Mulai di Layer 1 -> siapkan Fort & nyalakan **Fort Beacon** -> membuka Layer 2.
  2. Jelajahi semua pulau di Layer `N` & nyalakan seluruh Beacon -> membuka Boundary Fog ke Layer `N + 1`.

## 4. Klasifikasi Pulau & Aturan Kumulatif
- **Isi Dasar Pulau:**
  - **Wajib ada:** Container resource (kayu, makanan, amunisi) & musuh darat.
  - **Opsional/Acak:** Tools (di *fixed spawn spots* yang bisa zonk atau berisi tool acak sesuai tier area), Treasure, musuh laut (vessel), dan [[Entities_and_AI|Fortress Garrison NPC]] untuk diselamatkan.
- **Aturan Kumulatif (Wajib):** Pulau dengan tipe/angka lebih tinggi **harus** memiliki area, resource, treasure, musuh, dan peluang spawn lebih besar **serta** mewarisi mekanik/gimmick dari tipe pulau di bawahnya.

| Klasifikasi | Karakteristik Utama |
| :--- | :--- |
| **Lautan Kosong `[~]`** | Area perairan terbuka untuk navigasi, musuh roaming, dan Random Events. |
| **Pulau Tipe 1** | Pulau kecil fokus resource; tools jarang, treasure minimal. |
| **Pulau Tipe 2** | Memiliki quest untuk hadiah resource/treasure/tools dan/atau struktur bangunan *man-made*. |
| **Pulau Tipe 3** | Event/cerita lebih panjang & seru (contoh: membantu peradaban yang sedang diserang). |
| **Chained Island** | Quest/cerita berlanjut melintasi beberapa pulau (**maksimal 1 rantai per sesi**). Urutan bebas (misal `1→3→2`, `3→3→1`, `1→1→3`) asalkan melibatkan minimal satu Tipe 3. |
| **Final Island** | Di layer terluar; **terkunci** sampai seluruh pulau lain dijelajahi. Dijaga banyak musuh vessel. Tujuan tunggal: mengambil tools tier tertinggi & buff akhir sebelum **Final Siege**. |

## 5. Beacon, Panel Misi Pulau & Hex Map UI
- **Beacon Pulau:** Penanda progres; menyala setelah requirement pulau selesai (bervariasi dari membersihkan musuh hingga mengalahkan armada).
- **Mission Panel Kontekstual:** UI panel kecil hanya menampilkan misi pulau yang **sedang dipijak** pemain. Otomatis tertutup saat pemain meninggalkan pulau (anti-overwhelm).
- **Hex Map UI:** Menampilkan peta dalam format grid segi-6 lengkap dengan status kabut, pulau yang sudah/belum menyala Beacon-nya, serta posisi kapal/pemain saat ini.

## 6. Random Events di Lautan
- Terjadi dinamis selama pelayaran antar pulau agar lautan tidak pernah sepenuhnya aman:
  - **Cuaca & Lingkungan:** Kabut Tebal, Badai.
  - **Ancaman Laut:** Monster Laut (contoh: Kraken).
  - **Aggressive Wave:** Gelombang kapal musuh yang langsung menyerang kapal pemain (wajib terpicu **hanya saat semua pemain berada di dekat kapal** — detail di [[Entities_and_AI]]).
- Daftar lengkap event direncanakan di [[World_and_Enemies]].
