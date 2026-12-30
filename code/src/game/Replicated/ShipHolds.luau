--!strict
-- Ruang kering di dalam lambung kapal (palka / bilge) yang lantainya di bawah garis air: Part kotak tak terlihat
-- ber-Tag "ShipHold" di Model kapal. Di dalamnya pemain berjalan (SwimSimulation), tetap dihitung di atas kapal
-- (ShipSimulation), dan laut tidak digambar bila kameranya ikut di dalam (HoldController).
--   ShipHolds.at(position, ship?) -> Part | nil      `ship` = hanya palka milik kapal itu

local CollectionService = game:GetService("CollectionService")

local ShipHolds = {}

ShipHolds.Tag = "ShipHold"

local holds: { [BasePart]: true } = {}

local function add(instance: Instance)
	if instance:IsA("BasePart") then
		holds[instance] = true
	end
end

for _, instance in CollectionService:GetTagged(ShipHolds.Tag) do
	add(instance)
end
CollectionService:GetInstanceAddedSignal(ShipHolds.Tag):Connect(add)
CollectionService:GetInstanceRemovedSignal(ShipHolds.Tag):Connect(function(instance)
	holds[instance :: BasePart] = nil
end)

function ShipHolds.at(position: Vector3, ship: Model?): BasePart?
	for hold in holds do
		local offset = hold.CFrame:PointToObjectSpace(position)
		local half = hold.Size / 2
		if
			math.abs(offset.X) <= half.X
			and math.abs(offset.Y) <= half.Y
			and math.abs(offset.Z) <= half.Z
			and (not ship or hold:IsDescendantOf(ship))
		then
			return hold
		end
	end
	return nil
end

-- Titik di dalam palka yang paling dekat dengan `position`, berjarak `margin` dari dinding & langit-langitnya.
function ShipHolds.clamp(hold: BasePart, position: Vector3, margin: number): Vector3
	local limit = hold.Size / 2 - Vector3.one * margin
	local offset = hold.CFrame:PointToObjectSpace(position)
	return hold.CFrame:PointToWorldSpace(offset:Max(-limit):Min(limit))
end

return ShipHolds
