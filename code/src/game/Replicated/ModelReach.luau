--!strict
-- ModelReach: jarak & titik terdekat ke sebuah Model (kapal musuh besar, jadi pusat Model tidak cukup).
-- Memakai kotak tiap BasePart; dipakai senjata di server (Weapon) dan klien (bidik, bar HP).

local ModelReach = {}

-- Titik di kotak `part` yang terdekat ke `point` (point di dalam kotak = point itu sendiri).
function ModelReach.onPart(part: BasePart, point: Vector3): Vector3
	local cframe = part.CFrame
	local relative = cframe:PointToObjectSpace(point)
	local half = part.Size * 0.5
	return cframe:PointToWorldSpace(
		Vector3.new(
			math.clamp(relative.X, -half.X, half.X),
			math.clamp(relative.Y, -half.Y, half.Y),
			math.clamp(relative.Z, -half.Z, half.Z)
		)
	)
end

-- Titik terdekat model ke `point` beserta jaraknya. nil bila model tidak punya bagian.
function ModelReach.closest(model: Instance, point: Vector3): (Vector3?, number)
	local bestPoint: Vector3? = nil
	local bestDistance = math.huge
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("BasePart") then
			local candidate = ModelReach.onPart(descendant, point)
			local distance = (candidate - point).Magnitude
			if distance < bestDistance then
				bestPoint, bestDistance = candidate, distance
			end
		end
	end
	return bestPoint, bestDistance
end

local function onSegment(a: Vector3, b: Vector3, point: Vector3): Vector3
	local ab = b - a
	local lengthSquared = ab:Dot(ab)
	if lengthSquared < 1e-6 then
		return a
	end
	return a + ab * math.clamp((point - a):Dot(ab) / lengthSquared, 0, 1)
end

-- Titik terdekat model ke ruas garis a-b beserta jarak titik itu ke garis.
function ModelReach.closestToSegment(model: Instance, a: Vector3, b: Vector3): (Vector3?, number)
	local bestPoint: Vector3? = nil
	local bestDistance = math.huge
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("BasePart") then
			local first = ModelReach.onPart(descendant, onSegment(a, b, descendant.Position))
			local second = ModelReach.onPart(descendant, onSegment(a, b, first))
			local distance = (onSegment(a, b, second) - second).Magnitude
			if distance < bestDistance then
				bestPoint, bestDistance = second, distance
			end
		end
	end
	return bestPoint, bestDistance
end

return ModelReach
