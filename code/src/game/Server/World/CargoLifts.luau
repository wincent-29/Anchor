--!strict
-- Lift katrol Floodgate Valley: papan angkut naik turun di sisi dinding, batu pemberatnya bergerak berlawanan arah.
--   local start = CargoLifts.install(model, layout, top, plan.Places, "West", -1) ; start() setelah petaknya kering.
-- Balok kontrak di Plan: LiftCar, LiftWeight, LiftFrame berlabel "Cargo Lift"; titik Places: <Sisi>LiftTop, <Sisi>LiftBottom.
-- Bila modelnya terpasang, mesh LiftCar<Sisi> & LiftWeight<Sisi> ikut bergerak. Talinya dibuat di sini karena panjangnya berubah.
-- Dua tombol (atas & bawah), keduanya terjangkau dari papan: papan ada di sini -> berangkat, papan di seberang -> dipanggil.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local Interaction = require(script.Parent.Parent.Interaction)

local LiftConfig = Config.Floodgates.Lift
local TEXT = { Object = "Cargo Lift", Action = "Use Lift" }

local CargoLifts = {}

local function find(layout: Instance, top: CFrame, name: string, side: number): BasePart?
	for _, part in layout:GetChildren() do
		if
			part.Name == name
			and part:IsA("BasePart")
			and math.sign(top:PointToObjectSpace(part.Position).X) == side
		then
			return part
		end
	end
	return nil
end

-- Tali tegak dari `high` ke `low` (tinggi terhadap permukaan tanah pulau).
local function ropeShape(top: CFrame, x: number, z: number, high: number, low: number): (Vector3, CFrame)
	local width = LiftConfig.RopeWidth
	return Vector3.new(width, high - low, width), top * CFrame.new(x, (high + low) / 2, z)
end

function CargoLifts.install(
	model: Model,
	layout: Instance,
	top: CFrame,
	places: { [string]: any },
	sideName: string,
	side: number
): () -> ()
	local car = find(layout, top, "LiftCar", side)
	local weight = find(layout, top, "LiftWeight", side)
	local upper, lower = places[`{sideName}LiftTop`], places[`{sideName}LiftBottom`]
	if not car or not weight or not upper or not lower then
		return function() end
	end

	local carAt = top:PointToObjectSpace(car.Position)
	local weightAt = top:PointToObjectSpace(weight.Position)
	local travel = carAt.Y - car.Size.Y / 2 - (lower.Position.Y + LiftConfig.FloorGap)
	-- Ujung atas tali: lengan derek di atas papan.
	local beamHeight = carAt.Y
	for _, part in layout:GetChildren() do
		if part.Name == "LiftFrame" and part:IsA("BasePart") then
			local at = top:PointToObjectSpace(part.Position)
			if math.sign(at.X) == side then
				beamHeight = math.max(beamHeight, at.Y)
			end
		end
	end

	local function rope(at: Vector3): BasePart
		local part = Instance.new("Part")
		part.Name = "LiftRope"
		part.Anchored = true
		part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
		part.Material = Enum.Material.Fabric
		part.Color = LiftConfig.RopeColor
		part.Size, part.CFrame = ropeShape(top, at.X, at.Z, beamHeight, at.Y)
		part.Parent = model
		return part
	end
	-- Titik ikat tali terhadap pusat balok papan & pemberat.
	local carTie = car.Size.Y / 2 + LiftConfig.SlingHeight
	local weightTie = weight.Size.Y / 2
	local carRope = rope(carAt + Vector3.yAxis * carTie)
	local weightRope = rope(weightAt + Vector3.yAxis * weightTie)

	-- Benda yang ikut bergerak -> letak awalnya (papan di atas, pemberat di bawah).
	local home: { [BasePart]: CFrame } = { [car] = car.CFrame, [weight] = weight.CFrame }
	local direction: { [BasePart]: number } = { [car] = -1, [weight] = 1 }
	local visual = model:FindFirstChild("Model")
	for name, sign in { LiftCar = -1, LiftWeight = 1 } do
		local prefix = `{name}{sideName}_`
		for _, part in if visual then visual:GetChildren() else {} do
			if part:IsA("BasePart") and part.Name:sub(1, #prefix) == prefix then
				home[part], direction[part] = part.CFrame, sign
			end
		end
	end

	-- Ada orang tepat di bawah papan? Papan menunggu supaya tidak menjepitnya.
	local function occupiedBelow(): boolean
		for _, player in Players:GetPlayers() do
			local root = player.Character and player.Character.PrimaryPart
			if root then
				local offset = car.CFrame:PointToObjectSpace(root.Position)
				if
					math.abs(offset.X) < car.Size.X / 2 + 1
					and math.abs(offset.Z) < car.Size.Z / 2 + 1
					and offset.Y < 0
					and offset.Y > -travel - car.Size.Y
				then
					return true
				end
			end
		end
		return false
	end

	local down = false
	local moving = false
	local function send()
		if moving then
			return
		end
		moving = true
		task.wait(LiftConfig.BoardDelay)
		while not down and model.Parent and occupiedBelow() do
			task.wait(LiftConfig.ClearCheck)
		end
		down = not down
		local drop = if down then travel else 0
		local info = TweenInfo.new(travel / LiftConfig.Speed, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
		for part, start in home do
			local shift = Vector3.new(0, direction[part] * drop, 0)
			TweenService:Create(part, info, { CFrame = start + shift }):Play()
		end
		for part, at in
			{
				[carRope] = carAt + Vector3.yAxis * (carTie - drop),
				[weightRope] = weightAt + Vector3.yAxis * (weightTie + drop),
			}
		do
			local size, frame = ropeShape(top, at.X, at.Z, beamHeight, at.Y)
			TweenService:Create(part, info, { Size = size, CFrame = frame }):Play()
		end
		task.wait(info.Time)
		moving = false
	end

	local prompts = {}
	for _, spot in { upper, lower } do
		local anchor = Instance.new("Part")
		anchor.Name = "LiftPrompt"
		anchor.Anchored = true
		anchor.CanCollide, anchor.CanQuery, anchor.CanTouch = false, false, false
		anchor.Transparency = 1
		anchor.Size = Vector3.one
		anchor.CFrame = top * CFrame.new(spot.Position + Vector3.new(0, 3, 0))
		anchor.Parent = model
		local prompt = Prompts.create(anchor, {
			Name = "LiftPrompt",
			ActionText = TEXT.Action,
			ObjectText = TEXT.Object,
			HoldDuration = LiftConfig.Hold,
			MaxActivationDistance = LiftConfig.PromptDistance,
			Enabled = false,
		}, function(player)
			if Interaction.canUse(player, anchor.Position, LiftConfig.PromptDistance) then
				send()
			end
		end)
		table.insert(prompts, prompt)
	end
	return function()
		for _, prompt in prompts do
			prompt.Enabled = true
		end
	end
end

return CargoLifts
