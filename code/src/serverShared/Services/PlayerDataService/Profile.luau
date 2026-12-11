--!strict
-- Template profil default + sanitasi/migrasi data yang dibaca dari DataStore.
-- Data dari DataStore tetap diperlakukan tidak terpercaya: bisa korup, versi lama, atau dimanipulasi.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Types = require(ReplicatedStorage.Shared.Types)

local Profile = {}

-- Nama field statistik (skema). Dipakai sanitasi & validasi API PlayerDataService.
Profile.ModeStatFields = { "Played", "Won", "WinStreak", "BestWinStreak", "LoseStreak" }
Profile.TotalStatNames = { "EnemyDamage", "ShipDamage", "EnemiesKilled", "Repairs", "PlaytimeSeconds" }

local function newModeStats(): Types.ModeStats
	return { Played = 0, Won = 0, WinStreak = 0, BestWinStreak = 0, LoseStreak = 0 }
end

local function newStats(): Types.PlayerStats
	local modes = {}
	for _, mode in Config.Modes.Order do
		modes[mode] = newModeStats()
	end
	local totals = {}
	for _, name in Profile.TotalStatNames do
		totals[name] = 0
	end
	return { Modes = modes :: any, Totals = totals :: any }
end

local function newClasses(): Types.PlayerClasses
	local owned = {}
	for id, info in Config.Classes.Classes do
		if info.Free then
			owned[id] = true
		end
	end
	return { Owned = owned, Equipped = Config.Classes.DefaultClass }
end

function Profile.new(): Types.PlayerProfile
	local currencies = {}
	for name, info in Config.Economy.Currencies do
		currencies[name] = info.StartingAmount
	end

	return {
		SchemaVersion = Config.Data.SchemaVersion,
		Currencies = currencies :: any,
		UnlockedLateGame = false,
		Stats = newStats(),
		Classes = newClasses(),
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

	-- Migrasi per SchemaVersion:
	-- v1 -> v2: Stats lama (GamesPlayed/GamesWon tanpa mode) diganti Stats.Modes/Stats.Totals.
	-- Data v1 hanya berasal dari uji Studio (game belum rilis), jadi angka lama tidak dipindahkan.
	-- v2 -> v3: Classes baru; profil lama otomatis mendapat class gratis (default dari Profile.new).

	if type(data.Currencies) == "table" then
		for name in profile.Currencies do
			profile.Currencies[name] = sanitizeCount(data.Currencies[name], Config.Economy.MaxCurrencyBalance)
		end
	end

	profile.UnlockedLateGame = data.UnlockedLateGame == true

	local maxStat = Config.Data.MaxStatValue
	local stats = data.Stats
	if type(stats) == "table" then
		if type(stats.Modes) == "table" then
			for mode, modeStats in profile.Stats.Modes do
				local rawMode = stats.Modes[mode]
				if type(rawMode) == "table" then
					for _, field in Profile.ModeStatFields do
						(modeStats :: any)[field] = sanitizeCount(rawMode[field], maxStat)
					end
				end
			end
		end
		if type(stats.Totals) == "table" then
			for _, name in Profile.TotalStatNames do
				(profile.Stats.Totals :: any)[name] = sanitizeCount(stats.Totals[name], maxStat)
			end
		end
	end

	-- Hanya class yang dikenal Config yang dipertahankan; class gratis selalu dimiliki.
	local classes = data.Classes
	if type(classes) == "table" then
		if type(classes.Owned) == "table" then
			for id in Config.Classes.Classes do
				if classes.Owned[id] == true then
					profile.Classes.Owned[id] = true
				end
			end
		end
		if type(classes.Equipped) == "string" and profile.Classes.Owned[classes.Equipped] then
			profile.Classes.Equipped = classes.Equipped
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
