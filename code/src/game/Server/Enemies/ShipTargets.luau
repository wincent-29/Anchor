--!strict
-- Daftar kapal kru yang boleh diserang kapal musuh (kapal sesi, kapal sekutu) dan cara kapal musuh memilihnya.
-- Kapal kru baru = addSource. Versi darat: Enemies/Targets. Angka: ShipOrdersConfig.EnemyTargeting.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local ShipBrain = require(script.Parent.ShipBrain)

local TargetConfig = Config.ShipOrders.EnemyTargeting

local ShipTargets = {}

local sources: { () -> { BasePart } } = {}

function ShipTargets.addSource(source: () -> { BasePart })
	table.insert(sources, source)
end

function ShipTargets.list(): { BasePart }
	local hulls: { BasePart } = {}
	for _, source in sources do
		for _, hull in source() do
			if hull.Parent then
				table.insert(hulls, hull)
			end
		end
	end
	return hulls
end

-- Kapal kru terdekat; yang sudah dikeroyok sebagian besar musuh dihindari supaya sekutu ikut menanggung tembakan.
function ShipTargets.pick(ship: ShipBrain.Ship, ships: { ShipBrain.Ship }, hulls: { BasePart }): BasePart?
	if #hulls <= 1 then
		return hulls[1]
	end
	local engaged = 1 -- termasuk kapal ini
	local load: { [BasePart]: number } = {}
	for _, other in ships do
		if other ~= ship and other.Chasing and other.Target and not other.Dead then
			engaged += 1
			load[other.Target] = (load[other.Target] or 0) + 1
		end
	end
	local best: BasePart? = nil
	local bestScore = math.huge
	for _, hull in hulls do
		local score = Flat.distance(hull.Position, ship.Hull.Position)
		if hull == ship.Target then
			score -= TargetConfig.Keep
		end
		if ((load[hull] or 0) + 1) / engaged > TargetConfig.MaxShare and engaged > 1 then
			score += TargetConfig.Crowded
		end
		if score < bestScore then
			best, bestScore = hull, score
		end
	end
	return best
end

return ShipTargets
