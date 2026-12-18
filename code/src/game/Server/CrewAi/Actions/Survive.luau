--!strict
-- Aksi "Survive": HP rendah dan ada musuh dekat. Naik ke kapal bila dekat, kalau tidak menjauh dari musuh.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Body = require(script.Parent.Parent.Body)
local Crew = require(script.Parent.Parent.Crew)
local Deck = require(script.Parent.Parent.Deck)
local Types = require(script.Parent.Parent.Types)

local CrewConfig = Config.AICrew

local function step(crew: Types.Crew, view: Types.View)
	Crew.show(crew, "Retreating")
	Crew.say(crew, "Retreat")
	local body = crew.Body
	if body.Mode ~= "Land" then
		return
	end
	local position = body.Root.Position
	local hull = Deck.hull()
	if hull and (hull.Position - position).Magnitude <= CrewConfig.Transit.BoardDistance then
		Crew.board(crew)
	elseif view.Enemy then
		local away = position - view.Enemy:GetPivot().Position
		local side = Vector3.new(away.X, 0, away.Z)
		if side.Magnitude > 0.1 then
			Body.walkLand(body, position + side.Unit * CrewConfig.Brain.DangerRadius, 1, CrewConfig.Stats.WalkSpeed)
		end
	end
end

return { step = step } :: Types.Action
