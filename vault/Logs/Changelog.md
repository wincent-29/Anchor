# Changelog

Sumber kebenaran riwayat perubahan aktual pada **desain** dan **`code/src/`**.
> **Aturan hemat token:** Simpan **maksimal 5 entri terbaru** secara padat di sini. Saat menambah entri ke-6, pindahkan entri terlama **utuh** ke bagian atas [[Changelog_Archive]] dan catat judulnya di daftar bawah.

---

## 2026-12-29 — Semua Animasi Senjata Tanpa Pergelangan, Batas Gerak Torso Dihapus
- **Tipe:** animasi + kode + Config (baru: `source/no_wrist.py`; diubah: 56 klip, `soft_hands.py`, `pose_check.py`, `motion_check.py`, `grip_tracks.py`, `weapons.py`, `LimbIk.reach`, `ArmIk.carry`, `GripSimulation`, `Config/Moves/*`, `GripTracks`, `MovementConfig`, `ToolSkillsConfig`; dihapus: `soft_hands.json`).
- **Permintaan user:** jangan memakai pergelangan di animasi apa pun; hapus batas gerak torso; semua senjata sekaligus, langsung terpasang.
- **Isi:** Cutlass, Flintlock, Dual Dagger = senjata kaku di tangan dengan kemiringan tetap; Boarding Axe, Boarding Pike, Greatsword, Blunderbuss = `FreeWeapon`, tangan lurus menyusul gagang. Jalan & sprint tangan kosong ikut. Batas kepala (≤ 12°) tetap.
- **Teruji di Play (PC, 1 pemain, kamera berputar):** ketujuh senjata diam, jalan, sprint, lompat, combo, skill, bidik: pergelangan ≤ 0,5°, tangan kiri ≤ 0,07 stud dari gagang; semuanya mengenai musuh; console tanpa error dari kode kita. Sekali, saat klip baru pertama dimuat, terukur 6° sesaat (Axe) & 4,6° (Dagger), tidak terulang.
- **Sisa kecil dari `pose_check`:** bilah Cutlass pukulan 3 sedikit miring & pulangnya berputar jauh; lengan menyentuh badan / gagang sampai ±0,1 stud melewati batas di Axe, Pike, Blunderbuss, Greatsword; siku kiri terangkat 66–75° di jalan & sprint Pike dan sprint Blunderbuss.
- **Belum:** penilaian user, HP, 2+ pemain. Animasi 21 musuh & Arcane Staff belum diubah.

## 2026-12-29 — Angka Balancing Dikumpulkan di `Config/Balancing/`
- **Tipe:** Config (baru: 12 berkas `Config/Balancing/*`, `Utils/WithStats`; dihapus: `BalancingConfig`, `CrewScalingConfig`; diubah: berkas `Config` yang memuat angka kesulitan, `CannonTiming`, `AggressiveWaveService`, `MerchantService`).
- **Permintaan user:** semua yang membuat game lebih susah / gampang di satu folder; angkanya dipisah dari tampilan, bukan sekadar pindah berkas.
- **Isi:** musuh & kapal musuh satu baris per entri; `<Domain>Config` merujuk ke `Balancing`, jadi `Config.<Domain>` di kode tetap sama. `Config.Balancing` lama pindah: `Merchant.ResetInterval`, `Combat.Cannon.Zones`, `AggressiveWave.ProximityRadius`. Nilai tidak ada yang berubah.
- **Teruji:** 92.287 nilai Config lama & baru dibandingkan di Studio, semuanya sama; StyLua & Selene bersih.

## 2026-12-29 — Stutter Semua Senjata Diperbaiki (Badan Berebut Arah dengan Kamera)
- **Tipe:** kode + Config + animasi (baru: `GameShared/BodyTurn`; diubah: `MoveSimulation`, `DashSkillSimulation`, `AimController`, `CombatConfig.AttackWalk` (`SlowRate`, `ReturnTurn`), `FadeIn` di `Moves/{BoardingAxe,Cutlass,DualDagger,CaptainsGreatsword}`, `clip_io.py`, `soft_hands.py`, 4 klip serangan Axe).
- **Laporan user (video):** masih stuttering, di semua senjata.
- **Penyebab utama:** sesudah `LockAt`, `MoveSimulation` memaksa arah badan sementara PlayerModule memutarnya ke kamera: badan bergetar 3–8° tiap 3 bingkai selama kamera diputar.
- **Perbaikan bersama:** pukulan biasa membiarkan badan mengikuti kamera (arah damage tetap terkunci di `LockAt`); skill yang melesat mengunci badan dengan benar lalu berputar balik halus; dari lari ke langkah serangan melambat bertahap, bukan dalam satu bingkai; `FadeIn` 0,05–0,08 → 0,1.
- **Klip Axe:** goyangan ±0,5 stud selama kapak ditahan dihapus, putaran 86° per bingkai saat pulang dari pukulan 2 → maks 15°, klip serangan diekspor 60 gambar per detik (dulu 30 di awal & akhir).
- **Teruji di Play (galeri, PC, 1 pemain, kamera berputar 100°/dtk sambil berjalan):** ketujuh senjata, pukulan biasa 0 bingkai badan berbalik arah (sebelumnya terus-menerus); skill 0–4 bingkai di saat badan mulai terkunci. Axe 9 / 9 / 12,6 dan stagger hanya dari Cleave Down.
- **Belum:** penilaian user, HP, 2+ pemain, latensi internet sungguhan. Sesudah skill, badan masih menyusul kamera ±11° dalam satu bingkai bila kamera diputar secepat itu. Klip senjata selain Axe belum diekspor ulang.

## 2026-12-29 — Boarding Axe Rev 2: Tangan Mengikuti Gagang, Kapak Tenang, Stagger Hanya dari Skill
- **Tipe:** kode + Config + animasi (baru: `animations/source/{soft_hands,arm_solve}.py`; diubah: `ToolFactory`, `GripSimulation`, `ArmIk`, `Moves/init` (`FreeWeapon`), `Moves/BoardingAxe`, `GripTracks`, 8 klip, alat pemeriksa pose).
- **Permintaan user:** tangan cukup mengikuti gagang (terlihat memelintir), senjata bergetar saat jalan, pukulan biasa tanpa stagger.
- **Isi:** kapak punya sendi sendiri di klip, kedua tangan hanya menyusul titiknya di gagang. Puntiran pergelangan maks 96–167° → ≤ 18° di klip. Gerak kapak & waktu kena combo tetap. Anggukan kapak saat jalan ±9° → 1,7°, sprint ±11° → 0,7° (diukur di Play). `Push` ketiga pukulan biasa dihapus karena dorongan sekecil apa pun membatalkan serangan musuh.
- **Teruji di Play (galeri, PC, 1 pemain, Bone Warden bergerak bebas):** 8 pukulan biasa 9 / 9 / 12,6 tanpa stagger dan tidak ada serangan musuh yang batal; Cleave Down 27 + stagger, 2 dari 2; jalan, sprint, lompat; Pike & Cutlass tetap memakai sambungan lama; tanpa error dari kapak.
- **Pemeriksa cacat:** 13 dari 14 lulus. Sisa: pukulan 1 di badan boneka, lengan bawah bersilang 0,34 (batas 0,32); di badan avatar lulus.
- **Belum:** penilaian user, HP, 2+ pemain. Pukulan biasa Cutlass, Flintlock, Pike, Dagger, Greatsword, dan Blunderbuss masih mendorong / menyentak (tunggu keputusan user).

## 2026-12-29 — Boarding Axe Terpasang (Model 3,8 Stud, Combo Cepat, Cleave Down)
- **Tipe:** aset + Config + alat animasi (baru: `clips/Heavy/BoardingAxe{Idle,Swing1,Swing2,Swing3,CleaveDown}.py`, `stage/heavy.py`, `previews/BoardingAxe_play.mp4`, [[Ref_Axe_Two_Handed]]; diubah: `boarding_axe.py`, model, `Moves/BoardingAxe`, `ToolsConfig`, `GripTracks`, `tool_clips.py`, `weapons.py`, `led.py`, `build.py`).
- **Permintaan user:** revisi Axe sesudah Cutlass & Flintlock aman; The Forge jadi acuan animasi tambahan. Kartu gerak dan pose kunci disetujui.
- **Isi:** panjang 4,9 → 3,8 stud; genggaman 0,9 → 0,65. Pukulan 1 kanan atas → kiri bawah, 2 balik ke kanan dengan mata dibalik, 3 hantaman lurus. Jarak 0,55 / 0,55 / 0,70 dtk, tanpa maju. Cleave Down kena ±0,75 dtk, maju 1,5 stud (dulu 3). Damage tetap; `UseCooldown` (NPC) 0,8 → 0,55.
- **Teruji di Play (galeri, PC, 1 pemain, musuh dibekukan):** 9 / 9 / 12,6 berjarak ±0,6 dtk, satu sasaran walau dua musuh bertumpuk, skill 27, jalan, sprint, lompat, tanpa error dari kapak.
- **Pemeriksa cacat:** 13 dari 14 lulus. Sisa: pukulan 2 di badan boneka, lengan bawah bersilang 0,34 (batas 0,32) dan gagang ke lengan kiri 0,18 (batas 0,17); di badan avatar lulus.
- **Belum:** memukul sambil berjalan dengan klip baru, HP, 2+ pemain, musuh bergerak, suara dinilai user. Ikon tool masih render model lama.

