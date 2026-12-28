--!strict
-- Tampilan Beacon (monolith): celahnya terisi cahaya selama tombol ditahan, lalu api, pilar cahaya, dan gelombang yang
-- mendorong kabut saat menyala. Server hanya mengubah Attribute Lit & BeaconCharging di Model daratannya
-- (BeaconService); letaknya dari Attribute BeaconFoot (Server/World/Monolith). Angka: BeaconConfig.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local BeaconEffect = require(script.Parent.Parent.Beacons.BeaconEffect)
local BeaconWave = require(script.Parent.Parent.Beacons.BeaconWave)
local IslandFog = require(script.Parent.Parent.Fog.IslandFog)

local BeaconConfig = Config.Beacon
local GLOW_TAG = "BeaconGlow"
local STEPS = #BeaconConfig.Shape.Glow

type Beacon = {
	Effect: BeaconEffect.Effect,
	Foot: Vector3,
	Color: Color3,
	Level: number, -- 0..1: celah yang sudah terisi
	Lit: boolean,
	Since: number, -- detik sejak menyala
	Burst: boolean, -- ledakannya sudah diputar
	Shown: number, -- Level yang sudah digambar; -1 = gambar ulang
	Settled: boolean,
}

local BeaconController = {}

local root: Folder
local beacons: { [Instance]: Beacon } = {}
local glows: { [Instance]: { [BasePart]: number } } = {} -- daratan -> Part celah -> urutannya

local function landOf(part: Instance): Instance?
	local current = part.Parent
	while current and current:GetAttribute("BeaconFoot") == nil do
		current = current.Parent
	end
	return current
end

local function paint(part: BasePart, step: number, beacon: Beacon)
	-- Celah ke-n terisi pada bagian ke-n dari lamanya tombol ditahan.
	local fill = math.clamp(beacon.Level * STEPS - (step - 1), 0, 1)
	part.Material = if fill > 0 then Enum.Material.Neon else Enum.Material.Slate
	part.Color = BeaconConfig.UnlitColor:Lerp(beacon.Color, fill)
end

local function paintAll(land: Instance, beacon: Beacon)
	for part, step in glows[land] or {} do
		paint(part, step, beacon)
	end
	beacon.Shown = beacon.Level
end

local function watchGlow(instance: Instance)
	local land = landOf(instance)
	if not land or not instance:IsA("BasePart") then
		return
	end
	local list = glows[land] or {}
	glows[land] = list
	list[instance] = (instance:GetAttribute("Step") or 1) :: number
	local beacon = beacons[land]
	if beacon then
		beacon.Shown = -1
	end
end

local function unwatchGlow(instance: Instance)
	for _, list in glows do
		list[instance :: BasePart] = nil
	end
end

local function burst(land: Instance, beacon: Beacon)
	BeaconEffect.burst(beacon.Effect)
	local island = land:GetAttribute("Center") ~= nil
	local wave = BeaconConfig.Wave
	BeaconWave.play(
		beacon.Foot,
		if island then IslandFog.reach(land :: Model) else wave.FortressRadius,
		if island then wave.Seconds else wave.FortressSeconds,
		beacon.Color,
		island,
		root
	)
end

local function step(land: Instance, beacon: Beacon, dt: number)
	local lit = land:GetAttribute("Lit") == true
	if lit ~= beacon.Lit then
		beacon.Lit = lit
		beacon.Since = 0
		beacon.Burst = false
		beacon.Settled = false
		if not lit then
			BeaconEffect.setLit(beacon.Effect, false, 0)
		end
	end

	if lit then
		if beacon.Settled then
			return
		end
		beacon.Since += dt
		beacon.Level = 1
		BeaconEffect.setCharge(beacon.Effect, 0)
		local after = beacon.Since - BeaconConfig.Burst.Delay
		if after >= 0 then
			if not beacon.Burst then
				beacon.Burst = true
				burst(land, beacon)
			end
			local flash = math.max(1 - after / BeaconConfig.Burst.FlashSeconds, 0)
			BeaconEffect.setLit(beacon.Effect, true, flash ^ 2)
			beacon.Settled = flash == 0
		end
		return
	end

	local charging = land:GetAttribute("BeaconCharging") == true
	local power = land:GetAttribute("BeaconPower") :: number? -- daya dari misi pulau (Quests/BeaconMission), 0..1
	if charging then
		beacon.Level = math.min(beacon.Level + dt / BeaconConfig.HoldDuration, 1)
	elseif power then
		beacon.Level += math.clamp(power - beacon.Level, -dt, dt)
	elseif beacon.Level > 0 then
		beacon.Level = math.max(beacon.Level - dt / BeaconConfig.Charge.CoolSeconds, 0)
	end
	if charging or beacon.Level ~= beacon.Shown then
		BeaconEffect.setCharge(beacon.Effect, beacon.Level)
	end
end

local function addLand(land: Instance)
	local foot = land:GetAttribute("BeaconFoot")
	if beacons[land] or typeof(foot) ~= "Vector3" then
		return
	end
	local color = if land:GetAttribute("BeaconFinal") == true then BeaconConfig.FinalColor else BeaconConfig.Color
	local scale = (land:GetAttribute("BeaconScale") or 1) :: number
	local lit = land:GetAttribute("Lit") == true
	local beacon: Beacon = {
		Effect = BeaconEffect.create(foot, scale, color, root),
		Foot = foot,
		Color = color,
		Level = if lit then 1 else 0,
		Lit = lit,
		Since = 0,
		Burst = lit, -- sudah menyala sebelum pemain masuk: tanpa ledakan
		Shown = -1,
		Settled = lit,
	}
	beacons[land] = beacon
	BeaconEffect.setLit(beacon.Effect, lit, 0)
end

local function removeLand(land: Instance)
	local beacon = beacons[land]
	if beacon then
		beacon.Effect.Root:Destroy()
		beacons[land] = nil
	end
	glows[land] = nil
end

-- Audio API 3D butuh pendengar; SoundService.DefaultListenerLocation tidak bisa ditulis skrip.
local function listenFromCamera()
	local listener = Instance.new("AudioListener")
	listener.Name = "WorldListener"
	local output = Instance.new("AudioDeviceOutput")
	output.Parent = listener
	local wire = Instance.new("Wire")
	wire.SourceInstance = listener
	wire.TargetInstance = output
	wire.Parent = listener
	listener.Parent = Workspace.CurrentCamera
end

function BeaconController:Start()
	listenFromCamera()
	root = Instance.new("Folder")
	root.Name = "ClientBeacons"
	root.Parent = Workspace

	CollectionService:GetInstanceAddedSignal(GLOW_TAG):Connect(watchGlow)
	CollectionService:GetInstanceRemovedSignal(GLOW_TAG):Connect(unwatchGlow)
	for _, part in CollectionService:GetTagged(GLOW_TAG) do
		watchGlow(part)
	end

	local function watchLands(lands: Instance)
		lands.ChildAdded:Connect(addLand)
		lands.ChildRemoved:Connect(removeLand)
		for _, land in lands:GetChildren() do
			addLand(land)
		end
	end
	task.spawn(function()
		local world = Workspace:WaitForChild("World")
		watchLands(world:WaitForChild("Landmasses"))
		watchLands(world:WaitForChild("Showcase", math.huge)) -- contoh pulau dari panel DEV
	end)

	RunService.RenderStepped:Connect(function(dt)
		for land, beacon in beacons do
			step(land, beacon, dt)
			if beacon.Level ~= beacon.Shown then
				paintAll(land, beacon)
			end
		end
	end)
end

return BeaconController
