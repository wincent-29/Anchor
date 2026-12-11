--!strict
-- Token bucket per-pemain untuk membatasi spam Remote dari klien.

local Players = game:GetService("Players")

export type RateLimiter = {
	check: (self: RateLimiter, player: Player) -> boolean,
	_capacity: number,
	_refillPerSecond: number,
	_buckets: { [Player]: { tokens: number, last: number } },
}

local RateLimiter = {}
RateLimiter.__index = RateLimiter

-- capacity: jumlah request burst maksimum; refillPerSecond: token yang pulih per detik.
function RateLimiter.new(capacity: number, refillPerSecond: number): RateLimiter
	local self = setmetatable({
		_capacity = capacity,
		_refillPerSecond = refillPerSecond,
		_buckets = {},
	}, RateLimiter) :: any

	Players.PlayerRemoving:Connect(function(player)
		self._buckets[player] = nil
	end)

	return self
end

-- true jika request boleh diproses, false jika pemain melebihi batas.
function RateLimiter.check(self: RateLimiter, player: Player): boolean
	local now = os.clock()
	local bucket = self._buckets[player]
	if not bucket then
		bucket = { tokens = self._capacity, last = now }
		self._buckets[player] = bucket
	end

	bucket.tokens = math.min(self._capacity, bucket.tokens + (now - bucket.last) * self._refillPerSecond)
	bucket.last = now

	if bucket.tokens < 1 then
		return false
	end
	bucket.tokens -= 1
	return true
end

return RateLimiter
