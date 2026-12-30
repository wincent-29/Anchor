--!strict
-- Tepi layar memerah dari arah serangan saat pemain sendiri terluka. Bentuknya salinan DownedTint > Vignette (StarterGui),
-- jadi tidak ada objek UI baru. Angka: Config.HitFeedback.Hurt.
--   HurtEdge.show(asal: Vector3?, kuat: 0..1)     asal kosong = semua tepi sama
-- Kena lagi selagi merah = kembali ke yang terkuat, tidak berkedip mati-nyala.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Hurt = require(ReplicatedStorage.Shared.Config).HitFeedback.Hurt
local Hud = require(script.Parent.Hud)

-- Rotasi gradasi "Fade" menandai tepinya; arah layar (x kanan, y atas = depan kamera).
local SIDES = {
	[90] = Vector2.new(0, 1),
	[-90] = Vector2.new(0, -1),
	[0] = Vector2.new(-1, 0),
	[180] = Vector2.new(1, 0),
}

type Edge = { Frame: Frame, Side: Vector2, Level: number }

local HurtEdge = {}

local root: Frame? = nil
local edges: { Edge } = {}
local running: RBXScriptConnection? = nil

local function build()
	local source = Hud.find(Hud.screen("DownedTint"), "Vignette") :: any
	local copy = source:Clone()
	copy.Name = "HurtEdge"
	copy.Visible = false
	copy.Parent = source.Parent
	for _, child in copy:GetChildren() do
		local fade = child:FindFirstChildOfClass("UIGradient")
		local side = fade and SIDES[math.round(fade.Rotation)]
		if side then
			child.BackgroundColor3 = Hurt.Color
			child.BackgroundTransparency = 1
			table.insert(edges, { Frame = child, Side = side, Level = 0 })
		end
	end
	root = copy
end

local function step(dt: number)
	local alive = false
	for _, edge in edges do
		edge.Level = math.max(edge.Level - dt / Hurt.Seconds, 0)
		edge.Frame.BackgroundTransparency = 1 - edge.Level
		alive = alive or edge.Level > 0
	end
	if not alive and running then
		running:Disconnect()
		running = nil
		if root then
			root.Visible = false
		end
	end
end

function HurtEdge.show(origin: Vector3?, strength: number)
	if not root then
		build()
	end
	local camera = Workspace.CurrentCamera
	local toward: Vector2? = nil
	if origin and camera then
		local offset = (camera.Focus.Position - origin) * -1
		local right, look = camera.CFrame.RightVector, camera.CFrame.LookVector * Vector3.new(1, 0, 1)
		local flat = Vector2.new(offset:Dot(right), if look.Magnitude > 0.01 then offset:Dot(look.Unit) else 0)
		toward = if flat.Magnitude > 0.1 then flat.Unit else nil
	end
	for _, edge in edges do
		local share = if toward then math.max(toward:Dot(edge.Side), Hurt.Spread) else 1
		edge.Level = math.max(edge.Level, strength * share)
	end
	if root then
		root.Visible = true
	end
	if not running then
		running = RunService.RenderStepped:Connect(step)
	end
end

return HurtEdge
