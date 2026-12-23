--!strict
-- Shiftlock senjata di server: menyiapkan input & Attribute untuk GameShared/AimSimulation, lalu menjalankannya bersama
-- AttackStepSimulation (langkah kecil saat menyerang) & GripSimulation (tangan kiri di gagang).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local AimSimulation = require(ReplicatedStorage.GameShared.AimSimulation)
local AttackStepSimulation = require(ReplicatedStorage.GameShared.AttackStepSimulation)
local GripSimulation = require(ReplicatedStorage.GameShared.GripSimulation)

local AimLockService = {}

local function onCharacter(character: Model)
	local humanoid = character:WaitForChild("Humanoid", 10)
	if humanoid then
		humanoid:SetAttribute("AimLocked", false)
		humanoid:SetAttribute("AimLegs", "")
		humanoid:SetAttribute("AttackStep", Vector3.zero)
	end
	local hand = character:WaitForChild("LeftHand", 10)
	if hand then
		hand:SetAttribute("GripWeight", 0)
		hand:SetAttribute("GripOffset", CFrame.identity)
	end
end

local function onPlayer(player: Player)
	local context = Instance.new("InputContext")
	context.Name = AimSimulation.Name
	local action = Instance.new("InputAction")
	action.Name = AimSimulation.ActionName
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

function AimLockService:Start()
	AimSimulation.initialize()
	AttackStepSimulation.initialize()
	GripSimulation.initialize()
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayer, player)
	end
	Players.PlayerAdded:Connect(onPlayer)
end

return AimLockService
