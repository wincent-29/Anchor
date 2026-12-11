# Architecture: Asset Pipeline

> [!NOTE]
> **Status:** Planned (Standar Produksi Aset)  
> Terkait: [[00_Start_Here]] | [[01_LLM_Rules]] | [[Rojo_and_MCP_Workflow]] | [[_Reference_Template]]

## 1. Alur Kerja Aset End-to-End
```text
[Gemini / Video / Game Ref]
        │
        ▼
[vault/References/]  ──► Bedah mekanik, layout, gaya & "Takeaways"
        │
        ├──► UI & 2D Icons  ──► [Figma] ──► Export PNG/9-Slice ──► Roblox Studio UI
        ├──► Audio & SFX    ──► [ElevenLabs] ──► Trim/Normalize ──► Upload Audio + Pitch Variance
        ├──► 3D Low-Poly    ──► [Blender] ──► Blockout -> Stylized Low-Poly -> FBX/GLTF ──► Studio Prefab (+ Tags)
        └──► VFX & Animasi  ──► [Native Roblox] (ParticleEmitter, Beam, Trail, TweenService)
```

## 2. Standar per Jenis Aset

### A. Referensi (`Gemini` -> `vault/References/`)
- Setiap gambar referensi (termasuk hasil generate Gemini), video, atau link game disimpan & dibedah memakai [[_Reference_Template]].
- Wajib punya tautan `[[wikilinks]]` ke file `Design/` terkait agar keputusan visual langsung menyatu dengan desain.

### B. UI & 2D Art (`Figma`)
- **Tema & Layout (Preferensi User — [[Ref_UI_Thematic_Layout_and_Lobby]], [[Ref_UI_Pirate_Sailing_HUD]]):**
  - Tema bajak laut konsisten (kayu, tali, perkamen, kain layar/pita, kompas, kuningan/emas, besi tua) — **hindari** tampilan flat/minimalis korporat.
  - **Layout minimal & tidak overwhelm:** tengah layar terbuka, tombol tepi rapi (±3 per sisi), modal fokus satu tugas dengan latar `BlurEffect`, serta pola **3D Stage Preview** untuk Shop/Class/Ship dan **Master-Detail** untuk Quests.
- **Ramah Mobile:** Tombol ukuran nyaman disentuh jari (≥44px), tata letak responsif (`UIAspectRatioConstraint`, `UIScale`, `UIListLayout`), hindari teks kecil menumpuk.
- Gunakan **9-Slice** (`SliceCenter`) untuk panel/bingkai berornamen & tombol pita agar tajam di semua resolusi tanpa boros tekstur.
- **Animasi UI (`TweenService`):** Ikuti spesifikasi [[Ref_UI_Animation_System]] — durasi *snappy* (`0.15–0.30s`), 4 container *HUD Retraction*, `BlurEffect` modal, *camera overlay* untuk 3D Stage, pembatalan tween saat klik cepat, dan hindari *nested* `CanvasGroup` di mobile.

- **Alur Figma → Roblox Studio (UI)** *(dipakai sejak 2026-12-11)*:
  1. Di Figma, buat potongan **tanpa teks** dari tiap bingkai/tombol (section `RobloxExport` di halaman `Lobby HUD v2`); teks tetap `TextLabel` di Studio.
  2. Ekspor PNG 2x. Ekspor lewat Figma MCP datang di atas **latar putih** → buang latar (color-to-alpha terhadap warna sudut, hanya area yang tersambung ke tepi). File di `code/assets/ui/` (asli di `raw/`).
  3. Upload sebagai Image (Studio MCP `upload_image` dari `http://localhost`, karena URL Figma ditolak) → dapat `rbxassetid`.
  4. Bangun objeknya di `StarterGui` (ImageLabel/ImageButton; panel memakai 9-slice: `ScaleType = Slice`, `SliceScale = 0.5` karena 2x). Kode hanya menyambung lewat nama.
  - **Jebakan:** ScreenGui wajib `ZIndexBehavior = Sibling`; gambar latar jangan dipasang di dalam TextLabel (anak menimpa teks induk); isi kontainer ber-`UIListLayout` dipisah ke frame dalam agar latar tidak ikut diatur layout. Aset Image tidak bisa dihapus dari Roblox — upload hanya yang sudah final.
- **Aset UI Style C yang sudah di-upload** (sumber: `code/assets/ui/`):

  | Potongan | Asset ID | SliceCenter (px) |
  |---|---|---|
  | Medallion | `rbxassetid://100721974108823` | — |
  | WaxSeal | `rbxassetid://135761698781382` | — |
  | Panel | `rbxassetid://101124266439118` | `52, 52, 526, 580` |
  | HeaderPlaque | `rbxassetid://114119666748192` | — |
  | Ribbon | `rbxassetid://124218359670713` | `44, 34, 402, 142` |
  | PlayScroll | `rbxassetid://103513137610368` | — |
  | CurrencyFrame | `rbxassetid://136106546767598` | `52, 44, 502, 132` |
  | WoodButton | `rbxassetid://93173260250362` | — |
  | Row | `rbxassetid://88634101039668` | `60, 30, 398, 84` |
  | Icon Classes / Inventory / Invite | `rbxassetid://122919063624617` / `124475215780844` / `88097319354594` | — |
  | Icon Logbook / Shop / Quest | *belum diekspor* (masih glyph emoji) | — |

### C. Audio & SFX (`ElevenLabs`)
- Fokus pada SFX *crunchy* & memuaskan (*cannon fire*, *perfect hit ding*, *wood repair hammer*, *water leak splash*, *beacon light*, *UI wooden click*).
- **Anti-Repetitif (Wajib di Kode):** Variasikan `PlaybackSpeed` (misal `0.92 – 1.08`) setiap kali memutar SFX berulang (tembakan, perbaikan, langkah, hit).

### D. 3D Models (`Blender`)
- **Gaya Visual:** *Stylized low-poly* kartun kayu hangat ala *Sea of Thieves* (siluet kuat, warna kontras, mudah dibaca dari jarak jauh / Drone View; selaras dengan [[Ref_Ship_Beginner_Hull]] dan gaya UI [[Ref_UI_Pirate_Sailing_HUD]]).
- **Tahap Produksi:** Mulai dari **blockout** untuk uji skala gameplay (lebar dek kapal, jarak meriam, ukuran pulau hex) sebelum *polishing* detail.
- **Ramah Mobile:** Jaga *triangle count* rendah, minimalkan jumlah material/draw calls (gunakan *color palette atlas* bila memungkinkan), atur `CollisionFidelity` efisien (`Box`/`Hull` alih-alih `PreciseConvexDecomposition` kecuali perlu).
- **Tagging:** Setelah diimpor ke Roblox Studio sebagai prefab, pasang `CollectionService` Tags & Attributes sesuai [[Rojo_and_MCP_Workflow]].

### E. VFX (`Native Roblox` — Wajib)
- **DILARANG** memakai simulasi berat dari Blender (fluid/smoke bake/flipbook raksasa).
- Wajib pakai sistem native Roblox: `ParticleEmitter`, `Beam`, `Trail`, `Highlight`, dan `TweenService` (ringan di mobile, mudah di-pool & dikontrol via skrip).
- Batasi `Rate` & jumlah partikel aktif secara adaptif jika kualitas grafis mobile rendah.
