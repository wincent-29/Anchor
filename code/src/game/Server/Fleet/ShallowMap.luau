--!strict
-- Peta air dangkal untuk SeaRoute: pantai & karang asli yang melebar keluar dari kotak Ground / Shoal. Diukur dengan
-- pemeriksaan kandas yang sama dengan kapal (ShipSimulation.isShallow), sekali per daratan setelah peta jadi.
--   build(lands)          : ukur semua daratan (yield; dicicil supaya server tidak tersendat)
--   distance(point)       : jarak ke dangkal terdekat (studs, dibulatkan ke petak); math.huge = jauh
-- Angka: ShipOrdersConfig.Shallows.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local ShipBrain = require(script.Parent.Parent.Enemies.ShipBrain)

local ShallowConfig = Config.ShipOrders.Shallows
local CELL = ShallowConfig.CellSize
local STRIDE = 4096 -- kunci petak = x * STRIDE + z
local HALF = STRIDE // 2
local NEIGHBORS = { STRIDE, -STRIDE, 1, -1 }

local ShallowMap = {}

local ready = false
local near: { [number]: number } = {} -- petak -> jarak ke dangkal terdekat; petak jauh tidak dicatat

local function keyOf(point: Vector3): number
	return (math.round(point.X / CELL) + HALF) * STRIDE + math.round(point.Z / CELL) + HALF
end

-- false = belum selesai diukur; pemakai memakai kotak pulau dulu.
function ShallowMap.isReady(): boolean
	return ready
end

function ShallowMap.distance(point: Vector3): number
	return near[keyOf(point)] or math.huge
end

local function measure(rect: ShipBrain.Rect, draft: number, into: { [number]: boolean })
	local reach = math.ceil((rect.Reach + ShallowConfig.Margin) / CELL)
	local centerX, centerZ = math.round(rect.CenterX / CELL), math.round(rect.CenterZ / CELL)
	local rays = 0
	for x = centerX - reach, centerX + reach do
		for z = centerZ - reach, centerZ + reach do
			local point = Vector3.new(x * CELL, 0, z * CELL)
			local localPoint = rect.Inverse * point
			if
				math.abs(localPoint.X) > rect.HalfX + ShallowConfig.Margin
				or math.abs(localPoint.Z) > rect.HalfZ + ShallowConfig.Margin
			then
				continue
			end
			if ShipSimulation.isShallow(point, draft) then
				into[keyOf(point)] = true
			end
			rays += 1
			if rays % ShallowConfig.RaysPerStep == 0 then
				task.wait()
			end
		end
	end
end

function ShallowMap.build(lands: { Model }, draft: number)
	local shallow: { [number]: boolean } = {}
	for _, land in lands do
		local rect = ShipBrain.rectOf(land)
		if rect then
			measure(rect, draft, shallow)
		end
	end
	-- Jarak disebar dari petak tepi saja; bagian dalam = 0.
	local result: { [number]: number } = {}
	local spread = math.ceil(ShallowConfig.Reach / CELL)
	local edges = 0
	for key in shallow do
		result[key] = 0
		local edge = false
		for _, step in NEIGHBORS do
			edge = edge or not shallow[key + step]
		end
		if edge then
			for dx = -spread, spread do
				for dz = -spread, spread do
					local other = key + dx * STRIDE + dz
					local distance = math.sqrt(dx * dx + dz * dz) * CELL
					if not shallow[other] and distance < (result[other] or math.huge) then
						result[other] = distance
					end
				end
			end
			edges += 1
			if edges % ShallowConfig.RaysPerStep == 0 then
				task.wait()
			end
		end
	end
	near = result
	ready = true
end

return ShallowMap
