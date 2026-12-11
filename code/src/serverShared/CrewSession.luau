--!strict
-- CrewSession: data sesi kru yang DITULIS Lobby (saat Set Sail) dan DIBACA Main Game.
-- Disimpan di MemoryStore HashMap (server-only) dengan key = SessionId, yaitu GUID yang juga dipakai sebagai
-- TeleportOptions.ReservedServerId. TeleportData hanya membawa SessionId sebagai petunjuk; Main Game tetap
-- memverifikasi bahwa UserId pemain tercantum di daftar anggota sesi, jadi manipulasi TeleportData tidak berguna.

local MemoryStoreService = game:GetService("MemoryStoreService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Guard = require(ReplicatedStorage.Shared.Utils.Guard)
local Types = require(ReplicatedStorage.Shared.Types)

local SessionConfig = Config.Session

local CrewSession = {}

local map: MemoryStoreHashMap? = nil
local function getMap(): MemoryStoreHashMap
	if not map then
		map = MemoryStoreService:GetHashMap(SessionConfig.MemoryMapName)
	end
	return map :: MemoryStoreHashMap
end

local function withRetry<T>(label: string, fn: () -> T): (boolean, T?)
	for attempt = 1, SessionConfig.StoreAttempts do
		local ok, result = pcall(fn)
		if ok then
			return true, result
		end
		warn(`[CrewSession] {label} gagal (percobaan {attempt}): {result}`)
		task.wait(SessionConfig.StoreRetryDelay)
	end
	return false, nil
end

-- Validasi bentuk data sesi (data MemoryStore tetap diperlakukan tidak terpercaya).
function CrewSession.sanitize(raw: unknown): Types.CrewSession?
	if type(raw) ~= "table" then
		return nil
	end
	local data = raw :: any
	if
		not Guard.isStringWithin(data.SessionId, 1, 64)
		or not Guard.isStringWithin(data.CrewId, 1, 64)
		or not Guard.isOneOf(data.Mode, Config.Modes.Order)
		or not Guard.isFiniteNumber(data.HostUserId)
		or type(data.Members) ~= "table"
	then
		return nil
	end
	local members = {}
	for _, userId in data.Members do
		if Guard.isIntegerInRange(userId, -2 ^ 53, 2 ^ 53) and #members < Config.Crew.AbsoluteMaxPlayers then
			table.insert(members, userId)
		end
	end
	if #members == 0 then
		return nil
	end
	return {
		SessionId = data.SessionId,
		CrewId = data.CrewId,
		Mode = data.Mode,
		HostUserId = data.HostUserId,
		Members = members,
		CreatedAt = if Guard.isFiniteNumber(data.CreatedAt) then data.CreatedAt else 0,
	}
end

-- Lobby: simpan sesi sebelum teleport. Gagal -> jangan teleport.
function CrewSession.write(session: Types.CrewSession): boolean
	local ok = withRetry("SetAsync", function()
		return getMap():SetAsync(session.SessionId, session, SessionConfig.SessionTtl)
	end)
	return ok
end

-- Main Game: baca sesi berdasarkan SessionId. nil jika tidak ada / rusak / gagal dibaca.
function CrewSession.read(sessionId: unknown): Types.CrewSession?
	if not Guard.isStringWithin(sessionId, 1, 64) then
		return nil
	end
	local ok, raw = withRetry("GetAsync", function()
		return getMap():GetAsync(sessionId :: string)
	end)
	if not ok then
		return nil
	end
	return CrewSession.sanitize(raw)
end

function CrewSession.isMember(session: Types.CrewSession, userId: number): boolean
	return table.find(session.Members, userId) ~= nil
end

return CrewSession
