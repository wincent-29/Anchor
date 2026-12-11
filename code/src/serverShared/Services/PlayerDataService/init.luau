--!strict
-- PlayerDataService (Tier A): satu-satunya pintu baca/tulis profil pemain ke DataStore.
-- Dipakai Lobby & Main Game. Fitur:
--   * Session lock (JobId) agar dua server tidak menimpa profil yang sama (misal saat teleport).
--   * UpdateAsync + userIds (RTBF), retry, autosave berkala, simpan saat leave & BindToClose.
--   * Semua mutasi lewat API server yang tervalidasi; klien hanya menerima snapshot via ProfileChanged.
--   * Studio tanpa akses API: otomatis mode mock (data di memori, tidak disimpan).

local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local Guard = require(ReplicatedStorage.Shared.Utils.Guard)
local Net = require(ReplicatedStorage.Shared.Net)
local Types = require(ReplicatedStorage.Shared.Types)
local Profile = require(script.Profile)

local DataConfig = Config.Data

type Session = {
	profile: Types.PlayerProfile,
	userId: number,
	released: boolean,
}

local PlayerDataService = {}

local store: DataStore
local sessions: { [Player]: Session } = {}
local loadedEvent = Instance.new("BindableEvent")
local mockMode = false
local profileChanged: RemoteEvent

-- Dipanggil (player) setelah profil siap dipakai.
PlayerDataService.ProfileLoaded = loadedEvent.Event

local function keyFor(userId: number): string
	return DataConfig.KeyPrefix .. tostring(userId)
end

local function isStudioApiDenied(err: unknown): boolean
	local message = tostring(err)
	return RunService:IsStudio()
		and (string.find(message, "API", 1, true) ~= nil or string.find(message, "403", 1, true) ~= nil)
end

local function pushToClient(player: Player)
	local session = sessions[player]
	if session and player.Parent then
		profileChanged:FireClient(player, Profile.deepCopy(session.profile))
	end
end

-- Load dengan session lock. Mengembalikan profil, atau nil jika gagal total.
local function loadAsync(player: Player): Types.PlayerProfile?
	if mockMode then
		return Profile.new()
	end

	local key = keyFor(player.UserId)
	for attempt = 1, DataConfig.LoadMaxAttempts do
		local forceSteal = attempt == DataConfig.LoadMaxAttempts
		local lockedByOther = false

		local ok, result = pcall(function()
			return store:UpdateAsync(key, function(record: any)
				record = if type(record) == "table" then record else {}
				local lock = record.Lock
				local lockIsFresh = type(lock) == "table"
					and type(lock.Time) == "number"
					and os.time() - lock.Time < DataConfig.LockStaleAfter
				if lockIsFresh and lock.JobId ~= game.JobId and not forceSteal then
					lockedByOther = true
					return nil -- batalkan tulis, coba lagi nanti
				end
				if lockIsFresh and lock.JobId ~= game.JobId then
					warn(`[PlayerData] Mengambil alih lock profil {key} dari server {lock.JobId}`)
				end
				record.Profile = Profile.sanitize(record.Profile)
				record.Lock = { JobId = game.JobId, Time = os.time() }
				return record, { player.UserId }
			end)
		end)

		if ok and not lockedByOther and type(result) == "table" then
			return Profile.sanitize(result.Profile)
		end

		if not ok then
			if isStudioApiDenied(result) then
				warn("[PlayerData] Akses API Studio ditolak -> MODE MOCK (data tidak disimpan):", result)
				mockMode = true
				return Profile.new()
			end
			warn(`[PlayerData] Load {key} gagal (percobaan {attempt}): {result}`)
		end

		if not player.Parent then
			return nil
		end
		task.wait(DataConfig.LoadRetryDelay)
	end
	return nil
end

-- Simpan profil. release = true melepas session lock (saat pemain keluar / server tutup).
local function saveAsync(player: Player, release: boolean): boolean
	local session = sessions[player]
	if not session or session.released or mockMode then
		return true
	end
	if release then
		session.released = true
	end

	local key = keyFor(session.userId)
	local snapshot = Profile.deepCopy(session.profile)

	for attempt = 1, DataConfig.SaveMaxAttempts do
		local lostLock = false
		local ok, err = pcall(function()
			store:UpdateAsync(key, function(record: any)
				if type(record) ~= "table" or type(record.Lock) ~= "table" or record.Lock.JobId ~= game.JobId then
					lostLock = true
					return nil -- server lain sudah memegang profil ini; jangan timpa
				end
				record.Profile = snapshot
				record.Lock = if release then nil else { JobId = game.JobId, Time = os.time() }
				return record, { session.userId }
			end)
		end)

		if ok then
			if lostLock then
				warn(`[PlayerData] Lock profil {key} hilang; simpan dibatalkan agar tidak menimpa data`)
				return false
			end
			return true
		end
		warn(`[PlayerData] Save {key} gagal (percobaan {attempt}): {err}`)
		task.wait(DataConfig.SaveRetryDelay)
	end
	return false
end

local function onPlayerAdded(player: Player)
	local profile = loadAsync(player)

	if not player.Parent then
		-- Pemain keluar saat loading: lepas lock yang mungkin sudah diambil.
		if profile then
			sessions[player] = { profile = profile, userId = player.UserId, released = false }
			saveAsync(player, true)
			sessions[player] = nil
		end
		return
	end

	if not profile then
		player:Kick("Data kamu gagal dimuat. Silakan masuk lagi sebentar lagi.")
		return
	end

	sessions[player] = { profile = profile, userId = player.UserId, released = false }
	loadedEvent:Fire(player)
	pushToClient(player)
end

local function onPlayerRemoving(player: Player)
	if sessions[player] then
		saveAsync(player, true)
		sessions[player] = nil
	end
end

function PlayerDataService:Init()
	store = DataStoreService:GetDataStore(DataConfig.StoreName)
	profileChanged = Net.event("ProfileChanged")
end

-- KHUSUS STUDIO: BindableFunction di ServerStorage untuk menguji API dari command bar/MCP
-- (yang berjalan di VM terpisah sehingga tidak berbagi cache require). Tidak pernah dibuat di server live.
local function createStudioDevHook()
	if not RunService:IsStudio() then
		return
	end
	local hook = Instance.new("BindableFunction")
	hook.Name = "DevPlayerData"
	hook.OnInvoke = function(method: string, ...: any)
		local fn = (PlayerDataService :: any)[method]
		assert(type(fn) == "function", `[PlayerData] Method dev tidak dikenal: {method}`)
		return fn(PlayerDataService, ...)
	end
	hook.Parent = game:GetService("ServerStorage")
end

function PlayerDataService:Start()
	createStudioDevHook()
	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(onPlayerRemoving)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayerAdded, player)
	end

	game:BindToClose(function()
		local pending = 0
		for player in sessions do
			pending += 1
			task.spawn(function()
				saveAsync(player, true)
				pending -= 1
			end)
		end
		while pending > 0 do
			task.wait()
		end
	end)

	while true do
		task.wait(DataConfig.AutosaveInterval)
		for player, session in sessions do
			if not session.released then
				task.spawn(saveAsync, player, false)
			end
		end
	end
end

-- ===== API Publik (server saja) =====

-- Salinan read-only profil (nil jika belum dimuat). Ubah data HANYA lewat fungsi mutasi di bawah.
function PlayerDataService:GetProfile(player: Player): Types.PlayerProfile?
	local session = sessions[player]
	return if session then Profile.deepCopy(session.profile) else nil
end

function PlayerDataService:IsLoaded(player: Player): boolean
	return sessions[player] ~= nil
end

function PlayerDataService:IsMockMode(): boolean
	return mockMode
end

-- Menambah/mengurangi mata uang. Gagal (false) jika amount tidak valid atau saldo akan < 0 / > batas.
function PlayerDataService:AddCurrency(player: Player, currency: Types.CurrencyName, amount: number): boolean
	local session = sessions[player]
	local max = Config.Economy.MaxCurrencyBalance
	if not session or not Guard.isIntegerInRange(amount, -max, max) then
		return false
	end
	local current = session.profile.Currencies[currency]
	if current == nil then
		return false
	end
	local nextValue = current + amount
	if nextValue < 0 or nextValue > max then
		return false
	end
	session.profile.Currencies[currency] = nextValue
	pushToClient(player)
	return true
end

function PlayerDataService:SetUnlockedLateGame(player: Player)
	local session = sessions[player]
	if session and not session.profile.UnlockedLateGame then
		session.profile.UnlockedLateGame = true
		pushToClient(player)
	end
end

function PlayerDataService:IncrementStat(player: Player, statName: string, amount: number): boolean
	local session = sessions[player]
	local stats = if session then session.profile.Stats :: any else nil
	if not stats or type(stats[statName]) ~= "number" or not Guard.isIntegerInRange(amount, 1, 1e6) then
		return false
	end
	stats[statName] = math.min(stats[statName] + amount, Config.Economy.MaxCurrencyBalance)
	pushToClient(player)
	return true
end

return PlayerDataService
