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

Lisensi: dibuat dengan paket Free ElevenLabs; cek syarat komersial sebelum monetisasi.
