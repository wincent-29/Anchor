--!strict
-- Ruang kering di dalam lambung kapal (palka / bilge) yang lantainya di bawah garis air: Part kotak tak terlihat
-- ber-Tag "ShipHold" di Model kapal. Di dalamnya pemain berjalan (SwimSimulation), tetap dihitung di atas kapal
-- (ShipSimulation), dan laut tidak digambar bila kameranya ikut di dalam (HoldController).
--   ShipHolds.at(position, ship?) -> Part | nil      `ship` = hanya palka milik kapal itu

local CollectionService = game:GetService("CollectionService")

local ShipHolds = {}

ShipHolds.Tag = "ShipHold"

-- Palka yang mengikuti lambung menyempit ke kedua ujung: Attribute Front / Middle / Back = setengah lebar di haluan,
-- tengah, buritan palka (parabola di antaranya). Tanpa Attribute = kotak penuh.
local function halfWidth(hold: BasePart, z: number): number
	local front, middle, back = hold:GetAttribute("Front"), hold:GetAttribute("Middle"), hold:GetAttribute("Back")
	if type(front) ~= "number" or type(middle) ~= "number" or type(back) ~= "number" then
		return hold.Size.X / 2
	end
	local t = math.clamp(z / (hold.Size.Z / 2), -1, 1)
	return middle + (back - front) / 2 * t + ((back + front) / 2 - middle) * t * t
end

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
			math.abs(offset.Y) <= half.Y
			and math.abs(offset.Z) <= half.Z
			and math.abs(offset.X) <= halfWidth(hold, offset.Z)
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
	local inside = offset:Max(-limit):Min(limit)
	local side = math.max(halfWidth(hold, inside.Z) - margin, 0)
	return hold.CFrame:PointToWorldSpace(Vector3.new(math.clamp(inside.X, -side, side), inside.Y, inside.Z))
end

return ShipHolds
