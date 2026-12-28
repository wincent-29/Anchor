--!strict
-- Geometri & hitungan tabrakan poligon lambung kapal (2D di bidang XZ) untuk semua jenis kapal (pemain, sekutu, musuh).
-- Dipakai bersama oleh ShipSimulation (klien & server, prediksi mulus) dan ShipCollisionService (server, damage & impuls).
-- Angka tuning: ShipsConfig.Collision.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local CollisionConfig = Config.Ships.Collision
local VERTEX_COUNT = 7
local EPSILON = 1e-5

export type Body = {
	Position: Vector3,
	Velocity: Vector3,
	Yaw: number,
	HalfX: number,
	HalfZ: number,
	Radius: number,
	Mass: number,
}

export type Contact = {
	Normal: Vector3, -- arah unit datar dari B menuju A (mendorong A ke +Normal, B ke -Normal)
	Depth: number, -- kedalaman tembus (studs > 0)
	Point: Vector3, -- titik kontak dunia (di ketinggian tengah kedua lambung)
}

export type Impact = {
	ClosingSpeed: number, -- kecepatan relatif saling mendekat sepanjang normal (studs/dtk)
	ShareA: number, -- porsi dorongan untuk A (berdasar massa)
	ShareB: number, -- porsi dorongan untuk B
	BounceSpeed: number, -- kecepatan pantul total yang dibagi menurut ShareA/ShareB
	SeparationSpeed: number, -- kecepatan pemisah agar tidak saling tembus
	DamageA: number, -- damage hull untuk A (0 bila di bawah MinImpactSpeed)
	DamageB: number, -- damage hull untuk B
}

local ShipHullCollision = {}

-- Ukuran lambung datar & bobot massa relatif (sebanding luas lambung, supaya Man o' War jauh lebih berat dari Sloop).
function ShipHullCollision.dimensions(hull: BasePart): (number, number, number, number)
	local probe = hull:FindFirstChild("BowProbe")
	local probeZ = if probe and probe:IsA("Attachment") then math.abs(probe.Position.Z) else 0
	local halfX = hull.Size.X * 0.5 * CollisionConfig.HitboxScaleX
	local halfZ = math.max(hull.Size.Z * 0.5, probeZ) * CollisionConfig.HitboxScaleZ
	local radius = math.sqrt(halfX * halfX + halfZ * halfZ)
	local mass = math.max(halfX * halfZ, 1)
	return halfX, halfZ, radius, mass
end

function ShipHullCollision.bodyFromHull(hull: BasePart, yawOverride: number?, velocityOverride: Vector3?): Body
	local yaw = yawOverride
	if yaw == nil then
		local _, currentYaw = hull.CFrame:ToOrientation()
		yaw = currentYaw
	end
	local halfX, halfZ, radius, mass = ShipHullCollision.dimensions(hull)
	local velocity = velocityOverride or hull.AssemblyLinearVelocity
	return {
		Position = hull.Position,
		Velocity = Vector3.new(velocity.X, 0, velocity.Z),
		Yaw = yaw :: number,
		HalfX = halfX,
		HalfZ = halfZ,
		Radius = radius,
		Mass = mass,
	}
end

-- 7 titik poligon konveks lambung di bidang XZ: haluan lancip (-Z), sisi kiri/kanan lebar penuh, buritan datar (+Z).
-- Koordinat disimpan sejajar dalam dua array X & Z agar ringan tanpa alokasi Vector3 per titik.
local function buildPolygon(body: Body): ({ number }, { number })
	local cx, cz = body.Position.X, body.Position.Z
	local sinY, cosY = math.sin(body.Yaw), math.cos(body.Yaw)
	-- Basis lokal di dunia (haluan = -Z = (-sinY, -cosY), kanan = +X = (cosY, -sinY)).
	local rx, rz = cosY, -sinY
	local bx, bz = sinY, cosY -- arah +Z (menuju buritan)
	local hx, hz = body.HalfX, body.HalfZ
	local bowZ = -hz * CollisionConfig.BowTaperZ
	local sternZ = hz * CollisionConfig.SternTaperZ
	local sternX = hx * CollisionConfig.SternTaperX

	local xs = table.create(VERTEX_COUNT, 0)
	local zs = table.create(VERTEX_COUNT, 0)

	-- 1: ujung haluan (0, -hz)
	xs[1], zs[1] = cx - bx * hz, cz - bz * hz
	-- 2: bahu haluan kanan (+hx, bowZ)
	xs[2], zs[2] = cx + rx * hx + bx * bowZ, cz + rz * hx + bz * bowZ
	-- 3: bahu buritan kanan (+hx, sternZ)
	xs[3], zs[3] = cx + rx * hx + bx * sternZ, cz + rz * hx + bz * sternZ
	-- 4: sudut buritan kanan (+sternX, +hz)
	xs[4], zs[4] = cx + rx * sternX + bx * hz, cz + rz * sternX + bz * hz
	-- 5: sudut buritan kiri (-sternX, +hz)
	xs[5], zs[5] = cx - rx * sternX + bx * hz, cz - rz * sternX + bz * hz
	-- 6: bahu buritan kiri (-hx, sternZ)
	xs[6], zs[6] = cx - rx * hx + bx * sternZ, cz - rz * hx + bz * sternZ
	-- 7: bahu haluan kiri (-hx, bowZ)
	xs[7], zs[7] = cx - rx * hx + bx * bowZ, cz - rz * hx + bz * bowZ
	return xs, zs
end

local function project(xs: { number }, zs: { number }, ax: number, az: number): (number, number)
	local minP = xs[1] * ax + zs[1] * az
	local maxP = minP
	for index = 2, VERTEX_COUNT do
		local value = xs[index] * ax + zs[index] * az
		if value < minP then
			minP = value
		elseif value > maxP then
			maxP = value
		end
	end
	return minP, maxP
end

-- Titik terjauh dari poligon sepanjang (dirX, dirZ); bila dua titik hampir sejajar (tepi datar), pakai tengahnya.
local function supportPoint(xs: { number }, zs: { number }, dirX: number, dirZ: number): (number, number)
	local best = -math.huge
	for index = 1, VERTEX_COUNT do
		local value = xs[index] * dirX + zs[index] * dirZ
		if value > best then
			best = value
		end
	end
	local sumX, sumZ, count = 0, 0, 0
	for index = 1, VERTEX_COUNT do
		local value = xs[index] * dirX + zs[index] * dirZ
		if value >= best - 0.8 then
			sumX += xs[index]
			sumZ += zs[index]
			count += 1
		end
	end
	if count == 0 then
		return xs[1], zs[1]
	end
	return sumX / count, sumZ / count
end

-- Uji SAT 2D antara dua poligon lambung. Mengembalikan Contact bila tumpang tindih, nil bila terpisah.
function ShipHullCollision.test(a: Body, b: Body): Contact?
	local dx = a.Position.X - b.Position.X
	local dz = a.Position.Z - b.Position.Z
	local maxDist = a.Radius + b.Radius
	if dx * dx + dz * dz > maxDist * maxDist then
		return nil
	end

	local ax, az = buildPolygon(a)
	local bx, bz = buildPolygon(b)

	local minOverlap = math.huge
	local bestNx, bestNz = 0, 0
	local fromA = true

	local function testEdges(px: { number }, pz: { number }, isA: boolean): boolean
		for index = 1, VERTEX_COUNT do
			local nextIndex = if index == VERTEX_COUNT then 1 else index + 1
			local ex = px[nextIndex] - px[index]
			local ez = pz[nextIndex] - pz[index]
			local length = math.sqrt(ex * ex + ez * ez)
			if length > EPSILON then
				local nx, nz = -ez / length, ex / length
				local minA, maxA = project(ax, az, nx, nz)
				local minB, maxB = project(bx, bz, nx, nz)
				local overlap = math.min(maxA, maxB) - math.max(minA, minB)
				if overlap <= 0 then
					return false
				end
				if overlap < minOverlap then
					minOverlap = overlap
					bestNx, bestNz = nx, nz
					fromA = isA
				end
			end
		end
		return true
	end

	if not testEdges(ax, az, true) or not testEdges(bx, bz, false) then
		return nil
	end

	-- Pastikan normal mengarah dari B ke A.
	if dx * bestNx + dz * bestNz < 0 then
		bestNx, bestNz = -bestNx, -bestNz
	end

	-- Titik kontak: sudut terdalam dari kapal penabrak digeser setengah kedalaman tembus.
	local contactX, contactZ: number
	if fromA then
		local sx, sz = supportPoint(bx, bz, bestNx, bestNz)
		contactX = sx - bestNx * (minOverlap * 0.5)
		contactZ = sz - bestNz * (minOverlap * 0.5)
	else
		local sx, sz = supportPoint(ax, az, -bestNx, -bestNz)
		contactX = sx + bestNx * (minOverlap * 0.5)
		contactZ = sz + bestNz * (minOverlap * 0.5)
	end

	return {
		Normal = Vector3.new(bestNx, 0, bestNz),
		Depth = minOverlap,
		Point = Vector3.new(contactX, (a.Position.Y + b.Position.Y) * 0.5, contactZ),
	}
end

-- Pengali sudut hantaman: haluan lebih kokoh (BowMultiplier), lambung samping lebih rentan (BroadsideMultiplier).
local function angleMultiplier(body: Body, inwardNormal: Vector3): number
	local forward = Vector3.new(-math.sin(body.Yaw), 0, -math.cos(body.Yaw))
	local bowDot = forward:Dot(inwardNormal)
	if bowDot > 0.55 then
		return CollisionConfig.BowMultiplier
	end
	local sideDot = math.abs(Vector3.new(-forward.Z, 0, forward.X):Dot(inwardNormal))
	if sideDot > 0.55 then
		return CollisionConfig.BroadsideMultiplier
	end
	return 1
end

-- Hitung pantulan, pemisahan, dan damage untuk kedua kapal dari hasil Contact.
function ShipHullCollision.computeImpact(a: Body, b: Body, contact: Contact): Impact
	local normal = contact.Normal -- B -> A
	local invA, invB = 1 / a.Mass, 1 / b.Mass
	local totalInv = invA + invB
	local shareA = invA / totalInv
	local shareB = invB / totalInv

	-- Kecepatan saling mendekat (>0 berarti menabrak masuk, <=0 berarti sudah saling menjauh).
	local closing = (b.Velocity - a.Velocity):Dot(normal)
	local bounce = 0
	if closing > 0 then
		bounce = math.clamp(
			closing * (1 + CollisionConfig.Restitution),
			CollisionConfig.MinBounceSpeed,
			CollisionConfig.MaxBounceSpeed
		)
	end
	local separation = math.min(contact.Depth * CollisionConfig.SeparationGain, CollisionConfig.MaxSeparationSpeed)

	local damageA, damageB = 0, 0
	if closing >= CollisionConfig.MinImpactSpeed then
		local capped = math.min(closing, CollisionConfig.MaxImpactSpeed) - CollisionConfig.MinImpactSpeed
		local baseDamage = CollisionConfig.DamagePerSpeed * (capped ^ CollisionConfig.SpeedExponent)
		local ratioA = math.clamp(
			math.sqrt(b.Mass / a.Mass),
			CollisionConfig.MassDamageRatioMin,
			CollisionConfig.MassDamageRatioMax
		)
		local ratioB = math.clamp(
			math.sqrt(a.Mass / b.Mass),
			CollisionConfig.MassDamageRatioMin,
			CollisionConfig.MassDamageRatioMax
		)
		-- Normal mengarah dari B ke A: bagi A arah lawan adalah -normal; bagi B arah lawan adalah +normal.
		damageA = baseDamage * ratioA * angleMultiplier(a, -normal)
		damageB = baseDamage * ratioB * angleMultiplier(b, normal)
	end

	return {
		ClosingSpeed = closing,
		ShareA = shareA,
		ShareB = shareB,
		BounceSpeed = bounce,
		SeparationSpeed = separation,
		DamageA = damageA,
		DamageB = damageB,
	}
end

-- Berapa banyak kecepatan maju yang hilang & sentakan putaran yaw saat menerima dorongan sepanjang `pushDir` (unit).
function ShipHullCollision.impulseEffect(
	body: Body,
	contactPoint: Vector3,
	pushDir: Vector3,
	pushSpeed: number
): (number, number)
	local forward = Vector3.new(-math.sin(body.Yaw), 0, -math.cos(body.Yaw))
	local headOn = math.max(0, forward:Dot(-pushDir))
	local speedLoss = pushSpeed * headOn * CollisionConfig.SpeedLossFactor

	-- Torsi 2D: r x impulse (komponen Y = r.z * imp.x - r.x * imp.z; yaw positif = belok kiri).
	local rx = contactPoint.X - body.Position.X
	local rz = contactPoint.Z - body.Position.Z
	local lever = (rz * pushDir.X - rx * pushDir.Z) / math.max(body.Radius, 1)
	local yawKick = math.clamp(
		lever * pushSpeed * CollisionConfig.TorqueFactor,
		-CollisionConfig.MaxYawKick,
		CollisionConfig.MaxYawKick
	)
	return speedLoss, yawKick
end

return ShipHullCollision
