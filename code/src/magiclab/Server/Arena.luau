--!strict
-- Arena uji jurus: dibuat saat Play saja, jadi tidak ada yang tersimpan di place Design dan tidak mengganggu Fortress.

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local MagicConfig = require(ReplicatedStorage.MagicLab.MagicConfig)

local SAND = Color3.fromRGB(204, 160, 108)
local ROCK = Color3.fromRGB(150, 138, 124)
local STRAW = Color3.fromRGB(214, 178, 104)
-- Posisi boneka (x, z) dari titik muncul pemain; -z = depan.
local DUMMIES = {
	Vector2.new(0, -16),
	Vector2.new(-9, -20),
	Vector2.new(9, -20),
	Vector2.new(-5, -42),
	Vector2.new(6, -45),
	Vector2.new(-16, -60),
	Vector2.new(15, -62),
	Vector2.new(0, -66),
}

local Arena = {}
local folder: Folder
local template: Model

local function block(name: string, size: Vector3, cframe: CFrame, color: Color3, material: Enum.Material): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.Size = size
	part.CFrame = cframe
	part.Color = color
	part.Material = material
	part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	part.Parent = folder
	return part
end

local function spawnDummy(offset: Vector2)
	local dummy = template:Clone()
	local feet = MagicConfig.ArenaCenter + Vector3.new(offset.X, 0, offset.Y)
	dummy:PivotTo(CFrame.new(feet + Vector3.new(0, 3, 0)) * CFrame.Angles(0, math.pi, 0))
	dummy.Parent = folder
	CollectionService:AddTag(dummy, MagicConfig.DummyTag)
	local humanoid = dummy:FindFirstChildOfClass("Humanoid") :: Humanoid
	humanoid.Died:Once(function()
		task.wait(MagicConfig.DummyRespawn)
		dummy:Destroy()
		spawnDummy(offset)
	end)
end

function Arena.build()
	folder = Instance.new("Folder")
	folder.Name = "MagicArena"
	folder.Parent = Workspace

	local center, size = MagicConfig.ArenaCenter, MagicConfig.ArenaSize
	block("Ground", Vector3.new(size, 12, size), CFrame.new(center - Vector3.new(0, 6, 0)), SAND, Enum.Material.Sand)
	local random = Random.new(4)
	for index = 1, 22 do -- batu di tepi: pembanding ukuran efek
		local angle = index / 22 * math.pi * 2
		local radius = random:NextNumber(105, 170)
		local scale = random:NextNumber(8, 26)
		block(
			"Rock",
			Vector3.new(scale, scale * random:NextNumber(0.6, 1.3), scale * 0.8),
			CFrame.new(center + Vector3.new(math.cos(angle) * radius, scale * 0.2, math.sin(angle) * radius))
				* CFrame.Angles(random:NextNumber(-0.3, 0.3), random:NextNumber(0, 6), random:NextNumber(-0.3, 0.3)),
			ROCK,
			Enum.Material.Slate
		)
	end

	local description = Instance.new("HumanoidDescription")
	for _, limb in { "HeadColor", "TorsoColor", "LeftArmColor", "RightArmColor", "LeftLegColor", "RightLegColor" } do
		(description :: any)[limb] = STRAW
	end
	template = Players:CreateHumanoidModelFromDescription(description, Enum.HumanoidRigType.R15)
	template.Name = "Training Dummy"
	local humanoid = template:FindFirstChildOfClass("Humanoid") :: Humanoid
	humanoid.MaxHealth, humanoid.Health = MagicConfig.DummyHealth, MagicConfig.DummyHealth
	humanoid.DisplayName = "Training Dummy"
	for _, offset in DUMMIES do
		spawnDummy(offset)
	end
end

function Arena.spawnPoint(): CFrame
	return CFrame.new(MagicConfig.ArenaCenter + Vector3.new(0, 4, 6))
end

return Arena
