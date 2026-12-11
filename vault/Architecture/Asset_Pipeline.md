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
