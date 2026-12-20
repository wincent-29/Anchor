--!strict
-- Model greybox "Arcane Staff". Sumbu Y Handle = arah ujung tongkat; saat dipegang sama dengan arah -Z tangan (kontrak animasi).

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local MagicConfig = require(ReplicatedStorage.MagicLab.MagicConfig)

local LENGTH = 5.4
local GRIP = 2.2 -- jarak genggaman dari pangkal

local Staff = {}

local function piece(
	tool: Tool,
	handle: Part?,
	name: string,
	size: Vector3,
	offset: CFrame,
	color: Color3,
	material: Enum.Material
): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.Color = color
	part.Material = material
	part.CanCollide, part.Massless, part.CanQuery = false, true, false
	if handle then
		part.CFrame = handle.CFrame * offset
		local weld = Instance.new("WeldConstraint")
		weld.Part0, weld.Part1 = handle, part
		weld.Parent = part
	end
	part.Parent = tool
	return part
end

function Staff.create(): Tool
	local tool = Instance.new("Tool")
	tool.Name = MagicConfig.ToolName
	tool.CanBeDropped = false
	tool.ToolTip = "Press 1 - 5 to cast"
	tool.Grip = CFrame.new(0, GRIP - LENGTH / 2, 0)

	local wood, gold = Color3.fromRGB(74, 44, 40), Color3.fromRGB(222, 170, 72)
	local top = LENGTH / 2
	local handle =
		piece(tool, nil, "Handle", Vector3.new(0.26, LENGTH, 0.26), CFrame.identity, wood, Enum.Material.Wood)
	piece(tool, handle, "Collar", Vector3.new(0.5, 0.22, 0.5), CFrame.new(0, top - 0.1, 0), gold, Enum.Material.Metal)
	piece(tool, handle, "Foot", Vector3.new(0.38, 0.3, 0.38), CFrame.new(0, 0.05 - top, 0), gold, Enum.Material.Metal)
	for side = -1, 1, 2 do -- dua cakar emas penjepit kristal
		local claw = CFrame.new(side * 0.36, top + 0.35, 0) * CFrame.Angles(0, 0, side * -0.35)
		piece(tool, handle, "Claw", Vector3.new(0.16, 0.9, 0.2), claw, gold, Enum.Material.Metal)
	end
	local crystal = piece(
		tool,
		handle,
		"Crystal",
		Vector3.new(0.5, 0.5, 0.5),
		CFrame.new(0, top + 0.6, 0) * CFrame.Angles(math.rad(45), 0, math.rad(35)),
		Color3.fromRGB(255, 60, 110),
		Enum.Material.Neon
	)
	local tip = Instance.new("Attachment")
	tip.Name = "Tip"
	tip.Parent = crystal

	CollectionService:AddTag(tool, MagicConfig.ToolTag)
	return tool
end

return Staff
