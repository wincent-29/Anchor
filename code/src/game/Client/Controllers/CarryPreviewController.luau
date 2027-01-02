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

local CHECK_INTERVAL = 0.05 -- batas frekuensi raycast & cek tumpukan (20 Hz) agar tidak memicu stutter

local held: Model? = nil
local heldParts: { BasePart } = {}
local heldSize = Vector3.one
local heldCenter = Vector3.zero
local ghostPart: Part
local box: BoxHandleAdornment
local lastFree: boolean? = nil
local nextCheck = 0
local lastSpot: CarrySpot.Spot? = nil

local function clear()
	held = nil
	lastFree = nil
	lastSpot = nil
	nextCheck = 0
	for _, part in heldParts do
		part.LocalTransparencyModifier = 0
	end
	table.clear(heldParts)
	CarryPreviewController.CanPlace = false
	box.Adornee = nil
	if ghostPart then
		ghostPart.Parent = nil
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
			local size, center = held:GetAttribute("CarrySize"), held:GetAttribute("CarryCenter")
			heldSize = if typeof(size) == "Vector3" then size * PreviewConfig.Scale else Vector3.one
			heldCenter = if typeof(center) == "Vector3" then center * PreviewConfig.Scale else Vector3.zero
			ghostPart.Size = heldSize
			ghostPart.Parent = Workspace
			box.Size = heldSize
			box.CFrame = CFrame.identity
			box.Adornee = ghostPart
			for _, part in held:GetDescendants() do
				if part:IsA("BasePart") then
					part.LocalTransparencyModifier = PreviewConfig.HeldTransparency
					table.insert(heldParts, part)
				end
			end
		end
	end
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
	local model = held
	if not model or not root or not root:IsA("BasePart") then
		return
	end

	local now = os.clock()
	if now >= nextCheck then
		nextCheck = now + CHECK_INTERVAL
		local world = Workspace:FindFirstChild("World")
		local props = world and world:FindFirstChild("Props")
		local spot = CarrySpot.find(root.CFrame, if props then { props } else {}, function(_, index)
			return model:GetAttribute(CarrySpot.NoRest[index]) ~= true
		end)
		lastSpot = spot
		local free = spot ~= nil and not CarrySpot.blocked(model, spot.CFrame)
		CarryPreviewController.CanPlace = free
		if free ~= lastFree then
			lastFree = free
			local color = if free then PreviewConfig.Free else PreviewConfig.Blocked
			box.Color3 = color
			ghostPart.Color = color
		end
	end

	-- Tanpa pijakan (mis. di atas laut): bayangan setinggi kaki di depan pemain.
	local pivot = if lastSpot
		then lastSpot.CFrame
		else root.CFrame * CFrame.new(0, -PreviewConfig.FeetBelow, -CarryConfig.PlaceForward) * CFrame.Angles(
			0,
			math.pi,
			0
		)
	ghostPart.CFrame = pivot * CFrame.new(heldCenter)
end

function CarryPreviewController:Start()
	ghostPart = Instance.new("Part")
	ghostPart.Name = "CarryPreview"
	ghostPart.Anchored = true
	ghostPart.CanCollide = false
	ghostPart.CanQuery = false
	ghostPart.CanTouch = false
	ghostPart.CastShadow = false
	ghostPart.Material = Enum.Material.SmoothPlastic
	ghostPart.Transparency = PreviewConfig.Transparency

	box = Instance.new("BoxHandleAdornment")
	box.Name = "CarryPreviewBox"
	box.Transparency = PreviewConfig.BoxTransparency
	box.AlwaysOnTop = true
	box.Parent = player:WaitForChild("PlayerGui")
	RunService.RenderStepped:Connect(update)
end

return CarryPreviewController
