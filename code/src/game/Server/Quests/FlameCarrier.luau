--!strict
-- Misi Beacon "Flame Carrier" (Lighthouse Point, Sailor's Rest): bawa lentera Eternal Flame dari kuil ke monolith.
-- Selama lentera DIBAWA musuh terus keluar dari kabut di sekitar pembawanya; ditaruh = musuh baru berhenti (keputusan user).
-- Lentera tetap bisa diambil setelah misi selesai, tanpa musuh kabut: dipakai side quest mercusuar.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local BeaconMission = require(script.Parent.BeaconMission)
local FogSpawner = require(script.Parent.FogSpawner)
local QuestCarry = require(script.Parent.QuestCarry)
local QuestContext = require(script.Parent.QuestContext)
local QuestProps = require(script.Parent.QuestProps)

local BeaconConfig = Config.Beacon
local MESH = "FlameLantern"

local FlameCarrier = {}

-- Salinan lentera di model pulau (yang asli disembunyikan), atau bentuk greybox bila modelnya tidak terpasang.
local function buildLantern(ctx: QuestContext.Context, look: any): (Model, CFrame)
	local model = Instance.new("Model")
	model.Name = "FlameLantern"
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = Vector3.new(1, 0.2, 1)
	root.Transparency = 1
	root.Parent = model
	model.PrimaryPart = root

	local meshes = ctx:Meshes(MESH)
	local home = ctx:Place("LanternStand") * CFrame.new(0, look.StandHeight, 0)
	if #meshes > 0 then
		local low, high = math.huge, -math.huge
		for _, mesh in meshes do
			low = math.min(low, mesh.Position.Y - mesh.Size.Y / 2)
			high = math.max(high, mesh.Position.Y + mesh.Size.Y / 2)
		end
		local at = meshes[1].Position
		home = ctx.Top.Rotation + Vector3.new(at.X, low, at.Z)
		root.CFrame = home
		for _, mesh in meshes do
			local copy = mesh:Clone()
			copy.Parent = model
			ctx:Hide(mesh)
		end
	else
		local glass = Instance.new("Part")
		glass.Name = "Glass"
		glass.Material = Enum.Material.Neon
		glass.Color = BeaconConfig.Color
		glass.Size = look.Size
		glass.CFrame = CFrame.new(0, look.Size.Y / 2, 0)
		glass.Parent = model
	end
	QuestProps.glow(
		root,
		{ Color = BeaconConfig.Color, Range = look.Range, Brightness = look.Brightness, SparkleRate = look.SparkleRate }
	)
	return model, home
end

function FlameCarrier.start(ctx: QuestContext.Context, stage: BeaconMission.Stage): BeaconMission.Mission
	local settings, text = stage.Settings, stage.Text
	local model, home = buildLantern(ctx, settings.Lantern)
	local lantern = QuestCarry.new(ctx, {
		Model = model,
		Home = home,
		Key = "FlameLantern",
		Label = text.Label,
		Prompt = { Action = text.Take, Object = text.Label, Hold = settings.TakeHold },
		Settings = settings.Carry,
	})
	local fog = FogSpawner.new(ctx, {
		Settings = settings.Fog,
		Kinds = ctx.Config.FogKinds,
		Focus = function()
			return if lantern:Holder() then lantern:Position() else nil
		end,
	})
	local prompt: ProximityPrompt
	local warned = false

	local function refresh()
		if stage.IsFinished() then
			return
		end
		local state = lantern:State()
		prompt.ActionText = if state == "Carried" then text.LightLamp else text.Inspect
		prompt.HoldDuration = if state == "Carried" then settings.LampHold else 0
		if state == "Carried" then
			stage.Card:Set({ Step = 2, Objective = text.Carry, Marker = ctx.Beacon.Position })
		elseif state == "Dropped" then
			stage.Card:Set({ Step = 2, Objective = text.PickUp, Marker = lantern:Position() })
		else
			stage.Card:Set({ Step = 1, Objective = text.Find, Marker = lantern:Position() })
		end
	end
	local function lightLamp()
		if stage.IsFinished() then
			return
		end
		prompt.Enabled = false
		fog:Clear()
		stage.Finish()
		lantern:ReturnHome()
	end

	prompt = ctx:Prompt(QuestProps.beaconSpot(ctx), {
		Action = text.Inspect,
		Object = text.Monolith,
		Distance = BeaconConfig.ActivationDistance,
	}, function(player)
		if lantern:Holder() == player then
			lightLamp()
		else
			ctx:Tell(player, text.Hint)
		end
	end)
	lantern:AddDropoff(QuestProps.beaconSpot(ctx).Position, BeaconConfig.ActivationDistance + 4, function()
		if stage.IsFinished() then
			return false
		end
		lightLamp()
		return true
	end)
	lantern:OnChanged(function()
		if stage.IsFinished() then
			return
		end
		local carried = lantern:State() == "Carried"
		fog:SetActive(carried)
		if carried and not warned then
			warned = true
			ctx:Banner(text.Taken)
		end
		refresh()
	end)
	ctx:OnLit(function()
		prompt.Enabled = false
		fog:Clear()
	end)
	refresh()

	return {
		Lantern = lantern,
		Skip = function(): boolean
			if stage.IsFinished() then
				return false
			end
			lightLamp()
			return true
		end,
	}
end

return FlameCarrier
