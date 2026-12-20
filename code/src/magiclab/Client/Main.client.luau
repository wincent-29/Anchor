--!strict
-- Klien item pamer Arcane Staff: membidik, mengirim jurus ke server, memainkan siarannya, dan menampilkan angka damage.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Caster = require(script.Parent.Caster)
local Fx = require(script.Parent.Fx)
local Hotbar = require(script.Parent.Hotbar)
local View = require(script.Parent.View)

local AIM_REACH = 500
local GOLD = Color3.fromRGB(255, 226, 120)
local remotes = ReplicatedStorage:WaitForChild("MagicLab")
local cast = remotes:WaitForChild("Cast") :: RemoteEvent
local play = remotes:WaitForChild("Play") :: RemoteEvent
local hit = remotes:WaitForChild("Hit") :: RemoteEvent

local function aimPoint(): Vector3
	local camera = Workspace.CurrentCamera
	local point = UserInputService:GetMouseLocation()
	if UserInputService.PreferredInput ~= Enum.PreferredInput.KeyboardAndMouse then
		point = camera.ViewportSize / 2 -- sentuh & gamepad: bidik tengah layar
	end
	local ray = camera:ViewportPointToRay(point.X, point.Y)
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { Players.LocalPlayer.Character :: any }
	local result = Workspace:Raycast(ray.Origin, ray.Direction * AIM_REACH, params)
	return if result then result.Position else ray.Origin + ray.Direction * AIM_REACH
end

local function damageNumber(position: Vector3, damage: number)
	local anchor = Fx.point(Workspace, position + Vector3.new(math.random() * 2 - 1, 3, 0))
	local billboard = Instance.new("BillboardGui")
	billboard.Size = UDim2.fromOffset(120, 50)
	billboard.AlwaysOnTop = true
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Text = tostring(damage)
	label.Font = Enum.Font.GothamBlack
	label.TextSize = 30
	label.TextColor3 = GOLD
	label.TextStrokeTransparency = 0.2
	label.Parent = billboard
	billboard.Parent = anchor
	Fx.tween(anchor, 0.8, { Position = anchor.Position + Vector3.yAxis * 5 })
	Fx.tween(label, 0.8, { TextTransparency = 1, TextStrokeTransparency = 1 }).Completed:Once(function()
		anchor:Destroy()
	end)
end

-- Audio API butuh pendengar di kamera (DefaultListenerLocation tidak bisa ditulis skrip).
local function addListener()
	local listener = Instance.new("AudioListener")
	local output = Instance.new("AudioDeviceOutput")
	output.Parent = listener
	local wire = Instance.new("Wire")
	wire.SourceInstance, wire.TargetInstance = listener, output
	wire.Parent = listener
	listener.Parent = Workspace.CurrentCamera
end

addListener()
View.start()
Caster.preload()
play.OnClientEvent:Connect(function(player: Player, name: string, origin: Vector3, target: Vector3, direction: Vector3)
	if player == Players.LocalPlayer then
		Hotbar.startCooldown(name)
	end
	Caster.play(player, name, origin, target, direction)
end)
hit.OnClientEvent:Connect(damageNumber)
Hotbar.start(function(index)
	cast:FireServer(index, aimPoint())
end)
