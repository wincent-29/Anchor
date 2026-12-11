--!strict
-- CrewService (Tier A): hosting kru di Lobby -> teleport bersama ke private server Main Game.
-- Semua aksi klien masuk lewat RemoteFunction CrewAction dan divalidasi penuh di server:
-- rate limit, tipe & rentang argumen, kepemilikan (host), state kru, visibilitas, cooldown, unlock mode.

local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")
local TeleportService = game:GetService("TeleportService")

local Config = require(ReplicatedStorage.Shared.Config)
local Guard = require(ReplicatedStorage.Shared.Utils.Guard)
local Net = require(ReplicatedStorage.Shared.Net)
local RateLimiter = require(ReplicatedStorage.Shared.Utils.RateLimiter)
local Types = require(ReplicatedStorage.Shared.Types)
local PlayerDataService = require(ServerScriptService.ServerShared.Services.PlayerDataService)

local CrewConfig = Config.Crew

type Crew = {
	Id: string,
	Host: Player,
	Mode: Types.ModeName,
	Visibility: Types.CrewVisibility,
	MaxPlayers: number,
	Status: Types.CrewStatus,
	Members: { Player }, -- urutan masuk; Members[1] tidak selalu host
	JoinRequests: { [Player]: number }, -- pemain -> waktu kedaluwarsa
	Invites: { [Player]: number }, -- pemain diundang -> waktu kedaluwarsa
}

type Result = { Ok: boolean, Error: string? }

local CrewService = {}

local crews: { [string]: Crew } = {}
local crewOf: { [Player]: Crew } = {}
local cooldowns: { [string]: number } = {} -- "<tipe>:<userId>:<target>" -> waktu boleh lagi
local limiter = RateLimiter.new(CrewConfig.ActionBurst, CrewConfig.ActionRefillPerSecond)

local listChanged: RemoteEvent
local notify: RemoteEvent

-- ===== Helper =====

local function ok(): Result
	return { Ok = true }
end

local function fail(message: string): Result
	return { Ok = false, Error = message }
end

local function now(): number
	return os.clock()
end

local function memberInfo(player: Player): Types.CrewMemberInfo
	return { UserId = player.UserId, Name = player.DisplayName }
end

local function isFriend(a: Player, b: Player): boolean
	local success, result = pcall(a.IsFriendsWith, a, b.UserId)
	return success and result == true
end

local function canPlayMode(player: Player, mode: Types.ModeName): boolean
	local profile = PlayerDataService:GetProfile(player)
	if not profile then
		return false
	end
	local modeInfo = (Config.Modes.Modes :: any)[mode]
	if not modeInfo then
		return false
	end
	if modeInfo.RequiresLateGame and not profile.UnlockedLateGame then
		return false
	end
	return true
end

local function checkCooldown(kind: string, player: Player, target: string, duration: number): boolean
	local key = `{kind}:{player.UserId}:{target}`
	local readyAt = cooldowns[key]
	if readyAt and readyAt > now() then
		return false
	end
	cooldowns[key] = now() + duration
	return true
end

local function playerFromUserId(userId: unknown): Player?
	if not Guard.isIntegerInRange(userId, 1, 2 ^ 53) then
		return nil
	end
	return Players:GetPlayerByUserId(userId :: number)
end

local function findCrew(crewId: unknown): Crew?
	if not Guard.isStringWithin(crewId, 1, 64) then
		return nil
	end
	return crews[crewId :: string]
end

local function pruneExpired(crew: Crew)
	local t = now()
	for player, expiry in crew.JoinRequests do
		if expiry < t or not player.Parent or crewOf[player] then
			crew.JoinRequests[player] = nil
		end
	end
	for player, expiry in crew.Invites do
		if expiry < t or not player.Parent then
			crew.Invites[player] = nil
		end
	end
end

local function snapshotFor(viewer: Player): { Types.CrewInfo }
	local list = {}
	for _, crew in crews do
		pruneExpired(crew)
		local members = {}
		for _, member in crew.Members do
			table.insert(members, memberInfo(member))
		end
		local requests = {}
		if crew.Host == viewer then
			for player in crew.JoinRequests do
				table.insert(requests, memberInfo(player))
			end
		end
		table.insert(list, {
			Id = crew.Id,
			HostUserId = crew.Host.UserId,
			Mode = crew.Mode,
			Visibility = crew.Visibility,
			MaxPlayers = crew.MaxPlayers,
			Status = crew.Status,
			Members = members,
			PendingRequests = requests,
		})
	end
	return list
end

local function broadcast()
	for _, player in Players:GetPlayers() do
		listChanged:FireClient(player, snapshotFor(player))
	end
end

local function sendNotification(player: Player, notification: Types.CrewNotification)
	if player.Parent then
		notify:FireClient(player, notification)
	end
end

local function addMember(crew: Crew, player: Player)
	table.insert(crew.Members, player)
	crewOf[player] = crew
	crew.JoinRequests[player] = nil
	crew.Invites[player] = nil
	-- Pemain yang masuk kru otomatis membatalkan permintaan join ke kru lain.
	for _, other in crews do
		other.JoinRequests[player] = nil
	end
end

local function removeMember(crew: Crew, player: Player, reason: ("Leave" | "Kicked")?)
	local index = table.find(crew.Members, player)
	if index then
		table.remove(crew.Members, index)
	end
	crewOf[player] = nil

	if #crew.Members == 0 then
		crews[crew.Id] = nil
		return
	end

	if crew.Host == player then
		crew.Host = crew.Members[1]
		crew.JoinRequests = {}
		sendNotification(crew.Host, { Type = "Info", CrewId = crew.Id, Message = "You are now the crew host." })
	end

	if reason == "Kicked" then
		sendNotification(player, { Type = "Kicked", CrewId = crew.Id, Message = "You were removed from the crew." })
	end
end

local function validateSettings(player: Player, payload: any, current: Crew?): (Result?, any)
	if payload ~= nil and type(payload) ~= "table" then
		return fail("Invalid settings."), nil
	end
	payload = payload or {}

	local mode = if payload.Mode ~= nil then payload.Mode elseif current then current.Mode else CrewConfig.DefaultMode
	local visibility = if payload.Visibility ~= nil
		then payload.Visibility
		elseif current then current.Visibility
		else CrewConfig.DefaultVisibility
	local maxPlayers = if payload.MaxPlayers ~= nil
		then payload.MaxPlayers
		elseif current then current.MaxPlayers
		else CrewConfig.DefaultMaxPlayers

	if not Guard.isOneOf(mode, Config.Modes.Order) then
		return fail("Unknown mode."), nil
	end
	if not Guard.isOneOf(visibility, CrewConfig.Visibilities) then
		return fail("Unknown visibility."), nil
	end
	-- Sementara batas atas = DefaultMaxPlayers sampai kapasitas Hull tersedia.
	if not Guard.isIntegerInRange(maxPlayers, CrewConfig.MinMaxPlayers, CrewConfig.DefaultMaxPlayers) then
		return fail("Invalid player count."), nil
	end
	if current and maxPlayers < #current.Members then
		return fail("Player count is lower than current crew size."), nil
	end

	local members = if current then current.Members else { player }
	for _, member in members do
		if not canPlayMode(member, mode) then
			return fail(`{member.DisplayName} has not unlocked {mode} mode.`), nil
		end
	end

	return nil, { Mode = mode, Visibility = visibility, MaxPlayers = maxPlayers }
end

-- ===== Aksi =====

local Actions: { [string]: (player: Player, payload: any) -> Result } = {}

function Actions.Host(player, payload)
	if crewOf[player] then
		return fail("You are already in a crew.")
	end
	local err, settings = validateSettings(player, payload, nil)
	if err then
		return err
	end
	local crew: Crew = {
		Id = HttpService:GenerateGUID(false),
		Host = player,
		Mode = settings.Mode,
		Visibility = settings.Visibility,
		MaxPlayers = settings.MaxPlayers,
		Status = "Open",
		Members = {},
		JoinRequests = {},
		Invites = {},
	}
	crews[crew.Id] = crew
	addMember(crew, player)
	return ok()
end

function Actions.UpdateSettings(player, payload)
	local crew = crewOf[player]
	if not crew or crew.Host ~= player then
		return fail("Only the host can change settings.")
	end
	if crew.Status ~= "Open" then
		return fail("The crew is departing.")
	end
	local err, settings = validateSettings(player, payload, crew)
	if err then
		return err
	end
	crew.Mode = settings.Mode
	crew.Visibility = settings.Visibility
	crew.MaxPlayers = settings.MaxPlayers
	return ok()
end

local function checkCanEnter(player: Player, crew: Crew): Result?
	if crewOf[player] then
		return fail("You are already in a crew.")
	end
	if crew.Status ~= "Open" then
		return fail("The crew is departing.")
	end
	if #crew.Members >= crew.MaxPlayers then
		return fail("The crew is full.")
	end
	if not canPlayMode(player, crew.Mode) then
		return fail(`You have not unlocked {crew.Mode} mode.`)
	end
	return nil
end

function Actions.Join(player, payload)
	local crew = findCrew(type(payload) == "table" and payload.CrewId)
	if not crew then
		return fail("Crew not found.")
	end
	local err = checkCanEnter(player, crew)
	if err then
		return err
	end
	local allowed = crew.Visibility == "Public"
		or (crew.Visibility == "Friends" and isFriend(player, crew.Host))
		or (crew.Invites[player] ~= nil and crew.Invites[player] >= now())
	if not allowed then
		return fail("This crew is private. Use Ask to Join.")
	end
	-- isFriend bisa yield: cek ulang state kru (penuh/berangkat) sebelum menambah anggota.
	local recheck = checkCanEnter(player, crew)
	if recheck or not crews[crew.Id] then
		return recheck or fail("Crew not found.")
	end
	addMember(crew, player)
	return ok()
end

function Actions.AskToJoin(player, payload)
	local crew = findCrew(type(payload) == "table" and payload.CrewId)
	if not crew then
		return fail("Crew not found.")
	end
	local err = checkCanEnter(player, crew)
	if err then
		return err
	end
	if not checkCooldown("Ask", player, crew.Id, CrewConfig.AskToJoinCooldown) then
		return fail("Please wait before asking again.")
	end
	crew.JoinRequests[player] = now() + CrewConfig.JoinRequestExpiry
	sendNotification(crew.Host, {
		Type = "JoinRequest",
		CrewId = crew.Id,
		FromUserId = player.UserId,
		FromName = player.DisplayName,
	})
	return ok()
end

function Actions.RespondJoinRequest(player, payload)
	local crew = crewOf[player]
	if not crew or crew.Host ~= player then
		return fail("Only the host can answer requests.")
	end
	if type(payload) ~= "table" or type(payload.Accept) ~= "boolean" then
		return fail("Invalid response.")
	end
	local requester = playerFromUserId(payload.UserId)
	if not requester or not crew.JoinRequests[requester] or crew.JoinRequests[requester] < now() then
		return fail("This request has expired.")
	end
	crew.JoinRequests[requester] = nil
	if not payload.Accept then
		sendNotification(requester, { Type = "Info", Message = "Your join request was declined." })
		return ok()
	end
	local err = checkCanEnter(requester, crew)
	if err then
		return err
	end
	addMember(crew, requester)
	return ok()
end

function Actions.Invite(player, payload)
	local crew = crewOf[player]
	if not crew then
		return fail("You are not in a crew.")
	end
	if crew.Status ~= "Open" then
		return fail("The crew is departing.")
	end
	local target = playerFromUserId(type(payload) == "table" and payload.UserId)
	if not target or target == player then
		return fail("Player not found.")
	end
	if crewOf[target] then
		return fail(`{target.DisplayName} is already in a crew.`)
	end
	if #crew.Members >= crew.MaxPlayers then
		return fail("The crew is full.")
	end
	if not checkCooldown("Invite", player, tostring(target.UserId), CrewConfig.InviteCooldown) then
		return fail("Please wait before inviting again.")
	end
	crew.Invites[target] = now() + CrewConfig.InviteExpiry
	sendNotification(target, {
		Type = "Invite",
		CrewId = crew.Id,
		FromUserId = player.UserId,
		FromName = player.DisplayName,
	})
	return ok()
end

function Actions.RespondInvite(player, payload)
	if type(payload) ~= "table" or type(payload.Accept) ~= "boolean" then
		return fail("Invalid response.")
	end
	local crew = findCrew(payload.CrewId)
	if not crew or not crew.Invites[player] or crew.Invites[player] < now() then
		return fail("This invite has expired.")
	end
	if not payload.Accept then
		crew.Invites[player] = nil
		return ok()
	end
	local err = checkCanEnter(player, crew)
	if err then
		return err
	end
	addMember(crew, player)
	return ok()
end

function Actions.Leave(player, _payload)
	local crew = crewOf[player]
	if not crew then
		return fail("You are not in a crew.")
	end
	if crew.Status ~= "Open" then
		return fail("The crew is departing.")
	end
	removeMember(crew, player, "Leave")
	return ok()
end

function Actions.Kick(player, payload)
	local crew = crewOf[player]
	if not crew or crew.Host ~= player then
		return fail("Only the host can kick members.")
	end
	if crew.Status ~= "Open" then
		return fail("The crew is departing.")
	end
	local target = playerFromUserId(type(payload) == "table" and payload.UserId)
	if not target or target == player or crewOf[target] ~= crew then
		return fail("Member not found.")
	end
	removeMember(crew, target, "Kicked")
	return ok()
end

function Actions.Start(player, _payload)
	local crew = crewOf[player]
	if not crew or crew.Host ~= player then
		return fail("Only the host can start.")
	end
	if crew.Status ~= "Open" then
		return fail("The crew has already departed.")
	end
	if CrewConfig.MainGamePlaceId == 0 then
		return fail("Main Game place is not configured yet (CrewConfig.MainGamePlaceId).")
	end
	if RunService:IsStudio() then
		return fail("Teleport is not available in Studio. Test Start on a live server.")
	end
	for _, member in crew.Members do
		if not canPlayMode(member, crew.Mode) then
			return fail(`{member.DisplayName} has not unlocked {crew.Mode} mode.`)
		end
	end

	crew.Status = "Departing"
	local options = Instance.new("TeleportOptions")
	options.ReservedServerId = HttpService:GenerateGUID(false)
	-- PERINGATAN: TeleportData melewati klien -> Main Game TIDAK boleh mempercayainya untuk hal sensitif.
	options:SetTeleportData({ CrewId = crew.Id, Mode = crew.Mode, HostUserId = crew.Host.UserId })

	local members = table.clone(crew.Members)
	task.spawn(function()
		local success, err =
			pcall(TeleportService.TeleportAsync, TeleportService, CrewConfig.MainGamePlaceId, members, options)
		if not success then
			warn("[Crew] Teleport gagal:", err)
			if crews[crew.Id] then
				crew.Status = "Open"
			end
			for _, member in members do
				sendNotification(member, { Type = "Error", Message = "Failed to depart. Please try again." })
			end
			broadcast()
		end
	end)
	return ok()
end

-- ===== Siklus Hidup =====

local function handleAction(player: Player, action: unknown, payload: unknown): Result
	if not limiter:check(player) then
		return fail("Too fast. Please try again in a moment.")
	end
	if type(action) ~= "string" or not Actions[action] then
		return fail("Unknown action.")
	end
	if not PlayerDataService:IsLoaded(player) then
		return fail("Your data is still loading.")
	end

	local success, result = pcall(Actions[action], player, payload)
	if not success then
		warn(`[Crew] Aksi {action} error:`, result)
		return fail("A server error occurred.")
	end
	if result.Ok then
		broadcast()
	end
	return result
end

function CrewService:Init()
	listChanged = Net.event("CrewListChanged")
	notify = Net.event("CrewNotify")
	Net.func("CrewAction").OnServerInvoke = handleAction
end

function CrewService:Start()
	Players.PlayerAdded:Connect(function(player)
		listChanged:FireClient(player, snapshotFor(player))
	end)
	for _, player in Players:GetPlayers() do
		listChanged:FireClient(player, snapshotFor(player))
	end

	Players.PlayerRemoving:Connect(function(player)
		local crew = crewOf[player]
		if crew then
			removeMember(crew, player, "Leave")
		end
		for _, other in crews do
			other.JoinRequests[player] = nil
			other.Invites[player] = nil
		end
		for key in cooldowns do
			if string.find(key, `:{player.UserId}:`, 1, true) then
				cooldowns[key] = nil
			end
		end
		broadcast()
	end)

	TeleportService.TeleportInitFailed:Connect(function(player, _result, message)
		local crew = crewOf[player]
		if crew and crew.Status == "Departing" then
			crew.Status = "Open"
			broadcast()
		end
		sendNotification(player, { Type = "Error", Message = `Teleport failed: {message}` })
	end)
end

-- Untuk sistem lain (misal Dock/Staging): kru milik pemain, atau nil.
function CrewService:GetCrewId(player: Player): string?
	local crew = crewOf[player]
	return if crew then crew.Id else nil
end

return CrewService
