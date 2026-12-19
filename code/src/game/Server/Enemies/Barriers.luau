--!strict
-- Penghalang yang bisa dihancurkan musuh darat (gerbang Fortress). Pemiliknya mendaftar lewat add; musuh cukup bertanya
-- apakah ada penghalang di depannya.

local Workspace = game:GetService("Workspace")

export type Barrier = {
	Part: BasePart,
	IsBlocking: () -> boolean, -- false = terbuka / sudah hancur
	Damage: (amount: number) -> (),
}

local Barriers = {}

local barriers: { [BasePart]: Barrier } = {}
local parts: { Instance } = {}

function Barriers.add(barrier: Barrier)
	barriers[barrier.Part] = barrier
	table.insert(parts, barrier.Part)
end

-- Penghalang aktif pertama dalam `range` studs dari `from` ke arah mendatar `toward`.
function Barriers.ahead(from: Vector3, toward: Vector3, range: number): Barrier?
	local direction = (toward - from) * Vector3.new(1, 0, 1)
	if #parts == 0 or direction.Magnitude < 0.1 then
		return nil
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = parts
	params.RespectCanCollide = true
	local hit = Workspace:Raycast(from, direction.Unit * math.min(range, direction.Magnitude), params)
	local barrier = hit and barriers[hit.Instance :: BasePart]
	return if barrier and barrier.IsBlocking() then barrier else nil
end

-- Penghalang aktif terdekat.
function Barriers.nearest(from: Vector3): Barrier?
	local best: Barrier? = nil
	local bestDistance = math.huge
	for part, barrier in barriers do
		local distance = (part.Position - from).Magnitude
		if distance < bestDistance and barrier.IsBlocking() then
			best, bestDistance = barrier, distance
		end
	end
	return best
end

return Barriers
