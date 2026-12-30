--!strict
-- LifeService: tumbang, revive, mati, dan respawn pemain (vault Design/Systems_and_UX bagian 2).
-- HP habis -> Downed (merayap, tidak bisa beraksi) -> di-revive teman, atau mati (timer habis / Give Up) ->
-- respawn di kapal. Semua damage ke pemain wajib lewat LifeService:Damage.
-- Kontrak:
--   Player Attribute "LifeState" (nil = sehat | "Downed" | "Dead"), "LifeEndsAt" (GetServerTimeNow saat mati /
--     respawn), "LifeHelper" (nama teman yang sedang menolong atau nil).
--   HumanoidRootPart pemain tumbang > ProximityPrompt "RevivePrompt".
--   Remote "LifeAction" ("GiveUp"), GameNotify { Type = "PlayerDowned" | "PlayerRevived", ... }.
-- Selama LifeState terisi, CharacterCheck menganggap pemain tidak bisa beraksi dan musuh mengabaikannya.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local ActionServer = require(script.Parent.Parent.ActionServer)
local Interaction = require(script.Parent.Parent.Interaction)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local SeatExit = require(script.Parent.Parent.World.SeatExit)
local WalkSpeed = require(script.Parent.Parent.World.WalkSpeed)
local CarryService = require(script.Parent.CarryService)
local HotbarService = require(script.Parent.HotbarService)
local ShipService = require(script.Parent.ShipService)

local LifeConfig = Config.Life
local ReviveConfig = LifeConfig.Revive

-- Penolong: pemain, atau kru AI (cukup punya DisplayName).
export type Helper = Player | { DisplayName: string }

type Downed = {
	Humanoid: Humanoid,
	Prompt: ProximityPrompt,
	EndsAt: number,
	Helper: Helper?,
	HelpUntil: number, -- selama ini pemain belum mati walau timernya habis
	-- Nilai sebelum tumbang, dikembalikan saat bangkit.
	JumpPower: number,
	JumpHeight: number,
}

local LifeService = {}

local downed: { [Player]: Downed } = {}
local protectedUntil: { [Player]: number } = {}

local function now(): number
	return Workspace:GetServerTimeNow()
end

local function publish(player: Player, state: string?, endsAt: number?)
	player:SetAttribute("LifeEndsAt", endsAt)
	player:SetAttribute("LifeHelper", nil)
	player:SetAttribute("LifeState", state)
end

-- Lepas dari kemudi / meriam tanpa menyeret kapal.
local function leaveSeat(humanoid: Humanoid)
	local seat = humanoid.SeatPart
	if seat and seat:IsA("Seat") then
		local ship = ShipService:GetSessionShip()
		SeatExit.leave(seat, if ship and ship.PrimaryPart then ship.PrimaryPart else seat)
	end
end

local function setHelper(player: Player, state: Downed, helper: Helper?)
	state.Helper = helper
	state.HelpUntil = if helper then now() + ReviveConfig.HoldDuration + ReviveConfig.HoldGrace else 0
	player:SetAttribute("LifeHelper", if helper then helper.DisplayName else nil)
end

local function canHelp(helper: Player, humanoid: Humanoid): boolean
	local root = humanoid.RootPart
	return root ~= nil
		and root:IsDescendantOf(Workspace)
		and Interaction.canUse(helper, root.Position, ReviveConfig.ActivationDistance)
end

local function buildPrompt(player: Player, root: BasePart): ProximityPrompt
	local prompt = Prompts.create(root, {
		Name = "RevivePrompt",
		ActionText = "Revive",
		ObjectText = player.DisplayName,
		HoldDuration = ReviveConfig.HoldDuration,
		MaxActivationDistance = ReviveConfig.ActivationDistance,
	})

	prompt.PromptButtonHoldBegan:Connect(function(helper)
		local state = downed[player]
		if state and helper ~= player and not state.Helper and canHelp(helper, state.Humanoid) then
			setHelper(player, state, helper)
		end
	end)
	prompt.PromptButtonHoldEnded:Connect(function(helper)
		local state = downed[player]
		if state and state.Helper == helper then
			setHelper(player, state, nil)
		end
	end)
	prompt.Triggered:Connect(function(helper)
		local state = downed[player]
		if state and helper ~= player and canHelp(helper, state.Humanoid) then
			LifeService:Revive(player, helper)
		end
	end)
	return prompt
end

-- Berhenti melacak pemain tumbang (bangkit, mati, atau karakternya hilang).
local function clearDowned(player: Player): Downed?
	local state = downed[player]
	if state then
		downed[player] = nil
		state.Prompt:Destroy()
	end
	return state
end

local function onDied(player: Player)
	clearDowned(player)
	publish(player, "Dead", now() + LifeConfig.RespawnDuration)
end

local function onCharacter(player: Player, character: Model)
	clearDowned(player)
	protectedUntil[player] = nil
	publish(player, nil, nil)
	local humanoid = character:WaitForChild("Humanoid", 10)
	if humanoid and humanoid:IsA("Humanoid") then
		humanoid.Died:Once(function()
			if player.Character == character then
				onDied(player)
			end
		end)
	end
end

local function onPlayer(player: Player)
	player.CharacterAdded:Connect(function(character)
		onCharacter(player, character)
	end)
	if player.Character then
		task.spawn(onCharacter, player, player.Character)
	end
end

local function stepDowned(player: Player, state: Downed)
	local time = now()
	if state.Helper and time >= state.HelpUntil then
		setHelper(player, state, nil) -- penolong keluar atau tahanannya terputus tanpa kabar
	end
	if time >= state.EndsAt and not state.Helper then
		LifeService:Kill(player)
	end
end

-- ===== API Publik (server) =====

-- Satu-satunya pintu damage ke pemain. HP habis = tumbang, bukan langsung mati.
-- false bila damage-nya diabaikan (kebal, sudah tumbang).
function LifeService:Damage(player: Player, amount: number): boolean
	local _, humanoid = CharacterCheck.aliveRoot(player)
	if
		not humanoid
		or amount <= 0
		or player:GetAttribute("DevGodMode") == true
		or now() < (protectedUntil[player] or 0)
	then
		return false
	end
	if humanoid.Health - amount <= 0 then
		LifeService:Down(player)
	else
		humanoid.Health -= amount
	end
	return true
end

-- false bila pemain sudah tumbang / mati.
function LifeService:Down(player: Player): boolean
	local root, humanoid = CharacterCheck.aliveRoot(player)
	if not root or not humanoid then
		return false
	end
	CarryService:Drop(player)
	HotbarService:Unequip(player)
	leaveSeat(humanoid)

	local endsAt = now() + LifeConfig.DownedDuration
	downed[player] = {
		Humanoid = humanoid,
		Prompt = buildPrompt(player, root),
		EndsAt = endsAt,
		Helper = nil,
		HelpUntil = 0,
		JumpPower = humanoid.JumpPower,
		JumpHeight = humanoid.JumpHeight,
	}
	publish(player, "Downed", endsAt)
	humanoid.Health = LifeConfig.DownedHealth
	WalkSpeed.setFixed(humanoid, LifeConfig.DownedWalkSpeed)
	humanoid.JumpPower = 0
	humanoid.JumpHeight = 0
	Net.event("GameNotify"):FireAllClients({ Type = "PlayerDowned", UserId = player.UserId, Name = player.DisplayName })
	return true
end

-- Pertolongan kru AI. Selama berlangsung, pemain tidak mati walau waktunya habis. false bila sudah ditolong yang lain.
function LifeService:StartHelp(player: Player, helper: Helper): boolean
	local state = downed[player]
	if not state or (state.Helper and state.Helper ~= helper) then
		return false
	end
	setHelper(player, state, helper)
	return true
end

function LifeService:StopHelp(player: Player, helper: Helper)
	local state = downed[player]
	if state and state.Helper == helper then
		setHelper(player, state, nil)
	end
end

-- `helper` = teman yang menolong (nil = alat uji). false bila pemain tidak sedang tumbang.
function LifeService:Revive(player: Player, helper: Helper?): boolean
	local state = clearDowned(player)
	if not state then
		return false
	end
	local humanoid = state.Humanoid
	publish(player, nil, nil)
	protectedUntil[player] = now() + ReviveConfig.ProtectSeconds
	WalkSpeed.setFixed(humanoid, nil)
	humanoid.JumpPower = state.JumpPower
	humanoid.JumpHeight = state.JumpHeight
	humanoid.Health = humanoid.MaxHealth * ReviveConfig.HealthRatio
	Net.event("GameNotify"):FireAllClients({
		Type = "PlayerRevived",
		Name = player.DisplayName,
		Helper = if helper then helper.DisplayName else nil,
	})
	return true
end

-- Matikan pemain yang sedang tumbang (timer habis / Give Up). Sisanya berjalan lewat Humanoid.Died.
function LifeService:Kill(player: Player): boolean
	local state = clearDowned(player)
	if not state then
		return false
	end
	state.Humanoid.Health = 0
	return true
end

function LifeService:Init()
	Players.RespawnTime = LifeConfig.RespawnDuration
	Players.PlayerAdded:Connect(onPlayer)
	Players.PlayerRemoving:Connect(function(player)
		clearDowned(player)
		protectedUntil[player] = nil
	end)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
end

function LifeService:Start()
	ActionServer.bind("LifeAction", {
		GiveUp = function(player)
			return LifeService:Kill(player), "Invalid"
		end,
	})
	while true do
		task.wait(LifeConfig.TickInterval)
		for player, state in downed do
			Safe.call("Life", stepDowned, player, state)
		end
	end
end

return LifeService
