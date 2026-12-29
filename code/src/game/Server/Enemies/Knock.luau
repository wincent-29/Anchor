--!strict
-- Musuh darat terdorong, terlempar, atau tersentak oleh serangan pemain. Dijalankan EnemyService tiap frame.
-- Badan tetap di dalam pulau, dan berhenti di dinding (`OnWall` dipanggil sekali bila ada).

local Workspace = game:GetService("Workspace")

local Flat = require(game:GetService("ReplicatedStorage").Shared.Utils.Flat)

local WALL_PROBE = 1.5 -- jarak di depan badan yang diperiksa (studs)
local WALL_NORMAL_Y = 0.5 -- permukaan selandai ini dianggap lantai, bukan dinding

export type Push = {
	Direction: Vector3?, -- datar
	Distance: number?, -- studs
	ByLevel: { number }?, -- pengganti Distance per tingkat musuh (d1, d2, ...); tingkat tanpa angka tidak bergeming
	Time: number?, -- dtk
	Lift: number?, -- studs/dtk ke atas
	Stagger: number?, -- dtk diam, dihitung sejak kena
	OnWall: (() -> ())?,
}
export type Active = { Velocity: Vector3, Until: number, From: number, OnWall: (() -> ())? }
type Body = {
	Root: BasePart,
	Knock: Active?,
	StaggerUntil: number,
	Model: Model,
}

local Knock = {}

function Knock.push(enemy: Body, push: Push, now: number)
	enemy.StaggerUntil = math.max(enemy.StaggerUntil, now + (push.Stagger or 0))
	local distance, duration = push.Distance or 0, push.Time or 0.2
	local direction = push.Direction
	if direction and distance > 0 then
		enemy.StaggerUntil = math.max(enemy.StaggerUntil, now + duration)
		enemy.Knock = {
			-- Kecepatan turun lurus sampai nol, jadi kecepatan awal = 2x rata-rata.
			Velocity = Flat.unit(direction) * (2 * distance / duration),
			From = now,
			Until = now + duration,
			OnWall = push.OnWall,
		}
	end
	if push.Lift and push.Lift > 0 then
		local velocity = enemy.Root.AssemblyLinearVelocity
		enemy.Root.AssemblyLinearVelocity = Vector3.new(velocity.X, push.Lift, velocity.Z)
	end
end

local function wallAhead(root: BasePart, direction: Vector3): boolean
	local world = Workspace:FindFirstChild("World")
	local landmasses = world and world:FindFirstChild("Landmasses")
	if not landmasses then
		return false
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { landmasses }
	params.RespectCanCollide = true
	local hit = Workspace:Raycast(root.Position, direction * (root.Size.Z / 2 + WALL_PROBE), params)
	return hit ~= nil and hit.Normal.Y < WALL_NORMAL_Y
end

-- `clamp` = menjepit titik ke dalam pulau (LandBrain.clamp).
function Knock.step(enemy: Body, now: number, clamp: (point: Vector3) -> Vector3)
	local knock = enemy.Knock
	if not knock then
		return
	end
	local root = enemy.Root
	local velocity = root.AssemblyLinearVelocity
	local left = (knock.Until - now) / (knock.Until - knock.From)
	if left <= 0 then
		enemy.Knock = nil
		root.AssemblyLinearVelocity = Vector3.new(0, velocity.Y, 0)
		return
	end
	local direction = knock.Velocity.Unit
	local ahead = root.Position + direction
	local wall = wallAhead(root, direction)
	if wall or Flat.distance(clamp(ahead), ahead) > 0.1 then
		enemy.Knock = nil
		root.AssemblyLinearVelocity = Vector3.new(0, velocity.Y, 0)
		if wall and knock.OnWall then
			knock.OnWall()
		end
		return
	end
	local flat = knock.Velocity * left
	root.AssemblyLinearVelocity = Vector3.new(flat.X, velocity.Y, flat.Z)
end

return Knock
