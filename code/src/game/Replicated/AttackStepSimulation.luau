--!strict
-- Kaki saat menyerang & membidik senjata api, BERSAMA (Server Authority), untuk semua gerak ber-`Walk` tanpa klip tambahan:
--   1. Kuda-kuda klip ditegakkan & dirapatkan (Stance), supaya lutut tidak menekuk seperti orang jongkok.
--   2. Sambil bergerak, kedua telapak bergantian melangkah pendek searah gerak pemain (Steps), jadi kaki tidak meluncur.
-- Badan atas & senjata tidak disentuh, hanya ikut naik bersama pinggul. Angka: CombatConfig.AttackWalk.
-- Kontrak: Humanoid > Attribute AttackStep (Vector3, setengah panjang langkah di ruang HumanoidRootPart; nol = diam),
--   hanya ditulis di sini. Ketukan langkah dibaca dari time() dan bobotnya dari pudar klip, jadi tidak perlu disimpan.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local EquippedTool = require(script.Parent.EquippedTool)
local LimbIk = require(script.Parent.LimbIk)
local MoveSimulation = require(script.Parent.MoveSimulation)

local Steps = Config.Combat.AttackWalk.Steps
local Stance = Config.Combat.AttackWalk.Stance

local STEP_PRIORITY = 2525 -- setelah klip serangan & kaki dipilih, sebelum tangan (GripSimulation)
local OFF = 0.02 -- selisih langkah (studs) & bobot yang diabaikan
local MOVE_MIN = 0.1

type Legs = { Character: Model, Hips: LimbIk.Joint, Right: LimbIk.Limb, Left: LimbIk.Limb }

local AttackStepSimulation = {}

-- Klip serangan yang kakinya diatur di sini -> setengah jarak kakinya saat diam. Gerak yang melesat (Walk = false) & pose bidik memakai kakinya sendiri.
local STANCED: { [string]: number } = {}
-- Klip yang menggerakkan kaki selama membidik -> setengah jarak kakinya: `Aim` bila memuat seluruh badan, selain itu `Idle`.
local AIMED: { [string]: number } = {}
local IDLES: { [string]: boolean } = {}
for _, set in Config.Moves :: any do
	for _, move in if type(set) == "table" and set.Moves then set.Moves else {} do
		if move.Walk then
			STANCED[move.Animation] = move.Spread or Stance.Spread
		end
	end
	if type(set) == "table" and set.Aim then
		local first = set.Moves[set.Combo[1]]
		if set.AimWalk then
			AIMED[set.Aim] = first.Spread or Stance.Spread
		elseif set.Idle then
			IDLES[set.Idle] = true
		end
	end
end

-- Pose bidik yang hanya lengan: tidak menggerakkan kaki, jadi bukan klip langkah.
local AIM_ARMS: { [string]: boolean } = {}
for _, set in Config.Moves :: any do
	if type(set) == "table" and set.Aim then
		AIM_ARMS[set.AimWalk or set.Aim] = true
	end
end

local cache: { [Player]: Legs } = {} -- hanya simpanan rujukan sendi, bukan keadaan

local function legsOf(owner: Player, character: Model): Legs?
	local legs: Legs? = cache[owner]
	if legs and legs.Character == character then
		return legs
	end
	local function chain(side: string): LimbIk.Limb?
		return LimbIk.chain(
			character,
			{ { `{side}UpperLeg`, `{side}Hip` }, { `{side}LowerLeg`, `{side}Knee` }, { `{side}Foot`, `{side}Ankle` } }
		)
	end
	local hips, right, left = LimbIk.joint(character, "LowerTorso", "Root"), chain("Right"), chain("Left")
	legs = if hips and right and left then { Character = character, Hips = hips, Right = right, Left = left } else nil
	cache[owner] = legs :: any
	return legs
end

-- Letak telapak dalam satu putaran langkah: (-1..1 di sepanjang arah gerak, 0..1 tinggi angkatan).
-- Menapak = mundur rata terhadap badan (diam di tanah); melangkah = maju cepat sambil terangkat.
local function footAt(phase: number): (number, number)
	local ground = Steps.GroundShare
	if phase < ground then
		return 1 - 2 * phase / ground, 0
	end
	local ratio = (phase - ground) / (1 - ground)
	return -math.cos(math.pi * ratio), math.sin(math.pi * ratio)
end

-- (seberapa besar klip serangan sedang menggerakkan kaki 0..1, setengah jarak kakinya). Klip kaki sesudah serangan (Stride) mengambil alih.
-- `idling` = bobot klip Idle yang dihitung (membidik sambil melangkah dengan senjata yang pose bidiknya hanya lengan).
local function attackWeight(animator: Animator, idling: number): (number, number)
	local attack, stride = 0, 0
	local spread, most = Stance.Spread, 0
	for _, track in animator:GetPlayingAnimationTracks() do
		local asset = if track.Animation then track.Animation.AnimationId else ""
		local width = STANCED[asset] or AIMED[asset]
		if width then
			attack += track.WeightCurrent
			if track.WeightCurrent > most then
				spread, most = width, track.WeightCurrent
			end
		elseif IDLES[asset] then
			attack += track.WeightCurrent * idling
		elseif track.Priority == Enum.AnimationPriority.Action4 and not AIM_ARMS[asset] then
			stride += track.WeightCurrent
		end
	end
	return math.min(attack, 1) * (1 - math.min(stride, 1)), spread
end

local function pose(owner: Player, character: Model, humanoid: Humanoid, root: BasePart)
	local reach = humanoid:GetAttribute("AttackStep")
	local animator = humanoid:FindFirstChildOfClass("Animator")
	if typeof(reach) ~= "Vector3" or not animator or animator.EvaluationThrottled then
		return
	end
	local moving = math.min(reach.Magnitude / Steps.Reach.Along, 1)
	local aiming = MoveSimulation.isAiming(owner, humanoid)
	local weight, width = attackWeight(animator, if aiming then moving else 0)
	local legs = legsOf(owner, character)
	if weight < OFF or not legs then
		return
	end
	local clip = LimbIk.forward(CFrame.identity, legs.Hips)
	local shift = legs.Hips.Constraint.Transform.Position -- geseran pinggul dari pose berdiri
	local lunge = shift * Vector3.new(1, 0, 1) * (1 - Stance.KeepLunge)
	local hips = clip - lunge * weight
	local spread = math.lerp(width, Steps.Spread, moving)
	local ground = -humanoid.HipHeight - root.Size.Y / 2
	local beat = time() / Steps.CycleTime

	local tips = { clip * LimbIk.tip(legs.Right), clip * LimbIk.tip(legs.Left) }
	local ankles = {}
	for index, limb in { legs.Right, legs.Left } do
		ankles[index] = (LimbIk.measure(limb, tips[index], hips)).Z
	end
	local half = math.clamp((ankles[1] - ankles[2]) / 2, -spread, spread)
	local rise = math.max(-shift.Y, 0) * (1 - Stance.KeepCrouch)
	local feet = {}
	for index, limb in { legs.Right, legs.Left } do
		-- Pergelangan dipusatkan di bawah badan, jarak depan-belakangnya dibatasi, dan telapak tidak masuk ke lantai.
		local depth = if index == 1 then half else -half
		local sink = math.max(ground + (limb[3].Constraint.Parent :: BasePart).Size.Y / 2 - tips[index].Y, 0)
		local foot = tips[index] + Vector3.new(0, sink, depth - ankles[index]) * weight
		local along, lift = footAt((beat + index * 0.5) % 1)
		-- Batas naik: kaki sampai ke tanah di ujung langkahnya, dan pinggul hanya mengayun separuh naik-turunnya.
		local ankle, hip, length = LimbIk.measure(limb, foot, hips)
		local stretch = length * Stance.MaxStretch
		local far = (ankle - hip) * Vector3.new(1, 0, 1) + reach * math.sign(along) * (1 + math.abs(along)) / 2
		local height = math.sqrt(math.max(stretch * stretch - far:Dot(far), 0))
		rise = math.min(rise, math.max(ankle.Y + height - hip.Y, 0))
		feet[index] = foot + (reach * along + Vector3.yAxis * Steps.Lift * lift * moving) * weight
	end
	local raised = hips + Vector3.yAxis * rise * weight
	for index, limb in { legs.Right, legs.Left } do
		LimbIk.place(limb, raised:ToObjectSpace(feet[index]), 1)
	end
	LimbIk.aim(legs.Hips, CFrame.identity, raised)
end

-- Setengah panjang langkah yang diinginkan (ruang badan): lebih pendek ke samping supaya kaki tidak bersilang.
local function wantedReach(owner: Player, root: BasePart, humanoid: Humanoid): Vector3
	local state = MoveSimulation.read(root)
	local aiming = MoveSimulation.isAiming(owner, humanoid)
	local attacking = state ~= nil and state.Move.Walk and not MoveSimulation.legsFree(state)
	if
		not (attacking or (aiming and (not state or state.Move.Walk)))
		or humanoid.FloorMaterial == Enum.Material.Air
	then
		return Vector3.zero
	end
	local heading = humanoid.MoveDirection
	if state and attacking then
		heading = MoveSimulation.attackHeading(heading, state.Direction)
	end
	local direction = root.CFrame:VectorToObjectSpace(heading) * Vector3.new(1, 0, 1)
	if direction.Magnitude < MOVE_MIN then
		return Vector3.zero
	end
	-- Steps.Reach ditulis untuk kecepatan senjata jarak dekat; senjata api lebih pelan, jadi langkahnya lebih pendek.
	local tool = EquippedTool.info(owner)
	local slower = if tool and tool.Ranged then Config.Aim.WalkScale / Config.Combat.AttackWalk.Scale else 1
	return direction * Vector3.new(Steps.Reach.Side, 0, Steps.Reach.Along) * slower
end

local function step(owner: Player, dt: number)
	local character = owner.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not character or not humanoid or not root or not root:IsA("BasePart") then
		return
	end
	local current = (humanoid:GetAttribute("AttackStep") or Vector3.zero) :: Vector3
	local wanted = wantedReach(owner, root, humanoid)
	if current ~= wanted then
		local reach = current:Lerp(wanted, 1 - math.exp(-Steps.Follow * dt))
		humanoid:SetAttribute("AttackStep", if (reach - wanted).Magnitude < OFF then wanted else reach)
	end
	pose(owner, character, humanoid, root)
end

-- Pemain lain di layar klien: badannya tidak diprediksi, jadi hanya memasang langkah yang sudah dihitung server.
local function mirror(owner: Player)
	local character = owner.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if character and humanoid and root and root:IsA("BasePart") then
		pose(owner, character, humanoid, root)
	end
end

local initialized = false

-- Panggil sekali di server dan sekali di klien.
function AttackStepSimulation.initialize()
	if initialized then
		return
	end
	initialized = true
	Players.PlayerRemoving:Connect(function(owner)
		cache[owner] = nil
	end)
	RunService:BindToSimulation(function(dt)
		for _, owner in Players:GetPlayers() do
			local isMine = RunService:IsServer() or owner == Players.LocalPlayer
			Safe.call("AttackStep", if isMine then step else mirror, owner, dt)
		end
	end, Enum.StepFrequency.Hz60, STEP_PRIORITY)
end

return AttackStepSimulation
