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
	playtimeSince: number, -- os.time() terakhir playtime dicatat ke profil
	pushQueued: boolean, -- snapshot statistik sudah dijadwalkan ke klien
}

local PlayerDataService = {}
PlayerDataService.Critical = true -- gagal dimuat = server tidak layak dipakai (ServerBoot)

local store: DataStore
local sessions: { [Player]: Session } = {}
local loadedEvent = Instance.new("BindableEvent")
local updatedEvent = Instance.new("BindableEvent")
local mockMode = false
local savesInFlight = 0 -- simpan yang belum selesai; server menunggunya sebelum tutup
local profileChanged: RemoteEvent

-- Dipanggil (player) setelah profil siap dipakai.
PlayerDataService.ProfileLoaded = loadedEvent.Event
-- Dipanggil (player) setiap profil berubah (mata uang, unlock, statistik). Untuk sistem server lain (misal Plot Showcase).
PlayerDataService.ProfileUpdated = updatedEvent.Event

local function keyFor(userId: number): string
	return DataConfig.KeyPrefix .. tostring(userId)
end

local function isStudioApiDenied(err: unknown): boolean
	local message = tostring(err)
	return RunService:IsStudio()
		and (string.find(message, "API", 1, true) ~= nil or string.find(message, "403", 1, true) ~= nil)
end

local function newSession(player: Player, profile: Types.PlayerProfile): Session
	return { profile = profile, userId = player.UserId, released = false, playtimeSince = os.time(), pushQueued = false }
end

-- Kirim snapshot ke klien pemilik + beri tahu sistem server lain.
local function pushToClient(player: Player)
	local session = sessions[player]
	if session and player.Parent then
		profileChanged:FireClient(player, Profile.deepCopy(session.profile))
		updatedEvent:Fire(player)
	end
end

-- Statistik berubah tiap pukulan; kirim gabungan sekali per StatPushInterval, bukan seluruh profil tiap kali.
local function queuePush(player: Player)
	local session = sessions[player]
	if not session or session.pushQueued then
		return
	end
	session.pushQueued = true
	task.delay(DataConfig.StatPushInterval, function()
		session.pushQueued = false
		pushToClient(player)
	end)
end

-- Pindahkan waktu bermain sejak pencatatan terakhir ke Stats.Totals.PlaytimeSeconds.
local function accruePlaytime(session: Session): boolean
	local now = os.time()
	local elapsed = now - session.playtimeSince
	if elapsed <= 0 then
		return false
	end
	session.playtimeSince = now
	local totals = session.profile.Stats.Totals
	totals.PlaytimeSeconds = math.min(totals.PlaytimeSeconds + elapsed, DataConfig.MaxStatValue)
	return true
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

-- Profil sedang dipegang server lain: apa pun yang dikumpulkan di sini tidak akan tersimpan, jadi pemain dikeluarkan.
local function endSession(player: Player, session: Session)
	if session.released then
		return
	end
	session.released = true
	player:Kick("Your progress is open on another server. Please rejoin.")
end

local function writeAsync(player: Player, session: Session, release: boolean): boolean
	accruePlaytime(session)
	if mockMode then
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
				-- Autosave yang tersusul simpan terakhir juga sampai di sini; itu wajar (released).
				if release or not session.released then
					warn(`[PlayerData] Lock profil {key} hilang; simpan dibatalkan agar tidak menimpa data`)
				end
				endSession(player, session)
				return false
			end
			return true
		end
		warn(`[PlayerData] Save {key} gagal (percobaan {attempt}): {err}`)
		task.wait(DataConfig.SaveRetryDelay)
	end
	return false
end

-- Simpan profil. release = true melepas session lock (saat pemain keluar / server tutup).
local function saveAsync(player: Player, release: boolean): boolean
	local session = sessions[player]
	if not session or session.released then
		return true
	end
	savesInFlight += 1
	local ok, result = pcall(writeAsync, player, session, release)
	savesInFlight -= 1
	if not ok then
		warn(`[PlayerData] Save {player.Name} error: {result}`)
	end
	return ok and result
end

local function onPlayerAdded(player: Player)
	local profile = loadAsync(player)

	if not player.Parent then
		-- Pemain keluar saat loading: lepas lock yang mungkin sudah diambil.
		if profile then
			sessions[player] = newSession(player, profile)
			saveAsync(player, true)
			sessions[player] = nil
		end
		return
	end

	if not profile then
		player:Kick("Your data failed to load. Please rejoin in a moment.")
		return
	end

	sessions[player] = newSession(player, profile)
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
		for player in sessions do
			task.spawn(saveAsync, player, true)
		end
		-- Termasuk simpan milik pemain yang keluar tepat sebelum server tutup (PlayerRemoving).
		while savesInFlight > 0 do
			task.wait()
		end
	end)

	while true do
		task.wait(DataConfig.AutosaveInterval)
		for player, session in sessions do
			if not session.released then
				task.spawn(saveAsync, player, false)
				pushToClient(player) -- playtime baru tercatat saat autosave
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

-- Menambah statistik total (EnemyDamage, ShipDamage, EnemiesKilled, Repairs). PlaytimeSeconds dicatat otomatis.
function PlayerDataService:IncrementStat(player: Player, statName: Types.TotalStatName, amount: number): boolean
	local session = sessions[player]
	if
		not session
		or statName == "PlaytimeSeconds"
		or not table.find(Profile.TotalStatNames, statName)
		or not Guard.isIntegerInRange(amount, 1, 1e9)
	then
		return false
	end
	local totals = session.profile.Stats.Totals
	totals[statName] = math.min(totals[statName] + amount, DataConfig.MaxStatValue)
	queuePush(player)
	return true
end

-- ===== Class pemain =====

function PlayerDataService:OwnsClass(player: Player, classId: string): boolean
	local session = sessions[player]
	return session ~= nil and session.profile.Classes.Owned[classId] == true
end

-- Class yang sedang dipakai (nil jika profil belum dimuat).
function PlayerDataService:GetEquippedClass(player: Player): string?
	local session = sessions[player]
	return if session then session.profile.Classes.Equipped else nil
end

-- Memberi class (pembelian/hadiah). Gagal jika class tidak dikenal Config.
function PlayerDataService:GrantClass(player: Player, classId: string): boolean
	local session = sessions[player]
	if not session or type(classId) ~= "string" or not Config.Classes.Classes[classId] then
		return false
	end
	if not session.profile.Classes.Owned[classId] then
		session.profile.Classes.Owned[classId] = true
		pushToClient(player)
	end
	return true
end

-- Memakai class yang SUDAH dimiliki.
function PlayerDataService:SetEquippedClass(player: Player, classId: string): boolean
	local session = sessions[player]
	if not session or type(classId) ~= "string" or session.profile.Classes.Owned[classId] ~= true then
		return false
	end
	if session.profile.Classes.Equipped ~= classId then
		session.profile.Classes.Equipped = classId
		pushToClient(player)
	end
	return true
end

-- Mencatat hasil 1 match (dipanggil Main Game saat sesi berakhir): Played, Won, streak menang/kalah per mode.
function PlayerDataService:RecordMatchResult(player: Player, mode: Types.ModeName, won: boolean): boolean
	local session = sessions[player]
	local modeStats = if session then session.profile.Stats.Modes[mode] else nil
	if not modeStats or type(won) ~= "boolean" then
		return false
	end
	local max = DataConfig.MaxStatValue
	modeStats.Played = math.min(modeStats.Played + 1, max)
	if won then
		modeStats.Won = math.min(modeStats.Won + 1, max)
		modeStats.WinStreak = math.min(modeStats.WinStreak + 1, max)
		modeStats.BestWinStreak = math.max(modeStats.BestWinStreak, modeStats.WinStreak)
		modeStats.LoseStreak = 0
	else
		modeStats.WinStreak = 0
		modeStats.LoseStreak = math.min(modeStats.LoseStreak + 1, max)
	end
	pushToClient(player)
	return true
end

return PlayerDataService
