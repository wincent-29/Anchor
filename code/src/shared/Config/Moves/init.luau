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
	Shape: string, -- "Cone" (kipas di depan badan) | "Circle" (sekeliling titik di depan) | "Path" (jalur yang dilewati badan)
	Range: number, -- Cone: jangkauan; Circle & Path: jari-jari (studs)
	Degrees: number?, -- Cone: ke kiri & kanan arah serangan
	Ahead: number?, -- Circle & Path: titik pusat sejauh ini di depan badan
	Pitched: boolean?, -- Cone: ikut arah bidik naik-turun (senjata api)
	MaxTargets: number?, -- kosong = semua
	Damage: number?, -- pengali damage gerak ini (kosong = 1)
	Falloff: number?, -- Cone: pengali damage di ujung jangkauan (kosong = 1, tidak berkurang)
	BehindBonus: number?, -- pengali damage dari belakang musuh
	Push: number?, -- dorongan ke musuh (studs)
	PushTime: number?, -- lama terdorong (dtk)
	Lift: number?, -- kecepatan terlempar ke atas (studs/dtk)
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
	Walk: boolean, -- boleh berjalan selama gerak ini
	LockAt: number, -- arah serangan terkunci sejak detik ini
	CancelAt: number, -- mulai detik ini serangan / skill berikutnya diterima
	Motion: { Motion },
	Hits: { Hit },
	-- Tombol ditahan: klip berhenti di `At`, paling cepat dilepas setelah menahan Min, penuh setelah Max.
	Hold: { At: number, Min: number, Max: number, MinScale: number }?,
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
	Combo: { string }, -- urutan ayunan biasa
	ComboReset: number, -- dtk tanpa menyerang sebelum kembali ke ayunan pertama
	Skill: Skill,
	Moves: { [string]: Move },
	Extra: { [string]: any }?, -- angka khusus tool ini (Mastery, dst.)
	Effects: { [string]: any }?, -- suara & efek, dibaca Client/Moves/<Tool>
}

local sets: { [string]: MoveSet } = {}
for _, module in script:GetChildren() do
	if module:IsA("ModuleScript") then
		sets[module.Name] = require(module) :: any
	end
end

return sets
