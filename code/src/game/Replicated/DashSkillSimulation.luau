--!strict
-- Gerak Active Skill tipe dash (tahan -> lepas -> melesat -> membungkuk), BERSAMA (Server Authority): server & klien
-- menjalankan hitungan yang sama lewat RunService:BindToSimulation, jadi dash terasa instan dan tidak ditarik balik.
-- Damage, suara, dan efek TIDAK di sini: dibaca dari Attribute oleh ToolSkillService & ToolSkillController.
-- Kontrak (dibuat server, ToolSkillService):
--   Player > InputContext "ToolSkill" > InputAction "UseSkill".
--   HumanoidRootPart > LinearVelocity "ToolSkill" (Plane) + Attribute, hanya ditulis DI DALAM simulasi:
--     SkillId (nama skill yang berjalan), SkillPhase ("" | "Charge" | "Dash"; membungkuk ikut "Dash"),
--     SkillStartAt (time() awal phase), SkillReadyAt (cooldown selesai), SkillDirection, SkillHeld, SkillReleased.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local BodyTurn = require(script.Parent.BodyTurn)
local EquippedTool = require(script.Parent.EquippedTool)
local NoCooldown = require(script.Parent.NoCooldown)
local FlySimulation = require(script.Parent.FlySimulation)
local ShipSimulation = require(script.Parent.ShipSimulation)

local ToolSkillsConfig = Config.ToolSkills

local STEP_PRIORITY = 2500 -- setelah simulasi kapal & renang (bawaan 2000)
local EASE = 1.3 -- dash melesat di awal lalu melambat; sama dengan `travel` animasi di Blender
local CLIP_DRIFT = 0.06 -- selisih waktu klip (dtk) yang masih dibiarkan

local DashSkillSimulation = {}

DashSkillSimulation.Name = "ToolSkill" -- nama InputContext & LinearVelocity
DashSkillSimulation.ActionName = "UseSkill"
DashSkillSimulation.DashGroup = "Dashing" -- CollisionGroup selama melesat: menembus musuh, tetap tertahan dinding

local initialized = false
local animations: { [string]: Animation } = {}

-- Jarak yang sudah ditempuh `elapsed` detik setelah dilepas.
function DashSkillSimulation.travel(skill: any, elapsed: number): number
	local ratio = math.clamp((elapsed - skill.DashDelay) / skill.DashTime, 0, 1)
	return skill.Distance * (1 - (1 - ratio) ^ EASE)
end

-- Lama phase "Dash" sampai pemain bisa bergerak lagi.
function DashSkillSimulation.dashDuration(skill: any): number
	return skill.DashDelay + skill.DashTime + skill.Recovery
end

-- Sedang menahan, melesat, atau membungkuk.
function DashSkillSimulation.isActive(root: BasePart): boolean
	return (root:GetAttribute("SkillPhase") or "") ~= ""
end

-- Sedang melesat: badan terkunci ke arah dash.
function DashSkillSimulation.isDashing(root: BasePart): boolean
	return root:GetAttribute("SkillPhase") == "Dash"
end

-- Objek Animation skill ini (dipakai bersama; klien memuatnya lebih dulu).
function DashSkillSimulation.animationOf(skill: any): Animation
	local animation = animations[skill.Animation]
	if not animation then
		animation = Instance.new("Animation")
		animation.AnimationId = skill.Animation
		animations[skill.Animation] = animation
	end
	return animation
end

local function trackOf(humanoid: Humanoid, skill: any): AnimationTrack?
	local animator = humanoid:FindFirstChildOfClass("Animator")
	return if animator then animator:GetTrackByAnimationId(skill.Animation) else nil
end

-- Samakan klip dengan waktu simulasi (juga setelah rollback). `frozen` = pose tahan.
local function playClip(humanoid: Humanoid, skill: any, position: number, frozen: boolean)
	local track = trackOf(humanoid, skill)
	if not track then
		local animator = humanoid:FindFirstChildOfClass("Animator")
		if not animator then
			return
		end
		track = animator:LoadAnimation(DashSkillSimulation.animationOf(skill))
	end
	local clip = track :: AnimationTrack
	if not clip.IsPlaying then
		clip:Play(skill.Clip.FadeIn)
		clip.TimePosition = position
	elseif math.abs(clip.TimePosition - position) > CLIP_DRIFT then
		clip.TimePosition = position
	end
	local speed = if frozen then 0 else 1
	if clip.Speed ~= speed then
		clip:AdjustSpeed(speed)
	end
end

local function setGroup(character: Model, from: string, to: string)
	for _, child in character:GetChildren() do
		if child:IsA("BasePart") and child.CollisionGroup == from then
			child.CollisionGroup = to
		end
	end
end

-- Dipakai juga oleh MoveSimulation: selama jurus berpindah, badan menembus musuh.
function DashSkillSimulation.passEnemies(character: Model, on: boolean)
	if on then
		setGroup(character, "Default", DashSkillSimulation.DashGroup)
	else
		setGroup(character, DashSkillSimulation.DashGroup, "Default")
	end
end

local function canUse(player: Player, character: Model, root: BasePart, humanoid: Humanoid): boolean
	return humanoid.Health > 0
		and not humanoid.Sit
		and humanoid:GetState() ~= Enum.HumanoidStateType.Climbing
		and player:GetAttribute("LifeState") == nil
		and player:GetAttribute("Carrying") == nil
		and root:GetAttribute("SurfaceSwim") ~= true
		and not FlySimulation.isFlying(character)
end

local function finish(character: Model, root: BasePart, humanoid: Humanoid, force: LinearVelocity)
	local skill = ToolSkillsConfig[root:GetAttribute("SkillId") :: string]
	root:SetAttribute("SkillPhase", "")
	force.Enabled = false
	-- AutoRotate dikembalikan PlayerModule sendiri di langkah berikutnya (sesuai RotationType).
	setGroup(character, DashSkillSimulation.DashGroup, "Default")
	local track = if skill then trackOf(humanoid, skill) else nil
	if track and track.IsPlaying then
		track:Stop(skill.Clip.FadeOut)
	end
end

-- Puing & tanjakan melontarkan badan yang melesat; batasi kecepatan naiknya.
local function limitRise(root: BasePart, limit: number)
	local velocity = root.AssemblyLinearVelocity
	if velocity.Y > limit then
		root.AssemblyLinearVelocity = Vector3.new(velocity.X, limit, velocity.Z)
	end
end

-- Arah datar kamera pemain; arah badan bila belum ada datanya.
local function aimOf(player: Player, root: BasePart): Vector3
	local facing = Flat.unit(root.CFrame.LookVector)
	local camera = player:GetCameraState()
	return if camera and camera.CFrame then Flat.unit(camera.CFrame.LookVector, facing) else facing
end

local function step(player: Player, dt: number)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local force = root and root:FindFirstChild(DashSkillSimulation.Name)
	local context = player:FindFirstChild(DashSkillSimulation.Name)
	local action = context and context:FindFirstChild(DashSkillSimulation.ActionName)
	if
		not character
		or not humanoid
		or not root
		or not root:IsA("BasePart")
		or not force
		or not force:IsA("LinearVelocity")
		or not action
	then
		return
	end

	local now = time()
	local held = (action :: InputAction):GetState() == true
	local pressed = held and root:GetAttribute("SkillHeld") ~= true
	root:SetAttribute("SkillHeld", held)

	local phase = root:GetAttribute("SkillPhase") :: string
	local skillId, skill = EquippedTool.skill(player)
	if phase == "" then
		if NoCooldown.isOn(player) then
			root:SetAttribute("SkillReadyAt", 0)
		end
		local ready = now >= (root:GetAttribute("SkillReadyAt") :: number)
		local grounded = humanoid.FloorMaterial ~= Enum.Material.Air
		if not (pressed and skill and ready and grounded and canUse(player, character, root, humanoid)) then
			return
		end
		phase = "Charge"
		root:SetAttribute("SkillId", skillId)
		root:SetAttribute("SkillPhase", phase)
		root:SetAttribute("SkillStartAt", now)
		root:SetAttribute("SkillReleased", false)
	elseif not skill or skillId ~= root:GetAttribute("SkillId") or not canUse(player, character, root, humanoid) then
		finish(character, root, humanoid, force)
		return
	end

	local elapsed = now - (root:GetAttribute("SkillStartAt") :: number)
	humanoid.Jump = false
	local speed = 0

	if phase == "Charge" then
		local released = root:GetAttribute("SkillReleased") == true or not held
		root:SetAttribute("SkillReleased", released)
		local facing = Flat.unit(root.CFrame.LookVector)
		local aim = aimOf(player, root)
		if released and elapsed >= skill.ChargeTime then
			phase, elapsed = "Dash", 0
			root:SetAttribute("SkillPhase", phase)
			root:SetAttribute("SkillStartAt", now)
			root:SetAttribute("SkillReadyAt", now + skill.Cooldown)
			root:SetAttribute("SkillDirection", aim)
			setGroup(character, "Default", DashSkillSimulation.DashGroup)
		else
			BodyTurn.face(player, humanoid, root, Flat.unit(facing:Lerp(aim, math.min(skill.TurnSpeed * dt, 1)), aim))
			local position = math.min(skill.Clip.Start + elapsed, skill.Clip.Charged)
			playClip(humanoid, skill, position, position >= skill.Clip.Charged)
		end
	end

	local direction = root:GetAttribute("SkillDirection") :: Vector3
	if phase == "Dash" then
		if elapsed >= DashSkillSimulation.dashDuration(skill) then
			finish(character, root, humanoid, force)
			return
		end
		playClip(humanoid, skill, skill.Clip.Charged + elapsed, false)
		speed = (DashSkillSimulation.travel(skill, elapsed + dt) - DashSkillSimulation.travel(skill, elapsed)) / dt
		local landed = elapsed >= skill.DashDelay + skill.DashTime
		local facing = if landed then BodyTurn.toward(root, aimOf(player, root), dt) else direction
		BodyTurn.face(player, humanoid, root, facing)
		limitRise(root, if landed then 0 else skill.MaxRise)
		if landed then
			setGroup(character, DashSkillSimulation.DashGroup, "Default")
		end
	end

	-- Dek kapal punya constraint sendiri saat pemain terangkat dari lantai; selama skill, dash yang berkuasa.
	local carry = root:FindFirstChild(ShipSimulation.DeckCarryName)
	if carry and carry:IsA("LinearVelocity") then
		carry.Enabled = false
	end
	-- Ditambah kecepatan dek (juga saat terangkat sedikit), supaya tidak tertinggal kapal yang sedang melaju.
	local velocity = ShipSimulation.deckVelocity(root) + direction * speed
	force.PlaneVelocity = Vector2.new(velocity.X, velocity.Z)
	force.Enabled = true
end

-- Panggil sekali di server dan sekali di klien.
function DashSkillSimulation.initialize()
	if initialized then
		return
	end
	initialized = true
	RunService:BindToSimulation(function(dt)
		if RunService:IsServer() then
			for _, player in Players:GetPlayers() do
				step(player, dt)
			end
		else
			step(Players.LocalPlayer, dt)
		end
	end, Enum.StepFrequency.Hz60, STEP_PRIORITY)
end

return DashSkillSimulation
