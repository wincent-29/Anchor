--!strict
-- HP yang terbagi menjadi beberapa bagian, masing-masing punya tingkat lubang (kapal: HullService, Fortress:
-- FortressService). Hanya hitungan; tampilan & biaya tambal diurus pemakainya.
--   local parts = Compartments.new(centers, healthPerSection, holeLevels)
--   parts:hit(localPoint, amount) -> damage masuk ke bagian terdekat dan merembet bila penuh.

local EPSILON = 1e-3

local Compartments = {}
Compartments.__index = Compartments

type Fields = { _centers: { Vector3 }, _damage: { number }, _health: number, _levels: number }
export type Compartments = typeof(setmetatable({} :: Fields, Compartments))

function Compartments.new(centers: { Vector3 }, health: number, levels: number): Compartments
	local self = setmetatable(
		{ _centers = centers, _damage = table.create(#centers, 0), _health = health, _levels = levels } :: Fields,
		Compartments
	)
	return self
end

-- Tingkat lubang bagian itu: 0 (utuh) .. holeLevels.
function Compartments.level(self: Compartments, index: number): number
	local value = self._damage[index] or 0
	if value <= EPSILON then
		return 0
	end
	return math.min(self._levels, math.ceil(value * self._levels / self._health - EPSILON))
end

-- Jumlah lubang dan jumlah semua tingkatnya.
function Compartments.totals(self: Compartments): (number, number)
	local holes, levels = 0, 0
	for index in self._centers do
		local level = self:level(index)
		if level > 0 then
			holes += 1
			levels += level
		end
	end
	return holes, levels
end

function Compartments.maxHealth(self: Compartments): number
	return self._health * #self._centers
end

function Compartments.health(self: Compartments): number
	local missing = 0
	for _, value in self._damage do
		missing += value
	end
	return math.max(self:maxHealth() - missing, 0)
end

-- Ganti HP tiap bagian; HP yang sudah hilang tetap sama banyak. Bagian yang hancur tetap hancur.
function Compartments.setSectionHealth(self: Compartments, health: number)
	local old = self._health
	self._health = health
	for index, value in self._damage do
		self._damage[index] = if value >= old - EPSILON then health else math.min(value, health)
	end
end

function Compartments.hit(self: Compartments, point: Vector3, amount: number)
	local order: { number } = {}
	for index in self._centers do
		order[index] = index
	end
	table.sort(order, function(a, b)
		return (self._centers[a] - point).Magnitude < (self._centers[b] - point).Magnitude
	end)
	local remaining = amount
	for _, index in order do
		local take = math.min(self._health - self._damage[index], remaining)
		self._damage[index] += take
		remaining -= take
		if remaining <= 0 then
			break
		end
	end
end

-- Turunkan lubang sebanyak `levels` tingkat.
function Compartments.patch(self: Compartments, index: number, levels: number)
	self:setLevel(index, self:level(index) - levels)
end

-- Tetapkan tingkat lubang bagian itu: 0 (utuh) .. holeLevels (hancur).
function Compartments.setLevel(self: Compartments, index: number, level: number)
	self._damage[index] = math.clamp(level, 0, self._levels) * self._health / self._levels
end

-- Semua bagian kehilangan `ratio` (0..1) HP-nya; 0 = utuh lagi.
function Compartments.reset(self: Compartments, ratio: number?)
	for index in self._centers do
		self._damage[index] = self._health * (ratio or 0)
	end
end

return Compartments
