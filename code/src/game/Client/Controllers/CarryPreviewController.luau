--!strict
-- Bayangan benda yang sedang dibawa di titik jatuhnya nanti: hijau = bisa ditaruh, merah = terhalang benda bawaan lain
-- atau tidak ada pijakan. Kotak tipisnya terlihat menembus badan, dan benda di tangan dibuat tembus pandang, karena
-- keduanya menutupi titik jatuh dari kamera belakang. Hanya terlihat oleh pembawanya; keputusan akhir tetap di server (CarryService).
--   CarryPreviewController.CanPlace : dibaca TreasureController untuk tombol Place

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local CarrySpot = require(ReplicatedStorage.GameShared.CarrySpot)

local CarryConfig = Config.Treasure.Carry
local PreviewConfig = CarryConfig.Preview

local player = Players.LocalPlayer

local CarryPreviewController = { CanPlace = false }

local held: Model? = nil
local ghost: Model? = nil
local ghostParts: { BasePart } = {}
local heldParts: { BasePart } = {}
local box: BoxHandleAdornment

local function clear()
	held = nil
	for _, part in heldParts do
		part.LocalTransparencyModifier = 0
	end
	table.clear(heldParts)
	table.clear(ghostParts)
	CarryPreviewController.CanPlace = false
	box.Adornee = nil
	if ghost then
		ghost:Destroy()
		ghost = nil
	end
end

local function findHeld(): Model?
	for _, model in CollectionService:GetTagged(CarrySpot.Tag) do
		if model:IsA("Model") and model.PrimaryPart and model:GetAttribute(CarrySpot.Holder) == player.UserId then
			return model
		end
	end
	return nil
end

-- Salinan polos berisi Part saja: tanpa las (masih menunjuk badan pemain), tekstur, tombol, label, dan Tag.
local function buildGhost(model: Model): Model
	local copy = model:Clone()
	copy.Name = "CarryPreview"
	for _, tag in copy:GetTags() do
		copy:RemoveTag(tag)
	end
	for _, child in copy:GetDescendants() do
		if child:IsA("BasePart") then
			child.Anchored = true
			child.CanCollide = false
			child.CanQuery = false
			child.CanTouch = false
			child.CastShadow = false
			if child.Transparency < 1 then
				child.Transparency = PreviewConfig.Transparency
				child.Material = Enum.Material.SmoothPlastic
				if child:IsA("MeshPart") then
					child.TextureID = ""
				end
				table.insert(ghostParts, child)
			end
		elseif not child:IsA("DataModelMesh") and not child:IsA("Model") then
			child:Destroy()
		end
	end
	copy:ScaleTo(copy:GetScale() * PreviewConfig.Scale)
	copy.Parent = Workspace
	return copy
end

local function update()
	if player:GetAttribute("Carrying") == nil then
		if held then
			clear()
		end
		return
	end
	if not held or not held.Parent or held:GetAttribute(CarrySpot.Holder) ~= player.UserId then
		clear()
		held = findHeld()
		if held then
			local copy = buildGhost(held)
			local size, center = held:GetAttribute("CarrySize"), held:GetAttribute("CarryCenter")
			local base = copy.PrimaryPart
			if base and typeof(size) == "Vector3" and typeof(center) == "Vector3" then
				box.Size = size * PreviewConfig.Scale
				box.CFrame = base.CFrame:ToObjectSpace(copy:GetPivot() * CFrame.new(center * PreviewConfig.Scale))
				box.Adornee = base
			end
			ghost = copy
			for _, part in held:GetDescendants() do
				if part:IsA("BasePart") then
					table.insert(heldParts, part)
				end
			end
		end
	end
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	local model, copy = held, ghost
	if not model or not copy or not root or not root:IsA("BasePart") then
		return
	end

	local world = Workspace:FindFirstChild("World")
	local props = world and world:FindFirstChild("Props")
	local spot = CarrySpot.find(root.CFrame, if props then { props } else {}, function(_, index)
		return model:GetAttribute(CarrySpot.NoRest[index]) ~= true
	end)
	local free = spot ~= nil and not CarrySpot.blocked(model, spot.CFrame)
	CarryPreviewController.CanPlace = free
	local color = if free then PreviewConfig.Free else PreviewConfig.Blocked
	box.Color3 = color
	for _, part in ghostParts do
		part.Color = color
	end
	for _, part in heldParts do
		part.LocalTransparencyModifier = PreviewConfig.HeldTransparency
	end
	-- Tanpa pijakan (mis. di atas laut): bayangan setinggi kaki di depan pemain.
	copy:PivotTo(
		if spot
			then spot.CFrame
			else root.CFrame * CFrame.new(0, -PreviewConfig.FeetBelow, -CarryConfig.PlaceForward) * CFrame.Angles(
				0,
				math.pi,
				0
			)
	)
end

function CarryPreviewController:Start()
	box = Instance.new("BoxHandleAdornment")
	box.Name = "CarryPreviewBox"
	box.Transparency = PreviewConfig.BoxTransparency
	box.AlwaysOnTop = true
	box.Parent = player:WaitForChild("PlayerGui")
	RunService.RenderStepped:Connect(update)
end

return CarryPreviewController
