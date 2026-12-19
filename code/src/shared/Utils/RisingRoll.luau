--!strict
-- Undian berkala yang peluangnya naik setiap gagal. Bisa dipakai kejadian acak apa pun (Aggressive Wave, event laut).
--   local roll = RisingRoll.new({ RollSeconds = 12, BaseChance = 0.1, ChancePerMiss = 0.05 })
--   roll:start(os.clock())                         -- undian pertama RollSeconds kemudian
--   if roll:step(os.clock(), bolehDiundi) then ... -- dipanggil berkala; true = kejadiannya datang
-- Undian yang jatuh tempo saat `allowed` = false ditahan tanpa menaikkan peluang, lalu dilakukan begitu boleh lagi.

export type Settings = { RollSeconds: number, BaseChance: number, ChancePerMiss: number }

local RisingRoll = {}
RisingRoll.__index = RisingRoll

-- Hitungan murni, dipakai juga oleh simulasi balancing.
function RisingRoll.raise(chance: number, amount: number): number
	return math.clamp(chance + amount, 0, 1)
end

function RisingRoll.new(settings: Settings, random: Random?)
	return setmetatable({
		Settings = settings,
		Random = random or Random.new(),
		Chance = settings.BaseChance, -- peluang undian berikutnya
		NextAt = 0, -- jadwal undian berikutnya
	}, RisingRoll)
end

export type Roller = typeof(RisingRoll.new({} :: any))

-- Mulai dari awal dengan peluang dasar.
function RisingRoll.start(self: Roller, now: number)
	self.Chance = self.Settings.BaseChance
	self.NextAt = now + self.Settings.RollSeconds
end

-- Naikkan peluang di luar undian (mis. kru menyalakan Beacon).
function RisingRoll.boost(self: Roller, amount: number)
	self.Chance = RisingRoll.raise(self.Chance, amount)
end

-- Undi lagi `seconds` dari sekarang tanpa mengubah peluang.
function RisingRoll.postpone(self: Roller, now: number, seconds: number)
	self.NextAt = now + seconds
end

function RisingRoll.step(self: Roller, now: number, allowed: boolean): boolean
	if not allowed or now < self.NextAt then
		return false
	end
	if self.Random:NextNumber() < self.Chance then
		return true
	end
	self.Chance = RisingRoll.raise(self.Chance, self.Settings.ChancePerMiss)
	self.NextAt = now + self.Settings.RollSeconds
	return false
end

return RisingRoll
