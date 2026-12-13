--!strict
-- Mode terbang developer, BERSAMA (Server Authority): server & klien menjalankan gerak yang sama lewat
-- RunService:BindToSimulation, jadi posisi tidak ditarik balik server. Hanya dijalankan di Studio.
-- WASD = datar, Space = naik, Left Ctrl = turun.
-- Kontrak (semua dibuat server, DevService): Player Attribute "DevFlySpeed" (0/nil = tidak terbang),
--   Player > InputContext "DevFly" (InputAction "Up", "Down"), HumanoidRootPart > LinearVelocity "DevFly".

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local FlySimulation = {}

FlySimulation.Name = "DevFly" -- nama InputContext & LinearVelocity
FlySimulation.SpeedAttribute = "DevFlySpeed"

local initialized = false

local function speedOf(player: Player): number
	return (player:GetAttribute(FlySimulation.SpeedAttribute) or 0) :: number
end

function FlySimulation.isFlying(character: Model): boolean
	local player = Players:GetPlayerFromCharacter(character)
	return player ~= nil and speedOf(player) > 0
end

local function pressed(context: Instance, name: string): boolean
	local action = context:FindFirstChild(name)
	return action ~= nil and (action :: InputAction):GetState() == true
end

local function step(player: Player)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local force = root and root:FindFirstChild(FlySimulation.Name)
	if not humanoid or not force or not force:IsA("LinearVelocity") then
		return
	end
	local speed = speedOf(player)
	local context = player:FindFirstChild(FlySimulation.Name)
	if speed <= 0 or not context or humanoid.Sit or humanoid.Health <= 0 then
		if force.Enabled then
			force.Enabled = false
		end
		return
	end
	local move = humanoid.MoveDirection
	local vertical = (if pressed(context, "Up") then 1 else 0) - (if pressed(context, "Down") then 1 else 0)
	force.VectorVelocity = Vector3.new(move.X, vertical, move.Z) * speed
	force.Enabled = true
end

-- Panggil sekali di server dan sekali di klien.
function FlySimulation.initialize()
	if initialized or not RunService:IsStudio() then
		return
	end
	initialized = true
	RunService:BindToSimulation(function()
		if RunService:IsServer() then
			for _, player in Players:GetPlayers() do
				step(player)
			end
		else
			step(Players.LocalPlayer)
		end
	end)
end

return FlySimulation
