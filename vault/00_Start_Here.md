# 00 — Start Here: Roblox Pirate Survival

> [!IMPORTANT]
> **Indeks Statis:** File ini merangkum visi GDD & peta vault (tidak di-update per milestone). Untuk **kondisi & prioritas terkini** baca [[Session_Brief]]; untuk **bukti implementasi** cek `code/src/` dan [[Changelog]]. Aturan kerja AI ada di `AGENTS.md` (root workspace).

## Ringkasan Inti Game
**Roblox Pirate Survival** adalah game multiplayer *survival-adventure* bajak laut (inspirasi: *99 Nights in the Forest* & *Dead Rails*). Satu kru berlayar dengan satu kapal untuk **menaklukkan lautan hexagonal berlapis** sambil **mempertahankan Fortress** sampai **Final Siege**. Arsitektur **2-Place**: **Lobby** (16 pemain: Crew Hall, Outpost Plaza, Fishbone Dock) → **Main Game** (private server per kru).

## Pilar Desain
1. **Adiktif & Memuaskan (Dopamine):** Hit meriam *crunchy*, variasi pitch SFX, progres & hadiah terasa di tiap sesi.
2. **Intuitif & Mobile-First:** Aturan main langsung dipahami; ringan & nyaman di layar sentuh.
3. **5 Menit Pertama Krusial:** Onboarding *on-the-go* cepat tanpa mengunci main bareng teman.
4. **Mudah Di-*Balance*:** Semua angka berada di modul `Config` (`ReplicatedStorage`).
5. **Progres Permanen:** Menang maupun kalah tetap memberi hadiah (**Pearl & EXP**).
6. **Tema Bertahap:** Early–Mid = **Pirate Murni**; Late–Endgame = **Ekspansi Fantasi** hanya setelah `UnlockedLateGame = true` (menang Mode Hard ≥ 1x). **Pengecualian: tools** boleh bertema fantasi sejak Mode Easy ([[Systems_and_UX]] 1.1). **Pengecualian: mayat hidup** (faksi The Fog: Skeleton, Drowned, dan kapalnya) boleh sejak Mode Easy ([[World_and_Enemies]] 4).

## Perjalanan Pemain (Player Journey)
1. **Lobby:** Spawn di Crew Hall (rekrut Crew AI, Daily Quest, Map Table), belanja di Outpost Plaza (Shipwright, Mystic, Black Market, Hall of Fame, Training Dummy), pamer kapal di **Fishbone Dock (16 plot)**.
2. **Bentuk Kru & Staging:** Host via Map/Dock/tombol `PLAY` → kru pindah ke dek kapal host (**Pre-Departure Staging**: pilih class, mode, komponen) → **Set Sail** ke Main Game.
3. **Main Game:** Nyalakan Beacon Fort (Layer 1) → jelajahi pulau & nyalakan Beacon tiap layer untuk membuka kabut → kumpulkan resource/treasure, repair & upgrade Fort → Final Island → **Final Siege** saat Global Timer habis atau Skip Time.
4. **Akhir Sesi:** Menang (kalahkan Boss) atau kalah (Fort 0 HP) → scoreboard + Pearl & EXP → kembali ke Lobby.

---

## Peta Navigasi Vault
- **Kondisi Terkini & Langkah Berikutnya:** [[Session_Brief]]
- **Design (Blueprint GDD):** [[Core_Loop_and_Progression]] | [[Map_and_Exploration]] | [[Ship_and_Fortress]] | [[Entities_and_AI]] | [[Systems_and_UX]]
- **Content Lists:** [[Classes_and_Buffs]] | [[Ship_Components_and_Tools]] | [[World_and_Enemies]] | [[Island_Quests]] (spesifikasi script misi & quest pulau) | [[Distress_Signal]] (spesifikasi Chained Island pertama)
- **Architecture:** [[Content_Workflow]] (formulir & alur membuat konten baru) | [[World_Art_Rules]] (aturan baku 3D dunia & terrain) | [[Island_SOP]] (langkah baku membuat pulau) | [[Asset_Pipeline]] | [[Combat_Feel_Rules]] (aturan baku animasi, VFX, cahaya, SFX) | [[Animation_VFX_SFX_Workflow]] (cara membuatnya + log gaya user) | [[Rojo_and_MCP_Workflow]] | [[Config_Design]] | [[Dynamic_Algorithms]] (semua algoritma dinamis: yang sudah jalan & rencana)
- **Referensi Aktif (`References/` — wajib dilihat langsung, termasuk gambarnya, sebelum membuat hal yang terkait):**
  - [[Ref_Lobby_Hub_and_Fishbone_Dock]] — Tata ruang 3-tingkat Lobby & Dermaga Tulang Ikan 16 plot
  - [[Ref_Ship_Beginner_Hull]] — Beginner Ship Hull (Tier 1 Flat-Deck Modular)
  - [[Ref_Ship_Brig_Beam_Reach]] — Gaya kapal musuh: buritan melengkung, layar beam reach (gambar belum disimpan)
  - [[Ref_Ship_Sets]] — **Wajib untuk model Sail, Cannon, Helm, & Figurehead:** sketsa disetujui, 6 sudut + ukuran + warna
  - [[Ref_Ship_Livery]] — Cat, motif, & ornamen lambung: sketsa 3 tingkat Bridging, cara membuat Livery berikutnya
  - [[Ref_Ship_Cosmetics]] — Acuan tampilan Sail, Cannon, Helm, & Figurehead: bentuk sama, makin tinggi makin keren
  - [[Ref_Ship_SoT_Hull]] — **Wajib untuk Hull baru:** lambung melengkung ala Sea of Thieves, tidak kotak
  - [[Ref_Ship_Raised_Quarterdeck]] — Acuan kapal pemain kedua: geladak buritan naik, dua tiang
  - [[Ref_World_MoodyForest_Survival_HUD]] — Hutan berkabut bertekstur padat & layout HUD survival (gaya dunia sudah di-merge ke [[World_Art_Rules]]; layout HUD masih usulan)
  - [[Ref_Combat_VFX_and_SFX_Videos]] — Bedah 3 video VFX & SFX serangan (aturannya sudah di [[Animation_VFX_SFX_Workflow]])
  - [[Ref_Expectation_Slash]] — **Patokan mutu animasi & VFX** (video ekspektasi user) + kartu nilai
  - [[Ref_Locked_Leg_Attacks]] — **Kaki saat menyerang:** terkunci di satu kuda-kuda sementara badan tetap bisa bergerak
  - [[Ref_Locomotion_and_Attack_Steps]] — **Jalan, sprint, & langkah kecil saat menyerang:** Ghost of Tsushima dan game/animator Roblox, dengan patokan lolos
  - [[Ref_Greatsword_Carry]] — **Pose memegang pedang besar:** perbandingan 6 game + patokan lolos (contoh cara riset pose)
  - [[Ref_Flintlock_Pistol]] — **Memegang, menembak, & mengisi pistol:** Deepwoken, Marque of War + kartu gerak & patokan lolos
  - [[Ref_Roblox_Fast_Melee]] — **Serangan biasa cepat & sempit:** Arcane Odyssey, Deepwoken, The Strongest Battlegrounds + patokan lolos
  - [[Ref_Axe_Two_Handed]] — **Kapak dua tangan:** The Forge (acuan tambahan user), Deepwoken, Arcane Odyssey + patokan lolos
  - [[Ref_Spear_Two_Handed]] — **Tombak dua tangan:** The Forge & Arcane Odyssey (tempo, tarikan, cincin angin & asap gelap) + patokan lolos
  - [[Ref_Hit_Feedback]] — **Rasa saat pukulan masuk & saat terluka:** The Forge, Sea of Thieves, Monster Hunter, Sakurai + pendekatan D pilihan user
  - [[Ref_VFX_13_Layers]] — **Semua VFX baru:** 13 lapisan 3D supaya efek tidak gepeng
  - [[Ref_AI_Knight_Combat]] — **AI musuh, guard, Crew AI & efek pukulan:** bergiliran, menutup teman, warna status, suara benturan
  - [[Ref_World_Bog_ARK]] — **Tema Bog:** rimbun, serba berlumut, kabut hijau kebiruan (acuan user)
  - [[Ref_Enemy_Roblox_Avatar_Style]] — **Gaya karakter & musuh manusia:** avatar Roblox (kepala silinder, wajah decal, aksesori tebal)
  - [[Ref_World_Pirate_Outpost]] — **Bangunan bajak laut:** markas dari bangkai kapal, tanpa kemewahan (riset & batasan user)
  - [[Ref_World_Hidden_Lagoon]] — **Pulau berlaguna:** tebing condong, lengkungan batu, kapal di pantai dalam (acuan Corsair's Hollow)
  - [[Ref_Island_Arena_Design]] — **Pulau Tipe 2 ke atas:** cara desainer profesional merancang arena, irama, dan rasa penasaran
  - [[_Reference_Template]] — Template bedah referensi baru
  - *Arsip Referensi (`References/Archive/` — sudah di-merge, tidak perlu dibaca AI):* [[Ref_World_Arcane_Odyssey_Terrain_and_Buildings]], [[Ref_World_Deepwoken_and_WorldZero_Polish]], [[Ref_UI_Animation_System]], [[Ref_UI_Thematic_Layout_and_Lobby]], [[Ref_UI_Concept_Pirate_Styles]], [[Ref_UI_Pirate_Sailing_HUD]]
- **Log & Kontrak:** [[Changelog]] | [[Changelog_Archive]] | [[Design_Backlog]] | [[Bugs]] | [[Inbox]]
