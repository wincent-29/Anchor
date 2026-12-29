--!strict
-- Pembuat model tool yang dipegang pemain, GREYBOX (Design Backlog GM-10). Model final diletakkan di
-- ServerStorage.Assets.Tools.<Weapon> (Model, PrimaryPart "Handle" = titik genggam); kode tidak perlu berubah.
-- Senjata dua tangan terpisah (Dual Dagger): Model "OffHand" di dalamnya (PrimaryPart "OffHandle") dilas ke tangan kiri.
-- Bukan objek Tool bawaan Roblox: Tool belum didukung penuh oleh Server Authority, jadi model dilas ke tangan.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local MoveSets = require(ReplicatedStorage.Shared.Config.Moves)
local ToolsTypes = require(ReplicatedStorage.Shared.Config.ToolsConfig)

local ToolFactory = {}

local HOLD_OFFSET = CFrame.new(0, -0.2, 0) * CFrame.Angles(math.rad(-15), 0, 0)
-- Jenis yang animasinya butuh letak genggam persis (Cutlass: bilah lurus ke -Z tangan, sama dengan rig di Blender).
local STRAIGHT = CFrame.new(0, -0.158, 0)
local HOLD_OFFSETS: { [string]: CFrame } = { Cutlass = STRAIGHT }

local function part(name: string, size: Vector3, position: Vector3, color: Color3, material: Enum.Material): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.CFrame = CFrame.new(position)
	p.Color = color
	p.Material = material
	return p
end

local BUILDERS: { [string]: () -> { Part } } = {
	-- Part pertama wajib "Handle" (titik genggam di pusatnya).
	Shovel = function()
		local wood = Color3.fromRGB(134, 94, 58)
		local iron = Color3.fromRGB(110, 112, 118)
		return {
			part("Handle", Vector3.new(0.3, 4, 0.3), Vector3.zero, wood, Enum.Material.Wood),
			part("Grip", Vector3.new(1, 0.3, 0.3), Vector3.new(0, 2.1, 0), wood, Enum.Material.Wood),
			part("Blade", Vector3.new(1.1, 1.4, 0.2), Vector3.new(0, -2.4, 0), iron, Enum.Material.Metal),
		}
	end,
	-- Laras mengarah ke depan (-Z tangan): gagang & badan kayu + laras besi.
	Flintlock = function()
		local wood = Color3.fromRGB(134, 94, 58)
		local iron = Color3.fromRGB(70, 74, 82)
		return {
			part("Handle", Vector3.new(0.35, 0.9, 0.35), Vector3.zero, wood, Enum.Material.Wood),
			part("Body", Vector3.new(0.35, 0.45, 1.2), Vector3.new(0, 0.55, -0.2), wood, Enum.Material.Wood),
			part("Barrel", Vector3.new(0.25, 0.25, 2), Vector3.new(0, 0.6, -1.7), iron, Enum.Material.Metal),
		}
	end,
	-- Bilah ke -Z tangan. Part "Blade" = tempat jejak tebasan (ToolSkillController).
	Cutlass = function()
		local grip = Color3.fromRGB(92, 60, 44)
		local brass = Color3.fromRGB(196, 152, 72)
		local steel = Color3.fromRGB(196, 202, 210)
		return {
			part("Handle", Vector3.new(0.24, 0.24, 0.9), Vector3.zero, grip, Enum.Material.Wood),
			part("Guard", Vector3.new(0.5, 0.9, 0.16), Vector3.new(0, 0, -0.52), brass, Enum.Material.Metal),
			part("Blade", Vector3.new(0.12, 0.5, 2.9), Vector3.new(0, 0, -2.05), steel, Enum.Material.Metal),
		}
	end,
}

-- Tool berbasis data (Config.Moves) yang modelnya belum dipasang: tongkat polos.
local function placeholder(): { Part }
	local color = Color3.fromRGB(150, 150, 155)
	return {
		part("Handle", Vector3.new(0.3, 0.3, 1), Vector3.zero, color, Enum.Material.SmoothPlastic),
		part("Blade", Vector3.new(0.2, 0.6, 2.5), Vector3.new(0, 0, -1.75), color, Enum.Material.SmoothPlastic),
	}
end

local function build(weapon: string, kind: string): Model
	local assets = ServerStorage:FindFirstChild("Assets")
	local tools = assets and assets:FindFirstChild("Tools")
	local template = tools and tools:FindFirstChild(weapon)
	if template and template:IsA("Model") and template.PrimaryPart then
		return template:Clone()
	end

	local builder = BUILDERS[kind] or placeholder
	local model = Instance.new("Model")
	local parts = builder()
	local handle = parts[1]
	for _, p in parts do
		p.Parent = model
		if p ~= handle then
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = handle
			weld.Part1 = p
			weld.Parent = p
		end
	end
	model.PrimaryPart = handle
	return model
end

-- Pasang tool ke tangan kanan karakter. nil bila karakter belum lengkap.
function ToolFactory.attach(character: Model, tool: ToolsTypes.ToolInfo): Model?
	local hand = character:FindFirstChild("RightHand") or character:FindFirstChild("Right Arm")
	if not hand or not hand:IsA("BasePart") then
		return nil
	end
	local model = build(tool.Weapon, tool.Kind)
	model.Name = "EquippedTool"
	for _, child in model:GetDescendants() do
		if child:IsA("BasePart") then
			child.Anchored = false
			child.CanCollide = false
			child.CanTouch = false
			child.CanQuery = false
			child.Massless = true
		end
	end
	local handle = model.PrimaryPart :: BasePart
	local moves = if tool.Moves then (MoveSets :: any)[tool.Moves] else nil
	local offset = HOLD_OFFSETS[tool.Kind] or (if moves then moves.Grip or STRAIGHT else HOLD_OFFSET)
	model:PivotTo(hand.CFrame * offset)
	-- FreeWeapon: sendi yang digerakkan klip (Pose "Handle"); selain itu senjata kaku di tangan.
	local weld: JointInstance = if moves and moves.FreeWeapon then Instance.new("Motor6D") else Instance.new("Weld")
	weld.Name = "HandWeld"
	weld.Part0 = hand
	weld.Part1 = handle
	weld.C0 = offset
	weld.Parent = handle
	local offHand = model:FindFirstChild("OffHand")
	local leftHand = character:FindFirstChild("LeftHand")
	if offHand and offHand:IsA("Model") and offHand.PrimaryPart and leftHand and leftHand:IsA("BasePart") then
		offHand:PivotTo(leftHand.CFrame * offset)
		local offWeld = Instance.new("Weld")
		offWeld.Name = "OffHandWeld"
		offWeld.Part0 = leftHand
		offWeld.Part1 = offHand.PrimaryPart
		offWeld.C0 = offset
		offWeld.Parent = offHand.PrimaryPart
	end
	model.Parent = character
	return model
end

return ToolFactory
