--!strict
-- Aksi "Revive": hampiri teman yang tumbang (pemain atau AI) lalu tolong selama waktu yang sama dengan pemain.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Body = require(script.Parent.Parent.Body)
local Crew = require(script.Parent.Parent.Crew)
local Types = require(script.Parent.Parent.Types)

local ReviveConfig = Config.Life.Revive
local REACH = ReviveConfig.ActivationDistance / 2

local helping: { [Types.Crew]: Types.DownedTarget } = {}

local function stop(crew: Types.Crew)
	local target = helping[crew]
	if target then
		helping[crew] = nil
		target.StopHelp(crew)
	end
end

local function step(crew: Types.Crew, view: Types.View)
	local downed = view.Downed
	if not downed or not Crew.claim(crew, downed.Key) then
		stop(crew)
		return
	end
	Crew.show(crew, "Reviving")
	local current = helping[crew]
	if current and current.Key ~= downed.Key then
		stop(crew)
	end
	if not Crew.travel(crew, downed.Position, REACH) then
		stop(crew) -- sasaran merayap pergi: pertolongan diulang dari awal
		crew.Work = nil
		return
	end
	if not helping[crew] then
		if not downed.StartHelp(crew) then
			return -- sedang ditolong orang lain
		end
		helping[crew] = downed
		crew.Work = nil
		Crew.say(crew, "Revive")
	end
	Body.face(crew.Body, downed.Position)
	if Crew.work(crew, downed.Key, ReviveConfig.HoldDuration) then
		helping[crew] = nil
		downed.Finish(crew)
	end
end

return { step = step, stop = stop } :: Types.Action
