# Code Map — Mau Bikin X, Pakai Y

> Baca ini **sebelum menulis fungsi atau modul baru**. Cara pakai tiap modul ada di komentar paling atas filenya. Detail per sistem & jebakan: [[System_Notes]].
> Aturan: pola yang sama muncul untuk **kedua kalinya** → jadikan modul bersama dan tambahkan 1 baris di sini.

## 1. Bersama (`src/shared/`, kedua place)
| Mau | Pakai |
| :--- | :--- |
| Tombol interaksi di dunia (`ProximityPrompt`) | `Utils/Prompts.create(part, props, onTriggered)`; tombolnya selalu `E`, yang berdekatan dipilih `PromptFocusController` (`InteractionConfig.Focus`) |
| Kejadian acak berkala yang peluangnya naik (wave, badai, Kraken) | `Utils/RisingRoll` |
| Arah & jarak datar (abaikan Y) | `Utils/Flat` (`vector`, `distance`, `unit`) |
| Layar, label, tombol, daftar UI greybox | `Ui/Greybox` (`screen`, `frame`, `label`, `button`, `list`, `row`) |
| Menyambung layar final Main Game: cari objek, salin template, PC/HP, tombol sentuh, bar | `Ui/Hud` (`screen`, `find`, `clone`, `variant`, `bindPress`, `setBar`, `Changed`) |
| Animasi & modal UI final, suara UI | `Ui/HudMotion`, `Ui/UiSound` (otomatis) |
| Remote baru | Daftar di `Net/Definitions`, ambil lewat `Net.event` / `Net.func` |
| Validasi argumen klien, batasi spam | `Utils/Guard`, `Utils/RateLimiter` |
| Loop panjang yang tidak boleh mati karena satu error | `Utils/Safe.call(label, fungsi, ...)`, panggil per benda |
| Model final dari `ServerStorage.Assets` (server; nil = pakai greybox) | `Utils/AssetStore.find(folder, nama)` |
| Tumpukan item & kapasitas slot | `Utils/Stacks` |
| Kamera tidak menembus dinding tak terlihat | `Utils/CameraCollision.start(...)`; Main Game: beri Tag `CameraWall` pada collider ruang yang bisa dimasuki |
| Jarak kamera tetap tenang selama pemain melompat | `Utils/JumpSteady.new():filter(used, wanted, dt)`, `JumpSteady.jumping()` |
| Membuat layar kapal tembus pandang sementara (kemudi, meriam) | `Client/SailFade.new():set(ship \| nil, transparency)` |
| Bagian kapal yang menyala (denyut, bara, lampu, panas saat menembak) | MeshPart `<Part>_Glow` ber-Tag `ShipGlow` + Attribute `Aura` / `Slot` / `Center`; mesinnya `ShipAuraController`, angkanya `Config/ShipAuraConfig`. Aura baru = satu isian di `Auras` |
| Zoom kamera, ombak, laut | `Utils/CameraZoom`, `Ocean/WaveMath`, `Ocean/OceanRenderer` |
| Angka tuning | **kesulitan (HP, damage, harga, cooldown, peluang): `Config/Balancing/<File>`**; sisanya `Config/<Domain>Config` ([[Config_Design]] 2.1) |
| Menyatukan tampilan & angka per entri Config | `Utils/WithStats(label, tampilan, angka)` |

## 2. Main Game, klien (`src/game/Client/`)
| Mau | Pakai |
| :--- | :--- |
| Kirim aksi ke server + tampilkan pesan error | `ActionClient.new("NamaRemote")`; contoh `CombatClient`, `InventoryClient` |
| Karakter pemain lokal | `LocalCharacter` (`humanoid`, `alive`) |
| Pesan singkat, teks pemain | `Ui/Feed.push`, `Text` |
| Panel item berslot, hanya satu panel terbuka | `Ui/SlotGrid`, `Ui/Panels` |
| Ikon gambar (`Icons.image`), peta 2D, info di bar atas | `Ui/Icons`, `Ui/MapView`, `Ui/TopBar` |
| Kanvas yang bisa digeser & di-zoom (mouse, sentuh, gamepad) | `Ui/ChartCamera` (hitungan), `Ui/ChartInput` (input), `Ui/ChartGrid` (hex) |
| Gambar pulau dari atas; ikon siluet UI | `tools/island_chart.py`; `assets/ui/renders/render_hud_icons.py` → `glyphs.py` |
| Tombol keyboard, gamepad, HP | `GameInput` (`onPressed`, `isHeld`, `bindButton`) |
| Menyeret isi slot keluar areanya (mouse & sentuh) | `Ui/DragOut.bind`; ketukan biasa diperiksa dengan `DragOut.isDragging` |
| Layar yang butuh kursor (melepas shiftlock) | `Ui/Cursor.hold(nama, on)`; `Ui/Panels` sudah otomatis |
| Sedang shiftlock / membidik? | `AimState.Locked` (klien), `AimSimulation.isLocked(humanoid)` (bersama) |
| Sembunyikan UI lain saat melakukan kegiatan | `Activity` + `GameHudConfig.Activity.List` |
| Kamera yang tidak menembus kabut | `Fog/FogCamera.limit` |
| Suara 3D di dunia | `SpatialAudio` (`speaker`, `sound`, `play` dengan nada acak) |
| Suara & ketukan skill dash satu pemain; efek visualnya | `Skills/SkillRig`; `Skills/DashVfx` |
| Sabit tebasan jurus (boleh ikut badan yang melesat) | `Client/Vfx/SlashArc.play(pusat, look, calm, part?)` |
| Garis sayatan, garis angin sejajar, kilau ujung bilah | `Client/Vfx/BladeFx` (`cut`, `wind`, `glint`) |
| Tekstur efek baru yang tidak tampil saat pertama dipakai | `Client/Vfx/Warm.images({ id })` |
| Elemen panel DEV | `Ui/StudioKit` |

## 3. Main Game, server & bersama (`src/game/Server/`, `src/game/Replicated/`)
| Mau | Pakai |
| :--- | :--- |
| Boleh memakai benda ini? (setiap `ProximityPrompt.Triggered`) | `Interaction.canUse(player, posisi, jarakPrompt)` |
| Cek pemain hidup, dekat, atau duduk | `World/CharacterCheck` |
| RemoteFunction aksi pemain (batas spam, cek anggota, aman dari error) | `ActionServer.bind(namaRemote, HANDLERS)`; batas spam: `InteractionConfig.RateLimits` |
| Siapkan sesuatu untuk setiap anggota kru | `GameSessionService:OnMember(callback)`; daftarnya: `GetMembers()` |
| Tunggu kapal sesi muncul / kapal tenggelam | `ShipService:WaitForShip()` / sinyal `ShipService.Sunk` |
| Ubah kecepatan jalan pemain | `World/WalkSpeed` (server; jangan menulis `Humanoid.WalkSpeed` langsung, itu milik `SprintSimulation`) |
| Letakkan benda ringan di darat atau di dek kapal | `GameShared/Placement` + `PropFactory.makeCarriable` |
| Letak benda bawaan saat ditaruh, cek tumpukan, tempat kosong terdekat | `GameShared/CarrySpot` (`find`, `blocked`, `free`); bayangan hijau / merah: `CarryPreviewController` |
| Damage ke musuh / pemain / HP kapal | `CombatService` / `LifeService:Damage` / `ShipService:ChangeHealth` |
| Tangan menempel ke benda di semua ukuran avatar | `GameShared/ArmIk.solve` (tangan kiri), `.follow` (tangan kiri, senjata `FreeWeapon`) & `.carry` (senjata dipikul + tangan kanan); tanpa memutar pergelangan: `LimbIk.reach` (di dalam `BindToSimulation`) |
| Memutar / mengunci arah badan pemain saat menyerang | `GameShared/BodyTurn` (`face`, `toward`, `followsCamera`); jangan menulis `AutoRotate` / `root.CFrame` sendiri |
| IK lengan / kaki R15 dari pose animasi | `GameShared/LimbIk` (`chain`, `tip`, `place`); lengan senjata sudah ada di `ArmIk` |
| Kuda-kuda tegak & langkah kecil saat menyerang | Otomatis untuk gerak ber-`Walk = true` (`GameShared/AttackStepSimulation`) |
| Tahu pemain sedang lari | Attribute `Humanoid.SprintBlend` (0..1), `GameShared/SprintSimulation` |
| Melebarkan FOV kamera | `Client/Vfx/Fov.set(nama, derajat, kecepatan)` (jangan menulis `FieldOfView` langsung) |
| Memindah tombol Shift Lock bawaan | `Shared/Utils/ShiftLockKey` |
| Tool atau senjata baru | 1 entri di `ToolsConfig.Weapons` (4 tier) + `WeaponOrder` + `ToolLoot` di `IslandContentConfig`; bentuk greybox: `ToolFactory`, ikon di `Ui/Icons` |
| Undian tier & jenis tool | `World/ToolRoller` (`stage`, `roll`) |
| Tool yang dipegang pemain & Active Skill-nya (server & klien) | `GameShared/EquippedTool` (`info`, `skill`) |
| Skill dash baru (tahan → lepas → melesat) | 1 entri di `ToolSkillsConfig` + `Skill = "<Nama>"` di `ToolsConfig`; gerak: `GameShared/DashSkillSimulation`, damage: `ToolSkillService` |
| Pindahkan kapal | `ShipService:MoveShip` |
| Kecepatan dek di bawah pemain | `ShipSimulation.deckVelocity(root)` |
| Pindahkan item antar tempat | Remote `InventoryAction` aksi `Transfer` + `Stacks.Endpoint` |
| Layer terbuka, hitungan hex | `GameShared/WorldProgress.unlockedLayer`, `GameShared/HexGrid` |
| Beacon dinyalakan pemain | Sinyal `BeaconService.Lit` |
| Gelombang cahaya di tanah (opsional mendorong kabut) | `Client/Beacons/BeaconWave.play` |
| Angka per layer | `World/LayerValue` |
| Undian isi container atau jatuhan | `World/LootRoller` |
| Titik spawn pulau, laut kosong | `World/IslandSpots` (`containerKinds` = jenis container yang boleh di titik itu; di bawah atap tanpa pohon buah), `World/SeaFinder` |
| Api di pulau yang warnanya harus sama dengan Beacon | `World/BeaconTint` (mesh `_Ember`, Part `Fire<n>`; dipanggil `World/IslandLayout`) |
| Model benda, tool, meriam, musuh | `World/PropFactory`, `World/ToolFactory`, `World/CannonFactory`, `Enemies/EnemyFactory` |
| Tulisan melayang di atas benda | `World/WorldLabel.create` |
| Area terbuka yang dibeli di Fortress, isinya bertambah tiap level | `World/BuildArea.create(nama, level, titik, ukuran, warna)` |
| Bonus damage senjata kru | `Fort/CrewTraining.apply(damage)` (dipanggil setiap senjata baru) |
| Cek permukaan bertumpuk (z-fighting) sebelum ekspor | `code/assets/models/source/zfight.py` `zcheck(mesh, balok)`, `game_box()` untuk Part yang hanya ada di game |
| Merapikan otomatis papan & balok yang berjarak < 0,1 stud | `code/assets/models/source/znudge.py` `settle(objek)`, setelah `zfight.py`; lembaran terbuka besar tidak digeser |
| Membuang muka yang tidak pernah terlihat supaya model lebih ringan | `code/assets/models/source/bury.py` `bury(objek)`, **sesudah** `zfight.py` & `see_through.py` (keduanya butuh benda utuh); pulau: daftarkan di `LATE` |
| Memeriksa kolisi pulau: badan menembus mesh, lantai bolong, titik isi terhalang | `code/assets/models/source/body_check.py` (Blender, ±10 detik; cara pakai di kepala berkas) |
| Kotak kolisi pas dari mesh tiap benda | `source/harbor_kit.py` `tracked()` / `note()` → JSON `harbor_*_solids.json` → balok `Prop` di denah |
| Animasi musuh (pose → klip → aset) & pemeriksa tembus | `code/assets/animations/enemies/` (`kit.py`, `clips.py`, `film.py`, `all.py`); pemutar `Client/Enemies/EnemyAnimator`, cara: [[System_Notes]] "Animasi musuh" |
| Mayat memudar / larut jadi kabut | `Client/Enemies/CorpseFade`, angka `EnemiesConfig.LandDeath` |
| Animasi R15 baru dari pose | `code/assets/animations/source/animate.py` `build(...)` + `to_rbxmx.py` |
| Meracik & mengukur suara dari rekaman | `code/assets/audio/mixkit.py` (`Kit`, `mix`, `Check`) |
| Gelombang kejut di tanah (mahkota cahaya, pecahan tanah, debu, retakan) sebesar radius damage | `Client/Vfx/Shockwave.play(titik, radius, calm, abaikan)`; bentuknya `Config.Vfx.Shockwave` |
| Rasa kena pukul (kilat, serpihan & suara per jenis musuh, jeda, getar) untuk senjata lain | cukup isi `Effects.Feel` di `Config/Moves/<Tool>` (atau `Feel` di `ToolSkillsConfig`); mesinnya `Controllers/HitFeedbackController`, angka `Config.HitFeedback` |
| Seluruh badan menyala sesaat | `Client/Vfx/BodyFlash.play(model, look)` |
| Badan musuh bergetar / membeku sesaat; pose pemain sendiri ditahan sesaat | `EnemyAnimator.react(model, arah, studs, jeda)`; `Client/Vfx/PoseHold.play(detik)` |
| Tepi layar memerah dari arah serangan | `Client/Ui/HurtEdge.show(asal, kuat)` |
| Dorongan per tingkat musuh & damage susulan di sekitar titik hantam | `Hit.PushByLevel`, `Hit.Splash`, `Hit.RangeByTier` (`Config/Moves/init`) |
| VFX bertekstur (asap kartun, petir, sapuan kuas, kilat layar, getar kamera) | contoh di `src/magiclab/Client/{Fx,View,Timeline}`, showcase saja; pindahkan bagian yang perlu ke Main Game bila diminta |
| Angka Config Luau di skrip Blender | `code/assets/models/source/luau_config.py` `load(path)` |
| Stok bersama (barrel kapal; barrel Fortress tanpa batas) | `World/CrewStock.new(nama, slot)` |
| HP terbagi per bagian + tingkat lubang (kapal, Fortress) | `World/Compartments.new(pusat, hpPerBagian, tingkat)` |
| Lubang visual lambung kapal AI (sekutu & musuh, tanpa bocor DOT; mengecil saat heal di dermaga) | `World/ShipHullDamage.new(model, hull, maxHealth)` (`damageAt`, `syncHealth`, `clear`) |
| Tabrakan poligon lambung 2D antar kapal (SAT, massa, pantulan, damage berbasis kecepatan) | `GameShared/ShipHullCollision` (`dimensions`, `bodyFromHull`, `test`, `computeImpact`, `impulseEffect`); solver server: `ShipCollisionService` |
| Rusak & lubangi bagian lambung kapal pemain di titik dunia tertentu | `HullService:DamageAt(posisiDunia, jumlah)` |
| Tanda kerusakan tingkat 1–5 (satu bentuk untuk semua bahan; **pakai ini untuk semua yang bisa di-repair**) | `World/DamageMark.new(nama, putaran)` + `.resize(mark, tingkat, skala)`; skala milik Config komponennya; daun gerbang: `World/GateMarks`; Tag `HullHole` + prompt `RepairPrompt` membuat teks & mode aktivitasnya jalan sendiri |
| Bayar Wood untuk menambal | `World/WoodRepair.pay(player, tingkat, woodPerTingkat)` |
| Pijakan sungguhan di medan bertingkat (teras Fortress) | `World/Surface.find(ground, titik)` (beri `titik` setinggi lantainya bila diketahui, supaya di dalam bangunan tidak naik ke atap); kru AI: `CrewAi/Places.clamp` / `beside` |
| Penghalang yang bisa dijebol musuh darat | `Enemies/Barriers.add({ Part, IsBlocking, Damage })` |
| Jalur musuh darat yang naik-turun | `Enemies/Route.follow`; titik jalur tercapai: `Utils/Flat.reached` |
| Meriam di luar kapal | `CannonService:Install(model, posisi, stats)` |
| Layout polos Fortress | data `Config/Plans/FortressPlan` (digeser di `Workspace.Design`), pembuat `World/FortressLayout` |
| Geseran user di Studio → langsung terpakai saat Play | `Shared/Design/LivePlans`, pembacanya `Shared/Design/PlanRead` ([[Rojo_and_MCP_Workflow]] 5) |
| Layout polos pulau | `Plans/<Nama>Plan` + `IslandPlansConfig`, pembuat `World/IslandLayout`; warna tema per pulau `IslandPlansConfig.IslandTones` (`IslandLayout.tones(id)`); satu balok: `World/PlanBlocks.create` |
| Menulis & memeriksa denah pulau | `code/tools/island_kit.py`; contoh `island_three_palms.py` ([[Island_SOP]]) |
| Render layout polos dari Plan tanpa Studio (atas, 8 arah, mata pemain) | `code/tools/plan_shot.py` (Blender) |
| Generator denah pulau besar (Tipe 3) | `code/tools/island_big.py` (`Big`; `forest()` = pohon tersebar, `inward()` = tanjakan ke arah titik) |
| Kapal diam di contoh pulau (menilai jarak tembak) | `WorldConfig.Showcase.Ships` |
| Pintu air & danau surut bertahap | `Server/World/Floodgates.install(ctx, hooks)` → `OpenGate / OpenSluice / IsDeep` (dipanggil quest), angka di `FloodgatesConfig`; mesh `Floodgate*`/`Sluice*` ikut turun, roda `Wheel*` berputar |
| Aliran air buatan (air terjun, sungai, tumpahan pintu, terowongan) yang menyala & kering menurut sumbernya | `Server/World/WaterFlow`; teksturnya digeser `Client/WaterScroll` (Tag `WaterScroll`, Attribute `Scroll`) |
| Danau / kolam di darat yang bisa direnangi di permukaan & boleh surut | Part datar ber-Tag `WaterPool` di Model pulau → `GameShared/WaterPools` (renang, kamera); angka `WaveConfig.Pool` |
| Ganti kapal kru | `ShipService:ChangeShip(shipId)`; sistem yang menyimpan kapal / Hull wajib mendengar `ShipService.Replaced(old)`. Kapal baru: cetakan + satu entri `ShipsConfig.Stats` |
| Ganti komponen kapal (layar, kemudi, patung haluan, meriam) | `ShipService:SetParts(parts)`; set baru: model di `Assets.ShipComponents` + satu entri `ShipPartsConfig`. Tampilan: `World/ShipParts.dress`; meriam mendengar `ShipService.PartsChanged` |
| Tangga tali kapal (`E` = langsung ke dek) | TrussPart bernama `Ladder` di Model kapal; `World/ShipLadders.wire(model)` sudah dipanggil `ShipService` untuk semua kapal yang diluncurkan. Angka: `ShipsConfig.Boarding` |
| Ruang kering di lambung kapal yang lantainya di bawah garis air (palka / bilge) | Part kotak tak terlihat ber-Tag `ShipHold` di Model kapal + Part kaca `HoldGlass` di mulut tangganya → `GameShared/ShipHolds` (renang, di atas kapal), `HoldController` (kamera, laut, suasana remang). Ruang yang menyempit: Attribute `Front` / `Middle` / `Back` |
| Air menyucur dari lubang di dinding | `World/WaterLeak.new(mark, rotation, floorDrop, run)` + `:Set(level)`; angka `HullConfig.Leak` |
| Musuh misi lebih tebal & bernama sendiri | Config quest `Minibosses = { E14 = { HealthScale, DisplayName } }` (`QuestContext`) |
| Lift katrol (papan + pemberat, menunggu bila ada orang di bawahnya) | `Server/World/CargoLifts.install(ctx, sideName, side)` → fungsi `start()`; angka di `FloodgatesConfig.Lift`, balok `LiftCar`/`LiftWeight`, titik `<Sisi>LiftTop/Bottom` |
| Bangunan pulau (rumah, tembok benteng, menara, meriam, sekoci, peti besi, lantai batu) + perapi & penyatu mesh | `source/town_kit.py` (Blender); contoh `island_extra_FloodgateValley.py`, `island_extra_PinewatchFort.py` |
| Denah rumit: dua lantai, tebing condong, lengkungan, tanjakan bukit, laguna | `tools/island_floors.py` (`Floors`), `source/cliff_kit.py` (`cliffs`, `lawns`, `vines`); daftar teknik: [[Island_SOP]] 7.2 |
| Model pulau dari Plan & pasang | `source/island_model.py` → `generators/Island.luau`; inti kamera & tanaman: `World/PlanCore` (`decorate` mencari cetakan di beberapa tempat: `Fortress.Decor`, `Assets.ThemePlants`) |
| Memeriksa jangkauan AI satu pulau | `code/tools/island_reach.luau` (Server, saat Play) |
| Melihat pulau tanpa mencarinya di peta | `ShowcaseService:Open(prefabId)`, panel DEV "ISLAND SHOWCASE" |
| Tier & kelompok sebuah pulau | `GameShared/IslandCatalog`: `find(id)`, `groupOf`, `groups()`, `displayName`; versi lama = `Old = true` di `WorldConfig.Map.References` |
| Melihat semua musuh sebagai patung + lapangan uji | `EnemyGalleryService:Open()`, panel DEV "ENEMIES" → `Enemy Gallery` |
| Melihat semua kapal musuh + 2 plot perbandingan (bisa custom kapal pemain) | `EnemyShipGalleryService:Open()`, panel DEV "ENEMY SHIPS" → `Enemy Ship Gallery` |
| Isi khusus satu pulau (jumlah & jenis musuh) | `IslandContentConfig.Islands[prefabId]`, dibaca `IslandPlanner.override` |
| Sesuatu yang baru ada setelah Beacon Fortress menyala | `World/FortRestore.observe(fortress, function(restored) ... end)` |
| Pulau dengan dua wujud (rusak → dibangun lagi) | 1 entri `IslandPlansConfig.Dress` + 2 Plan hiasan; mesinnya `World/IslandDress` (Attribute `Restored`, `Villagers`) |
| Ukuran pohon beragam & bebas tabrakan (mesh asli) | `code/tools/tree_sizes.py` (`sebab` = alasan pohon tidak muat); sekali per pulau |
| Data ↔ Part yang bisa digeser user | `src/design/{PlanParts,PlanDiff}`, penulis file `tools/design_plan.py` ([[Rojo_and_MCP_Workflow]] 5) |
| Memperlambat kapal musuh di suatu tempat | `EnemyShipService:AddSpeedModifier` |
| **Quest pulau baru** | `Server/Quests/<Nama>.luau` (`start(ctx)` → `{ Skip }`) + `Config/IslandQuests/<Nama>`; semua alat ada di `Quests/QuestContext` (musuh per kelompok, prompt, kartu, banner, guard, kunci Beacon, hadiah, tween yang bersih saat diulang) |
| **Barang dibawa dua tangan** | `Services/CarryService` (`Add`, `Place`, `Drop`, `MoveTo`, `Remove`; Attribute Player `Carrying`). Barang quest yang tidak boleh hilang: `Quests/QuestCarry` (kembali ke asal bila tercebur, dibawa jauh, atau ditinggal) |
| **Misi Beacon Tipe 2** | Config `Module = "BeaconMission"`, `Mission`, `Sides = { modul }`; angka per misi di `Config/IslandQuests/Missions`. Tipe 1: `Module = "Guarded"` |
| **Musuh misi dari kabut** | `Quests/FogSpawner` (`SetActive`, `Clear`); tanpa Gold & jatuhan. Mengincar benda: `EnemyService:Spawn(..., { Prey })` + `Targets.addSource` (`Bait`) |
| **Guard langsung ikut** | `Quests/SideRecruit` (Config `Recruit`) |
| **Langkah side quest untuk tombol DEV** | `ctx:OnSkip(fungsi(player) -> boolean)`; wajib didaftarkan tiap side quest baru |
| Memasang / mengulang / melewati quest | `IslandQuestService:Install / Restart / Skip` |
| Guard yang sudah diajak (berjaga, bertarung, tumbang) | `FortGuardService` (catatan `ReplicatedStorage.FortGuards`) |
| **AI bertarung bersama** (sasaran, kepungan, mundur, menutup teman) | musuh: `Squad.new(side)`; tim kita: `Squad/Team.submit(nama, entries, wards)` + `CrewAi/Duel.step(fighter, musuh)`. Bobot: `SquadConfig` |
| Kaki model R15 mengikuti arah jalan saat badannya menghadap lawan | `Client/Enemies/LegTwist.aim` |
| Kru AI bisa berdiri di daratan uji di luar peta | `CrewAi/Places.addTestGround(ground)` |
| NPC menghadap sasaran sambil berjalan ke arah lain | `Squad/Facing.toward` / `.release` |
| Garis pandang / tembak NPC (daratan, bangunan Fortress, galeri) | `World/Sight.clear` / `.cast` |
| Peluru musuh yang bisa dihindari | server `Enemies/Projectiles.fire`; gambarnya `Client/Enemies/EnemyShots` lewat `CombatEvent` |
| Musuh ranged baru | 1 baris `Balancing/Enemies` (`SHOTS`) + 1 entri `EnemyShotsConfig.Weapons`; siklusnya `Enemies/Shooter`, tempatnya `Squad/Shooters` |
| Tempat berdiri yang aman di sekitar NPC | `Squad/Footing.check(entry, titik)` |
| Tumbang, revive, regen untuk NPC tim kita | `CrewAi/Vitals` dengan `Rules` sendiri; badan greybox di darat: `CrewAi/Body.newOnLand` |
| Berapa pemain sedang memukul musuh ini | `CombatService:CountPlayersHitting` |
| Musuh sekali muncul, memburu, atau per titik; tahu siapa yang mati | `EnemyService:Spawn(..., { SpotId, OneTime, Hunt })`, sinyal `Died` |
| Mengunci Beacon | `BeaconService:SetLocked` (Attribute `MissionLocked`), sinyal `Lit(beacon)` |
| Menara meriam darat menembaki kapal (+ lingkaran peringatan) | `World/CannonTower.new / line / mark / flash`; gambarnya `QuestShellController` |
| Kapal musuh berjalur tetap milik quest | `EnemyShipService:SpawnStation`; `ArriveReach` wajib > `SailSpeed / TurnSpeed` |
| Meriam berpeluru gratis / macet | `CannonService:Install(..., { FreeAmmo })`, `SetDisabled` |
| Menahan undian wave / kebocoran kapal selama quest | `AggressiveWaveService:Hold(key, held)`, `HullService:HoldLeaks(key, held)` |
| Kartu tujuan, penanda, banner | server: `ctx:Card` / `ctx:Banner`; klien `Ui/{QuestCards,QuestMarker,QuestBanner}`, angka `GameHudConfig.Quest` |
| Rute laut memutari pulau & karang; seberapa dekat ke daratan | `Fleet/SeaRoute.find` / `.approach` / `.nearLand`, `Fleet/ShallowMap.distance` |
| Mengemudikan kapal kru dari server | `ShipService:SetAutopilot(yaw, speed)` / `ClearAutopilot` / `PushOff`; sinyal `HelmTaken` |
| Kapal sekutu | `FleetService:Add(captainId)` / `Clear` / `Count`; kapten baru = 1 entri `ShipOrdersConfig.Fleet.Captains` |
| Menuang Gold selama tombol ditahan | `Server/GoldPour.bind(prompt, interval, step)` |
| Sasaran baru untuk kapal musuh | `Enemies/ShipTargets.addSource` |
| Animasi kapal tenggelam | `World/ShipSink.play` |
| Tanda tujuan kru | `ShipOrderService:SetMark(posisi)` |
| Sedang di atas kapal? | `ShipSimulation.isAboard` (bersama), `Client/ShipAboard.find()` |
| Menyambung daratan baru ke dasar laut | `World/Seabed.addFoot(model, pivot, ukuran)`; kapal baru yang bertabrakan fisik: `.ignoreShip` |
| NPC mengapung/berenang di air buatan (`WaterPool` Floodgate Valley) | `World/NpcSwim.step(root, humanoid)` (dipanggil `CrewAi/Body` & `EnemyService`) |
| Peluru meriam kabut spesial The Fog (awan kabut bercahaya + spawn pasukan) | `World/FogCannonball.fire(options)`, `.factionOf(shipId)`; VFX `CannonballController` (`FogCannonBurst`) & `CannonVfxConfig.Sets.FogSkeleton/FogDrowned` |
| Kamera sedang di bawah air | `OceanRenderer.isUnderwater()` |
| Turun dari kursi di kapal bergerak | `World/SeatExit.leave`; lepas paksa: `.eject` |
| Sasaran baru untuk musuh darat | `Enemies/Targets.addSource` |
| Dinding mengelilingi gabungan persegi (tanpa sekat di sambungan) | `lobby/Server/Border/Outline.walls` |
| Skala menurut ukuran kru | `CrewScaling` |
| Persediaan seluruh kru | `Waves/CrewSupplies` |
| Lintasan peluru & bidikan meriam | `GameShared/Ballistics`, `CannonAim`, `CannonTiming` |

## 4. Menambah Konten
| Mau | Caranya |
| :--- | :--- |
| Musuh baru | 1 baris `Balancing/Enemies` + 1 entri `EnemiesConfig` |
| Tool baru | 1 entri `Balancing/Weapons` + 1 entri `ToolsConfig` + bentuk di `ToolFactory` |
| Bangunan Fortress | 1 entri `FortBuildsConfig.Builds` + `Sites`; perilaku baru: `EFFECTS` di `FortBuildService` |
| Barang Shop Lobby | 1 entri `ShopConfig.Catalog` |
| Cooldown skill/aksi baru | ikut alat uji `No Cooldown`: `GameShared/NoCooldown.seconds(player, detik)` |
| Biaya resource / Gold baru | server: `InventoryService:GetSpendable` + `:Remove`, `GoldService:Get` + `:Spend`; klien: `GameShared/FreeResources.inBag` / `.inPurse` (ikut alat uji `Full Resource`) |
| Alat di panel DEV | 1 entri `HANDLERS` di `DevService` + 1 tombol di `DevPanelController` |
| Cerita Chained Island | 1 entri `WorldConfig.Map.Chain.Stories` (tiap pulau dengan `Layer`) + Plan tiap Id di `IslandPlansConfig` |
| Sistem baru | 1 ModuleScript di `Services/` atau `Controllers/` dengan `Init`/`Start`; dimuat otomatis. Server tidak layak jalan tanpanya: `Critical = true` (`ServerShared/ServerBoot`) |
- **Tool/senjata baru dengan animasi & skill:** ikuti [[System_Notes]] "Tool bergerak"; tipe isiannya di `Config/Moves/init`. Mesin: `MoveSimulation` + `MoveHitService` (jangan dibuat ulang). **Pilih archetype-nya dulu** ([[Ship_Components_and_Tools]] 6.3, `ArchetypesConfig`). Cara berdiri & melangkah: isi `Idle`, `Walk`, `Air` di Config, mesinnya memilih sendiri. Dorong musuh: `CombatService:Push`. Lampu efek: `Vfx/LightPool`; partikel, suara, & garis peluru: `Vfx/Fx`; efek senjata api: `Vfx/GunFx` + `Config/GunBlast`; jalur peluru server: `World/ShotCast`; getar kamera: `Vfx/CameraKick`.

## 5. File Besar (pecah saat memang perlu diubah)
`HudMotion`, `CrewService`, `CannonController`, `DevService`. **`ShipSimulation` jangan dipecah:** fisika kapal sensitif.
