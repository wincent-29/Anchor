--!strict
-- Pintu RemoteFunction aksi pemain: batas spam -> syarat pemakai -> cari aksi -> jalankan dengan aman.
-- Klien selalu menerima { Ok: boolean, Error: string? }; Error = kunci teks di klien.
--   ActionServer.bind("LifeAction", HANDLERS)
--   ActionServer.bind("DevAction", HANDLERS, function(player) return if boleh then nil else "NoAccess" end)
-- Batas spam: Config.Interaction.RateLimits.<NamaRemote> (tanpa entri = tidak dibatasi).
-- Handler wajib memvalidasi bentuk `value` sendiri (Utils/Guard).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local RateLimiter = require(ReplicatedStorage.Shared.Utils.RateLimiter)
local GameSessionService = require(script.Parent.Services.GameSessionService)

export type Handler = (player: Player, value: any) -> (boolean, string?)
-- Kode error bila pemain tidak boleh; nil = boleh.
export type Check = (player: Player) -> string?

local ActionServer = {}

local function onlyMembers(player: Player): string?
	return if GameSessionService:IsMember(player) then nil else "Invalid"
end

local function fail(code: string?): { Ok: boolean, Error: string? }
	return { Ok = false, Error = code or "Failed" }
end

-- `check` nil = hanya anggota kru sesi.
function ActionServer.bind(remoteName: string, handlers: { [string]: Handler }, check: Check?)
	local limit = Config.Interaction.RateLimits[remoteName]
	local limiter = if limit then RateLimiter.new(limit.Burst, limit.PerSecond) else nil
	local allowed: Check = check or onlyMembers

	Net.func(remoteName).OnServerInvoke = function(player: Player, action: unknown, value: unknown)
		if limiter and not limiter:check(player) then
			return fail("Cooldown")
		end
		local problem = allowed(player)
		if problem then
			return fail(problem)
		end
		local handler = if type(action) == "string" then handlers[action] else nil
		if not handler then
			return fail("Invalid")
		end
		local success, ok, err = pcall(handler, player, value)
		if not success then
			warn(`[{remoteName}] {action} dari {player.Name} error: {ok}`)
			return fail(nil)
		end
		return if ok then { Ok = true } else fail(err)
	end
end

return ActionServer
