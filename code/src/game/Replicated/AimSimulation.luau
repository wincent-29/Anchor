--!strict
-- Shiftlock senjata, BERSAMA (Server Authority): mencatat apakah pemain terkunci menghadap kamera, dan memilih klip kaki
-- sesuai arah gerak. Kapan terkunci diputuskan klien (AimController).
-- Badannya sendiri diputar PlayerModule bawaan (UserGameSettings.RotationType = CameraRelative, diteruskan ke server).
-- Jangan menulis Humanoid.AutoRotate / CFrame di sini: PlayerModule menulis ulang keduanya tiap langkah, jadi badan bergetar.
-- Kontrak (dibuat server, AimLockService): Player > InputContext "AimLock" > InputAction "FaceCamera" (Bool, binding
--   "Client"). Humanoid > Attribute AimLocked (bool) & AimLegs (klip kaki yang sedang diputar), hanya ditulis di sini.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local DashSkillSimulation = require(script.Parent.DashSkillSimulation)
local EquippedTool = require(script.Parent.EquippedTool)
local FlySimulation = require(script.Parent.FlySimulation)
local MoveSimulation = require(script.Parent.MoveSimulation)

local AimConfig = Config.Aim
local Legs = AimConfig.Legs

local STEP_PRIORITY = 2520 -- setelah MoveSimulation
local CLIP_SPEED = 16 -- studs/dtk yang digambar klip kaki
local WALK_MIN = 1 -- studs/dtk
local FADE = 0.15
local SHOT_FADE = 0.04 -- pose bidik menyingkir secepat ini saat menembak, supaya sentakannya utuh
local SPEED_STEP = 0.02

-- Pose bidik semua senjata api. Yang tidak diminta selalu dihentikan, juga milik tool yang baru saja disimpan.
local AIM_CLIPS: { string } = {}
for _, set in Config.Moves :: any do
	for _, asset in { set.Aim or "", set.AimWalk or "" } do
		if asset ~= "" then
			table.insert(AIM_CLIPS, asset)
		end
	end
end

local AimSimulation = {}

AimSimulation.Name = "AimLock"
AimSimulation.ActionName = "FaceCamera"

function AimSimulation.isLocked(humanoid: Humanoid): boolean
	return humanoid:GetAttribute("AimLocked") == true
end

-- Tangan & keadaan badan memungkinkan terkunci. Dipakai juga AimController, supaya klien & server selalu sepakat.
function AimSimulation.canLock(player: Player, character: Model, root: BasePart, humanoid: Humanoid): boolean
	local tool = EquippedTool.info(player)
	return tool ~= nil
		and (tool.Melee ~= nil or tool.Ranged ~= nil)
		and humanoid.Health > 0
		and not humanoid.Sit
		and humanoid:GetState() ~= Enum.HumanoidStateType.Climbing
		and player:GetAttribute("LifeState") == nil
		and player:GetAttribute("Carrying") == nil
		and root:GetAttribute("SurfaceSwim") ~= true
		and not FlySimulation.isFlying(character)
end

-- (klip kaki, kecepatannya) untuk arah gerak ini; "" = langkah biasa sudah cocok. `steady` = pinggul harus lurus.
local function legsOf(root: BasePart, humanoid: Humanoid, steady: boolean, own: { [string]: string }?): (string, number)
	local speed = humanoid.MoveDirection.Magnitude * humanoid.WalkSpeed
	if speed <= WALK_MIN or humanoid.FloorMaterial == Enum.Material.Air then
		return "", 1
	end
	local clips = own or Legs :: any
	local rate = speed / CLIP_SPEED
	local angle = MoveSimulation.moveAngle(root, humanoid)
	local side = math.abs(angle)
	local right = angle > 0
	if side < Legs.DiagonalFrom or side > 180 - Legs.DiagonalFrom then
		return "", 1
	elseif MoveSimulation.isSideways(root, humanoid) then
		if steady then
			return Legs.Shuffle, rate * Legs.ShuffleRate * (if right then 1 else -1)
		end
		return if right then clips.StrafeRight else clips.StrafeLeft, rate
	elseif steady then
		return "", 1
	elseif side < 90 then
		return if right then clips.DiagRight else clips.DiagLeft, rate
	end
	-- Serong mundur = serong maju ke sisi seberang, diputar terbalik.
	return if right then clips.DiagLeft else clips.DiagRight, -rate
end

local function clip(animator: Animator, asset: string, priority: Enum.AnimationPriority, speed: number)
	local track = animator:GetTrackByAnimationId(asset) or animator:LoadAnimation(MoveSimulation.animationOf(asset))
	if not track.IsPlaying then
		track.Priority = priority
		track.Looped = true
		track:Play(FADE)
	end
	if math.abs(track.Speed - speed) > SPEED_STEP then
		track:AdjustSpeed(speed)
	end
end

local function stopClip(animator: Animator, asset: string, fade: number?)
	local track = animator:GetTrackByAnimationId(asset)
	if track and track.IsPlaying then
		track:Stop(fade or FADE)
	end
end

local function updateClips(player: Player, root: BasePart, humanoid: Humanoid, locked: boolean)
	local animator = humanoid:FindFirstChildOfClass("Animator")
	if not animator then
		return
	end
	local state = MoveSimulation.read(root)
	local _, set, tool = MoveSimulation.setOf(player)
	local aim = if set and tool and tool.Ranged then set.Aim else nil
	if aim and set and set.AimWalk and humanoid.FloorMaterial == Enum.Material.Air then
		aim = set.AimWalk -- `Aim` memuat kaki; saat terangkat hanya badan atas yang membidik
	end
	-- Mengalah selama gerak berjalan; sejak AimAt sisa klipnya (kembali santai) ditimpa pose bidik.
	local resuming = state ~= nil and state.Move.AimAt ~= nil and state.Time >= state.Move.AimAt
	local showing = if locked and (not state or resuming) then aim else nil
	for _, asset in AIM_CLIPS do
		if asset ~= showing then
			stopClip(animator, asset, if state then SHOT_FADE else nil)
		end
	end
	if showing then
		-- Di atas klip menyerang (Action3), supaya pudarnya klip itu tidak menarik pistol turun.
		clip(animator, showing, Enum.AnimationPriority.Action4, 1)
	end

	local wanted, speed = "", 1
	local attacking = state ~= nil and MoveSimulation.legsFree(state) -- sebelum itu kakinya terkunci di klip serangan
	-- Membidik dengan senjata api: langkah kecilnya milik AttackStepSimulation.
	local walking = not DashSkillSimulation.isActive(root) and not MoveSimulation.isAiming(player, humanoid)
	if walking and (attacking or (locked and not state)) then
		wanted, speed = legsOf(root, humanoid, attacking, if set then set.Legs else nil)
	end
	local current = (humanoid:GetAttribute("AimLegs") or "") :: string
	if current ~= wanted then
		if current ~= "" then
			stopClip(animator, current)
		end
		humanoid:SetAttribute("AimLegs", wanted)
	end
	if wanted ~= "" then
		local steady = wanted == Legs.Shuffle
		clip(animator, wanted, if steady then Enum.AnimationPriority.Action4 else Enum.AnimationPriority.Action2, speed)
	end
end

local function step(player: Player)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local context = player:FindFirstChild(AimSimulation.Name)
	local action = context and context:FindFirstChild(AimSimulation.ActionName)
	if not character or not humanoid or not root or not root:IsA("BasePart") or not action then
		return
	end
	local locked = (action :: InputAction):GetState() == true
		and AimSimulation.canLock(player, character, root, humanoid)
	if AimSimulation.isLocked(humanoid) ~= locked then
		humanoid:SetAttribute("AimLocked", locked)
	end
	updateClips(player, root, humanoid, locked)
end

local initialized = false

-- Panggil sekali di server dan sekali di klien.
function AimSimulation.initialize()
	if initialized then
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
	end, Enum.StepFrequency.Hz60, STEP_PRIORITY)
end

return AimSimulation
