# Architecture: Asset Pipeline

> **Status:** Aktif — alur UI Figma Style C → `StarterGui` & alur 3D Blender 5.3 lokal → `.glb` PBR → Open Cloud → Studio sudah terverifikasi.

## A. Referensi Baru (`vault/References/`)
- Gambar kiriman user disimpan di `References/Images/` (video di `References/Videos/`, tidak di-commit) dan dibedah di `References/Ref_*` memakai [[_Reference_Template]] lengkap dengan blok **Deskripsi gambar** + tautan `[[wikilinks]]` ke file `Design/` terkait. Agen **wajib melihat gambarnya langsung** saat membuat hal yang terkait (`AGENTS.md` 1). Keputusan yang disetujui tetap **wajib** di-merge (gaya dunia → [[World_Art_Rules]]; mekanik & ukuran → `Design/`). Referensi yang sudah selesai di-merge dipindahkan ke `References/Archive/`.

## B. UI & 2D Art (`Figma` → `StarterGui` Studio)
- **Gaya Resmi = Style C:** Perkamen tropis cerah bertepi aus/lukisan tangan, kuningan, kayu madu, segel lilin merah, teks serif merah marun. Tengah layar selalu terbuka; tombol mobile ≥ 44 px; panel & pita memakai **9-Slice**; teks tetap `TextLabel` + `UIStroke` (bahasa Inggris).
- **Gaya Ikon:** Objek bajak laut ilustratif 3D agak "gemuk" agar siluetnya jelas di HP, *soft/cel shading* satu arah cahaya, outline gelap tegas, warna hangat (kayu/emas/merah/perkamen — **hindari biru/toska dominan** agar kontras di atas laut), cukup 1 detail khas per ikon.
- **Ikon barang = model 3D asli (keputusan user 2026-12-18):** kapal & komponen di Shop, Inventory, Mystic, dan kartu ditampilkan dari model game lewat `ViewportFrame` (bukan ikon gambar), kamera 3/4 dari haluan, cahaya hangat satu arah, latar transparan, model di-*fit* ke kotak dengan sedikit ruang. Untuk mockup Figma dipakai render Blender dengan gaya sama: skrip `code/assets/ui/renders/` (hasil `Ship/Hull/Helm/Sail/Cannon/Barrel.png`, outline gelap tipis). Ikon gambar 2D hanya untuk tab, mata uang, dan buff.
- **Panel wajib rapi di dalam border (keputusan user 2026-12-18):** `Panel` selalu `ScaleType = Slice` (`SliceCenter 52,52,526,580`, `SliceScale 0.5`) supaya tepinya tetap tipis berapa pun ukurannya; isi diberi jarak aman **≥ 44 px** dari tepi panel (HP ≥ 32 px). Daftar yang lebih panjang = `ScrollingFrame` yang memotong di batas aman, tampilkan baris/kartu utuh saja. Tidak ada elemen yang menembus border.
- **Papan judul (`HeaderPlaque`) dikalemkan (keputusan user 2026-12-18):** kilau emasnya terlalu ramai dan judul sulit dibaca. Pakai versi lebih gelap/redup (`ImageColor3` ±`180,160,140` atau potongan baru), judul krem `255,243,214` + `UIStroke` cokelat tua 3 px.
- **Animasi UI (`Shared/Ui/HudMotion`):** Durasi *snappy* (`0.15–0.30s`), *4-way HUD retraction*, `BlurEffect` + dim modal, *tilt-settle* & *modal swap* (tanpa tumpuk), pembatalan tween saat klik cepat, hindari *nested* `CanvasGroup` di mobile.
- **Alur Impor Figma → Studio:**
  1. Ekspor potongan **tanpa teks** PNG `2x` (`code/assets/ui/`, buang latar putih dari sudut bila lewat Figma MCP).
  2. Upload sebagai **Image** (`upload_image` via `http://localhost` atau Open Cloud `assetType: "Image"`, jangan `"Decal"`).
  3. Rakit sebagai objek nyata di `StarterGui` (`ScaleType = Slice`, `SliceScale = 0.5` karena `2x`).
  - **Jebakan:** `ScreenGui.ZIndexBehavior = Sibling`; jangan taruh gambar latar sebagai anak `TextLabel`; pisahkan frame isi ber-`UIListLayout` dari gambar latar. Upload hanya gambar final.
- **Aset UI Style C Terupload (`code/assets/ui/`):**

  | Potongan | Asset ID | SliceCenter (px) |
  |---|---|---|
  | Medallion / WaxSeal | `rbxassetid://100721974108823` / `135761698781382` | — |
  | Panel | `rbxassetid://101124266439118` | `52, 52, 526, 580` |
  | HeaderPlaque / PlayScroll / WoodButton | `rbxassetid://114119666748192` / `103513137610368` / `93173260250362` | — |
  | Ribbon | `rbxassetid://124218359670713` | `44, 34, 402, 142` |
  | CurrencyFrame / BlackPearlFrame | `rbxassetid://136106546767598` / `83214087647471` | `52, 44, 502, 132` |
  | Row | `rbxassetid://88634101039668` | `60, 30, 398, 84` |
  | Icon Pearl / BlackPearl | `rbxassetid://86573359882748` / `128581324134393` | — |
  | Icon Classes / Inventory / Invite | `rbxassetid://122919063624617` / `124475215780844` / `88097319354594` | — |
  | Play: PlayPanelWide / StagingBar | `rbxassetid://99318444331239` / `79434940226904` | — (Stretch) |
  | Play: CardDefault / CardSelected / CardLocked | `rbxassetid://82079903472045` / `122565389811749` / `133099756172819` | — (Stretch) |
  | Play: SlotFilled / SlotEmpty / SlotLocked / SlotAi | `rbxassetid://73886029062901` / `117990936179376` / `72963056054838` / `133831031450703` | — (Stretch) |
  | Play: ButtonRed / ButtonRedSmall / ButtonWood / ButtonWoodSmall / SquareWood | `rbxassetid://121896916241581` / `70606885133340` / `98585668345700` / `95165066650918` / `73813227227315` | — (Stretch) |
  | Play: RowPlain / StatTile / SegmentTray | `rbxassetid://137926001787916` / `136804539184083` / `135014701250436` | — (Stretch) |
  | Play: CompassMark / RopeH / RopeV / RopeHang | `rbxassetid://102204157888528` / `96337311110127` / `129900202458810` / `78908279014695` | — (Stretch) |
  | Play: ModeEasy / Medium / Hard / Extreme | `rbxassetid://98854099821110` / `77029703452365` / `140231731886880` / `115204722572684` | — (Stretch) |
  | Play: IconLock / Cannon / Hammer / Star | `rbxassetid://82599751830475` / `129269340468515` / `130239775872696` / `80364574061999` | — (Stretch) |
  | Icon Logbook / Shop / Quest | *belum diekspor* (sementara glyph) | — |

## C. Audio (`ElevenLabs`) & VFX (`Native Roblox`)
> Cara kerja lengkap (lapisan suara, prompt, pengukuran, animasi): [[Animation_VFX_SFX_Workflow]].
- **Audio:** Fokus SFX *crunchy* (tembakan meriam, *perfect hit ding*, palu kayu, cipratan bocor, klik kayu UI). Wajib variasikan `PlaybackSpeed` (`0.92–1.08`) di kode agar tidak repetitif.
- **VFX:** Dilarang bake simulasi berat dari Blender. Wajib native Roblox (`ParticleEmitter`, `Beam`, `Trail`, `Highlight`, `TweenService`) dengan batas partikel ramah mobile.

## D. 3D Models (`Blender 5.3 Lokal` → `.glb` PBR → Open Cloud → Studio)
- **Aturan Utama:** Semua model (bangunan, benteng, dermaga, tebing, pohon, prop, kapal) dibuat di `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` dengan tekstur PBR lembut sesuai [[World_Art_Rules]] bagian 1 (**Base Color + Normal + Roughness**, + Metallic untuk logam) pada skala `scale_length = 1.0` (`1 unit = 1 stud`), disimpan `.blend` + `.glb` di `code/assets/models/`. Jangan pakai Ropilot / mesh generator Studio. Laut tetap semi-stylized Skinned Mesh.
- **Anggaran Tekstur & Geometri *(AI)*:**
  - Tekstur `1024×1024` untuk trim sheet bersama / aset hero; `512×512` untuk prop kecil. Gunakan ulang trim sheet antar-model agar hemat memori HP. Bake shader prosedural ke gambar PNG sebelum ekspor.
  - Bentuk utama & bingkai memakai geometri nyata + **bevel**; detail mikro di Normal map. Target: modul tebing/pantai `500–3.000` tris, prop kecil `500–2.000` tris, pohon/prop besar `2.000–6.000`, potongan kit bangunan `100–1.000`, satu bangunan rakitan utuh termasuk interior `3.000–10.000` (Crew Hall/Fort boleh sampai ±`30.000` total) (batas keras `20.000` tris/mesh, `256` bone/Skinned Mesh).
- **Alur Impor & Perbaikan Wajib:**
  0. **Sebelum ekspor:** `source/zfight.py` harus lolos ([[World_Art_Rules]] 1.1). Skrip lama (Lobby, kapal) belum memanggilnya: pasang saat skrip itu dijalankan lagi.
  1. Upload via `open_cloud_invoke` (`POST /assets/v1/assets`, `assetType: "Model"`) → poll operasi → `insert_asset` di mode Edit.
  2. Reset rotasi Y acak dari `insert_asset`, set `Anchored = true`, atur `CollisionFidelity` efisien (`Box`/`Hull` atau Part kolisi tak terlihat untuk bangunan).
  3. Untuk daun/pelepah *alpha cutout*: di Blender sambung `TexImage.Alpha → Math(GREATER_THAN, 0.5) → PrincipledBSDF.Alpha` (+ *edge color bleed* pada piksel transparan); di Studio set `SurfaceAppearance.AlphaMode = Enum.AlphaMode.Transparency`, `DoubleSided = true`, `CanCollide = false`, dan **hapus `PackageLink`** pada master prefab. Akhiri dengan `ChangeHistoryService:SetWaypoint`.
  4. **Jebakan runtime:** `SurfaceAppearance.ColorMap` tidak bisa dibaca `LocalScript` — simpan ID tekstur di `Config` jika dibutuhkan klien.
- **Aset 3D Terupload (`code/assets/models/`):**

  | Aset | Asset ID Model | Lokasi | Catatan & ID Tekstur PBR |
  |---|---|---|---|
  | `PirateBarrel` | `139578843051711` | Place 2 `Workspace.PirateBarrel` | 1.696 tris, 4 mesh, tinggi 3.50 studs |
  | `OceanPatch` (v2) | `131114822466717` | Place 1 & 2 `ReplicatedStorage.Assets` | 288 tris, 169 bone, `288×288` studs, tekstur berulang tiap 72 stud (Col `75189364254085`, Nrm `111904985487310` (diunggah terpisah, dipasang manual), Rgh `80966154659108`). Setelah impor: `ScaleTo` ×3,5714, kosongkan `MetalnessMap`. Skrip: `source/ocean_tex.py`, `source/ocean_patch.py` |
  | `AO_CanopyTree` | `87959916042294` | Place 1 `ReplicatedStorage.Assets.Nature` | 4.921 tris, 3 mesh, `28.2×26.5×25.6` studs (`Bark`: `99688564306332` / `77187807015695` / `85844579319027`; `LeafBranches` Alpha: `95168439267921` / `137307677548415` / `99191726569124`; `FoliageCore`: `129310341479316` / `80421567792651` / `109305040430448`) |
  | `AO_PalmTall` | `107444829385642` | Place 1 `ReplicatedStorage.Assets.Nature` | 2.758 tris, 2 mesh, `18.7×26.8×18.5` studs (`PalmBark`: `108308676190901` / `75960553778234` / `119303606450232`; `PalmFronds` Alpha: `84604243429934` / `117159273647315` / `123081844929184`) |
  | `AO_PalmTwin` | `104812967692905` | Place 1 `ReplicatedStorage.Assets.Nature` | 4.403 tris, 2 mesh, `24.2×23.1×20.0` studs (berbagi tekstur PBR `AO_PalmTall`) |
  | `AO_TropicalBush` | `74420958144966` | Place 1 `ReplicatedStorage.Assets.Nature` | 1.520 tris, 2 mesh, `8.0×4.8×7.3` studs (`LeavesAndFlowers` Alpha: `95685566980173` / `115924911177213` / `131460696272785`; berbagi `FoliageCore`) |
  | `AO_CoastalRock` | `108321397360859` | Place 1 `ReplicatedStorage.Assets.Nature` | 1.178 tris, 1 mesh, `10.6×8.1×9.5` studs (`CoastalRock`: `102550915598241` / `90407382297239` / `122510131586578`) |
  | `FishboneDockKit` (v2) | `73137479799691` | Place 1 `ServerStorage.Assets.FishboneDockGenerator.Kit` + `Lobby.Docks.HarbourPlatform` | 24 modul, 56–3.892 tris per mesh; pivot = permukaan lantai. `DockWood` `1024`: `91833775971644` / `129307630817672` / `93618611629057`. Generator: `code/assets/generators/FishboneDock.luau` (salin manual ke Studio) |
  | `LobbyIsland` | `118115836240026` | Place 1 `Lobby.Island.Meshes` | 13 mesh, ±10 ribu tris total. `Rock`: `100250709840703` / `94969937811970` / `114637141570340`; `Grass`: `96724590523996` / `108198770368489` / `102565049097012`; `Sand`: `87541085824770` / `100047097317076` / `126387264551243`. Skrip Blender & tekstur kedua kit: `code/assets/models/source/` |
  | `LobbyCrewHall` (revisi 3) | `115173797922465` | Place 1 `Lobby.CrewHall` | 21 mesh, 26.492 tris, koordinat mesh = koordinat dunia Lobby. `Plaster` `512`: `132706073220568` / `118442746912471` / `86030120682443`; `RoofTile` `1024×512`: `91113853084457` / `77205758275555` / `80437318584270`; `Paper` (peta, quest, poster kru): `110314881647852` / `128793549334069` / `118440970589429`; `Cloth` `512`: `138852876533107` / `89139362194766` / `70922601298277` ; kayu, logam, & batu berbagi `DockWood`, `DockTrim`, `Rock` |
  | `LobbyPlaza` (rev 2) | `101555305544751` | Place 1 `Lobby.Plaza.*` + `Lobby.Docks.HarbourPlatform` | 25 mesh, 24.726 tris, koordinat lokal per model (depan `-z`). `PostRoof` `1024` (biru, ungu, emas, biru tua): `116655169857552` / `76109272938385` / `82056105098726`; `PostCloth` `512` (ungu, biru langit, marun, lembayung): `81388354388646` / `123913449629353` / `70922601298277`; lainnya berbagi dengan Crew Hall & pulau. `117680342953996` = rev 1, tidak dipakai |
  | `StarterShipKit` (rev 3) | `90854882828140` | Kedua place `ServerStorage.Assets.Ships.StarterShip`; Place 2 `ShipComponents.StarterCannon` | 12 mesh, 8.427 tris, ukuran impor 1:1. `ShipWood` `1024`: `115498328995728` (Normal & Roughness berbagi `DockWood`); `ShipTrim` `512` (besi, kain putih, kaca): `83976892562476` / `132283017273721` / `89475162174147`. Perakit: `code/assets/generators/StarterShip.luau` |
  | `Fortress` | `91822365178312` | Place 2 `ServerStorage.Assets.Fortress` + `.FortGates` | 114 mesh, 61.945 tris (termasuk `Ruin*` & `Tidy*`), nama = `<Bagian>_<Bahan>`, ukuran dari `FortressLayoutConfig`. `FortStone` `1024`: `117434601844679` / `130460157238761` / `76207623297561`; `FortPaving` `1024`: `105101285326581` / `72140779757869` / `90181298755941`; bahan lain memakai tekstur Lobby. Skrip: `code/assets/models/source/fortress.py`, perakit: `code/assets/generators/Fortress.luau` |
  | `DamageMarks` | `110451756085099` | Place 2 `ServerStorage.Assets.DamageMarks` | 10 mesh (5 tingkat × `Dark` + `Edge`), tekstur warna `75561557931584`. Skrip: `source/damage_mark.py`, perakit: `code/assets/generators/DamageMarks.luau` |
  | `Monolith` | `86547415005225` | Place 2 `ServerStorage.Assets.Monolith`, `ReplicatedStorage.Assets.BeaconRing` | 2 mesh, 864 + 384 tris, memakai tekstur `Rock` Lobby. Suara: `BeaconCharge` `74763443042701`, `BeaconBurst` `79774212748546` (`assets/audio/world/beacon_sfx.py`). Skrip: `source/monolith.py`, perakit: `generators/Monolith.luau` |
  | `IslandThreePalms` (batu alami) | `133512894292290` | Place 2 `ServerStorage.Assets.Island_T1_Palms` | 30 mesh, 29.597 tris, memakai tekstur Lobby (`Rock`, `Grass`) & `AO_PalmTall`; pantai `Beach_*` `512`: `107473163571743` / `85268349853635` / `118798683037709` (`source/beach_tex.py`). `132201540252420` (batu bertumpuk), `75132408209983`, `74745498578505` (pantai papan pasir), `126693942125669` (pantai batu), `117609251329670`, `83554113219915`, `85108897581857` = rev lama, tidak dipakai. Skrip: `source/island_model.py`, perakit: `generators/Island.luau` (`ANCHOR_CENTER` diisi angka yang dicetak skrip model) |
  | `IslandMossyHollow` (rev 4) | `90973095996794` | Place 2 `ServerStorage.Assets.Island_T1_MossyHollow` | 27 mesh, 32.559 tris (`89544529803636`, `75186476280541`, `88156803966046` = rev lama, tidak dipakai), tanpa unggahan tekstur baru: `FortMossRock` `93553574792889` (normal & roughness `Rock` Lobby), `Grass`, `Beach_*`, `Bark` milik `AO_CanopyTree`, semuanya digelapkan lewat `SurfaceAppearance.Color`. Tanamannya `MistForest`. Tema: `THEMES` di `source/island_model.py` & `generators/Island.luau` |
  | `MistForest` | `140680684419679` | Place 2 `ServerStorage.Assets.ThemePlants` (`MistGiant`, `MistStilt`, `MistSnag`, `MistFern`, `MistMushroom`, `MistMoss`) | 9 mesh, 416–1.366 tris per tanaman, dua set tekstur `1024` (`textures_mist/`): `MistBark` `124996625261755`, `MistLeaf` + alpha `90570215318075`. `113599952267233`, `112460315021206` = rev lama, tidak dipakai. Dipakai semua pulau bertema Hutan Berkabut. Skrip: `source/mist_forest_tex.py` → `source/mist_forest.py`, perakit: `generators/ThemePlants.luau` |
  | `IslandOldCampsite` (rev 4) | `79587431812177` | Place 2 `ServerStorage.Assets.Island_T1_OldCampsite` | 36 mesh, 32.648 tris, `110798224494886`, `93492777617466`, `121709676111828` = rev lama, tidak dipakai. Bahan sama dengan Mossy Hollow + `Canvas` (= `Cloth` Lobby). Bentuk khas: `source/island_extra_OldCampsite.py` |
  | `IslandVerdantGorge` (rev 6) | `108529490224313` | Place 2 `ServerStorage.Assets.Island_T1_VerdantGorge` | 30 mesh, 26.594 tris. `GorgeCliff` `512`: `137391863075190` / `104044498725857` / roughness `Rock` Lobby; `Water`: `75189364254085` / `111904985487310` / `80966154659108`; `GorgeLeaf` dari `GorgeForest`; lainnya tekstur Lobby & `Beach_*`. `133585266898909`, `95204500939947`, `78459993945719`, `127830878415191`, `109116593155386` = rev lama, tidak dipakai. Bentuk khas: `source/island_extra_VerdantGorge.py` |
  | `GorgeForest` | `129982167828227` | Place 2 `ServerStorage.Assets.ThemePlants` (`GorgeCanopy`, `GorgeSpire`, `GorgeVine`, `GorgeTreeFern`, `GorgeTaro`, `GorgeBush`) | 10 mesh. `GorgeBark`: `115100662969070` / `131782899852356` / `89153145015631`; `GorgeLeaf` + alpha: `90838497689267` / `131538109594834` / `73985897427091`. Untuk pulau bertema Ngarai Hijau. Skrip: `source/gorge_forest.py`, perakit: `generators/ThemePlants.luau` |
  | `IslandFoot` (rev 3) | `115491836361318` | Place 2 `ServerStorage.Assets.IslandFoot` | 3 mesh, 7.136 tris, lebar pulau 100 stud. Tekstur `textures_island/Foot_*` (warna mengikuti kedalaman) + `Rock` Lobby. `110451217812973` & `127662699548005` = rev lama, tidak dipakai. Skrip: `source/island_foot.py`, perakit: `generators/IslandFoot.luau` |
  - **MetalnessMap setelah impor:** importir Roblox membuat `MetalnessMap` putih (logam penuh) walau `metallicFactor = 0` di `.glb`. Kain dan kertas jadi abu-abu. Kosongkan `SurfaceAppearance.MetalnessMap` untuk semua bahan selain logam.
  - **Arah & tebal mesh:** mesh hasil impor terputar 180° terhadap koordinat Blender, jadi pasang dengan `asal * CFrame.new(pusat) * CFrame.Angles(0, math.pi, 0)`. Mesh setebal 0 (mis. selembar kertas datar) membuat upload gagal dengan `Unknown Error`.

### D.1 Gaya Dunia & Terrain
Bentuk, tekstur, suasana pulau, vegetasi, bangunan, dan dermaga: lihat **[[World_Art_Rules]]** (satu-satunya sumber). Bagian D ini hanya mengatur cara produksi, anggaran, dan impor.
