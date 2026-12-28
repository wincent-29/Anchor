--!strict
-- Tanda peluru meriam yang akan jatuh & kilat moncongnya (menara pulau dan kapal quest). Murni gambar, dari Remote "CombatEvent":
--   { Type = "ShellWarning", Position, Radius, Seconds, Muzzle?, Charge? }  lingkaran di titik jatuh, terisi penuh saat
--     pelurunya tiba; Muzzle = moncong yang menyala selama Charge detik sebelum menembak
--   { Type = "MuzzleFlash", Position }
-- Pelurunya sendiri digambar CannonballController. Angka: Config IslandQuests/PinewatchFort bagian Shells.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local WaveMath = require(ReplicatedStorage.Shared.Ocean.WaveMath)
local LightPool = require(script.Parent.Parent.Vfx.LightPool)

local Shells = Config.IslandQuests.Islands.T3_PinewatchFort.Shells
local SeaLevel = Config.World.SeaLevel
local SEA_TOLERANCE = 0.5 -- titik setinggi ini dari permukaan laut ikut naik turun ombak (studs)
local FLAT = CFrame.Angles(0, 0, math.rad(90)) -- silinder Part memanjang di sumbu X

-- `Step(t)` dengan t = 0..1; `Stop` dipanggil sekali di akhir.
type Effect = { Start: number, Seconds: number, Step: (t: number) -> (), Stop: () -> () }

local QuestShellController = {}

local folder: Folder
local effects: { [Effect]: boolean } = {}
local running: RBXScriptConnection? = nil

local function neon(name: string, shape: Enum.PartType, color: Color3): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Shape = shape
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.CastShadow = false
	part.Material = Enum.Material.Neon
	part.Color = color
	return part
end

local function step()
	local now = os.clock()
	for effect in effects do
		local t = (now - effect.Start) / effect.Seconds
		if t >= 1 then
			effects[effect] = nil
			effect.Stop()
		else
			effect.Step(t)
		end
	end
	if next(effects) == nil and running then
		running:Disconnect()
		running = nil
	end
end

local function play(seconds: number, onStep: (t: number) -> (), onStop: () -> ())
	effects[{ Start = os.clock(), Seconds = math.max(seconds, 0.05), Step = onStep, Stop = onStop }] = true
	onStep(0)
	if not running then
		running = RunService.RenderStepped:Connect(step)
	end
end

local function isFar(position: Vector3): boolean
	local camera = Workspace.CurrentCamera
	return camera == nil or (camera.CFrame.Position - position).Magnitude > Shells.MaxDistance
end

local function disc(name: string, transparency: number): Part
	local part = neon(name, Enum.PartType.Cylinder, Shells.RingColor)
	part.Transparency = transparency
	part.Parent = folder
	return part
end

local function showRing(position: Vector3, radius: number, seconds: number)
	local ring = disc("ShellRing", Shells.RingTransparency)
	local fill = disc("ShellFill", Shells.FillTransparency)
	ring.Size = Vector3.new(Shells.Thickness, radius * 2, radius * 2)
	local lamp = LightPool.hold(position + Vector3.yAxis * Shells.Lift, Shells.LightLevel, Shells.Glow)
	local onSea = math.abs(position.Y - SeaLevel) <= SEA_TOLERANCE
	play(seconds, function(t)
		local height = if onSea then WaveMath.getHeight(position.X, position.Z, time()) else position.Y
		local center = Vector3.new(position.X, height + Shells.Lift, position.Z)
		local width = radius * 2 * math.max(t, 0.05)
		ring.CFrame = CFrame.new(center) * FLAT
		fill.Size = Vector3.new(Shells.Thickness, width, width)
		fill.CFrame = CFrame.new(center + Vector3.yAxis * Shells.Thickness) * FLAT
		lamp.move(center + Vector3.yAxis)
		lamp.level(t)
	end, function()
		ring:Destroy()
		fill:Destroy()
		lamp.stop()
	end)
end

local function showCharge(position: Vector3, seconds: number)
	local glow = neon("MuzzleCharge", Enum.PartType.Ball, Shells.Glow)
	glow.Position = position
	glow.Parent = folder
	local lamp = LightPool.hold(position, Shells.LightLevel, Shells.Glow)
	play(seconds, function(t)
		glow.Size = Vector3.one * Shells.ChargeSize * (0.2 + 0.8 * t)
		glow.Transparency = 0.7 - 0.5 * t
		lamp.level(t)
	end, function()
		glow:Destroy()
		lamp.stop()
	end)
end

local function showFlash(position: Vector3)
	local flash = neon("MuzzleFlash", Enum.PartType.Ball, Shells.Glow)
	flash.Position = position
	flash.Parent = folder
	LightPool.flash(position, Shells.FlashLevel, Shells.Glow)
	play(Shells.FlashSeconds, function(t)
		flash.Size = Vector3.one * Shells.FlashSize * (0.4 + 0.6 * t)
		flash.Transparency = 0.15 + 0.85 * t
	end, function()
		flash:Destroy()
	end)
end

function QuestShellController:Start()
	folder = Instance.new("Folder")
	folder.Name = "QuestShells"
	folder.Parent = Workspace

	Net.event("CombatEvent").OnClientEvent:Connect(function(data: any)
		if type(data) ~= "table" then
			return
		end
		if data.Type == "ShellWarning" then
			if not isFar(data.Position) then
				showRing(data.Position, data.Radius, data.Seconds)
			end
			if data.Muzzle and data.Charge and not isFar(data.Muzzle) then
				showCharge(data.Muzzle, data.Charge)
			end
		elseif data.Type == "MuzzleFlash" and not isFar(data.Position) then
			showFlash(data.Position)
		end
	end)
end

return QuestShellController
