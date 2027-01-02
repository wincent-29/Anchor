--!strict
-- Bentuk data satu kru AI (dibuat CrewAiService) dan satu aksi (modul di Actions/).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local AICrewTypes = require(ReplicatedStorage.Shared.Config.AICrewConfig)
local ToolsTypes = require(ReplicatedStorage.Shared.Config.ToolsConfig)
local Body = require(script.Parent.Body)
local Duel = require(script.Parent.Duel)
local Strength = require(script.Parent.Strength)

export type Order = "Follow" | "Guard" | "Loot" | "Return"

export type Crew = {
	Id: string,
	Index: number,
	DisplayName: string,
	Role: AICrewTypes.Role,
	Ability: Strength.Ability, -- lengkap (Role.Ability + nilai netral)
	Melee: ToolsTypes.ToolInfo, -- paket tool tetap, sama untuk semua Role
	Ranged: ToolsTypes.ToolInfo,
	Body: Body.Body,
	Status: Configuration, -- keadaan yang dibaca klien (kontrak: CrewAiService)
	Health: number,
	State: string?, -- nil = sehat | "Downed" | "Dead"
	Order: Order,
	Leader: Player?, -- pemain yang terakhir memberi perintah
	LootPoint: Vector3?,
	Delivering: boolean, -- Loot: sedang pulang menyetor
	Bag: { [string]: number }, -- diubah hanya lewat modul Bag
	Haul: { [string]: number }, -- bagian Bag yang berasal dari loot
	BagSlots: number,
	Action: string?, -- aksi Brain yang sedang berjalan
	Fighter: Duel.Fighter,
	Rules: VitalRules,
	CombatAt: number, -- os.clock terakhir menyerang atau terkena serangan
	-- Pekerjaan berdurasi (menolong, menambal, membuka container); `Key` menandai sasarannya.
	Work: { Key: any, EndsAt: number }?,
	CarryTask: { Item: any, Kind: "Treasure" | "Quest", Leader: Player, Holding: boolean }?,
	RoamPoint: Vector3?,
	RoamAt: number,
	AttendSince: number?, -- sejak kapan pemain berdiri di dekatnya (DeckWork)
	SaidAt: { [string]: number },
}

-- Aturan HP yang dipakai Vitals.
export type VitalRules = {
	MaxHealth: number,
	Life: any, -- AICrewConfig.Life atau FortGuardsConfig.Life
	Say: (key: string, cooldown: number?) -> (),
	Leave: () -> (), -- waktu tumbang habis: badan hilang sampai muncul lagi
	Return: (() -> ())?,
}

-- Yang bisa tumbang dan ditolong: kru AI dan guard.
export type Patient = {
	DisplayName: string,
	Body: Body.Body,
	Status: Configuration,
	Health: number,
	State: string?,
	CombatAt: number,
	Rules: VitalRules,
}

-- Teman yang tumbang. `Key` = Player atau Crew.
export type DownedTarget = {
	Key: any,
	Position: Vector3,
	SecondsLeft: number,
	IsPlayer: boolean,
	Threat: Model?, -- musuh terdekat darinya
	ThreatDistance: number,
	StartHelp: (helper: Crew) -> boolean,
	StopHelp: (helper: Crew) -> (),
	Finish: (helper: Crew) -> (),
}

export type View = {
	Enemy: Model?, -- lawan pilihan otak kelompok; sebelum itu musuh terdekat yang boleh dilawan
	Enemies: { Model }, -- semua yang boleh dilawan
	EnemyDistance: number,
	Downed: DownedTarget?,
	LeaderPosition: Vector3?,
}

-- `step` dipanggil tiap keputusan selama aksi terpilih; `stop` sekali saat berganti aksi atau tumbang.
export type Action = {
	step: (crew: Crew, view: View) -> (),
	stop: ((crew: Crew) -> ())?,
}

return nil
