--!strict
-- Template profil default + sanitasi/migrasi data yang dibaca dari DataStore.
-- Data dari DataStore tetap diperlakukan tidak terpercaya: bisa korup, versi lama, atau dimanipulasi.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Types = require(ReplicatedStorage.Shared.Types)

local Profile = {}

local STAT_NAMES = { "GamesPlayed", "GamesWon" }

function Profile.new(): Types.PlayerProfile
	local currencies = {}
	for name, info in Config.Economy.Currencies do
		currencies[name] = info.StartingAmount
	end

	return {
		SchemaVersion = Config.Data.SchemaVersion,
		Currencies = currencies :: any,
		UnlockedLateGame = false,
		Stats = {
			GamesPlayed = 0,
			GamesWon = 0,
		},
	}
end

local function sanitizeCount(value: unknown, max: number): number
	if type(value) ~= "number" or value ~= value or value == math.huge or value == -math.huge then
		return 0
	end
	return math.clamp(math.floor(value), 0, max)
end

-- Mengembalikan profil valid dari data mentah apa pun (nil = pemain baru).
function Profile.sanitize(raw: unknown): Types.PlayerProfile
	local profile = Profile.new()
	if type(raw) ~= "table" then
		return profile
	end
	local data = raw :: any

	-- Migrasi per SchemaVersion ditambahkan di sini saat skema berubah (if data.SchemaVersion < 2 then ...).

	if type(data.Currencies) == "table" then
		for name in profile.Currencies do
			profile.Currencies[name] = sanitizeCount(data.Currencies[name], Config.Economy.MaxCurrencyBalance)
		end
	end

	profile.UnlockedLateGame = data.UnlockedLateGame == true

	if type(data.Stats) == "table" then
		for _, name in STAT_NAMES do
			(profile.Stats :: any)[name] = sanitizeCount(data.Stats[name], Config.Economy.MaxCurrencyBalance)
		end
	end

	return profile
end

function Profile.deepCopy<T>(value: T): T
	if type(value) ~= "table" then
		return value
	end
	local copy = {}
	for k, v in value :: any do
		copy[k] = Profile.deepCopy(v)
	end
	return copy :: any
end

return Profile
