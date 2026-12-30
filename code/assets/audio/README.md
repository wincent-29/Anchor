# Katalog Audio

Cek daftar ini dulu sebelum membuat atau meng-upload suara baru.

- `ui/` = versi final (sudah dipotong & diredam) yang dipakai game lewat `UiConfig.Sound`.
- `library/` = file asli ElevenLabs (0,48 dtk, belum dipotong), untuk dipakai atau diolah lagi.
- Asset ID = versi yang sudah diolah dan ter-upload di Roblox (pemilik: user game). Moderasi masih `Reviewing` saat di-upload 2026-12-13.

| Nama | Asset ID | Status | Karakter |
|---|---|---|---|
| `UiHover1` | `116096269169959` | Dipakai: hover | Klik saklar kayu tunggal; di game volumenya 0,06 |
| `UiOpen1` | `81373784711742` | Dipakai: klik & buka | Klik mekanis kering |
| `UiOpen2` | `88470785640381` | Dipakai: tutup (`Pitch` 1,15) | Klik mekanis ringan, bass sedikit |
| `UiOpen3` | `136763309195461` | Cadangan | Klik mekanis, paling berisi |
| `UiOpen4` | `105851998926689` | Cadangan | Klik mekanis ringan, mirip `UiOpen2` |
| `UiHover4` | `106631240666330` | Cadangan | Klik saklar kayu, lebih gelap |
| `UiClose1` | `95619014779866` | Cadangan; ditolak untuk tombol tutup (terlalu nge-bass) | Kotak kayu menutup, berdebum |
| `UiClose3` | `75997223229139` | Cadangan | Kotak kayu menutup, paling nge-bass |
| `UiHover2` | belum di-upload | Cadangan | Klik saklar kayu |
| `UiHover3` | belum di-upload | Cadangan | Klik saklar kayu, ekor lebih panjang |

`UiOpen1`, `UiOpen2`, dan `UiOpen4` versi asli terdengar lebih nyaring; versi Roblox diredam (low-pass 3 kHz). `UiOpen3`, `UiHover1`, `UiHover4` memakai 4,5 kHz.

## Senjata (`weapon/`)
Dirakit dari rekaman ElevenLabs di `weapon/raw/` lewat `weapon/source/cutlass_mix.py` (waktunya mengikuti `animations/CutlassLunge.json`). Disetujui user 2026-12-20; ID-nya dipakai di `ToolSkillsConfig`.

| Nama | Asset ID | Dipakai saat |
|---|---|---|
| `CutlassCharge` | `113528663909168` | Menahan tombol |
| `CutlassLunge1`–`3` | `132981739024425`, `139135971465839`, `83709760557497` | Melesat (3 variasi) |
| `CutlassHit1`–`3` | `77288892692365`, `84822575878113`, `131650013022362` | Musuh ke-1, 2, 3 dalam satu dash (nada & kerasnya naik; musuh ke-4 dst. pakai `3`) |
| `preview_mix` | tidak di-upload | Hanya untuk video pratinjau |

## Bahan sasaran & terluka (`impact/`)
Dilapis di atas suara kena senjatanya. Dirakit dari rekaman ElevenLabs di `impact/raw/` (paket gratis: buat ulang sebelum rilis komersial) + `weapon/raw/` lewat `impact/source/impact_mix.py`. **Belum dinilai user** (2026-12-30). ID dipakai di `HitFeedbackConfig`.

| Nama | Asset ID | Dipakai saat |
|---|---|---|
| `ImpactBone1`–`3` | `121042144103103`, `120102813994782`, `90241161375442` | Skeleton kena |
| `ImpactWet1`–`3` | `95007989361513`, `88137471048084`, `129190918973762` | Drowned kena |
| `ImpactCloth1`–`3` | `116956083446802`, `119491177999895`, `107936855382452` | Pirate kena |
| `ImpactPlate1`–`2` | `133340910834463`, `85755817435976` | Tambahan untuk musuh berzirah |
| `ImpactKill` | `83709159942654` | Musuh kalah |
| `HurtSelf1`–`2` | `94137225901218`, `101221427667403` | Pemain sendiri terluka |
| `HurtAlly` | `124270414521727` | Kru AI, guard, atau pemain lain terluka |

## Sihir (`magic/`), hanya showcase (magiclab.project.json)
Satu trek utuh per jurus, dirakit dari `magic/raw/` (ElevenLabs paket gratis) lewat `magic/source/magic_mix.py`; waktunya dari `MagicConfig`. Dilapis juga dengan `weapon/raw/Clink2`.

| Nama | Asset ID |
|---|---|
| `MagicBurst` | `114032344179381` |
| `MagicOrb` | `99991101595208` |
| `MagicDive` | `117699386879644` |
| `MagicPillar` | `124687556633874` |
| `MagicSphere` | `83307642794767` |

## Masih di ElevenLabs (belum diunduh)
Canvas: <https://elevenlabs.io/app/flows/koX2K7g6116Ps2FH76NE>. Enam gaya ini **ditolak/tidak dipilih untuk tombol HUD**, tetapi bisa cocok untuk hal lain (4 variasi per gaya):

| Node | Karakter |
|---|---|
| UI A - Wood Thock | Ketukan kayu empuk |
| UI B - Soft Pop | Pop bulat membal |
| UI C - Marimba Confirm | Satu nada marimba lembut |
| HUD D - Parchment Tap | Tepukan perkamen |
| HUD E - Brass Latch | Kait kuningan (user tidak suka brass nyaring) |
| HUD F - Wax Seal Stamp | Cap segel lilin |

Lisensi: dibuat dengan paket Free ElevenLabs, yang **tidak boleh untuk pemakaian komersial**. Sebelum rilis, buat ulang dengan paket berbayar atau ganti (`vault/Architecture/Animation_VFX_SFX_Workflow.md` 5.5).
