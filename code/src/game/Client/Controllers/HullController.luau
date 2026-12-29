--!strict
-- Teks prompt tambal lubang kapal & retakan Fortress (Part Tag "HullHole" > ProximityPrompt "RepairPrompt") mengikuti Wood di tas sendiri,
-- plus pesan "RepairFailed" dari server. Teks diubah lokal karena isi tas tiap pemain berbeda.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local FreeResources = require(ReplicatedStorage.GameShared.FreeResources)
local Text = require(script.Parent.Parent.Text)
local Feed = require(script.Parent.Parent.Ui.Feed)

local TAG = "HullHole"
local player = Players.LocalPlayer

local HullController = {}

local tracked: { [BasePart]: { RBXScriptConnection } } = {}

local function render(hole: BasePart)
	local prompt = hole:FindFirstChild("RepairPrompt", true) -- gerbang: di dalam Attachment
	if not prompt or not prompt:IsA("ProximityPrompt") then
		return
	end
	local level = hole:GetAttribute("Level")
	if type(level) ~= "number" then
		return
	end
	local perLevel = (hole:GetAttribute("WoodPerLevel") or 1) :: number
	local place = hole:GetAttribute("Place") -- hanya retakan Fortress
	local have = FreeResources.inBag(player, "Wood")
	local cost = level * perLevel
	local usable = math.min(level, math.floor(have / perLevel)) * perLevel

	prompt.ObjectText = if place then Text.Hull.Crack:format(place, level) else Text.Hull.Hole:format(level)
	if usable >= cost then
		prompt.ActionText = Text.Hull.Repair:format(cost)
	elseif usable > 0 then
		prompt.ActionText = Text.Hull.Partial:format(usable, cost)
	else
		prompt.ActionText = Text.Hull.NoWood:format(cost)
	end
end

local function untrack(hole: Instance)
	local connections = tracked[hole :: BasePart]
	if connections then
		for _, connection in connections do
			connection:Disconnect()
		end
		tracked[hole :: BasePart] = nil
	end
end

local function track(instance: Instance)
	if not instance:IsA("BasePart") or tracked[instance] then
		return
	end
	local hole = instance
	tracked[hole] = {
		hole:GetAttributeChangedSignal("Level"):Connect(function()
			render(hole)
		end),
		-- Prompt bisa tiba sedikit setelah Part lewat streaming.
		hole.DescendantAdded:Connect(function(child)
			if child.Name == "RepairPrompt" then
				render(hole)
			end
		end),
	}
	render(hole)
end

function HullController:Start()
	CollectionService:GetInstanceAddedSignal(TAG):Connect(track)
	CollectionService:GetInstanceRemovedSignal(TAG):Connect(untrack)
	for _, instance in CollectionService:GetTagged(TAG) do
		track(instance)
	end

	for _, attribute in { "Bag_Wood", FreeResources.Attribute } do
		player:GetAttributeChangedSignal(attribute):Connect(function()
			for hole in tracked do
				render(hole)
			end
		end)
	end

	Net.event("GameNotify").OnClientEvent:Connect(function(data)
		if data.Type == "RepairFailed" then
			local message = Text.Errors[data.Error]
			if message then
				Feed.push(message)
			end
		end
	end)
end

return HullController
