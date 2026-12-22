--!strict
-- GameSessionService: identitas sesi Main Game (1 reserved server = 1 kru).
-- * Live: sesi dibaca dari MemoryStore (ditulis Lobby saat Set Sail) memakai SessionId dari game.PrivateServerId
--   atau TeleportData (hanya petunjuk). Pemain yang TIDAK tercantum di daftar anggota dikembalikan ke Lobby.
-- * Server publik Place 2 (tanpa reserved server) tidak pernah valid -> semua pemain dikembalikan ke Lobby.
-- * Studio: datang lewat Set Sail = jalur yang sama dengan live (PrivateServerId kosong, jadi memakai TeleportData).
--   Place 2 dibuka langsung = sesi uji otomatis (Config.Session.StudioTestSession), semua pemain dianggap anggota.
-- Ukuran kru (GetCrewSize) = anggota sesi, bukan yang sedang online, jadi tidak turun saat ada yang terputus.
-- Status sesi direplikasi ke klien lewat Attribute Workspace: SessionMode, SessionCrewSize, SessionIsTest.

local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")
local TeleportService = game:GetService("TeleportService")

local Config = require(ReplicatedStorage.Shared.Config)
local Types = require(ReplicatedStorage.Shared.Types)
local CrewSession = require(ServerScriptService.ServerShared.CrewSession)

local SessionConfig = Config.Session

local GameSessionService = {}
GameSessionService.Critical = true

local session: Types.CrewSession? = nil
local isTestSession = false
local crewSizeOverride: number? = nil
local loading = false
local members: { [Player]: boolean } = {}
local memberObservers: { (player: Player) -> () } = {}
local rejected: { [Player]: boolean } = {} -- sedang dikembalikan ke Lobby
local readyEvent = Instance.new("BindableEvent")

-- (session) sekali saat sesi berhasil diikat ke server ini.
GameSessionService.SessionReady = readyEvent.Event

local function publish(current: Types.CrewSession)
	workspace:SetAttribute("SessionMode", current.Mode)
	workspace:SetAttribute("SessionCrewSize", #current.Members)
	workspace:SetAttribute("SessionIsTest", isTestSession)
end

local function bind(current: Types.CrewSession)
	session = current
	publish(current)
	print(`[Session] Terikat ke sesi {current.SessionId} (mode {current.Mode}, {#current.Members} anggota)`)
	readyEvent:Fire(current)
end

local function newTestSession(): Types.CrewSession
	return {
		SessionId = "STUDIO-" .. HttpService:GenerateGUID(false),
		CrewId = "STUDIO",
		Mode = SessionConfig.StudioTestSession.Mode :: Types.ModeName,
		HostUserId = 0,
		Members = {},
		CreatedAt = os.time(),
	}
end

local function teleportedSessionId(player: Player): string?
	local joinData = player:GetJoinData()
	local teleportData: any = joinData and joinData.TeleportData
	if type(teleportData) == "table" and type(teleportData.SessionId) == "string" then
		return teleportData.SessionId
	end
	return nil
end

-- Petunjuk SessionId: PrivateServerId (sama dengan GUID kita di live) lalu TeleportData pemain.
local function sessionIdHints(player: Player): { string }
	local hints = {}
	if game.PrivateServerId ~= "" then
		table.insert(hints, game.PrivateServerId)
	end
	local teleported = teleportedSessionId(player)
	if teleported then
		table.insert(hints, teleported)
	end
	return hints
end

-- Mengikat sesi dari MemoryStore (hanya pemain pertama yang memicu baca; lainnya menunggu).
local function ensureSession(player: Player)
	while loading do
		task.wait()
	end
	if session then
		return
	end
	if RunService:IsStudio() and not teleportedSessionId(player) then
		isTestSession = true
		bind(newTestSession())
		return
	end
	loading = true
	for _, hint in sessionIdHints(player) do
		local found = CrewSession.read(hint)
		if found and CrewSession.isMember(found, player.UserId) then
			bind(found)
			break
		end
	end
	loading = false
end

local function kickRejected(player: Player)
	if rejected[player] and player.Parent then
		player:Kick("No active voyage found. Please set sail from the Lobby.")
	end
end

-- Kembalikan ke Lobby. Teleport bisa gagal saat itu juga, belakangan (TeleportInitFailed), atau tanpa kabar;
-- ketiganya berakhir dengan kick supaya orang luar tidak tertinggal di sesi kru ini.
local function reject(player: Player, reason: string)
	warn(`[Session] Menolak {player.Name}: {reason}`)
	task.wait(SessionConfig.RejectDelay)
	if not player.Parent then
		return
	end
	rejected[player] = true
	if pcall(TeleportService.TeleportAsync, TeleportService, SessionConfig.LobbyPlaceId, { player }) then
		task.wait(SessionConfig.RejectTimeout)
	end
	kickRejected(player)
end

local function admit(player: Player)
	members[player] = true
	for _, observer in memberObservers do
		task.spawn(observer, player)
	end
end

local function onPlayerAdded(player: Player)
	if game.PrivateServerId == "" and not RunService:IsStudio() then
		reject(player, "server publik Place 2 (bukan reserved server)")
		return
	end

	ensureSession(player)
	if not player.Parent then
		return
	end
	if isTestSession then
		local current = session :: Types.CrewSession
		if not table.find(current.Members, player.UserId) then
			table.insert(current.Members, player.UserId)
			publish(current)
		end
		admit(player)
		return
	end

	if not session or not CrewSession.isMember(session, player.UserId) then
		reject(player, "bukan anggota sesi")
		return
	end
	admit(player)
end

function GameSessionService:Start()
	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(function(player)
		members[player] = nil
		rejected[player] = nil
	end)
	TeleportService.TeleportInitFailed:Connect(kickRejected)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayerAdded, player)
	end
end

-- ===== API Publik (server) =====

function GameSessionService:GetSession(): Types.CrewSession?
	return session
end

function GameSessionService:GetMode(): Types.ModeName?
	return if session then session.Mode else nil
end

-- Jumlah anggota kru untuk Multiplayer Scaling (minimal 1).
function GameSessionService:GetCrewSize(): number
	return crewSizeOverride or math.max(if session then #session.Members else 0, 1)
end

-- Alat uji (DevService): anggap kru berisi sekian orang. nil = kembali ke ukuran asli.
function GameSessionService:SetCrewSizeOverride(size: number?)
	crewSizeOverride = size
end

-- Panggil `callback` tepat satu kali untuk setiap anggota sah: yang sudah masuk dan yang masuk nanti.
function GameSessionService:OnMember(callback: (player: Player) -> ())
	table.insert(memberObservers, callback)
	for player in members do
		task.spawn(callback, player)
	end
end

-- Anggota kru yang sedang ada di server.
function GameSessionService:GetMembers(): { Player }
	local list: { Player } = {}
	for _, player in Players:GetPlayers() do
		if members[player] then
			table.insert(list, player)
		end
	end
	return list
end

-- true jika pemain sudah diverifikasi sebagai anggota kru sesi ini.
function GameSessionService:IsMember(player: Player): boolean
	return members[player] == true
end

return GameSessionService
