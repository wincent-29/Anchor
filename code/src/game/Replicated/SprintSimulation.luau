--!strict
-- Lari, BERSAMA (Server Authority). Satu-satunya penulis Humanoid.WalkSpeed pemain, DI DALAM simulasi, jadi klien
-- memprediksinya tanpa tersentak. Angka: Config.Movement.Sprint. Klipnya dipilih MoveSimulation.
-- Kontrak: Player > InputContext "Sprint" > InputAction "Run" (Bool, binding "Client"; dibuat SprintService).
--   Humanoid > Attribute BaseSpeed (kecepatan tanpa lari, ditulis Server/World/WalkSpeed) & SprintBlend (0..1, hanya di sini).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local EquippedTool = require(script.Parent.EquippedTool)
local FlySimulation = require(script.Parent.FlySimulation)
local MoveSimulation = require(script.Parent.MoveSimulation)

local SprintConfig = Config.Movement.Sprint

local STEP_PRIORITY = 2505 -- sebelum MoveSimulation, supaya klip & kecepatannya selalu cocok
local MOVE_MIN = 0.1
local SPEED_STEP = 0.01

local SprintSimulation = {}

SprintSimulation.Name = "Sprint"
SprintSimulation.ActionName = "Run"

-- Boleh berlari dalam keadaan ini (tanpa melihat tombolnya).
local function canSprint(player: Player, character: Model, root: BasePart, humanoid: Humanoid): boolean
	local tool = EquippedTool.info(player)
	local aiming = humanoid:GetAttribute("AimLocked") == true and tool ~= nil and tool.Ranged ~= nil
	return humanoid.Health > 0
		and not humanoid.Sit
		and not aiming
		and player:GetAttribute("LifeState") == nil
		and player:GetAttribute("CarryingTreasure") == nil
		and root:GetAttribute("SurfaceSwim") ~= true
		and humanoid.MoveDirection.Magnitude > MOVE_MIN
		and math.abs(MoveSimulation.moveAngle(root, humanoid)) <= SprintConfig.MaxAngle
		and not MoveSimulation.busy(root)
		and not FlySimulation.isFlying(character)
end

local function step(player: Player, dt: number)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local base = humanoid and humanoid:GetAttribute("BaseSpeed")
	if not character or not humanoid or not root or not root:IsA("BasePart") or type(base) ~= "number" then
		return
	end
	local context = player:FindFirstChild(SprintSimulation.Name)
	local action = context and context:FindFirstChild(SprintSimulation.ActionName)
	local wanted = action ~= nil
		and (action :: InputAction):GetState() == true
		and canSprint(player, character, root, humanoid)
	local blend = (humanoid:GetAttribute("SprintBlend") or 0) :: number
	local change = dt / SprintConfig.RampTime
	local nextBlend = math.clamp(blend + (if wanted then change else -change), 0, 1)
	if nextBlend ~= blend then
		humanoid:SetAttribute("SprintBlend", nextBlend)
	end
	local speed = base * math.lerp(1, SprintConfig.Multiplier, nextBlend)
	if math.abs(humanoid.WalkSpeed - speed) > SPEED_STEP then
		humanoid.WalkSpeed = speed
	end
end

local initialized = false

-- Panggil sekali di server dan sekali di klien.
function SprintSimulation.initialize()
	if initialized then
		return
	end
	initialized = true
	RunService:BindToSimulation(function(dt)
		for _, player in if RunService:IsServer() then Players:GetPlayers() else { Players.LocalPlayer } do
			Safe.call("Sprint", step, player, dt)
		end
	end, Enum.StepFrequency.Hz60, STEP_PRIORITY)
end

return SprintSimulation
