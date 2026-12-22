--!strict
-- CrewService: hosting kru di Lobby -> Pre-Departure Staging di kapal host -> teleport bersama ke Main Game.
-- Alur status: Open (kumpul kru) -> Staging (slot penuh / host menekan Start; semua anggota dipindah ke dek
-- kapal host di Dock untuk kustomisasi terakhir) -> Departing (host menekan Set Sail -> TeleportAsync).
-- Semua aksi klien masuk lewat RemoteFunction CrewAction dan divalidasi penuh di server:
-- rate limit, tipe & rentang argumen, kepemilikan (host), state kru, visibilitas, cooldown, unlock mode.

local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local TeleportService = game:GetService("TeleportService")

local Config = require(ReplicatedStorage.Shared.Config)
local Guard = require(ReplicatedStorage.Shared.Utils.Guard)
local Net = require(ReplicatedStorage.Shared.Net)
local RateLimiter = require(ReplicatedStorage.Shared.Utils.RateLimiter)
local StatsSummary = require(ReplicatedStorage.Shared.Utils.StatsSummary)
local Types = require(ReplicatedStorage.Shared.Types)
local CrewSession = require(ServerScriptService.ServerShared.CrewSession)
local PlayerDataService = require(ServerScriptService.ServerShared.Services.PlayerDataService)
local PlotService = require(script.Parent.PlotService)
local Departure = require(script.Parent.Parent.Crew.Departure)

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
	-- (Class pemain disimpan di profil lewat PlayerDataService, bukan di kru.)
	StagingRequests: { [Player]: { Kind: string, Mode: string?, Expiry: number } },
	-- Sesi Main Game sejak Set Sail pertama. Dipakai ulang saat mencoba lagi agar kru tetap satu server.
	SessionId: string?,
	Sailed: boolean, -- true = sebagian kru sudah berangkat; sesi & mode-nya tidak boleh berubah lagi
}

type Result = { Ok: boolean, Error: string? }

local CrewService = {}
CrewService.Critical = true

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

-- `withStats`: hanya untuk penerima yang berhak melihat Quick Stats (sesama kru / host yang dimintai join).
local function memberInfo(player: Player, crew: Crew?, withStats: boolean): Types.CrewMemberInfo
	local profile = if withStats then PlayerDataService:GetProfile(player) else nil
	return {
		Stats = if profile then StatsSummary.of(profile.Stats) else nil,
		UserId = player.UserId,
		Name = player.DisplayName,
		Class = if crew then PlayerDataService:GetEquippedClass(player) or Config.Classes.DefaultClass else nil,
	}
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

-- Catatan: pemain uji Studio (Test > Server & Clients) memakai UserId NEGATIF (-1, -2, ...), jadi rentang
-- tidak boleh dimulai dari 1. Aman: GetPlayerByUserId hanya mengembalikan pemain yang benar-benar ada di server.
local function playerFromUserId(userId: unknown): Player?
	if not Guard.isIntegerInRange(userId, -2 ^ 53, 2 ^ 53) or userId == 0 then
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
	for player, request in crew.StagingRequests do
		if request.Expiry < t or crewOf[player] ~= crew then
			crew.StagingRequests[player] = nil
		end
	end
end

local function snapshotFor(viewer: Player): { Types.CrewInfo }
	local list = {}
	for _, crew in crews do
		pruneExpired(crew)
		local members = {}
		for _, member in crew.Members do
			table.insert(members, memberInfo(member, crew, crewOf[viewer] == crew))
		end
		local requests = {}
		if crew.Host == viewer then
			for player in crew.JoinRequests do
				table.insert(requests, memberInfo(player, nil, true))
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

-- ===== Staging (kapal host di Dock) =====

local function returnToLobby(player: Player)
	if player.Parent then
		task.spawn(player.LoadCharacter, player)
	end
end

local function placeOnDeck(member: Player, index: number, spawns: { CFrame })
	local character = member.Character
	if character then
		local spot = spawns[(index - 1) % #spawns + 1]
		character:PivotTo(spot * CFrame.new(0, 3, 0))
	end
end

local function boardHostShip(crew: Crew): boolean
	local spawns = PlotService:GetDeckSpawns(crew.Host)
	if #spawns == 0 then
		return false
	end
	for index, member in crew.Members do
		placeOnDeck(member, index, spawns)
	end
	return true
end

-- Kembali berkumpul di Lobby. Anggota bisa berubah setelah ini, jadi sesi lama tidak berlaku lagi.
local function reopen(crew: Crew)
	crew.Status = "Open"
	crew.SessionId = nil
	crew.Sailed = false
end

local function enterStaging(crew: Crew): Result
	if not boardHostShip(crew) then
		return fail("The host's ship is not ready at the dock.")
	end
	crew.Status = "Staging"
	crew.JoinRequests = {}
	crew.Invites = {}
	for _, member in crew.Members do
		sendNotification(member, {
			Type = "Info",
			CrewId = crew.Id,
			Message = "All aboard! Final preparations before setting sail.",
		})
	end
	return ok()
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
	-- Slot penuh -> otomatis masuk Staging (GDD: "begitu semua slot terisi, atau host memaksa mulai").
	if crew.Status == "Open" and player ~= crew.Host and #crew.Members >= crew.MaxPlayers then
		enterStaging(crew)
	end
end

local function removeMember(crew: Crew, player: Player, reason: ("Leave" | "Kicked")?)
	local index = table.find(crew.Members, player)
	if index then
		table.remove(crew.Members, index)
	end
	crewOf[player] = nil
	crew.StagingRequests[player] = nil
	local wasStaging = crew.Status == "Staging"
	local departing = crew.Status == "Departing"
	if departing then
		crew.Sailed = true
	end
	if wasStaging and reason then
		returnToLobby(player)
	end

	if #crew.Members == 0 then
		crews[crew.Id] = nil
		return
	end

	if crew.Host == player then
		crew.Host = crew.Members[1]
		crew.JoinRequests = {}
		crew.StagingRequests = {}
		if not departing then -- saat berangkat, kru pergi satu per satu; pesannya hanya mengganggu
			sendNotification(crew.Host, { Type = "Info", CrewId = crew.Id, Message = "You are now the crew host." })
		end
		-- Kapal milik host lama -> Staging batal, kru kembali ke Lobby dan berkumpul lagi.
		if wasStaging then
			reopen(crew)
			for _, member in crew.Members do
				returnToLobby(member)
				sendNotification(member, {
					Type = "Info",
					CrewId = crew.Id,
					Message = "The host left the ship. Back to the lobby.",
				})
			end
		end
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
	if current and current.Sailed and mode ~= current.Mode then
		return fail("Your crew has already set sail in this mode."), nil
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
		StagingRequests = {},
		Sailed = false,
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
	if crew.Status == "Departing" then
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
	if crew.Status == "Departing" then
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
	if crew.Status == "Departing" then
		return fail("The crew is departing.")
	end
	local target = playerFromUserId(type(payload) == "table" and payload.UserId)
	if not target or target == player or crewOf[target] ~= crew then
		return fail("Member not found.")
	end
	removeMember(crew, target, "Kicked")
	return ok()
end

-- Host memaksa mulai (atau otomatis saat slot penuh): semua anggota naik ke kapal host di Dock.
function Actions.Start(player, _payload)
	local crew = crewOf[player]
	if not crew or crew.Host ~= player then
		return fail("Only the host can start.")
	end
	if crew.Status ~= "Open" then
		return fail("The crew is already aboard.")
	end
	return enterStaging(crew)
end

-- Host membatalkan Staging: kru kembali ke Lobby dan bisa menerima anggota lagi.
function Actions.CancelStaging(player, _payload)
	local crew = crewOf[player]
	if not crew or crew.Host ~= player then
		return fail("Only the host can do that.")
	end
	if crew.Status ~= "Staging" then
		return fail("The crew is not aboard.")
	end
	reopen(crew)
	for _, member in crew.Members do
		returnToLobby(member)
	end
	return ok()
end

-- Ganti class sendiri saat Staging. Hanya class yang dimiliki (dicek di profil server).
function Actions.SetClass(player, payload)
	local crew = crewOf[player]
	if not crew then
		return fail("You are not in a crew.")
	end
	if crew.Status ~= "Staging" then
		return fail("Classes are chosen aboard the ship.")
	end
	local classId = type(payload) == "table" and payload.Class
	if not Guard.isOneOf(classId, Config.Classes.Order) then
		return fail("Unknown class.")
	end
	if not PlayerDataService:SetEquippedClass(player, classId :: string) then
		return fail("You don't own this class yet.")
	end
	return ok()
end

-- Anggota (bukan host) meminta host mengganti mode / kustomisasi kapal / memakai komponen miliknya.
function Actions.RequestChange(player, payload)
	local crew = crewOf[player]
	if not crew or crew.Host == player then
		return fail("Only crew members can send requests.")
	end
	if crew.Status ~= "Staging" then
		return fail("Requests are sent aboard the ship.")
	end
	if type(payload) ~= "table" or not Guard.isOneOf(payload.Kind, CrewConfig.StagingRequestKinds) then
		return fail("Invalid request.")
	end
	local mode: string? = nil
	if payload.Kind == "Mode" then
		if not Guard.isOneOf(payload.Mode, Config.Modes.Order) or payload.Mode == crew.Mode then
			return fail("Invalid mode.")
		end
		mode = payload.Mode
	end
	if not checkCooldown("Staging", player, crew.Id, CrewConfig.StagingRequestCooldown) then
		return fail("Please wait before sending another request.")
	end
	crew.StagingRequests[player] =
		{ Kind = payload.Kind, Mode = mode, Expiry = now() + CrewConfig.StagingRequestExpiry }
	sendNotification(crew.Host, {
		Type = "StagingRequest",
		CrewId = crew.Id,
		FromUserId = player.UserId,
		FromName = player.DisplayName,
		RequestKind = payload.Kind,
		Mode = mode,
	})
	sendNotification(player, { Type = "Info", Message = "Request sent to the host." })
	return ok()
end

function Actions.RespondStagingRequest(player, payload)
	local crew = crewOf[player]
	if not crew or crew.Host ~= player then
		return fail("Only the host can answer requests.")
	end
	if type(payload) ~= "table" or type(payload.Accept) ~= "boolean" then
		return fail("Invalid response.")
	end
	local requester = playerFromUserId(payload.UserId)
	local request = requester and crew.StagingRequests[requester]
	if not requester or not request or request.Expiry < now() or crewOf[requester] ~= crew then
		return fail("This request has expired.")
	end
	crew.StagingRequests[requester] = nil
	if not payload.Accept then
		sendNotification(requester, { Type = "Info", Message = "The host declined your request." })
		return ok()
	end
	if request.Kind == "Mode" then
		local err, settings = validateSettings(player, { Mode = request.Mode }, crew)
		if err then
			return err
		end
		crew.Mode = settings.Mode
		sendNotification(requester, { Type = "Info", Message = `The host switched to {crew.Mode} mode.` })
	else
		-- Sistem komponen/kustomisasi kapal belum ada: setujui saja dan beri tahu.
		sendNotification(requester, {
			Type = "Info",
			Message = "The host accepted. Ship customization is coming soon.",
		})
	end
	return ok()
end

-- Sebagian atau seluruh kru gagal berangkat: kembali ke Staging supaya Set Sail bisa ditekan lagi.
local function onStranded(crew: Crew, stranded: { Player })
	if crews[crew.Id] ~= crew or crew.Status ~= "Departing" then
		return
	end
	crew.Status = "Staging"
	if crew.Sailed then
		boardHostShip(crew) -- host lama (pemilik kapal) mungkin sudah berangkat
	end
	for _, player in stranded do
		sendNotification(player, {
			Type = "Error",
			Message = if crew.Sailed
				then "Your crew is already at sea. The host can press Set Sail to catch up."
				else "Failed to depart. Please try again.",
		})
	end
	broadcast()
end

function Actions.SetSail(player, _payload)
	local crew = crewOf[player]
	if not crew or crew.Host ~= player then
		return fail("Only the host can set sail.")
	end
	if crew.Status ~= "Staging" then
		return fail("Board the ship first (Start).")
	end
	if CrewConfig.MainGamePlaceId == 0 then
		return fail("Main Game place is not configured yet (CrewConfig.MainGamePlaceId).")
	end
	for _, member in crew.Members do
		if not canPlayMode(member, crew.Mode) then
			return fail(`{member.DisplayName} has not unlocked {crew.Mode} mode.`)
		end
	end

	crew.Status = "Departing"
	local sessionId = crew.SessionId or HttpService:GenerateGUID(false)
	crew.SessionId = sessionId
	local members = table.clone(crew.Members)

	task.spawn(function()
		-- Bila sebagian kru sudah di laut, data sesinya (termasuk daftar anggota) tetap yang lama.
		if not crew.Sailed then
			local memberIds = {}
			for _, member in members do
				table.insert(memberIds, member.UserId)
			end
			local stored = CrewSession.write({
				SessionId = sessionId,
				CrewId = crew.Id,
				Mode = crew.Mode,
				HostUserId = crew.Host.UserId,
				Members = memberIds,
				CreatedAt = os.time(),
			})
			if not stored then
				onStranded(crew, members)
				return
			end
		end
		Departure.begin(sessionId, members, function(stranded)
			onStranded(crew, stranded)
		end)
	end)
	return ok()
end

-- ===== Untuk LobbyBorderService =====

-- Host yang kapalnya sedang ditempati pemain ini (Staging atau berangkat); nil bila pemain bebas di Lobby.
function CrewService:GetBoardedHost(player: Player): Player?
	local crew = crewOf[player]
	if crew and crew.Status ~= "Open" then
		return crew.Host
	end
	return nil
end

-- Mengembalikan anggota yang keluar dari kapal (jatuh, respawn) ke dek kapal host.
function CrewService:ReturnAboard(player: Player)
	local crew = crewOf[player]
	local index = crew and table.find(crew.Members, player)
	if not crew or not index then
		return
	end
	local spawns = PlotService:GetDeckSpawns(crew.Host)
	if #spawns > 0 then
		placeOnDeck(player, index, spawns)
	end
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
			removeMember(crew, player, nil) -- nil: pemain keluar game, jangan respawn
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

	TeleportService.TeleportInitFailed:Connect(function(player, result, message)
		warn(`[Crew] Teleport {player.Name} gagal ({result.Name}): {message}`)
		Departure.retry(player, result)
	end)
end

return CrewService
