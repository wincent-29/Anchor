--!strict
-- Air buatan di atas permukaan laut (danau Floodgate Valley): Part datar ber-Tag "WaterPool", muka atasnya = permukaan air.
-- Partnya boleh bergerak (danau surut). Pemain hanya bisa berenang di permukaannya, tidak menyelam (SwimSimulation).
--   WaterPools.at(position) -> (tinggi permukaan, Part) | nil      WaterPools.keepAbove(anchor, position) -> posisi kamera
--   Angka: Config.Waves.Pool. Pulau pemilik air = Model terdekat di atas Part-nya.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local PoolConfig = Config.Waves.Pool

local WaterPools = {}

WaterPools.Tag = "WaterPool"

local pools: { [BasePart]: true } = {}

local function add(instance: Instance)
	if instance:IsA("BasePart") then
		pools[instance] = true
	end
end

for _, instance in CollectionService:GetTagged(WaterPools.Tag) do
	add(instance)
end
CollectionService:GetInstanceAddedSignal(WaterPools.Tag):Connect(add)
CollectionService:GetInstanceRemovedSignal(WaterPools.Tag):Connect(function(instance)
	pools[instance :: BasePart] = nil
end)

-- Permukaan tertinggi di titik ini; nil = tidak di dalam wilayah air mana pun (atau jauh di bawah pulaunya).
function WaterPools.at(position: Vector3): (number?, BasePart?)
	local height: number?, found: BasePart? = nil, nil
	for pool in pools do
		local offset = pool.CFrame:PointToObjectSpace(position)
		local half = pool.Size / 2
		if math.abs(offset.X) <= half.X and math.abs(offset.Z) <= half.Z and offset.Y > -PoolConfig.Depth then
			local surface = pool.Position.Y + half.Y
			if not height or surface > height then
				height, found = surface, pool
			end
		end
	end
	return height, found
end

-- Kamera tidak ikut masuk ke bawah air selama yang dilihatnya (`anchor`) ada di permukaan atau di atasnya.
function WaterPools.keepAbove(anchor: Vector3, position: Vector3): Vector3
	local surface = WaterPools.at(position)
	if not surface or position.Y >= surface + PoolConfig.CameraLift or anchor.Y < surface - PoolConfig.CameraReach then
		return position
	end
	return Vector3.new(position.X, surface + PoolConfig.CameraLift, position.Z)
end

return WaterPools
