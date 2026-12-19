--!strict
-- Bentuk data satu Titik Bangun, dipakai FortBuildService, Defenses, dan BuildModels.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ConfigTypes = require(ReplicatedStorage.Shared.Config.FortBuildsConfig)

export type Site = {
	Info: ConfigTypes.Site,
	Base: CFrame, -- alas bangunan, menghadap keluar Fortress
	Post: BasePart,
	Label: TextLabel,
	BuildPrompt: ProximityPrompt, -- pilih bangunan / tuang Gold
	ChangePrompt: ProximityPrompt,
	RepairPrompt: ProximityPrompt,
	Build: string?, -- bangunan yang dipilih
	Level: number, -- 0 = belum jadi
	Paid: number, -- Gold yang sudah dituang untuk level berikutnya
	Pending: { [number]: number }, -- UserId -> bagian dari Paid
	Spent: { [number]: number }, -- UserId -> Gold di level yang sudah jadi
	Health: number,
	MaxHealth: number,
	Model: Model?,
	ReadyAt: number, -- os.clock() aksi berikutnya
}

return {}
