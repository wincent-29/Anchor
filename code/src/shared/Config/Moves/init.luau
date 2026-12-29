--!strict
-- Gerak tool (ayunan biasa + Active Skill) sebagai data. Satu file per tool di folder ini; dirujuk
-- ToolsConfig.Weapons[nama].Moves. Dijalankan GameShared/MoveSimulation (gerak & klip, Server Authority),
-- MoveHitService (damage), dan MoveEffectController (suara & efek).
-- SEMUA WAKTU = detik di dalam klip animasinya (sama dengan BEAT di skrip Blender), jadi gambar, suara, dan damage
-- tidak bisa bergeser satu sama lain.

-- Kapan & di mana serangan mengenai musuh. Tiap musuh kena sekali per Hit.
export type Hit = {
	From: number,
	To: number,
	-- "Cone" (kipas di depan badan) | "Line" (lurus ke depan) | "Circle" (sekeliling titik di depan) | "Path" (jalur
	-- yang dilewati badan) | "Shot" (satu peluru lurus searah bidikan, tertahan dinding, boleh mengenai kapal)
	Shape: string,
	Range: number, -- Cone, Line, Shot: jangkauan; Circle & Path: jari-jari (studs)
	RangeByTier: { number }?, -- Circle: pengganti Range per tier tool
	Width: number?, -- Line: setengah lebar jalur; Shot: jarak meleset yang masih kena (studs)
	Degrees: number?, -- Cone: ke kiri & kanan arah serangan
	Ahead: number?, -- Circle & Path: titik pusat sejauh ini di depan badan
	Pitched: boolean?, -- Cone: ikut arah bidik naik-turun (senjata api)
	MaxTargets: number?, -- kosong = semua
	Damage: number?, -- pengali damage gerak ini (kosong = 1)
	Falloff: { { At: number, Scale: number } }?, -- Cone: pengali damage per jarak (studs), lurus di antaranya
	BehindBonus: number?, -- pengali damage dari belakang musuh
	Push: number?, -- dorongan ke musuh (studs)
	PushByLevel: { number }?, -- pengganti Push: studs untuk d1, d2, ... (mengabaikan KnockTaken); tingkat tanpa angka kebal dorongan & Stagger
	PushTime: number?, -- lama terdorong (dtk)
	Lift: number?, -- kecepatan terlempar ke atas (studs/dtk)
	Splash: boolean?, -- akibat susulan: melewati musuh yang sudah kena Hit lain di gerak ini & mendorong keluar dari titik pusatnya
	SingleBelowTier: number?, -- di bawah tier ini: hanya 1 musuh, dan perpindahan badan berhenti saat kena
	Stagger: number?, -- musuh diam sekian dtk & serangannya batal
}

-- Perpindahan badan selama From..To searah serangan.
export type Motion = {
	From: number,
	To: number,
	Distance: number, -- studs; negatif = mundur
	Ease: number?, -- 1 = rata, > 1 = cepat di awal
	Rise: number?, -- tinggi lengkung lompatan (studs)
	Scaled: boolean?, -- jarak & lamanya ikut lama tombol ditahan (lihat Hold)
}

export type Move = {
	Animation: string,
	Length: number,
	FadeIn: number?,
	FadeOut: number?,
	-- true = badan tetap bisa digeser pemain, lebih pelan (CombatConfig.AttackWalk): kuda-kuda klip ini ditahan dan
	-- kaki melangkah kecil-kecil (AttackStepSimulation). false = badan hanya digerakkan Motion.
	Walk: boolean,
	Spread: number?, -- setengah jarak kaki depan-belakang saat diam (kosong = CombatConfig.AttackWalk.Stance.Spread)
	WalkScale: number?, -- pengali kecepatan jalan khusus gerak ini (kosong = CombatConfig.AttackWalk.Scale)
	LegsFreeAt: number?, -- sejak detik ini kaki melangkah lagi & kecepatan kembali penuh (kosong = CancelAt + AttackWalk.LegsDelay)
	LockAt: number, -- arah serangan terkunci sejak detik ini
	CancelAt: number, -- mulai detik ini serangan / skill berikutnya diterima
	AimAt: number?, -- senjata api: bila tombol bidik ditahan, langsung kembali membidik sejak detik ini
	SkillCancelAt: number?, -- skill boleh memotong mulai detik ini (kosong = CancelAt)
	Motion: { Motion },
	Hits: { Hit },
	-- Tombol ditahan: klip berhenti di `At`, paling cepat dilepas setelah menahan Min, penuh setelah Max.
	Hold: { At: number, Min: number, Max: number, MinScale: number }?,
	-- Bagian klip yang diulang selama tombol skill ditahan (berlari menusuk).
	Loop: { From: number, To: number, MaxLoops: number }?,
	-- Tekan skill lagi di From..To = lanjut ke gerak lain (tanpa cooldown tambahan).
	Recast: { From: number, To: number, Move: string, MinTier: number? }?,
}

export type Skill = {
	DisplayName: string,
	Move: string,
	AirMove: string?, -- dipakai bila sedang di udara
	AirMinTier: number?,
	Cooldown: number,
	Damage: { [number]: number }, -- per tier tool
	Stacks: { [number]: number }?, -- per tier; kosong = 1
	FreeAmmo: boolean?, -- true = tidak memakan peluru
}

export type MoveSet = {
	Grip: CFrame?, -- letak Handle terhadap tangan (kosong = CFrame.new(0, -0.158, 0))
	-- true = senjata punya sendi sendiri di klip (Pose "Handle", dibuat soft_hands.py): kedua tangan hanya menyusul titiknya di
	-- gagang, jadi putaran bilah tidak memelintir lengan. Klip lama (senjata kaku di tangan) harus tetap kosong.
	FreeWeapon: boolean?,
	Idle: string?, -- berdiri santai sambil memegang (berulang, seluruh badan)
	Walk: string?, -- melangkah sambil memegang (berulang, digambar untuk 16 studs/dtk); kosong = jalan bawaan Roblox
	Sprint: string?, -- lari (berulang, digambar untuk 26 studs/dtk); kosong = Walk dipercepat
	Stride: string?, -- hanya kaki: melangkah lagi sesudah LegsFreeAt, selama klip serangannya belum habis; kosong = STRIDE
	Air: string?, -- hanya lengan: melompat, berenang, duduk
	Legs: { [string]: string }?, -- StrafeRight/StrafeLeft/DiagRight/DiagLeft khusus tool ini (dada menyerong); kosong = AimConfig.Legs
	Aim: string?, -- hanya lengan & dada: senjata api selama membidik (shiftlock)
	AimWalk: string?, -- hanya lengan & dada: membidik sambil melangkah. Diisi = `Aim` berisi seluruh badan, khusus berdiri
	ShotHeight: number?, -- "Shot": peluru berangkat setinggi ini di atas pusat badan (studs)
	Combo: { string }, -- urutan ayunan biasa
	ComboReset: number, -- dtk tanpa menyerang sebelum kembali ke ayunan pertama
	Skill: Skill?, -- kosong = tool ini memakai ToolSkillsConfig (Slash Dash)
	Moves: { [string]: Move },
	Extra: { [string]: any }?, -- angka khusus tool ini (Mastery, dst.)
	Effects: { [string]: any }?, -- suara & efek, dibaca Client/Moves/<Tool>
}

-- Langkah kaki bersama semua tool (ToolStride).
local STRIDE = "rbxassetid://127474154769989"

local sets: { [string]: MoveSet } = {}
for _, module in script:GetChildren() do
	if module:IsA("ModuleScript") then
		local set = require(module) :: any
		set.Stride = set.Stride or STRIDE
		sets[module.Name] = set
	end
end

return sets
