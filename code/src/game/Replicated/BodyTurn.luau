--!strict
-- Memutar badan pemain ke satu arah selama serangan, BERSAMA (Server Authority), tanpa berebut dengan PlayerModule.
--   BodyTurn.followsCamera(player)                       PlayerModule sedang memutar badan ke arah kamera
--   BodyTurn.face(player, humanoid, root, direction)     hanya di dalam simulasi; tidak berbuat apa-apa selama followsCamera
--   BodyTurn.toward(root, aim, dt)                       arah badan berikutnya bila berputar halus ke `aim`
--   BodyTurn.initialize(isCommitted)                     sekali di server & klien; isCommitted(root) = badan sedang terkunci
-- PlayerModule menulis arah badan tiap langkah simulasi (UserGameSettings.RotationType = CameraRelative, diteruskan ke server).
-- Menulisnya juga di sini membuat badan bergetar 3-8 derajat tiap kali kamera diputar. Untuk benar-benar mengunci badan,
-- klien mematikan CameraRelative dulu (AimController, MoveSimulation.isCommitted).
-- AutoRotate harus dimatikan di BindToAnimation: PlayerModule menyalakannya di fase itu, dan di BindToSimulation sudah terlambat.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)

local ANIMATION_PRIORITY = 3000 -- sesudah PlayerModule
local TURN_EPSILON = 0.9999

local BodyTurn = {}

function BodyTurn.followsCamera(player: Player): boolean
	local contexts = player:FindFirstChild("InputContexts")
	local context = contexts and contexts:FindFirstChild("CharacterContext")
	local action = context and context:FindFirstChild("RotationAction")
	return action ~= nil and action:IsA("InputAction") and action:GetState() == true
end

function BodyTurn.face(player: Player, humanoid: Humanoid, root: BasePart, direction: Vector3)
	if BodyTurn.followsCamera(player) then
		return
	end
	humanoid.AutoRotate = false
	if Flat.unit(root.CFrame.LookVector):Dot(direction) < TURN_EPSILON then
		root.CFrame = CFrame.lookAlong(root.Position, direction)
	end
end

function BodyTurn.toward(root: BasePart, aim: Vector3, dt: number): Vector3
	local facing = Flat.unit(root.CFrame.LookVector)
	return Flat.unit(facing:Lerp(aim, 1 - math.exp(-Config.Combat.AttackWalk.ReturnTurn * dt)), aim)
end

local initialized = false

function BodyTurn.initialize(isCommitted: (root: BasePart) -> boolean)
	if initialized then
		return
	end
	initialized = true
	RunService:BindToAnimation(function()
		for _, player in if RunService:IsServer() then Players:GetPlayers() else { Players.LocalPlayer } do
			local character = player.Character
			local humanoid = character and character:FindFirstChildOfClass("Humanoid")
			local root = humanoid and humanoid.RootPart
			if humanoid and root and not BodyTurn.followsCamera(player) and isCommitted(root) then
				humanoid.AutoRotate = false
			end
		end
	end, Enum.StepFrequency.Hz60, ANIMATION_PRIORITY)
end

return BodyTurn
