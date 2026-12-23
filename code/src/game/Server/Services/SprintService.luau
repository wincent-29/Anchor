--!strict
-- Lari di server: menyiapkan input & Attribute untuk GameShared/SprintSimulation, lalu menjalankannya.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local SprintSimulation = require(ReplicatedStorage.GameShared.SprintSimulation)
local WalkSpeed = require(script.Parent.Parent.World.WalkSpeed)

local SprintService = {}

local function onCharacter(character: Model)
	local humanoid = character:WaitForChild("Humanoid", 10)
	if humanoid and humanoid:IsA("Humanoid") then
		humanoid:SetAttribute("SprintBlend", 0)
		WalkSpeed.start(humanoid)
	end
end

local function onPlayer(player: Player)
	local context = Instance.new("InputContext")
	context.Name = SprintSimulation.Name
	local action = Instance.new("InputAction")
	action.Name = SprintSimulation.ActionName
	action.Type = Enum.InputActionType.Bool
	local binding = Instance.new("InputBinding")
	binding.Name = "Client"
	binding.Type = Enum.InputBindingType.Scriptable
	binding.Parent = action
	action.Parent = context
	context.Parent = player

	player.CharacterAdded:Connect(onCharacter)
	if player.Character then
		task.spawn(onCharacter, player.Character)
	end
end

function SprintService:Start()
	SprintSimulation.initialize()
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayer, player)
	end
	Players.PlayerAdded:Connect(onPlayer)
end

return SprintService
