--!strict
-- Gerak tool berbasis data (ayunan berantai, skill, tahan, tekan lagi), BERSAMA (Server Authority). Data: Config.Moves.
-- Slash Dash milik Cutlass tetap memakai DashSkillSimulation.
-- Damage, suara, dan efek TIDAK di sini: dibaca dari Attribute oleh MoveHitService & MoveEffectController.
-- Kontrak (dibuat server, MoveHitService):
--   Player > InputContext "ToolMove" > InputAction "Attack" (Bool), "Aim" (Direction3D; klien mengisi arah bidik).
--   Tombol skill memakai aksi "UseSkill" milik DashSkillSimulation.
--   HumanoidRootPart > LinearVelocity "ToolMove" (Plane). Humanoid > Attribute, hanya ditulis DI DALAM simulasi:
--     MoveSet, MoveId ("" = tidak ada), MoveStartAt (time()), MoveSerial (naik tiap gerak baru), MoveDirection (datar),
--     MoveAim (arah bidik penuh), MoveScale (0..1 lama menahan), MoveHolding, MoveTier, MoveSlot, MoveCombo,
--     MoveExtra (dtk yang dipakai mengulang Loop), MoveHalt (perpindahan dihentikan server), MoveIdle (animasi memegang),
--     MoveComboUntil, MoveQueuedAt, MoveAttackHeld, MoveSkillHeld, MoveRecast,
--     MoveSpent<slot> & MoveReady<slot> (stack skill terpakai & kapan satu kembali), per slot Hotbar.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local MoveTypes = require(ReplicatedStorage.Shared.Config.Moves)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local BodyTurn = require(script.Parent.BodyTurn)
local DashSkillSimulation = require(script.Parent.DashSkillSimulation)
local EquippedTool = require(script.Parent.EquippedTool)
local FlySimulation = require(script.Parent.FlySimulation)
local FreeResources = require(script.Parent.FreeResources)
local NoCooldown = require(script.Parent.NoCooldown)
local ShipSimulation = require(script.Parent.ShipSimulation)

local STEP_PRIORITY = 2510 -- tepat setelah DashSkillSimulation
local CLIP_DRIFT = 0.06 -- selisih waktu klip (dtk) yang masih dibiarkan
local INPUT_BUFFER = 0.3 -- tombol yang ditekan lebih awal diingat selama ini (dtk)
local DEFAULT_FADE_IN = 0.06
local WALK_CLIP_SPEED = 16 -- studs/dtk yang digambar klip jalan (assets/animations/source/gait.py)
local SPRINT_CLIP_SPEED = 26 -- studs/dtk yang digambar klip lari (gait.py)
local SPRINT_FROM = 0.5 -- SprintBlend sejak klip lari dipakai
local WALK_MIN = 1 -- studs/dtk; di bawah ini dianggap diam
local BACKWARD = -0.5 -- arah gerak terhadap arah badan; di bawah ini klip jalan diputar mundur
local SPEED_STEP = 0.02 -- perubahan kecepatan klip yang diabaikan
local DEFAULT_FADE_OUT = 0.2
local AIM_MIN, AIM_MAX = 0.5, 1.5 -- panjang vektor bidik yang masih masuk akal

local MoveSimulation = {}

MoveSimulation.Name = "ToolMove"
MoveSimulation.AttackName = "Attack"
MoveSimulation.AimName = "Aim"

export type State = {
	Set: string,
	Id: string,
	Move: MoveTypes.Move,
	Time: number, -- detik di dalam klip
	Speed: number, -- pengali kecepatan klip (AttackSpeed untuk serangan biasa, 1 untuk skill)
	Serial: number,
	Scale: number,
	Tier: number,
	Slot: number,
	Direction: Vector3,
	Aim: Vector3,
	Holding: boolean,
	IsSkill: boolean,
}

-- Nilai awal semua Attribute (server menulisnya saat karakter muncul supaya tipenya tetap).
function MoveSimulation.defaults(): { [string]: any }
	local list: { [string]: any } = {
		MoveSet = "",
		MoveId = "",
		MoveStartAt = 0,
		MoveSerial = 0,
		MoveDirection = Vector3.zero,
		MoveAim = Vector3.zero,
		MoveScale = 1,
		MoveExtra = 0,
		MoveHalt = false,
		MoveIdle = "",
		MoveHolding = false,
		MoveTier = 1,
		MoveSlot = 1,
		MoveCombo = 0,
		MoveComboUntil = 0,
		MoveQueuedAt = 0,
		MoveAttackHeld = false,
		MoveSkillHeld = false,
		MoveRecast = false,
	}
	for slot = 1, Config.Tools.HotbarSlots do
		list[`MoveSpent{slot}`] = 0
		list[`MoveReady{slot}`] = 0
	end
	return list
end

-- Tempat Attribute: Humanoid (selalu ikut diprediksi). Bukan HumanoidRootPart: total Attribute satu objek dibatasi
-- 1024 byte, dan HumanoidRootPart sudah hampir penuh oleh kapal, renang, dan Slash Dash.
function MoveSimulation.host(root: BasePart): Instance
	local character = root.Parent
	return character and character:FindFirstChildOfClass("Humanoid") or root
end

local function get(root: BasePart, name: string): any
	return MoveSimulation.host(root):GetAttribute(name)
end

local function put(root: BasePart, name: string, value: any)
	MoveSimulation.host(root):SetAttribute(name, value)
end

local function number(root: BasePart, name: string): number
	return (get(root, name) or 0) :: number
end

-- Arah jalan saat menyerang: bagian yang menjauhi arah serangan dikali BackScale.
function MoveSimulation.attackHeading(moving: Vector3, direction: Vector3): Vector3
	local ahead = moving:Dot(direction)
	return if ahead < 0 then moving - direction * ahead * (1 - Config.Combat.AttackWalk.BackScale) else moving
end

-- Kuda-kuda klip serangan ditahan sampai saat ini (hanya langkah kecil, AttackStepSimulation); sesudahnya boleh berjalan lagi.
function MoveSimulation.legsFree(state: State): boolean
	local move = state.Move
	local freeAt = move.LegsFreeAt or move.CancelAt + Config.Combat.AttackWalk.LegsDelay
	return move.Walk and not state.Holding and state.Time >= freeAt
end

function MoveSimulation.isActive(root: BasePart): boolean
	return (get(root, "MoveId") or "") ~= ""
end

-- Gerakan apa pun sedang berjalan (termasuk Slash Dash): tidak boleh menyerang / memakai benda.
function MoveSimulation.busy(root: BasePart): boolean
	return MoveSimulation.isActive(root) or DashSkillSimulation.isActive(root)
end

-- Sedang membidik dengan senjata api (AimLocked ditulis AimSimulation): jalan pelan dengan langkah kecil, tanpa klip jalan.
function MoveSimulation.isAiming(player: Player, humanoid: Humanoid): boolean
	local tool = EquippedTool.info(player)
	return tool ~= nil and tool.Ranged ~= nil and humanoid:GetAttribute("AimLocked") == true
end

-- Badan terkunci ke arah serangannya (skill yang melesat, Slash Dash). AimController berhenti mengikuti kamera selama ini.
function MoveSimulation.isCommitted(root: BasePart): boolean
	local state = MoveSimulation.read(root)
	if state then
		return not state.Move.Walk and state.Time >= state.Move.LockAt
	end
	return DashSkillSimulation.isDashing(root)
end

-- (nama set, set) tool yang dipegang.
function MoveSimulation.setOf(player: Player): (string?, MoveTypes.MoveSet?, any?)
	local tool = EquippedTool.info(player)
	local name = if tool then tool.Moves else nil
	if not name then
		return nil, nil, tool
	end
	return name, (Config.Moves :: any)[name], tool
end

function MoveSimulation.stacks(skill: MoveTypes.Skill, tier: number): number
	return if skill.Stacks then skill.Stacks[tier] or 1 else 1
end

-- (stack siap, sisa detik sampai satu stack kembali) untuk HUD.
function MoveSimulation.charge(root: BasePart, skill: MoveTypes.Skill, slot: number, tier: number): (number, number)
	local spent = number(root, `MoveSpent{slot}`)
	local ready = math.max(MoveSimulation.stacks(skill, tier) - spent, 0)
	return ready, if spent > 0 then math.max(number(root, `MoveReady{slot}`) - time(), 0) else 0
end

-- Dari simulasi, atau dari server di luar simulasi (PostSimulation): isi penuh lagi skill di slot ini.
function MoveSimulation.refill(root: BasePart, slot: number)
	put(root, `MoveSpent{slot}`, 0)
end

-- Server, di luar simulasi: hentikan perpindahan gerak yang sedang berjalan (terjangan kena musuh pertama).
function MoveSimulation.halt(root: BasePart)
	put(root, "MoveHalt", true)
end

-- Bagian klip yang dilompati karena tombol dilepas sebelum penuh.
local function skipped(move: MoveTypes.Move, scale: number): (number, number)
	for _, motion in move.Motion do
		if motion.Scaled then
			local full = motion.To - motion.From
			return motion.From + full * scale, full * (1 - scale)
		end
	end
	return math.huge, 0
end

local function clipTime(move: MoveTypes.Move, elapsed: number, scale: number): number
	local cut, skip = skipped(move, scale)
	return if elapsed > cut then elapsed + skip else elapsed
end

local function attackSpeedOf(setName: string, isSkill: boolean): number
	if isSkill then
		return 1
	end
	local globalSpeed = Config.Combat.AttackSpeed or 1
	local perWeapon = Config.Combat.AttackSpeedByWeapon[setName] or 1
	return math.max(globalSpeed * perWeapon, 0.1)
end

-- Keadaan sekarang; nil bila tidak ada gerak yang berjalan. Dipakai damage & efek.
function MoveSimulation.read(root: BasePart): State?
	local id = (get(root, "MoveId") or "") :: string
	if id == "" then
		return nil
	end
	local setName = get(root, "MoveSet") :: string
	local set = (Config.Moves :: any)[setName] :: MoveTypes.MoveSet?
	local move = if set then set.Moves[id] else nil
	if not set or not move then
		return nil
	end
	local isSkill = table.find(set.Combo, id) == nil
	local speedScale = attackSpeedOf(setName, isSkill)
	local holding = get(root, "MoveHolding") == true
	local scale = number(root, "MoveScale")
	local elapsed = (time() - number(root, "MoveStartAt") - number(root, "MoveExtra")) * speedScale
	return {
		Set = setName,
		Id = id,
		Move = move,
		Time = if holding and move.Hold then math.min(elapsed, move.Hold.At) else clipTime(move, elapsed, scale),
		Speed = speedScale,
		Serial = number(root, "MoveSerial"),
		Scale = scale,
		Tier = number(root, "MoveTier"),
		Slot = number(root, "MoveSlot"),
		Direction = get(root, "MoveDirection") :: Vector3,
		Aim = get(root, "MoveAim") :: Vector3,
		Holding = holding,
		IsSkill = isSkill,
	}
end

-- ===== Klip =====

local animations: { [string]: Animation } = {}

function MoveSimulation.animationOf(asset: string): Animation
	local animation = animations[asset]
	if not animation then
		animation = Instance.new("Animation")
		animation.AnimationId = asset
		animations[asset] = animation
	end
	return animation
end

local function playClip(humanoid: Humanoid, move: MoveTypes.Move, position: number, frozen: boolean, speedScale: number)
	local animator = humanoid:FindFirstChildOfClass("Animator")
	if not animator or move.Animation == "" then
		return
	end
	local track = animator:GetTrackByAnimationId(move.Animation)
		or animator:LoadAnimation(MoveSimulation.animationOf(move.Animation))
	if not track.IsPlaying then
		track.Priority = Enum.AnimationPriority.Action3
		track:Play(move.FadeIn or DEFAULT_FADE_IN)
		track.TimePosition = position
	elseif math.abs(track.TimePosition - position) > CLIP_DRIFT then
		track.TimePosition = position
	end
	local speed = if frozen then 0 else speedScale
	if math.abs(track.Speed - speed) > SPEED_STEP then
		track:AdjustSpeed(speed)
	end
end

local function stopClip(humanoid: Humanoid, move: MoveTypes.Move, fade: number?)
	local animator = humanoid:FindFirstChildOfClass("Animator")
	local track = if animator and move.Animation ~= "" then animator:GetTrackByAnimationId(move.Animation) else nil
	if track and track.IsPlaying then
		track:Stop(fade or move.FadeOut or DEFAULT_FADE_OUT)
	end
end

-- Arah gerak terhadap arah badan (derajat, 0 = depan, + = kanan).
function MoveSimulation.moveAngle(root: BasePart, humanoid: Humanoid): number
	local offset = root.CFrame:VectorToObjectSpace(humanoid.MoveDirection)
	return math.deg(math.atan2(offset.X, -offset.Z))
end

-- Melangkah ke samping: kakinya diurus AimSimulation (Shuffle), bukan Stride.
function MoveSimulation.isSideways(root: BasePart, humanoid: Humanoid): boolean
	local side = math.abs(MoveSimulation.moveAngle(root, humanoid))
	return side >= Config.Aim.Legs.SideFrom and side <= 180 - Config.Aim.Legs.SideFrom
end

-- Animasi memegang yang cocok dengan keadaan badan: diam, melangkah (kecepatan klip ikut badan), atau hanya lengan
-- (melompat, berenang, duduk). Arah jalan dari MoveDirection, supaya kecepatan kapal tidak ikut terhitung.
local function stanceOf(
	player: Player,
	set: { Idle: string?, Walk: string?, Sprint: string?, Air: string? },
	character: Model,
	root: BasePart,
	humanoid: Humanoid
): (string, number)
	local idle = set.Idle or ""
	local state = humanoid:GetState()
	if
		humanoid.Health <= 0
		or player:GetAttribute("LifeState") ~= nil
		or player:GetAttribute("Carrying") ~= nil
		or state == Enum.HumanoidStateType.Climbing
	then
		return "", 1
	end
	if
		humanoid.Sit
		or root:GetAttribute("SurfaceSwim") == true
		or humanoid.FloorMaterial == Enum.Material.Air
		or FlySimulation.isFlying(character)
	then
		return set.Air or idle, 1
	end
	local direction = humanoid.MoveDirection
	local speed = direction.Magnitude * humanoid.WalkSpeed
	if set.Walk and speed > WALK_MIN and not MoveSimulation.isAiming(player, humanoid) then
		local back = direction:Dot(root.CFrame.LookVector) < BACKWARD * direction.Magnitude
		if set.Sprint and not back and (humanoid:GetAttribute("SprintBlend") or 0) :: number >= SPRINT_FROM then
			return set.Sprint, speed / SPRINT_CLIP_SPEED
		end
		return set.Walk, speed / WALK_CLIP_SPEED * (if back then -1 else 1)
	end
	return idle, 1
end

-- Ganti klip saat tool atau keadaan badan berganti.
local function updateIdle(root: BasePart, humanoid: Humanoid, wanted: string, speed: number)
	local animator = humanoid:FindFirstChildOfClass("Animator")
	if not animator then
		return
	end
	local current = get(root, "MoveIdle")
	local phase = 0 -- jalan <-> lari menyambung di langkah yang sama, supaya kaki tidak tersandung
	if current ~= wanted then
		if current and current ~= "" then
			local old = animator:GetTrackByAnimationId(current)
			if old then
				phase = if old.Length > 0 then old.TimePosition / old.Length % 1 else 0
				old:Stop(DEFAULT_FADE_OUT)
			end
		end
		put(root, "MoveIdle", wanted)
	end
	if wanted == "" then
		return
	end
	local track = animator:GetTrackByAnimationId(wanted) or animator:LoadAnimation(MoveSimulation.animationOf(wanted))
	if not track.IsPlaying then
		track.Priority = Enum.AnimationPriority.Action
		track.Looped = true
		track:Play(DEFAULT_FADE_OUT)
		track.TimePosition = phase * track.Length
	end
	if math.abs(track.Speed - speed) > SPEED_STEP then
		track:AdjustSpeed(speed)
	end
end

-- Sesudah pukulannya selesai (legsFree) dan pemain masih berjalan: kaki melangkah lagi, badan atas menyelesaikan klip.
local function updateStride(humanoid: Humanoid, set: MoveTypes.MoveSet, on: boolean, speed: number)
	local animator = humanoid:FindFirstChildOfClass("Animator")
	if not animator or not set.Stride then
		return
	end
	local track = animator:GetTrackByAnimationId(set.Stride)
	if not on then
		if track and track.IsPlaying then
			track:Stop(DEFAULT_FADE_OUT)
		end
		return
	end
	track = track or animator:LoadAnimation(MoveSimulation.animationOf(set.Stride))
	if not track.IsPlaying then
		track.Priority = Enum.AnimationPriority.Action4
		track.Looped = true
		track:Play(DEFAULT_FADE_IN)
	end
	if math.abs(track.Speed - speed) > SPEED_STEP then
		track:AdjustSpeed(speed)
	end
end

-- ===== Gerak =====

local function canAct(player: Player, character: Model, root: BasePart, humanoid: Humanoid): boolean
	return humanoid.Health > 0
		and not humanoid.Sit
		and humanoid:GetState() ~= Enum.HumanoidStateType.Climbing
		and player:GetAttribute("LifeState") == nil
		and player:GetAttribute("Carrying") == nil
		and root:GetAttribute("SurfaceSwim") ~= true
		and not DashSkillSimulation.isActive(root)
		and not FlySimulation.isFlying(character)
end

-- Arah bidik penuh dari klien (divalidasi); arah kamera bila belum ada.
local function aimOf(player: Player, root: BasePart, context: Instance): Vector3
	local action = context:FindFirstChild(MoveSimulation.AimName)
	local value = if action and action:IsA("InputAction") then action:GetState() else nil
	if typeof(value) == "Vector3" then
		local magnitude = value.Magnitude
		if magnitude == magnitude and magnitude >= AIM_MIN and magnitude <= AIM_MAX then
			return value.Unit
		end
	end
	local camera = player:GetCameraState()
	return if camera and camera.CFrame then camera.CFrame.LookVector else root.CFrame.LookVector
end

-- Detik klip sejak perpindahan & semua hantamannya selesai: badan boleh berputar balik ke arah kamera.
local function strikeEnd(move: MoveTypes.Move): number
	local last = move.LockAt
	for _, motion in move.Motion do
		last = math.max(last, motion.To)
	end
	for _, hit in move.Hits do
		last = math.max(last, hit.To)
	end
	return last
end

-- Bagian jarak yang sudah ditempuh (0..1) pada detik klip `at`.
local function progress(motion: MoveTypes.Motion, at: number): number
	local ratio = math.clamp((at - motion.From) / (motion.To - motion.From), 0, 1)
	return 1 - (1 - ratio) ^ (motion.Ease or 1)
end

local function begin(root: BasePart, id: string, now: number)
	put(root, "MoveId", id)
	put(root, "MoveStartAt", now)
	put(root, "MoveSerial", number(root, "MoveSerial") + 1)
	put(root, "MoveScale", 1)
	put(root, "MoveExtra", 0)
	put(root, "MoveHalt", false)
	put(root, "MoveHolding", false)
	put(root, "MoveQueuedAt", 0)
	put(root, "MoveRecast", false)
end

local function finish(root: BasePart, humanoid: Humanoid, force: LinearVelocity, move: MoveTypes.Move?)
	put(root, "MoveId", "")
	DashSkillSimulation.passEnemies(root.Parent :: Model, false)
	put(root, "MoveHolding", false)
	force.Enabled = false
	-- AutoRotate dikembalikan PlayerModule sendiri di langkah berikutnya (sesuai RotationType).
	if move then
		stopClip(humanoid, move)
	end
end

function MoveSimulation.hasAmmo(player: Player, tool: any): boolean
	local ranged = tool.Ranged
	return not ranged or FreeResources.inBag(player, ranged.Ammo) >= ranged.AmmoPerShot
end

-- Gerak skill yang bisa dimulai sekarang; nil bila tidak boleh.
local function skillMove(
	player: Player,
	root: BasePart,
	set: MoveTypes.MoveSet,
	tool: any,
	slot: number,
	grounded: boolean
): string?
	local skill = set.Skill
	if not skill then
		return nil
	end
	if number(root, `MoveSpent{slot}`) >= MoveSimulation.stacks(skill, tool.Tier) then
		return nil
	end
	if not skill.FreeAmmo and not MoveSimulation.hasAmmo(player, tool) then
		return nil
	end
	if grounded then
		return skill.Move
	end
	return if skill.AirMove and tool.Tier >= (skill.AirMinTier or 1) then skill.AirMove else nil
end

local function spend(root: BasePart, skill: MoveTypes.Skill, slot: number, now: number)
	local spent = number(root, `MoveSpent{slot}`)
	if spent == 0 then
		put(root, `MoveReady{slot}`, now + skill.Cooldown)
	end
	put(root, `MoveSpent{slot}`, spent + 1)
end

local function recover(root: BasePart, skill: MoveTypes.Skill, slot: number, now: number)
	local spent = number(root, `MoveSpent{slot}`)
	local ready = number(root, `MoveReady{slot}`)
	if spent > 0 and now >= ready then
		put(root, `MoveSpent{slot}`, spent - 1)
		put(root, `MoveReady{slot}`, ready + skill.Cooldown)
	end
end

local function step(player: Player, dt: number)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local force = root and root:FindFirstChild(MoveSimulation.Name)
	local context = player:FindFirstChild(MoveSimulation.Name)
	local attack = context and context:FindFirstChild(MoveSimulation.AttackName)
	local skillContext = player:FindFirstChild(DashSkillSimulation.Name)
	local useSkill = skillContext and skillContext:FindFirstChild(DashSkillSimulation.ActionName)
	if
		not character
		or not humanoid
		or not root
		or not root:IsA("BasePart")
		or not force
		or not force:IsA("LinearVelocity")
		or not context
		or not attack
		or not useSkill
	then
		return
	end

	local now = time()
	local attackHeld = (attack :: InputAction):GetState() == true
	local skillHeld = (useSkill :: InputAction):GetState() == true
	local attackPressed = attackHeld and get(root, "MoveAttackHeld") ~= true
	local skillPressed = skillHeld and get(root, "MoveSkillHeld") ~= true
	put(root, "MoveAttackHeld", attackHeld)
	put(root, "MoveSkillHeld", skillHeld)

	local setName, set, tool = MoveSimulation.setOf(player)
	local slot = EquippedTool.cooldownSlot(player)
	if set then
		if NoCooldown.isOn(player) then
			MoveSimulation.refill(root, slot)
		elseif set.Skill then
			recover(root, set.Skill, slot, now)
		end
	end

	local stance, stanceSpeed = stanceOf(player, set or Config.Movement.Bare, character, root, humanoid)
	updateIdle(root, humanoid, stance, stanceSpeed)

	local state = MoveSimulation.read(root)
	if state and (state.Set ~= setName or not canAct(player, character, root, humanoid)) then
		updateStride(humanoid, (Config.Moves :: any)[state.Set], false, 1)
		finish(root, humanoid, force, state.Move)
		return
	end
	if not set or not setName or not tool then
		return
	end
	local striding = state ~= nil
		and MoveSimulation.legsFree(state)
		and stance == set.Walk
		and not MoveSimulation.isSideways(root, humanoid)
	updateStride(humanoid, set, striding, stanceSpeed)

	if attackPressed then
		put(root, "MoveQueuedAt", now)
	end
	local queuedAt = number(root, "MoveQueuedAt")
	local attackQueued = queuedAt > 0 and now - queuedAt <= INPUT_BUFFER

	-- Tekan lagi (Mastery / terjangan kedua) diingat sampai jendelanya terbuka.
	local recast = if state then state.Move.Recast else nil
	if state and recast and skillPressed and state.Time <= recast.To and state.Tier >= (recast.MinTier or 1) then
		put(root, "MoveRecast", true)
	end

	-- Gerak berikutnya.
	local nextId: string? = nil
	local grounded = humanoid.FloorMaterial ~= Enum.Material.Air
	if state and recast and get(root, "MoveRecast") == true and state.Time >= recast.From then
		nextId = recast.Move
	elseif not state or not state.Holding then
		local attackFree = not state or state.Time >= state.Move.CancelAt
		local skillFree = not state or state.Time >= (state.Move.SkillCancelAt or state.Move.CancelAt)
		if (attackFree or skillFree) and canAct(player, character, root, humanoid) then
			local skillId = if skillPressed and skillFree
				then skillMove(player, root, set, tool, slot, grounded)
				else nil
			if skillId and set.Skill then
				nextId = skillId
				spend(root, set.Skill, slot, now)
				put(root, "MoveCombo", 0)
			elseif attackFree and attackQueued and #set.Combo > 0 and MoveSimulation.hasAmmo(player, tool) then
				local index = if now <= number(root, "MoveComboUntil") then number(root, "MoveCombo") else 0
				index = index % #set.Combo + 1
				nextId = set.Combo[index]
				put(root, "MoveCombo", index)
				local comboSpeed = attackSpeedOf(setName, false)
				put(root, "MoveComboUntil", now + set.Moves[nextId :: string].Length / comboSpeed + set.ComboReset)
			end
		end
	end
	if nextId then
		if state and state.Move.Animation ~= set.Moves[nextId].Animation then
			stopClip(humanoid, state.Move, set.Moves[nextId].FadeIn or DEFAULT_FADE_IN)
		end
		begin(root, nextId, now)
		put(root, "MoveSet", setName)
		put(root, "MoveTier", tool.Tier)
		put(root, "MoveSlot", slot)
		local aim = aimOf(player, root, context)
		put(root, "MoveAim", aim)
		put(root, "MoveDirection", Flat.unit(aim, Flat.unit(root.CFrame.LookVector)))
		if set.Moves[nextId].Hold then
			put(root, "MoveHolding", true)
		end
		state = MoveSimulation.read(root)
	end
	if not state then
		return
	end

	local move = state.Move
	local at = state.Time

	-- Menahan: klip berhenti di `At`; dilepas = lanjut dengan kekuatan sesuai lama menahan.
	local hold = move.Hold
	if hold and state.Holding then
		local held = now - number(root, "MoveStartAt") - hold.At
		if held >= hold.Max or (held >= hold.Min and not skillHeld) then
			local ratio = math.clamp((held - hold.Min) / math.max(hold.Max - hold.Min, 1e-3), 0, 1)
			put(root, "MoveScale", hold.MinScale + (1 - hold.MinScale) * ratio)
			put(root, "MoveHolding", false)
			put(root, "MoveStartAt", now - hold.At)
			state = MoveSimulation.read(root) :: State
			at = state.Time
		end
	end
	local loop = move.Loop
	if loop and skillHeld and not state.Holding and at >= loop.To and at < loop.To + dt * 2 then
		local span = loop.To - loop.From
		local extra = number(root, "MoveExtra")
		if extra < span * (loop.MaxLoops - 0.5) then
			put(root, "MoveExtra", extra + span)
			at -= span
		end
	end
	if at >= move.Length then
		finish(root, humanoid, force, move)
		return
	end

	-- Arah: ikut bidikan sampai LockAt.
	local direction = state.Direction
	if at < move.LockAt then
		local aim = aimOf(player, root, context)
		direction = Flat.unit(aim, direction)
		put(root, "MoveAim", aim)
		put(root, "MoveDirection", direction)
	end
	DashSkillSimulation.passEnemies(character, state.IsSkill and #move.Motion > 0)
	-- Pukulan biasa: badan terus mengikuti kamera, hanya arah damage yang terkunci di LockAt.
	local facing = direction
	if not move.Walk and at >= strikeEnd(move) then
		facing = BodyTurn.toward(root, Flat.unit(aimOf(player, root, context), direction), dt)
	end
	BodyTurn.face(player, humanoid, root, facing)
	playClip(humanoid, move, at, state.Holding, state.Speed)

	-- Perpindahan.
	local speed: number? = nil
	for _, motion in move.Motion do
		if at >= motion.From and at < motion.To and not state.Holding then
			local ahead = math.min(at + dt * state.Speed, motion.To)
			local halted = get(root, "MoveHalt") == true
			speed = if halted then 0 else motion.Distance * (progress(motion, ahead) - progress(motion, at)) / dt
			if motion.Rise then
				local span = motion.To - motion.From
				local ratio = (at - motion.From) / span
				local velocity = root.AssemblyLinearVelocity
				root.AssemblyLinearVelocity =
					Vector3.new(velocity.X, 4 * motion.Rise * (1 - 2 * ratio) / span, velocity.Z)
			end
		end
	end
	if speed == nil and MoveSimulation.legsFree(state) then
		force.Enabled = false
		return
	end
	-- Kuda-kuda ditahan, badan tetap digeser pemain lebih pelan. Lewat LinearVelocity, bukan Humanoid.WalkSpeed:
	-- WalkSpeed milik server, jadi mengubahnya di sini membuat prediksi klien meleset.
	local walk = Vector3.zero
	if move.Walk then
		local scale = move.WalkScale or Config.Combat.AttackWalk.Scale
		if tool.Ranged then
			-- Selama membidik, WalkSpeed sudah dipelankan SprintSimulation.
			scale = if MoveSimulation.isAiming(player, humanoid) then 1 else Config.Aim.WalkScale
		end
		walk = MoveSimulation.attackHeading(humanoid.MoveDirection, direction) * humanoid.WalkSpeed * scale
	end
	if speed ~= nil or not move.Walk then
		humanoid.Jump = false
	end
	-- Dek kapal punya constraint sendiri saat pemain terangkat; selama gerak ini, gerak yang berkuasa.
	local carry = root:FindFirstChild(ShipSimulation.DeckCarryName)
	if carry and carry:IsA("LinearVelocity") then
		carry.Enabled = false
	end
	-- Langkah serangan (Motion) mengisi kekurangannya saja, supaya tidak melesat bila pemain memang sedang maju, dan
	-- dilewati bila pemain sedang mundur, supaya badan tidak tersentak ke depan.
	local lunge = speed or 0
	if move.Walk then
		local ahead = walk:Dot(direction)
		local retreating = humanoid.MoveDirection:Dot(direction) * humanoid.WalkSpeed < -WALK_MIN
		lunge = if retreating then 0 else math.max(lunge - ahead, 0)
	end
	local deck = ShipSimulation.deckVelocity(root)
	if speed == nil then
		-- Dari berlari ke langkah serangan melambat sebentar, bukan berhenti mendadak dalam satu langkah simulasi.
		local current = Flat.vector(root.AssemblyLinearVelocity - deck)
		walk = current:Lerp(walk, 1 - math.exp(-Config.Combat.AttackWalk.SlowRate * dt))
	end
	local velocity = deck + walk + direction * lunge
	force.PlaneVelocity = Vector2.new(velocity.X, velocity.Z)
	force.Enabled = true
end

local initialized = false

-- Panggil sekali di server dan sekali di klien.
function MoveSimulation.initialize()
	if initialized then
		return
	end
	initialized = true
	BodyTurn.initialize(MoveSimulation.isCommitted)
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

return MoveSimulation
