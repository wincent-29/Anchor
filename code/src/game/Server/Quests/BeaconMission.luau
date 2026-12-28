--!strict
-- Quest pulau Tipe 2: satu misi Beacon (Config `Mission`: MissingGem / BrokenMonolith / FlameCarrier) ditambah side quest
-- opsional (Config `Sides` = nama modul di folder ini). Semua musuh penjaga dilepas dari awal, muncul saat didekati.
--   Mission.start(ctx, card) -> { Skip, Lantern? }   ;   Side.start(ctx, mission)
-- Kunci, pengumuman, dan kartu "selesai" ada di sini; misinya memanggil finish() saat Beacon boleh dinyalakan.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local QuestCarry = require(script.Parent.QuestCarry)
local QuestContext = require(script.Parent.QuestContext)

-- Alat bersama ketiga misi.
export type Stage = {
	Card: QuestContext.Card,
	Steps: number,
	Settings: any, -- Config.IslandQuests.Missions[nama]
	Text: any,
	SetPower: (power: number?) -> (), -- 0..1: celah monolith yang menyala
	Finish: () -> (), -- syarat terpenuhi: Beacon boleh dinyalakan
	IsFinished: () -> boolean,
}
export type Mission = { Skip: () -> boolean, Lantern: QuestCarry.Carry? }

local BeaconMission = {}

function BeaconMission.start(ctx: QuestContext.Context)
	local settings = Config.IslandQuests.Missions[ctx.Config.Mission]
	local text = settings.Text
	local card = ctx:Card("Main", ctx.Name, settings.Steps)
	local finished = false

	local function setPower(power: number?)
		ctx.Island:SetAttribute("BeaconPower", power)
	end
	ctx:Add(function()
		setPower(nil)
	end)

	local stage: Stage = {
		Card = card,
		Steps = settings.Steps,
		Settings = settings,
		Text = text,
		SetPower = setPower,
		Finish = function()
			if finished then
				return
			end
			finished = true
			setPower(1)
			ctx:UnlockBeacon()
			ctx:Banner(text.Ready)
			card:Set({ Step = settings.Steps, Objective = text.LightBeacon, Marker = ctx.Beacon.Position })
		end,
		IsFinished = function()
			return finished
		end,
	}

	ctx:LockBeacon()
	for name in ctx.Config.Groups do
		ctx:Release(name)
	end
	local mission: Mission = (require(script.Parent:FindFirstChild(ctx.Config.Mission)) :: any).start(ctx, stage)
	for _, side in ctx.Config.Sides do
		(require(script.Parent:FindFirstChild(side)) :: any).start(ctx, mission)
	end
	ctx:OnLit(function()
		finished = true
		setPower(nil)
		card:Done()
		ctx:Banner(text.Lit)
	end)
	return { Skip = mission.Skip }
end

return BeaconMission
