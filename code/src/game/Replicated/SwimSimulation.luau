--!strict
-- Renang di permukaan ombak BERSAMA (Server Authority): dijalankan di server (semua karakter) DAN klien
-- (karakter lokal) lewat RunService:BindToSimulation.
--
-- Game tidak memakai Terrain Water: permukaannya bisa menembus lembah ombak Skinned Mesh dan membengkokkan dasar laut.
-- Begitu root karakter turun di bawah permukaan ombak (WaveMath, time() tersinkron), karakter dipaksa ke state
-- Swimming (state darat dinonaktifkan agar tidak berkedip), lalu AlignPosition Y "SwimFloat" menahan root di tinggi
-- ombak - FloatDepth. Gerak mendatar mengikuti Humanoid.MoveDirection.
--   * Menyelam (kamera/stik ke bawah) atau sudah dalam -> SwimFloat menahan kedalaman; naik-turun ikut arah gerak
--     (tombol lompat = naik), dan diam di tempat bila tidak bergerak.
--   * Dasar yang dangkal (pantai) -> berdiri & berjalan seperti biasa.
--   * Lompat di dekat permukaan -> keluar air dengan dorongan naik (bisa naik ke tepi pulau / kapal).
--   * Di dalam palka kapal (ShipHolds) tidak ada air, walaupun lantainya di bawah permukaan laut.
--   * Air buatan di darat (WaterPools, danau): permukaannya datar & bisa turun; tidak bisa menyelam di sana.
-- State (Attribute di HumanoidRootPart, hanya ditulis DI DALAM simulasi): SurfaceSwim, SwimExitUntil.
-- Constraint "SwimFloat" dibuat server di luar simulasi (CharacterAdded).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local FlySimulation = require(script.Parent.FlySimulation)
local ShipHolds = require(script.Parent.ShipHolds)
local WaterPools = require(script.Parent.WaterPools)
local WaveMath = require(ReplicatedStorage.Shared.Ocean.WaveMath)

local SwimConfig = Config.Waves.Swim
local PoolConfig = Config.Waves.Pool
local DRY_BELOW = Config.Waves.DryBelow
local State = Enum.HumanoidStateType

local SwimSimulation = {}

SwimSimulation.FloatName = "SwimFloat"

-- State darat yang dimatikan selama renang permukaan (tanpa ini Humanoid langsung keluar dari Swimming).
local LAND_STATES = {
	State.GettingUp,
	State.FallingDown,
	State.Freefall,
	State.Running,
	State.RunningNoPhysics,
	State.Landed,
	State.Ragdoll,
}

local initialized = false
local shoreParams = RaycastParams.new()
shoreParams.FilterType = Enum.RaycastFilterType.Include
shoreParams.RespectCanCollide = true

local function setLandStates(humanoid: Humanoid, enabled: boolean)
	for _, state in LAND_STATES do
		if humanoid:GetStateEnabled(state) ~= enabled then
			humanoid:SetStateEnabled(state, enabled)
		end
	end
end

local function exitSwim(humanoid: Humanoid, root: BasePart, float: AlignPosition)
	float.Enabled = false
	setLandStates(humanoid, true)
	if root:GetAttribute("SurfaceSwim") == true then
		root:SetAttribute("SurfaceSwim", false)
	end
end

-- Kedalaman air di pijakan daratan tepat di bawah badan; math.huge = tidak ada pijakan yang terjangkau.
-- `pool` = air buatan tempatnya berenang: pijakannya pulau pemilik air itu.
local function wadeDepth(position: Vector3, waveY: number, pool: BasePart?): number
	local world = Workspace:FindFirstChild("World")
	local landmasses = world and world:FindFirstChild("Landmasses")
	local ground = if pool then pool:FindFirstAncestorOfClass("Model") else landmasses
	if not ground then
		return math.huge
	end
	shoreParams.FilterDescendantsInstances = { ground }
	local hit = Workspace:Raycast(position, Vector3.new(0, -SwimConfig.StandReach, 0), shoreParams)
	return if hit then waveY - hit.Position.Y else math.huge
end

-- Di air buatan, tangga curam menahan badan sebelum pijakan di bawahnya dangkal: lihat juga ke depan.
local function standingDepth(position: Vector3, waveY: number, pool: BasePart?, move: Vector3): number
	local depth = wadeDepth(position, waveY, pool)
	local flat = Vector3.new(move.X, 0, move.Z)
	if pool and flat.Magnitude > 0.1 then
		depth = math.min(depth, wadeDepth(position + flat.Unit * PoolConfig.WadeAhead, waveY, pool))
	end
	return depth
end

local function stepCharacter(character: Model, dt: number)
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	local root = character:FindFirstChild("HumanoidRootPart")
	if not humanoid or not root or not root:IsA("BasePart") then
		return
	end
	local float = root:FindFirstChild(SwimSimulation.FloatName)
	if not float or not float:IsA("AlignPosition") then
		return
	end

	local state = humanoid:GetState()
	local swimming = root:GetAttribute("SurfaceSwim") == true
	-- Tiap langkah, bukan hanya saat masuk / keluar air: tanpa ini, sesudah lompat keluar air Humanoid sering kembali ke
	-- GettingUp di tengah berenang (dugaan: koreksi prediksi klien mengembalikan Attribute, tetapi tidak izin state).
	setLandStates(humanoid, not swimming)
	local poolY, pool = WaterPools.at(root.Position)
	if
		state == State.Dead
		or state == State.Seated
		or state == State.Climbing
		or humanoid.Sit
		or FlySimulation.isFlying(character)
		or (not poolY and root.Position.Y < DRY_BELOW)
		or ShipHolds.at(root.Position) ~= nil
	then
		if swimming then
			exitSwim(humanoid, root, float)
		end
		return
	end

	local now = time()
	local pos = root.Position
	local waveY = poolY or WaveMath.getHeight(pos.X, pos.Z, now)
	local targetY = waveY - SwimConfig.FloatDepth

	if not swimming then
		local exitUntil = (root:GetAttribute("SwimExitUntil") or 0) :: number
		if now < exitUntil or pos.Y > waveY - SwimConfig.EnterDepth then
			return
		end
		if standingDepth(pos, waveY, pool, humanoid.MoveDirection) < SwimConfig.StandDepth then
			return
		end
		-- Masuk air dari atas (jatuh dari kapal / pulau) atau naik dari renang dalam.
		swimming = true
		root:SetAttribute("SurfaceSwim", true)
		setLandStates(humanoid, false)
	end

	-- Keluar: terangkat jauh di atas air (mis. naik ke sesuatu) atau sampai di air dangkal.
	local wade = if pool then PoolConfig.WadeDepth else SwimConfig.WadeDepth
	if pos.Y > waveY + SwimConfig.ExitHeight or standingDepth(pos, waveY, pool, humanoid.MoveDirection) < wade then
		exitSwim(humanoid, root, float)
		return
	end

	-- Lompat keluar air di dekat permukaan.
	if humanoid.Jump and pos.Y > targetY - SwimConfig.JumpOutDepth then
		exitSwim(humanoid, root, float)
		root:SetAttribute("SwimExitUntil", now + SwimConfig.ExitGrace)
		humanoid:ChangeState(State.Jumping)
		local v = root.AssemblyLinearVelocity
		root.AssemblyLinearVelocity = Vector3.new(v.X, SwimConfig.JumpOutSpeed, v.Z)
		return
	end

	if state ~= State.Swimming then
		humanoid:ChangeState(State.Swimming)
	end

	local diving = not pool
		and (humanoid.MoveDirection.Y < -SwimConfig.DiveThreshold or pos.Y < targetY - SwimConfig.CaptureDepth)
	local goalY = targetY
	if diving then
		local climb = if humanoid.Jump then 1 else humanoid.MoveDirection.Y
		goalY = math.min(pos.Y + climb * SwimConfig.DiveSpeed / SwimConfig.FloatResponsiveness, targetY)
	end
	float.Position = Vector3.new(pos.X, goalY, pos.Z)
	float.Enabled = true

	-- Kecepatan mendatar diatur di sini, jangan mengandalkan tenaga renang Humanoid: sesudah lompat keluar air (paling
	-- jelas sambil sprint) tenaga itu sering mati, dan badan meluncur lurus tanpa bisa dibelokkan atau berhenti.
	local move = humanoid.MoveDirection
	local steering = move.Magnitude >= 0.1
	local goal = if steering then move * humanoid.WalkSpeed else Vector3.zero
	local v = root.AssemblyLinearVelocity
	local keep = math.exp(-(if steering then SwimConfig.SteerRate else SwimConfig.WaterDrag) * dt)
	root.AssemblyLinearVelocity = Vector3.new(math.lerp(goal.X, v.X, keep), v.Y, math.lerp(goal.Z, v.Z, keep))
end

-- ===== Setup constraint (server, di luar simulasi) =====

local function ensureFloat(character: Model)
	local root = character:WaitForChild("HumanoidRootPart", 10)
	if not root or not root:IsA("BasePart") or root:FindFirstChild(SwimSimulation.FloatName) then
		return
	end
	local attachment = root:FindFirstChild("RootAttachment")
	if not attachment or not attachment:IsA("Attachment") then
		local created = Instance.new("Attachment")
		created.Name = "RootAttachment"
		created.Parent = root
		attachment = created
	end
	local float = Instance.new("AlignPosition")
	float.Name = SwimSimulation.FloatName
	float.Mode = Enum.PositionAlignmentMode.OneAttachment
	float.Attachment0 = attachment :: Attachment
	float.ForceLimitMode = Enum.ForceLimitMode.PerAxis
	float.MaxAxesForce = Vector3.new(0, SwimConfig.FloatMaxForce, 0)
	float.Responsiveness = SwimConfig.FloatResponsiveness
	float.MaxVelocity = SwimConfig.RiseSpeed
	float.Enabled = false
	float.Parent = root
	root:SetAttribute("SurfaceSwim", false)
	root:SetAttribute("SwimExitUntil", 0)
end

local function trackPlayer(player: Player)
	player.CharacterAdded:Connect(function(character)
		task.spawn(ensureFloat, character)
	end)
	if player.Character then
		task.spawn(ensureFloat, player.Character)
	end
end

-- Panggil sekali di server dan sekali di klien.
function SwimSimulation.initialize()
	if initialized then
		return
	end
	initialized = true

	if RunService:IsServer() then
		for _, player in Players:GetPlayers() do
			trackPlayer(player)
		end
		Players.PlayerAdded:Connect(trackPlayer)
	end

	RunService:BindToSimulation(function(dt: number)
		if RunService:IsServer() then
			for _, player in Players:GetPlayers() do
				local character = player.Character
				if character and character.Parent then
					stepCharacter(character, dt)
				end
			end
		else
			local character = Players.LocalPlayer.Character
			if character and character.Parent then
				stepCharacter(character, dt)
			end
		end
	end)
end

return SwimSimulation
