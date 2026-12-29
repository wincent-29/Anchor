--!strict
-- Bentuk data AI combat berkelompok (Server/Squad).

-- Shoot hanya untuk yang bersenjata jarak jauh (Shooters).
export type State = "Attack" | "Shoot" | "Circle" | "Recover" | "Cover" | "Free" -- Free = tidak sedang diatur kelompok

export type Foe = {
	Key: Instance,
	Position: Vector3,
	Look: Vector3?, -- arah hadap; kosong = tidak punya "belakang"
	Limit: number, -- penyerang yang boleh bersamaan
	Shooters: number?, -- penembak yang boleh bersamaan
}

-- Keadaan satu AI. Dibuat Squad.member; pemiliknya hanya membaca State, Target, Goal, Token dan mengisi Busy & InReachAt.
export type Member = {
	Key: Model,
	State: State,
	StateAt: number,
	Target: Foe?,
	Goal: Vector3?, -- tempat berdiri untuk Circle / Recover / Cover; kosong = tidak ada tempat yang aman
	Pace: number, -- kecepatan mengitari (fraksi WalkSpeed)
	Radius: number, -- jarak mengitarinya
	Spin: number, -- arah mengitarinya: 1 atau -1
	RoamUntil: number, -- sesudah ini jarak, kecepatan, & arahnya diacak ulang
	TurnReadyAt: number, -- boleh berbalik arah lagi
	Token: boolean, -- termasuk penyerang (garis depan)
	HoldUntil: number,
	InReachAt: number, -- terakhir kali sasaran dalam jangkauan
	ReadyAt: number, -- cooldown pukulannya habis
	Shift: number, -- geseran acak sesudah memukul (rad)
	Depth: number, -- jarak acaknya (x jangkauan)
	Busy: boolean, -- sedang mengayun: tempatnya tidak diambil
	WaitSince: number,
	RestUntil: number,
	RecoverReadyAt: number,
	AmbushUntil: number, -- sedang menyergap dari blindspot
	CoveredUntil: number, -- ada teman yang menyergap pemukulnya: kesempatan mundur
	SpotUntil: number, -- penembak: sesudah ini mencari tempat berdiri lagi
	Restless: boolean, -- penembak: baru menembak, waktunya pindah tempat
	Blocked: boolean, -- penembak: teman menghalangi garis tembaknya
	Pressure: number, -- 0..1
	HitAt: number,
	HitBy: Instance?,
	Scores: { [string]: number },
	Say: ((key: string) -> ())?,
}

-- Jarak senjata seorang penembak (EnemyShotsConfig).
export type Range = { Near: number, Min: number, Max: number, Range: number }

export type Entry = {
	Member: Member,
	Position: Vector3,
	Foes: { Foe }, -- yang boleh dikejar AI ini
	Allows: ((point: Vector3) -> boolean)?, -- batas tambahan pemiliknya (mis. jarak pulang)
	Ground: BasePart,
	Reach: number, -- jangkauan pukulnya (studs)
	Range: Range?, -- terisi = penembak
}

-- Yang harus dilindungi: teman yang menolong, pemain ber-HP rendah.
export type Ward = { Key: any, Position: Vector3 }

return nil
