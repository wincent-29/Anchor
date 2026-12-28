--!strict
-- Penanda tujuan quest di layar: belah ketupat + jarak, ukurannya tetap. Di luar kotak `Edge` penanda menempel di
-- tepi kotak dan ujungnya menunjuk arah. Memakai hitungan posisi dunia saja, jadi tujuannya boleh belum ter-stream.
--   QuestMarker.set("Main" | "Side", Vector3?)   QuestMarker.step(dt, hidden) tiap RenderStepped

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local LocalCharacter = require(script.Parent.Parent.LocalCharacter)
local Text = require(script.Parent.Parent.Text)
local Hud = require(script.Parent.Hud)
local QuestGui = require(script.Parent.QuestGui)

local MarkerConfig = Config.GameHud.Quest.Marker

local TINY = 1e-3

type Marker = { Object: any, Target: Vector3?, Meters: number }

local QuestMarker = {}

local markers: { [string]: Marker } = {}

-- Titik di layar, dan arah keluar (nil bila tujuan ada di dalam kotak).
local function place(camera: Camera, target: Vector3): (Vector2, Vector2?)
	local view = camera.ViewportSize
	local edge = if Hud.isCompact() then MarkerConfig.CompactEdge else MarkerConfig.Edge
	local low = Vector2.new(view.X * edge.Side, view.Y * edge.Top)
	local high = Vector2.new(view.X * (1 - edge.Side), view.Y * (1 - edge.Bottom))
	local point = camera:WorldToViewportPoint(target)
	if point.Z > 0 and point.X >= low.X and point.X <= high.X and point.Y >= low.Y and point.Y <= high.Y then
		return Vector2.new(point.X, point.Y), nil
	end
	-- Arah dari ruang kamera, bukan dari titik layar: titik di belakang kamera terbalik.
	local offset = camera.CFrame:PointToObjectSpace(target)
	local direction = Vector2.new(offset.X, -offset.Y)
	direction = if direction.Magnitude < TINY then Vector2.yAxis else direction.Unit
	local center = view / 2
	local reach = math.huge
	if math.abs(direction.X) > TINY then
		reach = math.min(reach, ((if direction.X > 0 then high.X else low.X) - center.X) / direction.X)
	end
	if math.abs(direction.Y) > TINY then
		reach = math.min(reach, ((if direction.Y > 0 then high.Y else low.Y) - center.Y) / direction.Y)
	end
	return center + direction * reach, direction
end

local function aimPoint(camera: Camera): Vector2
	if UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse then
		return UserInputService:GetMouseLocation()
	end
	return camera.ViewportSize / 2
end

local function render(marker: Marker, camera: Camera, viewer: Vector3, aim: Vector2, blend: number)
	local target = marker.Target :: Vector3
	local object = marker.Object
	local position, direction = place(camera, target)
	object.Position = UDim2.fromOffset(position.X, position.Y)
	object.Pointer.Visible = direction ~= nil
	if direction then
		object.Pointer.Rotation = math.deg(math.atan2(direction.X, -direction.Y))
	end
	local distance = (target - viewer).Magnitude
	local meters = math.round(distance)
	if meters ~= marker.Meters then
		marker.Meters = meters
		object.Distance.Text = Text.Quest.Distance:format(meters)
	end
	local faded = distance <= MarkerConfig.NearDistance or (position - aim).Magnitude <= MarkerConfig.AimRadius
	local goal = if faded then MarkerConfig.FadedTransparency else 0
	if not object.Visible then
		object.Visible = true
		object.GroupTransparency = goal
	else
		object.GroupTransparency += (goal - object.GroupTransparency) * blend
	end
end

function QuestMarker.set(name: string, target: Vector3?)
	markers[name].Target = target
end

function QuestMarker.step(dt: number, hidden: boolean)
	local camera = Workspace.CurrentCamera
	local main, side = markers.Main, markers.Side
	if hidden or not camera or not (main.Target or side.Target) then
		main.Object.Visible = false
		side.Object.Visible = false
		return
	end
	local root = LocalCharacter.alive()
	local viewer = if root then root.Position else camera.CFrame.Position
	local aim = aimPoint(camera)
	local blend = 1 - math.exp(-MarkerConfig.FadeSpeed * dt)
	for _, marker in markers do
		if marker.Target then
			render(marker, camera, viewer, aim, blend)
		else
			marker.Object.Visible = false
		end
	end
end

function QuestMarker.start()
	local gui = QuestGui.markers()
	for _, name in { "Main", "Side" } do
		markers[name] = { Object = Hud.find(gui, name), Target = nil, Meters = -1 }
	end
	local function refresh()
		for _, marker in markers do
			HudMotion.setLayoutScale(marker.Object, if Hud.isCompact() then MarkerConfig.CompactScale else 1)
		end
	end
	Hud.Changed:Connect(refresh)
	refresh()
end

return QuestMarker
