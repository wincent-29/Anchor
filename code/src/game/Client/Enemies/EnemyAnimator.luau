--!strict
-- Animasi musuh darat, dimainkan di tiap klien dari yang direplikasi server: gerak badannya, dan Attribute
-- Attacking / Health / StaggerCount / SpawnedAt / Dead. Tidak memengaruhi aturan main (damage tetap di LandBrain).
-- Klip, laju, dan waktu transisi: Config.EnemyAnimations. Musuh tanpa klip hanya memudar saat mati (CorpseFade).

local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local CorpseFade = require(script.Parent.CorpseFade)
local Config = require(ReplicatedStorage.Shared.Config)

local Animations = Config.EnemyAnimations
local Fade = Animations.Fade

type Rig = {
	Model: Model,
	Root: BasePart,
	Tracks: { [string]: AnimationTrack },
	Attacks: { string },
	HitTime: number, -- dtk klip serangan sampai mengenai
	Windup: number, -- dtk ancang-ancang (Attribute "Windup"; lebih lama dari belakang)
	Scale: number, -- ukuran badan terhadap kerangka asal
	RunFrom: number, -- studs/dtk mulai memakai Chase
	Gait: string,
	Speed: number,
	Direction: number, -- 1 maju, -1 mundur
	Last: Vector3,
	Attack: AnimationTrack?,
	AttackAt: number,
	Combo: number,
	Dead: boolean,
	Connections: { RBXScriptConnection },
}

local EnemyAnimator = {}

local rigs: { [Model]: Rig } = {}

local PRIORITY: { [string]: Enum.AnimationPriority } = {
	Idle = Enum.AnimationPriority.Idle,
	Walk = Enum.AnimationPriority.Movement,
	Chase = Enum.AnimationPriority.Movement,
	Hit = Enum.AnimationPriority.Action2,
	Stagger = Enum.AnimationPriority.Action3,
	Death = Enum.AnimationPriority.Action4,
	Rise = Enum.AnimationPriority.Action4,
}

local function drop(rig: Rig)
	rigs[rig.Model] = nil
	for _, connection in rig.Connections do
		connection:Disconnect()
	end
end

local function setGait(rig: Rig, gait: string)
	if rig.Gait == gait then
		return
	end
	local previous = rig.Tracks[rig.Gait]
	if previous then
		previous:Stop(Fade.Move)
	end
	rig.Gait = gait
	rig.Tracks[gait]:Play(Fade.Move)
end

local function stopAttack(rig: Rig)
	if rig.Attack then
		rig.Attack:Stop(Fade.AttackOut)
		rig.Attack = nil
	end
end

local function onAttacking(rig: Rig)
	local now = os.clock()
	if rig.Model:GetAttribute("Attacking") == true then
		stopAttack(rig)
		rig.Combo = if now - rig.AttackAt > Animations.ComboReset then 1 else rig.Combo % #rig.Attacks + 1
		rig.AttackAt = now
		local track = rig.Tracks[rig.Attacks[rig.Combo]]
		local windup = rig.Model:GetAttribute("Windup")
		rig.Windup = if type(windup) == "number" and windup > 0 then windup else rig.Windup
		track:Play(Fade.Attack, 1, rig.HitTime / rig.Windup)
		rig.Attack = track
	elseif now - rig.AttackAt < rig.Windup * 0.8 then
		stopAttack(rig) -- batal sebelum mengenai (tersentak / sasaran hilang)
	end
end

local function onDead(rig: Rig)
	rig.Dead = true
	drop(rig)
	for name, track in rig.Tracks do
		if name ~= "Death" then
			track:Stop(Fade.Death)
		end
	end
	local death = rig.Tracks.Death
	death:Play(Fade.Death)
	task.delay(Animations.DeathHold, function()
		death:AdjustSpeed(0) -- tetap tergeletak sampai larut
	end)
end

local function update(dt: number)
	for model, rig in rigs do
		if not model.Parent then
			drop(rig)
			continue
		end
		local position = rig.Root.Position
		local moved = (position - rig.Last) * Vector3.new(1, 0, 1)
		rig.Last = position
		rig.Speed += (moved.Magnitude / dt - rig.Speed) * math.min(Animations.SpeedSmoothing * dt, 1)

		local speed = rig.Speed
		local gait = if speed < Animations.MoveSpeed then "Idle" elseif speed < rig.RunFrom then "Walk" else "Chase"
		setGait(rig, gait)
		if gait ~= "Idle" then
			local natural = (if gait == "Walk" then Animations.WalkClipSpeed else Animations.ChaseClipSpeed) * rig.Scale
			local range = Animations.SpeedRange
			-- Berjalan mundur (menghadap lawan sambil menjauh) = klipnya diputar terbalik.
			local ahead = if moved.Magnitude > 0 then rig.Root.CFrame.LookVector:Dot(moved.Unit) else 1
			if math.abs(ahead) > Animations.BackwardDot then
				rig.Direction = math.sign(ahead)
			end
			rig.Tracks[gait]:AdjustSpeed(math.clamp(speed / natural, range.Min, range.Max) * rig.Direction)
			-- Pukulannya sudah lewat dan badannya berjalan lagi: jangan meluncur dalam pose menyerang.
			if rig.Attack and model:GetAttribute("Attacking") ~= true then
				stopAttack(rig)
			end
		end
	end
end

function EnemyAnimator.track(model: Instance)
	if not model:IsA("Model") or rigs[model] then
		return
	end
	local enemyId = model:GetAttribute("EnemyId") :: string
	local set = Animations.Sets[enemyId]
	local definition = Config.Enemies.Land[enemyId]
	local humanoid = if set then model:WaitForChild("Humanoid", 10) else nil
	local animator = if humanoid then humanoid:WaitForChild("Animator", 10) else nil
	local root = if animator then model:WaitForChild("HumanoidRootPart", 10) else nil
	if not animator or not root or not model.Parent then
		-- Greybox atau belum punya klip.
		model:GetAttributeChangedSignal("Dead"):Once(function()
			CorpseFade.play(model)
		end)
		return
	end

	local tracks: { [string]: AnimationTrack } = {}
	for name, asset in set.Clips do
		local animation = Instance.new("Animation")
		animation.AnimationId = asset
		local track = (animator :: Animator):LoadAnimation(animation)
		track.Priority = PRIORITY[name] or Enum.AnimationPriority.Action
		tracks[name] = track
	end
	local rig: Rig = {
		Model = model,
		Root = root :: BasePart,
		Tracks = tracks,
		Attacks = set.Attacks,
		HitTime = set.HitTime,
		Windup = definition.AttackWindup,
		Scale = (definition.Height or Animations.RigHeight) / Animations.RigHeight,
		RunFrom = definition.WalkSpeed * Animations.ChaseRatio,
		Gait = "Idle",
		Speed = 0,
		Direction = 1,
		Last = (root :: BasePart).Position,
		Attack = nil,
		AttackAt = 0,
		Combo = 0,
		Dead = false,
		Connections = {},
	}
	rigs[model] = rig
	tracks.Idle:Play(0)

	local health = (model:GetAttribute("Health") or 0) :: number
	local staggers = model:GetAttribute("StaggerCount")
	local function listen(attribute: string, handler: () -> ())
		table.insert(rig.Connections, model:GetAttributeChangedSignal(attribute):Connect(handler))
	end
	listen("Attacking", function()
		onAttacking(rig)
	end)
	listen("Health", function()
		local value = (model:GetAttribute("Health") or 0) :: number
		-- Saat ancang-ancang pukulannya tetap terbaca: tidak ditimpa Hit.
		if value < health and value > 0 and model:GetAttribute("Attacking") ~= true then
			tracks.Hit:Play(Fade.Hit)
		end
		health = value
	end)
	listen("StaggerCount", function()
		if model:GetAttribute("StaggerCount") ~= staggers then
			staggers = model:GetAttribute("StaggerCount")
			stopAttack(rig)
			tracks.Stagger:Play(Fade.Hit)
		end
	end)
	listen("Dead", function()
		onDead(rig)
		CorpseFade.play(model)
	end)

	local spawnedAt = model:GetAttribute("SpawnedAt")
	if type(spawnedAt) == "number" and Workspace:GetServerTimeNow() - spawnedAt < Animations.RiseSeconds / 2 then
		tracks.Rise:Play(Fade.Rise)
	end
end

function EnemyAnimator.start()
	RunService.PreRender:Connect(update)
	task.spawn(function()
		local list = {}
		for _, set in Animations.Sets do
			for _, asset in set.Clips do
				local animation = Instance.new("Animation")
				animation.AnimationId = asset
				table.insert(list, animation)
			end
		end
		ContentProvider:PreloadAsync(list)
	end)
end

return EnemyAnimator
