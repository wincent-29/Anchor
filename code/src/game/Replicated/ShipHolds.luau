--!strict
-- Ruang kering di dalam lambung kapal (palka / bilge) yang lantainya di bawah garis air: Part kotak tak terlihat
-- ber-Tag "ShipHold" di Model kapal. Di dalamnya pemain berjalan (SwimSimulation), tetap dihitung di atas kapal
-- (ShipSimulation), dan laut tidak digambar bila kameranya ikut di dalam (HoldController).
--   ShipHolds.at(position, ship?) -> Part | nil      `ship` = hanya palka milik kapal itu

local CollectionService = game:GetService("CollectionService")

local ShipHolds = {}

ShipHolds.Tag = "ShipHold"

-- Bentuk palka, dibaca sekali dari Attribute (tanpa Attribute = kotak penuh):
--   HalfWidths: NumberSequence = setengah lebar dari ujung haluan (0) ke ujung buritan (1); ruangnya mengikuti lambung.
--   FloorRise: number + FlatFloor: NumberRange (z lokal) = lantai di luar rentang itu panggung setinggi FloorRise.
--   Front / Middle / Back: number = bentuk lama (parabola).
type Shape = { Widths: { NumberSequenceKeypoint }?, Rise: number, FlatFrom: number, FlatTo: number }

local holds: { [BasePart]: Shape } = {}

local function readShape(hold: BasePart): Shape
	local widths, rise, flat =
		hold:GetAttribute("HalfWidths"), hold:GetAttribute("FloorRise"), hold:GetAttribute("FlatFloor")
	local shape: Shape = { Widths = nil, Rise = 0, FlatFrom = -math.huge, FlatTo = math.huge }
	if typeof(widths) == "NumberSequence" then
		shape.Widths = widths.Keypoints
	end
	if type(rise) == "number" and typeof(flat) == "NumberRange" then
		shape.Rise, shape.FlatFrom, shape.FlatTo = rise, flat.Min, flat.Max
	end
	return shape
end

local function halfWidth(hold: BasePart, shape: Shape, z: number): number
	local widths = shape.Widths
	if widths then
		local t = math.clamp(z / hold.Size.Z + 0.5, 0, 1)
		for index = 2, #widths do
			local from, to = widths[index - 1], widths[index]
			if t <= to.Time then
				return math.lerp(from.Value, to.Value, (t - from.Time) / (to.Time - from.Time))
			end
		end
	end
	local front, middle, back = hold:GetAttribute("Front"), hold:GetAttribute("Middle"), hold:GetAttribute("Back")
	if type(front) ~= "number" or type(middle) ~= "number" or type(back) ~= "number" then
		return hold.Size.X / 2
	end
	local t = math.clamp(z / (hold.Size.Z / 2), -1, 1)
	return middle + (back - front) / 2 * t + ((back + front) / 2 - middle) * t * t
end

local function add(instance: Instance)
	if instance:IsA("BasePart") then
		holds[instance] = readShape(instance)
	end
end

for _, instance in CollectionService:GetTagged(ShipHolds.Tag) do
	add(instance)
end
CollectionService:GetInstanceAddedSignal(ShipHolds.Tag):Connect(add)
CollectionService:GetInstanceRemovedSignal(ShipHolds.Tag):Connect(function(instance)
	holds[instance :: BasePart] = nil :: any
end)

function ShipHolds.at(position: Vector3, ship: Model?): BasePart?
	for hold, shape in holds do
		local offset = hold.CFrame:PointToObjectSpace(position)
		local half = hold.Size / 2
		if
			math.abs(offset.Y) <= half.Y
			and math.abs(offset.Z) <= half.Z
			and math.abs(offset.X) <= halfWidth(hold, shape, offset.Z)
			and (not ship or hold:IsDescendantOf(ship))
		then
			return hold
		end
	end
	return nil
end

-- Titik di dalam palka yang paling dekat dengan `position`, berjarak `margin` dari dinding, lantai, & langit-langitnya.
function ShipHolds.clamp(hold: BasePart, position: Vector3, margin: number): Vector3
	local shape = holds[hold] or readShape(hold)
	local limit = hold.Size / 2 - Vector3.one * margin
	local offset = hold.CFrame:PointToObjectSpace(position)
	local inside = offset:Max(-limit):Min(limit)
	local side = math.max(halfWidth(hold, shape, inside.Z) - margin, 0)
	local raised = inside.Z < shape.FlatFrom or inside.Z > shape.FlatTo
	local y = if raised then math.max(inside.Y, shape.Rise - limit.Y) else inside.Y
	return hold.CFrame:PointToWorldSpace(Vector3.new(math.clamp(inside.X, -side, side), y, inside.Z))
end

return ShipHolds
