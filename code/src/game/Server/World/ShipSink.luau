--!strict
-- Kapal AI (musuh & sekutu) tenggelam: berhenti, miring, turun, lalu modelnya dihapus. Angka bawaan: EnemiesConfig.ShipSpawn.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config)
local ShipBrain = require(script.Parent.Parent.Enemies.ShipBrain)

local ShipSpawn = Config.Enemies.ShipSpawn

local ShipSink = {}

-- `onDone` dipanggil sesudah modelnya dihapus.
function ShipSink.play(ship: ShipBrain.Ship, onDone: () -> ())
	local hull = ship.Hull
	for _, constraint in { ship.Constraints.Velocity, ship.Constraints.Orientation, ship.Constraints.Float } do
		constraint:Destroy()
	end
	hull.Anchored = true
	hull.AssemblyLinearVelocity = Vector3.zero
	local tilt = math.rad(ShipSpawn.SinkTiltDegrees) * (if math.random() < 0.5 then 1 else -1)
	local depth = ship.Definition.SinkDepth or ShipSpawn.SinkDepth
	local goal = CFrame.new(hull.Position - Vector3.new(0, depth, 0)) * hull.CFrame.Rotation * CFrame.Angles(0, 0, tilt)
	local seconds = ship.Definition.SinkSeconds or ShipSpawn.SinkSeconds
	local tween = TweenService:Create(
		hull,
		TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.In),
		{ CFrame = goal }
	)
	tween.Completed:Once(function()
		ship.Model:Destroy()
		onDone()
	end)
	tween:Play()
end

return ShipSink
