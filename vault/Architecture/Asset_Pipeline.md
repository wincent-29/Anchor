# Architecture: Asset Pipeline

> [!NOTE]
> **Status:** In Progress — alur UI Figma → `StarterGui` & alur 3D Blender 5.3 lokal → `.glb` → Open Cloud sudah jalan & terverifikasi (2026-12-11)  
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

### D. 3D Models (`Blender` 5.3 Lokal → Open Cloud → Studio)
- **Gaya Visual:** *Stylized low-poly* kartun kayu hangat (selaras [[Ref_Ship_Beginner_Hull]] & [[Ref_UI_Pirate_Sailing_HUD]]), dan lautan **semi-stylized ala *Sea of Thieves*** (keputusan user 2026-12-11).
- **Preferensi Tool User (2026-12-11):** Bangun model di **Blender 5.3 lokal** (`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`), ekspor `.glb` (beserta file `.blend` sumber) ke `code/assets/models/`, lalu kirim ke Studio via Open Cloud (`rbx-import-asset`). **Jangan pakai Ropilot dan jangan generate mesh langsung di Studio MCP.**
- **Tahap Produksi:** Mulai dari **blockout** untuk uji skala gameplay (lebar dek kapal, jarak meriam, ukuran pulau hex) sebelum *polishing* detail.
- **Alur Impor & Perbaikan Wajib (`rbx-import-asset`):**
  1. Cek batas segitiga (maks 20.000 tris/mesh; maks 256 bone/Skinned Mesh). Simpan `.blend` & ekspor `.glb` (Y-up, PBR embedded) ke `code/assets/models/` (folder sudah di-approve di MCP Permissions Place 2).
  2. Upload lewat `open_cloud_invoke` (`POST /assets/v1/assets`, `assetType: "Model"`) → poll operasi → `insert_asset` di mode Edit.
  3. **Verifikasi & perbaiki selalu:** glTF/GLB datang pada skala `1 m = 1 stud` (kalikan `1 / 0.28` ≈ `3.5714×`), rotasi Y acak, `Anchored = false`, dan warna polos tanpa tekstur sering di-reset ke abu-abu `(163, 162, 165)` (pulihkan dari nilai sRGB). Tutup edit dengan `ChangeHistoryService:SetWaypoint`.
  4. **Jebakan runtime:** `SurfaceAppearance.ColorMap` tidak bisa dibaca `LocalScript` (lacking capability Plugin) — catat ID tekstur di `Config` bila perlu dipakai ulang di skrip klien.
- **Aset 3D Blender yang sudah di-upload** (sumber: `code/assets/models/`):

  | Aset | Asset ID Model | Lokasi di Place 2 | Catatan |
  |---|---|---|---|
  | `PirateBarrel` | `139578843051711` | `Workspace.PirateBarrel` (uji impor) | 1.696 tris, 4 mesh, tinggi 3.50 studs |
  | `OceanPatch` | `104191155213467` | `ReplicatedStorage.Assets.OceanPatch` | 392 tris, 225 bone, `280×280` studs (`ColorMap 88191008461045`, `NormalMap 137112689860852`, `RoughnessMap 75366556833955`) |

- **Ramah Mobile:** Jaga *triangle count* rendah, minimalkan jumlah material/draw calls, atur `CollisionFidelity` efisien (`Box`/`Hull`).
- **Tagging:** Setelah diimpor ke Roblox Studio sebagai prefab, pasang `CollectionService` Tags & Attributes sesuai [[Rojo_and_MCP_Workflow]].

### E. VFX (`Native Roblox` — Wajib)
- **DILARANG** memakai simulasi berat dari Blender (fluid/smoke bake/flipbook raksasa).
- Wajib pakai sistem native Roblox: `ParticleEmitter`, `Beam`, `Trail`, `Highlight`, dan `TweenService` (ringan di mobile, mudah di-pool & dikontrol via skrip).
- Batasi `Rate` & jumlah partikel aktif secara adaptif jika kualitas grafis mobile rendah.
