--!strict
-- Bentuk data AI combat berkelompok (Server/Squad).

export type State = "Attack" | "Circle" | "Recover" | "Cover" | "Free" -- Free = tidak sedang diatur kelompok

export type Foe = {
	Key: Instance,
	Position: Vector3,
	Look: Vector3?, -- arah hadap; kosong = tidak punya "belakang"
	Limit: number, -- penyerang yang boleh bersamaan
}

-- Keadaan satu AI. Dibuat Squad.member; pemiliknya hanya membaca State, Target, Goal, Token dan mengisi Busy & InReachAt.
export type Member = {
	Key: Model,
	State: State,
	StateAt: number,
	Target: Foe?,
	Goal: Vector3?, -- tempat berdiri untuk Circle / Recover / Cover; kosong = tidak ada tempat yang aman
	GoalUntil: number,
	Radius: number, -- jarak mengitarinya
	Token: boolean, -- memegang giliran menyerang
	TokenAt: number,
	InReachAt: number, -- terakhir kali sasaran dalam jangkauan
	Swings: number,
	MaxSwings: number,
	Busy: boolean, -- sedang mengayun: gilirannya tidak diambil
	WaitSince: number,
	RestUntil: number,
	RecoverReadyAt: number,
	Pressure: number, -- 0..1
	HitAt: number,
	HitBy: Instance?,
	Scores: { [string]: number },
	Say: ((key: string) -> ())?,
}

export type Entry = {
	Member: Member,
	Position: Vector3,
	Foes: { Foe }, -- yang boleh dikejar AI ini
	Allows: ((point: Vector3) -> boolean)?, -- batas tambahan pemiliknya (mis. jarak pulang)
	Ground: BasePart,
}

-- Yang harus dilindungi: teman yang menolong, pemain ber-HP rendah.
export type Ward = { Key: any, Position: Vector3 }

return nil
