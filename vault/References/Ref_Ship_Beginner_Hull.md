# Reference: Beginner Ship Hull (Tier 1 Flat-Deck Modular Body)

> **Sumber:** Concept sheet orthographic & perspektif (dikirim user) — `![[Ref_Ship_Beginner_Hull_2026-12-11.jpg]]`  
> **Tanggal:** `2026-12-11`  
> **Terkait Design:** [[Ship_and_Fortress]] / [[Ship_Components_and_Tools]] / [[Systems_and_UX]] / [[Asset_Pipeline]] / [[Design_Backlog]] (`SH-02`)

> **Untuk AI:** file gambar di catatan ini diblokir; pakai blok **Deskripsi gambar** di bawah tiap gambar *(AI, dari pengamatan 2026-12-12; ukuran adalah perkiraan visual)*. Gambar hanya untuk user di Obsidian.

![[Ref_Ship_Beginner_Hull_2026-12-11.jpg]]

- **Deskripsi gambar:**
  - **Komposisi:** Lembar konsep berlatar putih: atas berisi tampak depan, samping (starboard), dan belakang; bawah berisi perspektif dengan label slot.
  - **Bentuk:** Lambung gemuk membulat seperti perahu besar. Haluan lancip dan naik lebih tinggi dari tengah, buritan rata berbentuk U. Panjang kira-kira 3× lebar. Pagar lambung tebal mengelilingi dek; bagian tengahnya lebih rendah. Dek cekung di dalam pagar, satu lantai tanpa kabin. Tiang bulat polos tepat di tengah.
  - **Warna:** Cokelat kayu hangat; garis papan lebih gelap; lis pagar dan lunas sedikit lebih terang.
  - **Detail:** Papan lambung memanjang mengikuti lengkung badan. Lunas/linggi tebal di haluan. Bukaan meriam berupa takik persegi di pagar, satu di tiap sisi dan **tidak sejajar** (satu lebih ke haluan, satu lebih ke buritan). Dua lingkaran slot barrel berdekatan di dekat haluan. Kemudi di dekat buritan. Tangga tali 5–6 anak tangga di sisi starboard, di belakang bukaan meriam. Daun kemudi berengsel besi dengan tuas kayu di buritan. Papan `SHIP NAME` di tengah buritan, lentera di kanannya. Rusuk kayu terlihat di sisi dalam pagar.
  - **Yang dipakai:** Siluet, posisi slot, dan kelengkapan buritan. Garis kartunnya diganti tekstur realistis.

## 1. Ringkasan Visual & Konteks
- Lembar referensi 4 sudut pandang (**Front**, **Side / Starboard**, **Rear / Stern**, dan **Perspective Bow-to-Stern**) untuk **Beginner Ship Hull (Tier 1)** dengan konsep dek datar (*flat-deck*) dan slot komponen modular.
- Siluet kapal kompak (*sloop* bajak laut murni): lambung papan kayu melengkung hangat, dek datar luas agar pergerakan karakter dan navigasi di mobile tidak terhalang tangga/kabin rumit.
- **Slot modular & fitur yang tampak pada hull:**
  - **2× Cannon Slot** (sisi kiri/port & kanan/starboard) berupa bukaan di pagar lambung (*gunwale cutout*).
  - **2× Barrel Slot** (area haluan/port) berbentuk lingkaran di dek. *(Catatan: di gambar tertulis `(WOOD / FOOD / AMMO)`, selaras dengan aturan terbaru bahwa **barrel kapal bersifat universal** — satu barrel menampung semua jenis raw resource sekaligus).*
  - **1× Helm Slot** di buritan (*stern*) dengan siluet roda kemudi.
  - **Tiang Utama (Mast)** di tengah dek sebagai titik pasang komponen **Sail**.
  - **Detail fungsional:** tangga tali (*rope ladder*) di sisi lambung, daun kemudi (*rudder*) + *tiller* di belakang, papan **Ship Name** + lentera hangat di buritan.
  - **Catatan kelengkapan:** slot **Figurehead** belum digambar di sheet ini (bisa ditempatkan di ujung haluan / *bow*).

## 2. Bedah Teknis di Roblox
- **Mekanik & Alur Interaksi:**
  - **Flat-Deck Navigation:** Dek datar satu lantai mencegah karakter tersangkut saat kapal melaju di laut (cocok dengan sistem *character-on-moving-deck* dan kontrol sentuh mobile).
  - **Tangga Sisi Lambung:** Dipakai pemain untuk naik kembali ke kapal dari air menggunakan `TrussPart` tak terlihat atau `ProximityPrompt` panjat agar tidak bergantung pada loncatan yang licin di mobile. *(AI)*
  - **Slot Modular:** Setiap komponen (Helm, Sail, Cannon, Figurehead, Universal Barrel) dipasang ke titik `Attachment` / pivot slot di Hull sehingga skin/Transmog bisa ditukar tanpa mengganti prefab Hull.
  - **Ship Nameplate:** `SurfaceGui` di bagian buritan (*stern*), teks wajib difilter lewat `TextService:FilterStringAsync` di server (`AGENTS.md`).
- **Gaya Visual 3D / VFX / Audio:**
  - **Estetika (diperbarui 2026-12-12):** bentuk & layout hull tetap seperti concept sheet, tetapi materialnya **realistis & bertekstur** (kayu hangat berserat, besi aus, tali), bukan kartun polos ([[Asset_Pipeline]] bagian D).
  - **Ringan di Mobile:** sambungan papan dan serat lewat *trim sheet* + normal map; geometri dipakai untuk bentuk utama, bingkai, dan tepi ber-bevel.
  - **VFX & Lighting Native:** Lentera buritan pakai `PointLight` redup hangat + `ParticleEmitter` pijar ringan; ombak haluan (*bow wake*) pakai `Trail`/`ParticleEmitter` native Roblox.
- **Ide Implementasi Scripting:**
  - **Kontrak Greybox → Final ([[Design_Backlog]] `SH-02`):** Model `ServerStorage.Assets.Ships.StarterShip` wajib mempertahankan:
    - Attribute `ShipId`
    - `PrimaryPart = Hull`
    - Part `Deck` berisi `Attachment` `DeckSpawn1..4` (posisi kru saat Pre-Departure Staging & spawn sesi).
  - **Ekstensi Kontrak Modular untuk Main Game *(AI)*:**
    - `Attachment` slot: `HelmSlot`, `SailSlot`, `FigureheadSlot`, `CannonSlot1..2`, `BarrelSlot1..2`.
    - `Part` / `SurfaceGui` papan nama: `Nameplate` (di buritan).
    - Bagian hull dinamis bertag `ShipHullSection` (untuk sistem 5 tingkat lubang air) & `ProximityPrompt` bertag `PushShipPrompt` di sisi lambung (Grounding).

## 3. Kebutuhan Aset Produksi
- **Blender (Realistis & Bertekstur):**
  - Mesh `StarterHull` (badan kapal + dek datar + pagar dengan 2 bukaan meriam + dasar tiang + rudder + papan nama + lentera).
  - Mesh terpisah untuk komponen modular Tier 1: `StarterHelm`, `StarterSail`, `StarterCannon`, `UniversalBarrel`, dan `RopeLadder` (bisa ikut hull atau modular).
  - Tekstur kayu realistis (trim sheet papan kayu + aksen besi/tali; Base Color, Normal, Roughness) agar konsisten di semua kapal Pirate tier awal.
- **Native Roblox (VFX/Lighting):**
  - `SurfaceGui` untuk `Ship Name` di buritan, `PointLight` pada lentera, serta partikel percikan air & efek lubang bocor.
- **ElevenLabs (SFX):**
  - Derit kayu kapal saat berlayar, bunyi langkah kaki di papan dek, dan suara *creak* saat kandas (*grounding*).

## 4. Takeaways for Roblox Pirate Survival
> Disetujui user & sudah di-merge ke [[Ship_and_Fortress]], [[Ship_Components_and_Tools]], [[Asset_Pipeline]], dan [[Design_Backlog]] (`2026-12-11`).

- [x] Jadikan konsep ini sebagai acuan resmi model final **Beginner Ship Hull (`SH-02` `StarterShip`)**: dek datar (*flat-deck*), 2 slot Cannon (port/starboard), 2 slot Universal Barrel, 1 slot Helm di buritan, dan 1 tiang utama di tengah.
- [x] Kayu hangat dengan tekstur PBR realistis selaras dengan tema UI Style C ([[Asset_Pipeline]]).
- [x] Tambahkan titik `Attachment` `FigureheadSlot` di ujung haluan (*bow*) saat pemodelan Blender agar komponen Figurehead bisa dipasang.
- [x] Gunakan papan `SHIP NAME` di buritan sebagai lokasi resmi **Ship Nameplate** (dengan filter `TextService:FilterStringAsync` di server).
- [x] Pastikan model final tetap mematuhi kontrak `SH-02` (`ShipId`, `PrimaryPart = Hull`, `Deck` + `DeckSpawn1..4`) sehingga bisa langsung menggantikan greybox di Lobby & Main Game tanpa mengubah kode.
