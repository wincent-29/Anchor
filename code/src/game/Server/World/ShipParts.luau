--!strict
-- Mengganti tampilan komponen kapal: Sail, Helm, Figurehead, Livery (meriam dipasang CannonService).
-- Kontrak model: ServerStorage.Assets.ShipComponents.<PartId> > Model "<ShipId>" (dibuat khusus kapal itu) atau "Default";
-- pivotnya = titik slot (Livery: pusat Part "Hull"). Slot = Attachment "<Slot>Slot" di Part "Hull" (kapal: assets/generators/StarterShip, Wavebreaker).
-- Hasil: Model bernama slotnya di dalam Model kapal, dilas ke Hull.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ShipPartsTypes = require(ReplicatedStorage.Shared.Config.ShipPartsConfig)
local ShipsConfig = require(ReplicatedStorage.Shared.Config.ShipsConfig)
local AssetStore = require(ReplicatedStorage.Shared.Utils.AssetStore)

local SLOTS = { "Sail", "Helm", "Figurehead" }

local ShipParts = {}

-- Bagian bawaan cetakan kapal + letaknya relatif Hull. nil = kapal ini tidak punya bawaannya (Figurehead).
local function builtIn(shipId: string, slot: string): (Model?, CFrame?)
	local template = AssetStore.find("Ships", shipId)
	local part = template and template:FindFirstChild(slot)
	local hull = template and template.PrimaryPart
	if part and part:IsA("Model") and hull then
		return part:Clone(), hull.CFrame:ToObjectSpace(part:GetPivot())
	end
	return nil, nil
end

local function component(shipId: string, slot: string, partId: string?, hull: BasePart): (Model?, CFrame?)
	if not partId then
		return builtIn(shipId, slot)
	end
	local model = AssetStore.find("ShipComponents", partId, shipId)
		or AssetStore.find("ShipComponents", partId, "Default")
	local point = hull:FindFirstChild(`{slot}Slot`)
	if model and point and point:IsA("Attachment") then
		return model:Clone(), point.CFrame
	end
	warn(`[ShipParts] {partId} tidak ada untuk {shipId}, dipakai bawaan kapal`)
	return builtIn(shipId, slot)
end

-- Las semua mesh ke Hull di letaknya sekarang.
local function weldTo(hull: BasePart, model: Instance)
	for _, item in model:GetDescendants() do
		if item:IsA("WeldConstraint") then
			item:Destroy() -- las bawaan cetakan menunjuk Hull cetakannya
		elseif item:IsA("BasePart") then
			item.Anchored = false
			item.Massless = true
			local weld = Instance.new("Weld")
			weld.Part0 = hull
			weld.Part1 = item
			weld.C0 = hull.CFrame:ToObjectSpace(item.CFrame)
			weld.Parent = item
		end
	end
end

-- Livery mengganti kayu lambung bawaan (HullModel.Hull_Wood) dengan versi bercat + ornamennya. Kayu aslinya hanya
-- disembunyikan, supaya bisa kembali tanpa cetakan.
local function paint(ship: Model, shipId: string, hull: BasePart, liveryId: string?)
	local old = ship:FindFirstChild("Livery")
	if old then
		old:Destroy()
	end
	local body = ship:FindFirstChild("HullModel")
	local wood = body and body:FindFirstChild("Hull_Wood")
	if not wood or not wood:IsA("BasePart") then
		return
	end
	local livery = liveryId and AssetStore.find("ShipComponents", liveryId, shipId)
	if liveryId and not livery then
		warn(`[ShipParts] {liveryId} belum dibuat untuk {shipId}, lambung tetap polos`)
	end
	wood.Transparency = if livery then 1 else 0
	wood.CastShadow = livery == nil
	if livery then
		local model = livery:Clone()
		model.Name = "Livery"
		model:PivotTo(hull.CFrame)
		weldTo(hull, model)
		model.Parent = ship
	end
end

function ShipParts.dress(ship: Model, shipId: string, parts: ShipPartsTypes.Parts)
	local hull = ship.PrimaryPart
	if not hull then
		return
	end
	for _, slot in SLOTS do
		local current = ship:FindFirstChild(slot)
		if current then
			current:Destroy()
		end
		local model, relative = component(shipId, slot, (parts :: any)[slot], hull)
		if model and relative then
			model.Name = slot
			model:PivotTo(hull.CFrame * relative)
			weldTo(hull, model)
			model.Parent = ship
		end
	end
	paint(ship, shipId, hull, parts.Livery)
end

-- Pengingat untuk pembuat konten: tiap Livery wajib ada di semua kapal, dan sebaliknya.
function ShipParts.warnMissingLiveries()
	for _, set in ShipPartsTypes.Sets do
		local liveryId = set.Parts.Livery
		for shipId in ShipsConfig.Stats do
			if liveryId and not AssetStore.find("ShipComponents", liveryId, shipId) then
				warn(`[ShipParts] {liveryId} belum dibuat untuk {shipId}`)
			end
		end
	end
end

return ShipParts
