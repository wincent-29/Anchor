--!strict
-- Departure: membawa sekelompok pemain ke SATU reserved server Main Game (ReservedServerId = SessionId).
-- * Teleport yang gagal dicoba lagi ke SessionId yang sama, jadi kru tidak pernah terpecah ke server berbeda.
-- * Pemain yang tetap tertinggal (percobaan habis / waktu habis) dilaporkan sekali lewat `onStranded`.
-- Modul ini tidak tahu soal kru, mode, atau UI; semuanya diurus CrewService.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TeleportService = game:GetService("TeleportService")

local Config = require(ReplicatedStorage.Shared.Config)

local DepartureConfig = Config.Session.Departure

type Voyage = {
	SessionId: string,
	Waiting: { [Player]: number }, -- pemain yang belum berangkat -> jumlah percobaan gagal
	Stranded: { Player }, -- percobaannya sudah habis
	LastLaunch: number,
	OnStranded: ({ Player }) -> (),
}

local Departure = {}

local voyageOf: { [Player]: Voyage } = {}

local function launch(voyage: Voyage, players: { Player })
	local options = Instance.new("TeleportOptions")
	options.ReservedServerId = voyage.SessionId
	-- TeleportData melewati klien: hanya petunjuk SessionId. Data sesi asli dibaca Main Game dari MemoryStore.
	options:SetTeleportData({ SessionId = voyage.SessionId })
	voyage.LastLaunch = os.clock()
	local ok, err = pcall(TeleportService.TeleportAsync, TeleportService, Config.Crew.MainGamePlaceId, players, options)
	if not ok then
		warn(`[Departure] TeleportAsync gagal: {err}`)
		for _, player in players do
			Departure.retry(player, Enum.TeleportResult.Failure)
		end
	end
end

-- Dipanggil setiap kali teleport seorang pemain gagal. false bila pemain tidak sedang berangkat.
function Departure.retry(player: Player, result: Enum.TeleportResult): boolean
	local voyage = voyageOf[player]
	if not voyage or not voyage.Waiting[player] then
		return false
	end
	if result == Enum.TeleportResult.IsTeleporting then
		return true -- percobaan sebelumnya masih berjalan
	end
	local failures = voyage.Waiting[player] + 1
	voyage.Waiting[player] = failures
	if failures >= DepartureConfig.Attempts or result == Enum.TeleportResult.Unauthorized then
		voyage.Waiting[player] = nil
		table.insert(voyage.Stranded, player)
		return true
	end
	local delay = if result == Enum.TeleportResult.Flooded
		then DepartureConfig.FloodedDelay
		else DepartureConfig.RetryDelay
	voyage.LastLaunch = os.clock() + delay -- jeda tidak memakan batas waktu
	task.delay(delay, function()
		if voyageOf[player] == voyage and voyage.Waiting[player] and player.Parent then
			launch(voyage, { player })
		end
	end)
	return true
end

-- Menunggu sampai semua pemain pergi, gagal, atau kehabisan waktu.
local function watch(voyage: Voyage, players: { Player })
	while true do
		task.wait(DepartureConfig.CheckInterval)
		for player in voyage.Waiting do
			if not player.Parent then
				voyage.Waiting[player] = nil
			end
		end
		if not next(voyage.Waiting) then
			break
		end
		if os.clock() - voyage.LastLaunch > DepartureConfig.Timeout then
			warn("[Departure] Waktu teleport habis")
			for player in voyage.Waiting do
				table.insert(voyage.Stranded, player)
			end
			break
		end
	end

	for _, player in players do
		if voyageOf[player] == voyage then
			voyageOf[player] = nil
		end
	end
	local stranded = {}
	for _, player in voyage.Stranded do
		if player.Parent then
			table.insert(stranded, player)
		end
	end
	if #stranded > 0 then
		voyage.OnStranded(stranded)
	end
end

function Departure.begin(sessionId: string, players: { Player }, onStranded: ({ Player }) -> ())
	local voyage: Voyage = {
		SessionId = sessionId,
		Waiting = {},
		Stranded = {},
		LastLaunch = os.clock(),
		OnStranded = onStranded,
	}
	for _, player in players do
		voyage.Waiting[player] = 0
		voyageOf[player] = voyage
	end
	task.spawn(watch, voyage, players)
	launch(voyage, players)
end

return Departure
