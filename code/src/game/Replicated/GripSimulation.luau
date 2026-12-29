--!strict
-- Tangan kiri menempel di gagang senjata dua tangan, BERSAMA (Server Authority). Klip animasi hanya menyimpan putaran
-- sendi, jadi di avatar yang ukurannya lain tangan kiri akan lepas dari gagang; ArmIk menariknya kembali.
-- Letak & kapan memegang: Config/GripTracks (dibuat assets/animations/source/grip_tracks.py).
-- LeftHand > Attribute GripWeight (0..1) & GripOffset (terhadap tangan kanan), hanya ditulis di sini.
-- RightHand > Attribute HoldWeight (0..1) & HoldAt (letak senjata terhadap UpperTorso): pedang yang dipikul tetap di bahu.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local GripTracks = require(ReplicatedStorage.Shared.Config.GripTracks)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local AimSimulation = require(script.Parent.AimSimulation)
local ArmIk = require(script.Parent.ArmIk)
local MoveSimulation = require(script.Parent.MoveSimulation)

local STEP_PRIORITY = 2530 -- setelah AimSimulation
local FOLLOW = 18 -- seberapa cepat bobot & letak berpindah antar klip (per detik)
local OFF = 0.01

local GripSimulation = {}

local arms: { [Player]: ArmIk.Arm } = {} -- hanya simpanan rujukan sendi, bukan keadaan

-- (bobot, geseran di sepanjang gagang) pada satu detik klip.
local function keyAt(keys: { { number } }, at: number): (number, number)
	local previous = keys[1]
	for _, key in keys do
		if at < key[1] then
			local span = key[1] - previous[1]
			local alpha = if span > 0 then (at - previous[1]) / span else 1
			return math.lerp(previous[2], key[2], alpha), math.lerp(previous[3] or 0, key[3] or 0, alpha)
		end
		previous = key
	end
	return previous[2], previous[3] or 0
end

-- (track, bobot, letak) klip yang sedang menggerakkan lengan pemain ini. Letak dibaca sedikit di depan waktu klip karena
-- `step` membuatnya menyusul pelan (FOLLOW).
local function current(owner: Player, root: BasePart, humanoid: Humanoid): (GripTracks.Track?, number, CFrame)
	local state = MoveSimulation.read(root)
	if state then
		local track = GripTracks[state.Move.Animation]
		if not track then
			return nil, 0, CFrame.identity
		end
		local weight = keyAt(track.Keys, state.Time)
		local _, slide = keyAt(track.Keys, state.Time + 1 / FOLLOW)
		return track, weight, track.Offset + Vector3.zAxis * slide
	end
	local _, set = MoveSimulation.setOf(owner)
	local stance = (humanoid:GetAttribute("MoveIdle") or "") :: string
	local asset = if set and set.Aim and stance ~= "" and AimSimulation.isLocked(humanoid) then set.Aim else stance
	local track = GripTracks[asset]
	if not track then
		return nil, 0, CFrame.identity
	end
	local weight, slide = keyAt(track.Keys, 0)
	return track, weight, track.Offset + Vector3.zAxis * slide
end

local function armOf(owner: Player, character: Model): ArmIk.Arm?
	local arm: ArmIk.Arm? = arms[owner]
	if not arm or arm.Character ~= character then
		arm = ArmIk.new(character)
		arms[owner] = arm :: any
	end
	return arm
end

-- Senjata yang disandarkan di bahu (GripTracks.Hold): letak & bobotnya. Bobotnya dihitung ulang tiap langkah dari
-- pudar klip (bukan disimpan), supaya koreksi server tidak membuat lengan melompat: klip memikul masuk, klip serangan keluar.
local function holdStep(character: Model, humanoid: Humanoid): Instance?
	local right = character:FindFirstChild("RightHand")
	local torso = character:FindFirstChild("UpperTorso")
	local animator = humanoid:FindFirstChildOfClass("Animator")
	if not right or not torso or not torso:IsA("BasePart") or not animator then
		return nil
	end
	local carried, attack = 0, 0
	local hold: CFrame? = nil
	for _, playing in animator:GetPlayingAnimationTracks() do
		local animation = playing.Animation
		local track = animation and GripTracks[animation.AnimationId]
		if track and track.Hold then
			carried += playing.WeightCurrent
			hold = track.Hold
		elseif playing.Priority == Enum.AnimationPriority.Action3 then
			attack += playing.WeightCurrent -- dijumlah: di sambungan combo dua klip serangan sedang bergantian
		end
	end
	if hold then
		right:SetAttribute("HoldAt", hold.Rotation + hold.Position * torso.Size)
	end
	right:SetAttribute("HoldWeight", math.min(carried, 1) * (1 - math.min(attack, 1)))
	return right
end

-- Sendi senjata MoveSet.FreeWeapon (ToolFactory); nil = senjata kaku di tangan kanan.
local function freeGrip(character: Model): Motor6D?
	local tool = character:FindFirstChild("EquippedTool")
	local handle = tool and tool:FindFirstChild("Handle")
	local grip = handle and handle:FindFirstChild("HandWeld")
	return if grip and grip:IsA("Motor6D") then grip else nil
end

-- Pasang bobot & letak yang tersimpan di Attribute kedua tangan ke sendi lengan.
local function pose(owner: Player, character: Model, left: Instance, right: Instance?)
	local weight, offset = left:GetAttribute("GripWeight"), left:GetAttribute("GripOffset")
	if type(weight) ~= "number" or weight <= 0 or typeof(offset) ~= "CFrame" then
		return
	end
	local arm = armOf(owner, character)
	if not arm then
		return
	end
	local grip = freeGrip(character)
	local holdWeight, holdAt = right and right:GetAttribute("HoldWeight"), right and right:GetAttribute("HoldAt")
	if grip and type(holdWeight) == "number" and holdWeight > 0 and typeof(holdAt) == "CFrame" then
		ArmIk.carry(arm, grip, holdAt, Vector3.yAxis * offset.Y, holdWeight) -- tinggi gagang sama untuk kedua tangan
	end
	if grip then
		ArmIk.follow(arm, grip, offset.Position, weight)
	else
		ArmIk.solve(arm, offset, weight)
	end
end

local function step(owner: Player, dt: number)
	local character = owner.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local hand = character and character:FindFirstChild("LeftHand")
	if not character or not humanoid or not root or not root:IsA("BasePart") or not hand then
		return
	end
	local track, wanted, target = current(owner, root, humanoid)
	local weight = (hand:GetAttribute("GripWeight") or 0) :: number
	if not track and weight == 0 then
		return
	end
	local blend = 1 - math.exp(-FOLLOW * dt)
	local offset = (hand:GetAttribute("GripOffset") or CFrame.identity) :: CFrame
	if track then
		offset = if weight == 0 then target else offset:Lerp(target, blend)
		hand:SetAttribute("GripOffset", offset)
	end
	weight += (wanted - weight) * blend
	if weight < OFF and wanted == 0 then
		weight = 0
	end
	hand:SetAttribute("GripWeight", weight)
	pose(owner, character, hand, holdStep(character, humanoid))
end

-- Pemain lain di layar klien: badannya tidak diprediksi, jadi hanya memasang bobot & letak yang sudah dihitung server.
local function mirror(owner: Player)
	local character = owner.Character
	local hand = character and character:FindFirstChild("LeftHand")
	local right = character and character:FindFirstChild("RightHand")
	if character and hand and right then
		pose(owner, character, hand, right)
	end
end

local initialized = false

-- Panggil sekali di server dan sekali di klien.
function GripSimulation.initialize()
	if initialized then
		return
	end
	initialized = true
	Players.PlayerRemoving:Connect(function(owner)
		arms[owner] = nil
	end)
	RunService:BindToSimulation(function(dt)
		if RunService:IsServer() then
			for _, owner in Players:GetPlayers() do
				Safe.call("Grip", step, owner, dt)
			end
		else
			for _, owner in Players:GetPlayers() do
				Safe.call("Grip", if owner == Players.LocalPlayer then step else mirror, owner, dt)
			end
		end
	end, Enum.StepFrequency.Hz60, STEP_PRIORITY)
end

return GripSimulation
