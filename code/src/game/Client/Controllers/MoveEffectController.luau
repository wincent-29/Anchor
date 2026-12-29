--!strict
-- Suara & efek gerak tool (Config.Moves) untuk semua pemain. Waktunya dibaca dari MoveSimulation, jadi serempak dengan
-- animasi. Isi efek tiap tool: modul Client/Moves/<Tool>:
--   Cues   = { [MoveId] = { { At = detik klip, Run = function(context) end } } }   dipanggil sekali saat waktunya lewat
--   Update = function(context, dt) end   tiap frame selama gerak berjalan
--   Stop   = function(context) end       gerak selesai / batal (matikan jejak, lampu, suara panjang)
--   Hit    = function(context, data) end data = siaran "MoveHit" (Position, Order, HitIndex, MoveId, Killed)
--   Assets = { "rbxassetid://..." }      suara yang dimuat lebih awal; Images = { ... } untuk gambar

local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local EquippedTool = require(ReplicatedStorage.GameShared.EquippedTool)
local MoveSimulation = require(ReplicatedStorage.GameShared.MoveSimulation)
local Net = require(ReplicatedStorage.Shared.Net)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)

export type Context = {
	Player: Player,
	Character: Model,
	Root: BasePart,
	Tool: Model?, -- model "EquippedTool" di tangan
	State: MoveSimulation.State,
	Calm: boolean, -- milik pemain lain: efek lebih tenang, tanpa getar kamera
	Effects: { [string]: any }, -- Config.Moves.<Tool>.Effects
	Data: { [string]: any }, -- catatan bebas milik modul, dikosongkan tiap gerak baru
}
export type Cue = { At: number, Run: (context: Context) -> () }
export type ToolEffects = {
	Cues: { [string]: { Cue } }?,
	Update: ((context: Context, dt: number) -> ())?,
	Stop: ((context: Context) -> ())?,
	Hit: ((context: Context, data: any) -> ())?,
	Assets: { string }?,
	Images: { string }?,
}
type Track = { Serial: number, Time: number, Context: Context }

local MoveEffectController = {}

local player = Players.LocalPlayer
local modules: { [string]: ToolEffects } = {}
local tracks: { [Player]: Track } = {}
local loaded: { [string]: boolean } = {}

-- Cara berdiri & melangkah semua tool dimuat sejak awal, supaya lengan tidak sempat kaku saat tool pertama dipegang.
local function preloadStances()
	local assets: { any } = {}
	for _, asset in Config.Movement.Bare do
		table.insert(assets, MoveSimulation.animationOf(asset))
	end
	for _, set in Config.Moves :: any do
		for _, stance in { "Idle", "Walk", "Sprint", "Stride", "Air", "Aim", "AimWalk" } do
			if set[stance] then
				table.insert(assets, MoveSimulation.animationOf(set[stance]))
			end
		end
		for _, asset in set.Legs or {} do
			table.insert(assets, MoveSimulation.animationOf(asset))
		end
	end
	for _, name in { "StrafeRight", "StrafeLeft", "DiagRight", "DiagLeft", "Shuffle" } do
		table.insert(assets, MoveSimulation.animationOf((Config.Aim.Legs :: any)[name]))
	end
	task.spawn(function()
		ContentProvider:PreloadAsync(assets)
	end)
end

-- Klip & suara dimuat saat tool-nya mulai dipegang; tanpa itu pemakaian pertama terlambat.
local function preload(setName: string)
	if loaded[setName] then
		return
	end
	loaded[setName] = true
	local assets: { any } = {}
	for _, move in (Config.Moves :: any)[setName].Moves do
		if move.Animation ~= "" then
			table.insert(assets, MoveSimulation.animationOf(move.Animation))
		end
	end
	local module = modules[setName]
	for _, asset in if module and module.Assets then module.Assets else {} do
		-- PreloadAsync menganggap teks sebagai gambar, jadi suara harus lewat objek Sound.
		local sound = Instance.new("Sound")
		sound.SoundId = asset
		table.insert(assets, sound)
	end
	for _, image in if module and module.Images then module.Images else {} do
		table.insert(assets, image)
	end
	task.spawn(function()
		ContentProvider:PreloadAsync(assets)
	end)
end

local function stop(owner: Player)
	local track = tracks[owner]
	tracks[owner] = nil
	local module = track and modules[track.Context.State.Set]
	if track and module and module.Stop then
		Safe.call("MoveEffect", module.Stop, track.Context)
	end
end

local function update(owner: Player, dt: number)
	local tool = EquippedTool.info(owner)
	if tool and tool.Moves then
		preload(tool.Moves)
	end
	local character = owner.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local state = if root and root:IsA("BasePart") then MoveSimulation.read(root) else nil
	local track = tracks[owner]
	if track and (not state or state.Serial ~= track.Serial) then
		stop(owner)
		track = nil :: any
	end
	if not state or not character or not root or not root:IsA("BasePart") then
		return
	end
	local module = modules[state.Set]
	if not module then
		return
	end
	if not track then
		local model = character:FindFirstChild("EquippedTool")
		track = {
			Serial = state.Serial,
			Time = -1,
			Context = {
				Player = owner,
				Character = character,
				Root = root,
				Tool = if model and model:IsA("Model") then model else nil,
				State = state,
				Calm = owner ~= player,
				Effects = (Config.Moves :: any)[state.Set].Effects or {},
				Data = {},
			},
		}
		tracks[owner] = track
	end
	track.Context.State = state
	-- Waktu tidak pernah mundur, jadi koreksi server tidak memutar cue dua kali.
	local at = math.max(state.Time, track.Time)
	local cues = module.Cues and module.Cues[state.Id]
	for _, cue in cues or {} do
		if cue.At > track.Time and cue.At <= at then
			Safe.call("MoveEffect", cue.Run, track.Context)
		end
	end
	track.Time = at
	if module.Update then
		Safe.call("MoveEffect", module.Update, track.Context, dt)
	end
end

local function onHit(data: any)
	local module = modules[data.Set]
	local track = tracks[data.Attacker]
	if module and module.Hit and track then
		Safe.call("MoveEffect", module.Hit, track.Context, data)
	end
end

function MoveEffectController:Start()
	for _, module in script.Parent.Parent.Moves:GetChildren() do
		if module:IsA("ModuleScript") then
			modules[module.Name] = require(module) :: any
		end
	end
	MoveSimulation.initialize()
	preloadStances()
	Players.PlayerRemoving:Connect(function(owner)
		tracks[owner] = nil
	end)
	Net.event("CombatEvent").OnClientEvent:Connect(function(data)
		if data.Type == "MoveHit" then
			onHit(data)
		end
	end)
	RunService.RenderStepped:Connect(function(dt)
		for _, owner in Players:GetPlayers() do
			Safe.call("MoveEffect", update, owner, dt)
		end
	end)
end

return MoveEffectController
