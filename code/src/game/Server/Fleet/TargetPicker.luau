--!strict
-- Membagi kapal musuh ke kapal-kapal kru: masing-masing melawan musuh yang berbeda, dan baru mengeroyok bila musuhnya
-- kurang. Hitungan murni; hasil langsung ditulis ke `ship.Target`. Angka: ShipOrdersConfig.Targeting.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local ShipBrain = require(script.Parent.Parent.Enemies.ShipBrain)

local TargetConfig = Config.ShipOrders.Targeting

local TargetPicker = {}

-- `members` urut hak memilih (kapal utama dulu). Tidak ada musuh = Target nil.
function TargetPicker.assign(members: { ShipBrain.Ship }, enemies: { ShipBrain.Ship }, flagship: BasePart)
	local taken: { [ShipBrain.Ship]: number } = {}
	for _, member in members do
		local best: ShipBrain.Ship? = nil
		local bestScore = math.huge
		for _, enemy in enemies do
			local score = Flat.distance(enemy.Hull.Position, member.Hull.Position)
			score += (taken[enemy] or 0) * TargetConfig.Taken
			if enemy.Hull == member.Target then
				score -= TargetConfig.Keep
			end
			if enemy.Chasing and enemy.Target == flagship then
				score -= TargetConfig.AttackingFlagship
			end
			if enemy.Health < enemy.MaxHealth * TargetConfig.WeakRatio then
				score -= TargetConfig.Weak
			end
			if score < bestScore then
				best, bestScore = enemy, score
			end
		end
		local hull = if best then best.Hull else nil
		if hull ~= member.Target then
			member.Target = hull
			member.Chasing = false -- jalur & arah putar dipilih lagi untuk sasaran baru
		end
		if best then
			taken[best] = (taken[best] or 0) + 1
			best.Hunted = true
		end
	end
end

return TargetPicker
