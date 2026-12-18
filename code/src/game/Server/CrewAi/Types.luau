--!strict
-- Bentuk data satu kru AI (dibuat CrewAiService) dan satu aksi (modul di Actions/).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local AICrewTypes = require(ReplicatedStorage.Shared.Config.AICrewConfig)
local ToolsTypes = require(ReplicatedStorage.Shared.Config.ToolsConfig)
local Body = require(script.Parent.Body)

export type Order = "Follow" | "Guard" | "Loot" | "Return"

export type Crew = {
	Id: string,
	Index: number,
	DisplayName: string,
	Role: AICrewTypes.Role,
	Tool: ToolsTypes.ToolInfo,
	Body: Body.Body,
	Status: Configuration, -- keadaan yang dibaca klien (kontrak: CrewAiService)
	Health: number,
	State: string?, -- nil = sehat | "Downed" | "Dead"
	Order: Order,
	Leader: Player?, -- pemain yang terakhir memberi perintah
	LootPoint: Vector3?,
	Delivering: boolean, -- Loot: sedang pulang menyetor
	Bag: { [string]: number },
	Action: string?, -- aksi Brain yang sedang berjalan
	NextAttack: number,
	-- Pekerjaan berdurasi (menolong, menambal, membuka container); `Key` menandai sasarannya.
	Work: { Key: any, EndsAt: number }?,
	RoamPoint: Vector3?,
	RoamAt: number,
	SaidAt: { [string]: number },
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
	Enemy: Model?, -- musuh terdekat yang boleh dilawan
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
