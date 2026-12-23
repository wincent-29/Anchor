--!strict
-- Langkah kecil saat menyerang sambil bergerak, BERSAMA (Server Authority). Klip serangan menahan kaki di satu kuda-kuda;
-- di sini kedua telapak bergantian bergeser sedikit di sekitar letaknya, searah gerak pemain, jadi kuda-kudanya tetap
-- dan kaki tidak meluncur. Berlaku untuk semua tool tanpa klip tambahan. Angka: CombatConfig.AttackWalk.Steps.
-- Kontrak: Humanoid > Attribute AttackStep (Vector3, setengah panjang langkah di ruang HumanoidRootPart; nol = diam),
--   hanya ditulis di sini. Ketukan langkah dibaca dari time(), jadi tidak perlu disimpan.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local LimbIk = require(script.Parent.LimbIk)
local MoveSimulation = require(script.Parent.MoveSimulation)

local Steps = Config.Combat.AttackWalk.Steps

local STEP_PRIORITY = 2525 -- setelah klip serangan & kaki dipilih, sebelum tangan (GripSimulation)
local OFF = 0.02 -- studs; langkah lebih kecil dari ini dianggap diam
local MOVE_MIN = 0.1

type Legs = { Character: Model, Hips: LimbIk.Joint, Right: LimbIk.Limb, Left: LimbIk.Limb }

local AttackStepSimulation = {}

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

local function pose(owner: Player, character: Model, humanoid: Humanoid)
	local reach = humanoid:GetAttribute("AttackStep")
	local animator = humanoid:FindFirstChildOfClass("Animator")
	if typeof(reach) ~= "Vector3" or reach.Magnitude < OFF or not animator or animator.EvaluationThrottled then
		return
	end
	local legs = legsOf(owner, character)
	if not legs then
		return
	end

	local hips = LimbIk.forward(CFrame.identity, legs.Hips)
	local full = math.min(reach.Magnitude / Steps.Reach.Along, 1)
	local lowered = hips - Vector3.yAxis * Steps.HipDrop * full
	local beat = time() / Steps.CycleTime
	for index, limb in { legs.Right, legs.Left } do
		local along, lift = footAt((beat + index * 0.5) % 1)
		local stance = hips * LimbIk.tip(limb)
		local gathered = stance - Vector3.zAxis * stance.Z * Steps.Gather * full
		local foot = gathered + reach * along + Vector3.yAxis * Steps.Lift * lift * full
		LimbIk.place(limb, lowered:ToObjectSpace(foot), 1, math.lerp(0.999, Steps.MaxStretch, full))
	end
	LimbIk.aim(legs.Hips, CFrame.identity, lowered)
end

-- Setengah panjang langkah yang diinginkan (ruang badan): lebih pendek ke samping supaya kaki tidak bersilang.
local function wantedReach(root: BasePart, humanoid: Humanoid): Vector3
	local state = MoveSimulation.read(root)
	if
		not state
		or not state.Move.Walk
		or MoveSimulation.legsFree(state)
		or humanoid.FloorMaterial == Enum.Material.Air
	then
		return Vector3.zero
	end
	local direction = root.CFrame:VectorToObjectSpace(humanoid.MoveDirection) * Vector3.new(1, 0, 1)
	if direction.Magnitude < MOVE_MIN then
		return Vector3.zero
	end
	return direction * Vector3.new(Steps.Reach.Side, 0, Steps.Reach.Along)
end

local function step(owner: Player, dt: number)
	local character = owner.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not character or not humanoid or not root or not root:IsA("BasePart") then
		return
	end
	local current = (humanoid:GetAttribute("AttackStep") or Vector3.zero) :: Vector3
	local wanted = wantedReach(root, humanoid)
	if current == Vector3.zero and wanted == Vector3.zero then
		return
	end
	local reach = current:Lerp(wanted, 1 - math.exp(-Steps.Follow * dt))
	if wanted == Vector3.zero and reach.Magnitude < OFF then
		reach = Vector3.zero
	end
	humanoid:SetAttribute("AttackStep", reach)
	pose(owner, character, humanoid)
end

-- Pemain lain di layar klien: badannya tidak diprediksi, jadi hanya memasang langkah yang sudah dihitung server.
local function mirror(owner: Player)
	local character = owner.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if character and humanoid then
		pose(owner, character, humanoid)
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
