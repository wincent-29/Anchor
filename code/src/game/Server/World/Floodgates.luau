--!strict
-- Air Floodgate Valley (greybox): tiga petak danau yang surut sendiri-sendiri.
--   Pintu air besar (barat / timur) dibuka -> petak desa di sisi itu surut & air terjunnya jalan.
--   Pintu air kecil di petak yang sudah kering dibuka -> alun-alun Beacon surut.
-- Danau di ketinggian tidak bisa direnangi: pemain yang tercebur dikembalikan ke tempat kering terakhirnya.
--   Floodgates.install(model, prefabId) ; tidak berbuat apa-apa bila Plan-nya tidak punya balok "Lake".
-- Sisi sebuah balok dibaca dari X-nya terhadap pusat pulau: -1 barat, 1 timur, 0 alun-alun.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local Interaction = require(script.Parent.Parent.Interaction)

local FloodConfig = Config.Floodgates
local TEXT = {
	Gate = { Action = "Open Floodgate", Object = "Floodgate" },
	Sluice = { Action = "Open Sluice", Object = "Inner Sluice" },
}

local Floodgates = {}

type Side = number
type Parts = { [string]: { BasePart } }

local function collect(layout: Instance): Parts
	local parts: Parts = { Lake = {}, Falls = {}, Runoff = {}, Floodgate = {}, Sluice = {} }
	for _, part in layout:GetChildren() do
		if parts[part.Name] and part:IsA("BasePart") then
			table.insert(parts[part.Name], part)
		end
	end
	return parts
end

-- Titik prompt di tengah roda pemutar, supaya jaraknya tidak meleset.
local function addPrompt(
	model: Model,
	spot: CFrame,
	text: { Action: string, Object: string },
	hold: number,
	open: () -> ()
)
	local anchor = Instance.new("Part")
	anchor.Name = "FloodgatePrompt"
	anchor.Anchored = true
	anchor.CanCollide, anchor.CanQuery, anchor.CanTouch = false, false, false
	anchor.Transparency = 1
	anchor.Size = Vector3.one
	anchor.CFrame = spot * CFrame.new(0, 3, 0)
	anchor.Parent = model
	local prompt: ProximityPrompt
	prompt = Prompts.create(anchor, {
		Name = "FloodgatePrompt",
		ActionText = text.Action,
		ObjectText = text.Object,
		HoldDuration = hold,
		MaxActivationDistance = FloodConfig.PromptDistance,
	}, function(player)
		if prompt.Enabled and Interaction.canUse(player, anchor.Position, FloodConfig.PromptDistance) then
			prompt.Enabled = false
			open()
		end
	end)
	return prompt
end

local function move(part: BasePart, rise: number, duration: number): Tween
	local info = TweenInfo.new(duration, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	local tween = TweenService:Create(part, info, { CFrame = part.CFrame + Vector3.new(0, rise, 0) })
	tween:Play()
	return tween
end

-- Mengembalikan pemain yang tercebur ke danau yang belum surut.
local function watch(model: Model, lakes: { BasePart })
	local dry: { [Player]: CFrame } = {}
	while model.Parent do
		for _, player in Players:GetPlayers() do
			local character = player.Character
			local root = character and character.PrimaryPart
			local humanoid = character and character:FindFirstChildOfClass("Humanoid")
			if not character or not root or not humanoid then
				continue
			end
			local over, deep = false, false
			for _, lake in lakes do
				local offset = lake.CFrame:PointToObjectSpace(root.Position)
				if math.abs(offset.X) < lake.Size.X / 2 and math.abs(offset.Z) < lake.Size.Z / 2 then
					over = over or offset.Y < 0
					deep = deep or offset.Y < -FloodConfig.DrownDepth
				end
			end
			local safe = dry[player]
			if deep and safe then
				root.AssemblyLinearVelocity = Vector3.zero
				character:PivotTo(safe + Vector3.new(0, FloodConfig.RescueLift, 0))
			elseif not over and humanoid.FloorMaterial ~= Enum.Material.Air then
				dry[player] = character:GetPivot()
			end
		end
		for player in dry do
			if not player.Parent then
				dry[player] = nil
			end
		end
		task.wait(FloodConfig.CheckInterval)
	end
end

function Floodgates.install(model: Model, prefabId: string)
	local plan = Config.IslandPlans.Plans[prefabId]
	local layout = model:FindFirstChild("Layout")
	local ground = model.PrimaryPart
	if not plan or not layout or not ground then
		return
	end
	local parts = collect(layout)
	if #parts.Lake == 0 then
		return
	end
	local top = ground.CFrame * CFrame.new(0, ground.Size.Y / 2, 0)

	local function sideOf(part: BasePart): Side
		local x = top:PointToObjectSpace(part.Position).X
		return if math.abs(x) < part.Size.X / 2 then 0 else math.sign(x)
	end

	local function onSide(name: string, side: Side): { BasePart }
		local list = {}
		for _, part in parts[name] do
			if sideOf(part) == side then
				table.insert(list, part)
			end
		end
		return list
	end

	local function show(side: Side, visible: boolean)
		for _, name in { "Falls", "Runoff" } do
			for _, part in onSide(name, side) do
				part.Transparency = if visible then FloodConfig.WaterTransparency else 1
			end
		end
	end

	-- Muka air turun sampai sedikit di bawah `floor` (tinggi dari permukaan tanah), lalu `after` dipanggil.
	local function drain(side: Side, floor: number, duration: number, after: (() -> ())?)
		local last: Tween? = nil
		for _, lake in onSide("Lake", side) do
			local surface = top:PointToObjectSpace(lake.Position).Y + lake.Size.Y / 2
			last = move(lake, floor - FloodConfig.DrainBelowFloor - surface, duration)
		end
		if last and after then
			last.Completed:Once(after)
		end
	end

	local places = plan.Places
	local squareOpened = false
	for _, lake in parts.Lake do
		lake.Transparency = FloodConfig.WaterTransparency
	end
	for side, name in { [-1] = "West", [1] = "East" } do
		show(side, false)
		local sluiceSpot = places[`{name}Sluice`].Position
		local sluice = addPrompt(model, top * CFrame.new(sluiceSpot), TEXT.Sluice, FloodConfig.SluiceHold, function()
			for _, gate in onSide("Sluice", side) do
				move(gate, FloodConfig.GateLift, FloodConfig.GateTime)
			end
			if not squareOpened then -- pintu kecil kedua hanya menambah jalan masuk
				squareOpened = true
				drain(0, places.Beacon.Position.Y, FloodConfig.SquareDrainTime)
			end
		end)
		sluice.Enabled = false
		addPrompt(model, top * CFrame.new(places[`{name}Wheel`].Position), TEXT.Gate, FloodConfig.GateHold, function()
			for _, gate in onSide("Floodgate", side) do
				move(gate, FloodConfig.GateLift, FloodConfig.GateTime)
			end
			show(side, true)
			drain(side, sluiceSpot.Y, FloodConfig.RowDrainTime, function()
				sluice.Enabled = true
			end)
		end)
	end
	task.spawn(watch, model, parts.Lake)
end

return Floodgates
