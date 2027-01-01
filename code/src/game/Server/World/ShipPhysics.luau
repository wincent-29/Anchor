--!strict
-- Penahan fisika kapal (dipakai kapal pemain & kapal musuh): gerak datar, arah hadap, dan apung.
-- `cframe` = pose awal Hull; tingginya dipakai sebagai tinggi apung sampai simulasi berjalan.
-- Hasil di Part "Hull": Attachment "ShipCenter", LinearVelocity "ShipVelocity", AlignOrientation "ShipOrientation",
-- AlignPosition "ShipFloat". Nilainya diisi tiap langkah oleh simulasi kapal.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local PhysicsConfig = Config.Ships.Physics

local ShipPhysics = {}

export type Constraints = { Velocity: LinearVelocity, Orientation: AlignOrientation, Float: AlignPosition }

function ShipPhysics.attach(hull: BasePart, cframe: CFrame): Constraints
	local center = Instance.new("Attachment")
	center.Name = "ShipCenter"
	center.Parent = hull

	local velocity = Instance.new("LinearVelocity")
	velocity.Name = "ShipVelocity"
	velocity.Attachment0 = center
	velocity.RelativeTo = Enum.ActuatorRelativeTo.World
	velocity.VelocityConstraintMode = Enum.VelocityConstraintMode.Plane
	velocity.PrimaryTangentAxis = Vector3.xAxis
	velocity.SecondaryTangentAxis = Vector3.zAxis
	velocity.PlaneVelocity = Vector2.zero
	velocity.MaxForce = PhysicsConfig.MaxForce
	velocity.Parent = hull

	local orientation = Instance.new("AlignOrientation")
	orientation.Name = "ShipOrientation"
	orientation.Mode = Enum.OrientationAlignmentMode.OneAttachment
	orientation.Attachment0 = center
	orientation.CFrame = cframe.Rotation
	orientation.MaxTorque = PhysicsConfig.MaxForce
	orientation.Responsiveness = PhysicsConfig.UprightResponsiveness
	orientation.Parent = hull

	-- Mengapung: hanya sumbu Y yang ditahan ke permukaan laut.
	local float = Instance.new("AlignPosition")
	float.Name = "ShipFloat"
	float.Mode = Enum.PositionAlignmentMode.OneAttachment
	float.Attachment0 = center
	float.ForceLimitMode = Enum.ForceLimitMode.PerAxis
	float.MaxAxesForce = Vector3.new(0, PhysicsConfig.MaxForce, 0)
	float.Position = Vector3.new(0, cframe.Position.Y, 0)
	float.Responsiveness = PhysicsConfig.FloatResponsiveness
	float.Parent = hull
	return { Velocity = velocity, Orientation = orientation, Float = float }
end

return ShipPhysics
