--!strict
-- Hitungan murni: tempat berdiri di sekeliling sasaran. Sudut dalam radian di bidang datar.

local Formation = {}

local TAU = 2 * math.pi

function Formation.bearing(center: Vector3, position: Vector3): number
	return math.atan2(position.Z - center.Z, position.X - center.X)
end

function Formation.point(center: Vector3, angle: number, radius: number): Vector3
	return center + Vector3.new(math.cos(angle) * radius, 0, math.sin(angle) * radius)
end

-- Selisih sudut -pi..pi.
function Formation.turn(from: number, to: number): number
	return (to - from + math.pi) % TAU - math.pi
end

-- 0..1: seberapa jauh `angle` dari penyerang terdekat (1 = sisi berlawanan). Tanpa penyerang = 0.
function Formation.flank(angle: number, attackers: { number }): number
	if #attackers == 0 then
		return 0
	end
	local nearest = math.pi
	for _, other in attackers do
		nearest = math.min(nearest, math.abs(Formation.turn(other, angle)))
	end
	return nearest / math.pi
end

-- Tempat yang dibagi rata menurut sudut. Urutannya mengikuti sudut sekarang, jadi tidak ada yang saling menyilang.
function Formation.slots(bearings: { number }): { number }
	local count = #bearings
	local order: { number } = {}
	for index = 1, count do
		order[index] = index
	end
	table.sort(order, function(a, b)
		return bearings[a] % TAU < bearings[b] % TAU
	end)
	local step = TAU / math.max(count, 1)
	local x, z = 0, 0
	for rank, index in order do
		local offset = bearings[index] - (rank - 1) * step
		x += math.cos(offset)
		z += math.sin(offset)
	end
	local base = math.atan2(z, x)
	local slots: { number } = {}
	for rank, index in order do
		slots[index] = base + (rank - 1) * step
	end
	return slots
end

-- Arah mundur: menjauh dari sasaran, dibelokkan ke belakang teman terdekat.
function Formation.retreat(angle: number, mates: { number }, maxTurn: number): number
	local best: number? = nil
	for _, mate in mates do
		local turn = Formation.turn(angle, mate)
		if best == nil or math.abs(turn) < math.abs(best) then
			best = turn
		end
	end
	return angle + math.clamp(best or 0, -maxTurn, maxTurn)
end

-- Titik di antara pengejar dan yang dilindungi.
function Formation.between(chaser: Vector3, ward: Vector3, standOff: number): Vector3
	local offset = (ward - chaser) * Vector3.new(1, 0, 1)
	if offset.Magnitude < 0.1 then
		return ward
	end
	return chaser + offset.Unit * math.min(standOff, offset.Magnitude / 2) + Vector3.new(0, ward.Y - chaser.Y, 0)
end

return Formation
