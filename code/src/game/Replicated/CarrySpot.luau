--!strict
-- Letak benda bawaan (Treasure, barang quest) saat ditaruh. Dipakai server untuk menaruh dan klien untuk bayangannya,
-- jadi keduanya selalu menunjuk titik yang sama. Benda bawaan tidak boleh saling menumpuk.
--   CarrySpot.register(model)                        : catat ukuran alasnya & beri Tag (server, sekali)
--   CarrySpot.find(root, ignore, canRest) -> spot?   : tempat di depan pemain, atau di kakinya bila depan kosong
--   CarrySpot.blocked(model, cframe) -> boolean      : ada benda bawaan lain di situ?
--   CarrySpot.free(model, cframe, ignore, canRest)   : tempat kosong terdekat di sekitar `cframe`
-- Kontrak Model: Tag "Carriable", Attribute "CarrySize" & "CarryCenter" (relatif pivot), "HolderId" (UserId pembawa),
--   "NoRest1" / "NoRest2" = titik depan / kaki ditolak syarat khusus benda itu (hanya dihitung server).

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Placement = require(script.Parent.Placement)
local ShipSimulation = require(script.Parent.ShipSimulation)

local CarryConfig = Config.Treasure.Carry
local SIZE = "CarrySize"
local CENTER = "CarryCenter"

export type Spot = { CFrame: CFrame, Hit: RaycastResult }
-- `index` = titik ke berapa yang diuji (1 = depan, 2 = kaki).
export type CanRest = (hit: RaycastResult, index: number) -> boolean

local CarrySpot = {
	Tag = "Carriable",
	Holder = "HolderId",
	NoRest = { "NoRest1", "NoRest2" },
}

local function upOf(hit: RaycastResult): Vector3
	local model = hit.Instance:FindFirstAncestorOfClass("Model")
	while model do
		if model:HasTag(ShipSimulation.Tag) then
			local hull = model.PrimaryPart
			return if hull then hull.CFrame.UpVector else Vector3.yAxis
		end
		model = model:FindFirstAncestorOfClass("Model")
	end
	return Vector3.yAxis
end

local function spotAt(hit: RaycastResult, facing: Vector3): Spot
	return { CFrame = Placement.upright(hit.Position, facing, upOf(hit)), Hit = hit }
end

function CarrySpot.register(model: Model)
	local pivot = model:GetPivot()
	local low, high = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") and part.Transparency < 1 then
			local offset = pivot:ToObjectSpace(part.CFrame)
			local half = part.Size / 2
			local reach = offset.RightVector:Abs() * half.X
				+ offset.UpVector:Abs() * half.Y
				+ offset.LookVector:Abs() * half.Z
			low = low:Min(offset.Position - reach)
			high = high:Max(offset.Position + reach)
		end
	end
	if low.X > high.X then
		low, high = Vector3.zero, Vector3.zero
	end
	model:SetAttribute(SIZE, high - low)
	model:SetAttribute(CENTER, (high + low) / 2)
	model:AddTag(CarrySpot.Tag)
end

-- Titik yang diuji untuk pembawa di `root`, berurutan.
function CarrySpot.points(root: CFrame): { Vector3 }
	return { root.Position + root.LookVector * CarryConfig.PlaceForward, root.Position }
end

function CarrySpot.find(root: CFrame, ignore: { Instance }, canRest: CanRest?): Spot?
	for index, point in CarrySpot.points(root) do
		local hit = Placement.below(point, CarryConfig.PlaceDrop, ignore)
		if hit and (not canRest or canRest(hit, index)) then
			return spotAt(hit, -root.LookVector) -- bagian depan benda menghadap pemain
		end
	end
	return nil
end

-- Dua kotak berputar saling masuk? Diuji di bidang alas `a`, dengan celah PlaceGap; beda lantai tidak dihitung.
local function overlaps(a: CFrame, aSize: Vector3, b: CFrame, bSize: Vector3): boolean
	local offset = a:ToObjectSpace(b)
	local between = offset.Position
	if math.abs(between.Y) >= (aSize.Y + bSize.Y) / 2 then
		return false
	end
	local right, back = offset.RightVector, offset.ZVector
	for _, axis in { Vector3.xAxis, Vector3.zAxis, right, back } do
		local flat = axis * Vector3.new(1, 0, 1)
		if flat.Magnitude > 0.01 then
			local unit = flat.Unit
			local reach = (math.abs(unit.X) * aSize.X + math.abs(unit.Z) * aSize.Z) / 2
				+ (math.abs(unit:Dot(right)) * bSize.X + math.abs(unit:Dot(back)) * bSize.Z) / 2
			if math.abs(between:Dot(unit)) >= reach + CarryConfig.PlaceGap then
				return false
			end
		end
	end
	return true
end

local function boxOf(model: Model, pivot: CFrame): (CFrame?, Vector3)
	local size, center = model:GetAttribute(SIZE), model:GetAttribute(CENTER)
	if typeof(size) ~= "Vector3" or typeof(center) ~= "Vector3" then
		return nil, Vector3.zero
	end
	return pivot * CFrame.new(center), size
end

function CarrySpot.blocked(model: Model, cframe: CFrame): boolean
	local box, size = boxOf(model, cframe)
	if not box then
		return false
	end
	for _, other in CollectionService:GetTagged(CarrySpot.Tag) do
		if other ~= model and other:IsA("Model") and other:GetAttribute(CarrySpot.Holder) == nil then
			local otherBox, otherSize = boxOf(other, other:GetPivot())
			if otherBox and overlaps(box, size, otherBox, otherSize) then
				return true
			end
		end
	end
	return false
end

-- Cincin demi cincin menjauh dari `cframe`, hanya di lantai yang kurang lebih sama tinggi. nil = penuh semua.
function CarrySpot.free(model: Model, cframe: CFrame, ignore: { Instance }, canRest: CanRest?): Spot?
	local search = CarryConfig.FreeSearch
	for ring = 1, search.Rings do
		for step = 1, search.Directions do
			local angle = step / search.Directions * 2 * math.pi
			local reach = Vector3.new(math.cos(angle), 0, math.sin(angle)) * ring * search.Step
			local hit = Placement.below(cframe.Position + reach, CarryConfig.PlaceDrop, ignore)
			if hit and math.abs(hit.Position.Y - cframe.Y) <= search.MaxRise and (not canRest or canRest(hit, 1)) then
				local spot = spotAt(hit, cframe.LookVector)
				if not CarrySpot.blocked(model, spot.CFrame) then
					return spot
				end
			end
		end
	end
	return nil
end

return CarrySpot
