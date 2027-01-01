--!strict
-- Laut Place 2: menjalankan renderer laut bersama + VFX busa haluan & jejak buritan kapal.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local OceanRenderer = require(ReplicatedStorage.Shared.Ocean.OceanRenderer)
local ShipHolds = require(ReplicatedStorage.GameShared.ShipHolds)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local SwimSimulation = require(ReplicatedStorage.GameShared.SwimSimulation)

local WaterScroll = require(script.Parent.Parent.WaterScroll)

type WakeEntry = {
	Hull: BasePart,
	BowEmitter: ParticleEmitter,
	SternEmitter: ParticleEmitter,
}

local OceanController = {}

local wakes: { [Model]: WakeEntry } = {}

-- ===== VFX Busa Haluan & Jejak Kapal (native ParticleEmitter ringan) =====

local function createFoamEmitter(parent: Instance, isBow: boolean): ParticleEmitter
	local emitter = Instance.new("ParticleEmitter")
	emitter.Name = if isBow then "BowFoam" else "SternWake"
	emitter.Color = ColorSequence.new(Color3.fromRGB(235, 250, 255))
	emitter.LightEmission = 0.15
	emitter.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.45),
		NumberSequenceKeypoint.new(0.25, 0.2),
		NumberSequenceKeypoint.new(1, 1),
	})
	emitter.Size = if isBow
		then NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.2), NumberSequenceKeypoint.new(1, 4.2) })
		else NumberSequence.new({ NumberSequenceKeypoint.new(0, 2.2), NumberSequenceKeypoint.new(1, 7.0) })
	emitter.Lifetime = if isBow then NumberRange.new(0.5, 0.9) else NumberRange.new(1.0, 1.8)
	emitter.Speed = if isBow then NumberRange.new(4, 9) else NumberRange.new(1, 3)
	emitter.SpreadAngle = if isBow then Vector2.new(65, 35) else Vector2.new(35, 10)
	emitter.EmissionDirection = if isBow then Enum.NormalId.Top else Enum.NormalId.Back
	emitter.Drag = 2.5
	emitter.Rate = 0
	emitter.LockedToPart = false
	emitter.Parent = parent
	return emitter
end

local function attachWake(model: Instance)
	if not model:IsA("Model") or wakes[model] then
		return
	end
	local hull = model.PrimaryPart or model:WaitForChild("Hull", 10)
	if not hull or not hull:IsA("BasePart") then
		return
	end
	local bow = hull:FindFirstChild("BowProbe") or hull:WaitForChild("BowProbe", 5)
	if not bow then
		return
	end
	-- Kapal besar mengapung lebih tinggi: buihnya tetap di permukaan air.
	local shipStats = Config.Ships.Stats[model:GetAttribute("ShipId") :: string]
	local lower = if shipStats and shipStats.FloatOffset
		then Config.Ships.Physics.FloatOffset - shipStats.FloatOffset
		else 0
	local function foamPoint(name: string, position: Vector3): Attachment
		local point = Instance.new("Attachment")
		point.Name = name
		point.Position = position + Vector3.yAxis * lower
		point.Parent = hull
		return point
	end
	local bowFoam = foamPoint("ClientBowFoam", (bow :: Attachment).Position)
	local stern = foamPoint("ClientSternWake", Vector3.new(0, -1, hull.Size.Z * 0.48))

	wakes[model] = {
		Hull = hull,
		BowEmitter = createFoamEmitter(bowFoam, true),
		SternEmitter = createFoamEmitter(stern, false),
	}
end

local function detachWake(model: Instance)
	local entry = wakes[model :: Model]
	if not entry then
		return
	end
	for _, emitter in { entry.BowEmitter, entry.SternEmitter } do
		if emitter.Parent then
			emitter.Parent:Destroy() -- Attachment buatan klien
		end
	end
	wakes[model :: Model] = nil
end

local function stepWakes()
	-- Perbarui VFX busa haluan/buritan kapal sesuai kecepatan. Dari dalam palka buihnya menembus lambung: disembunyikan.
	local camera = Workspace.CurrentCamera
	local hidden = if camera and ShipHolds.at(camera.CFrame.Position) then 1 else 0
	for model, wake in wakes do
		if model.Parent and wake.Hull.Parent then
			wake.BowEmitter.LocalTransparencyModifier = hidden
			wake.SternEmitter.LocalTransparencyModifier = hidden
			local speed = (wake.Hull:GetAttribute("Speed") or 0) :: number
			if speed > 1.5 then
				local ratio = math.clamp(speed / 30, 0, 1)
				wake.BowEmitter.Rate = 6 + ratio * 22
				wake.SternEmitter.Rate = 5 + ratio * 18
			else
				wake.BowEmitter.Rate = 0
				wake.SternEmitter.Rate = 0
			end
		end
	end
end

-- ===== Siklus =====

function OceanController:Init() end

function OceanController:Start()
	SwimSimulation.initialize()
	task.spawn(OceanRenderer.start, nil, nil)

	for _, ship in CollectionService:GetTagged(ShipSimulation.Tag) do
		task.spawn(attachWake, ship)
	end
	CollectionService:GetInstanceAddedSignal(ShipSimulation.Tag):Connect(function(ship)
		task.spawn(attachWake, ship)
	end)
	CollectionService:GetInstanceRemovedSignal(ShipSimulation.Tag):Connect(detachWake)
	RunService.RenderStepped:Connect(stepWakes)
	WaterScroll.start(RunService.RenderStepped)
end

return OceanController
