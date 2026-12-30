--!strict
-- Animasi musuh darat, dimainkan di tiap klien dari yang direplikasi server: gerak badannya, dan Attribute
-- Attacking / Health / StaggerCount / SpawnedAt / Dead, dan Gun / GunSeconds (membidik & mengisi). Tidak memengaruhi aturan main (damage tetap di LandBrain).
-- Klip, laju, dan waktu transisi: Config.EnemyAnimations. Musuh tanpa klip hanya memudar saat mati (CorpseFade).

local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local CorpseFade = require(script.Parent.CorpseFade)
local LegTwist = require(script.Parent.LegTwist)
local Config = require(ReplicatedStorage.Shared.Config)

local Animations = Config.EnemyAnimations
local Fade = Animations.Fade
local HitFeedback = Config.HitFeedback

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
	Velocity: Vector3, -- gerak datar yang dihaluskan
	Direction: number, -- 1 maju, -1 mundur
	Legs: LegTwist.Twist?, -- pinggul mengikuti arah jalan, dada tetap menghadap lawan
	Last: Vector3,
	Attack: AnimationTrack?,
	AttackAt: number,
	Combo: number,
	Dead: boolean,
	Frozen: { [AnimationTrack]: number }, -- klip yang dibekukan sesaat & laju asalnya
	FrozenUntil: number,
	Rattle: { From: number, Side: Vector3, Studs: number }?,
	Connections: { RBXScriptConnection },
}

local EnemyAnimator = {}

local rigs: { [Model]: Rig } = {}

local PRIORITY: { [string]: Enum.AnimationPriority } = {
	Idle = Enum.AnimationPriority.Idle,
	Walk = Enum.AnimationPriority.Movement,
	Chase = Enum.AnimationPriority.Movement,
	Shoot = Enum.AnimationPriority.Action2,
	Shoot2 = Enum.AnimationPriority.Action2,
	Bash = Enum.AnimationPriority.Action2, -- memukul dengan popor sambil mengisi
	Hit = Enum.AnimationPriority.Action2,
	Stagger = Enum.AnimationPriority.Action3,
	Death = Enum.AnimationPriority.Action4,
	Rise = Enum.AnimationPriority.Action4,
}

local function drop(rig: Rig)
	rigs[rig.Model] = nil
	if rig.Legs then
		LegTwist.shift(rig.Legs, Vector3.zero)
	end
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

-- Badan bergetar ke samping arah pukulan, mereda sampai diam.
local function rattle(rig: Rig, now: number)
	local shake = rig.Rattle
	if not shake or not rig.Legs then
		return
	end
	local left = 1 - (now - shake.From) / HitFeedback.RattleSeconds
	if left <= 0 then
		rig.Rattle = nil
		LegTwist.shift(rig.Legs, Vector3.zero)
		return
	end
	local swing = math.cos((now - shake.From) * HitFeedback.RattleFrequency * 2 * math.pi) * left * shake.Studs
	LegTwist.shift(rig.Legs, rig.Root.CFrame:VectorToObjectSpace(shake.Side) * swing)
end

local function thaw(rig: Rig)
	for track, speed in rig.Frozen do
		track:AdjustSpeed(speed)
	end
	table.clear(rig.Frozen)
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

-- Membidik (berulang sampai menembak) atau mengisi (lajunya mengikuti lama mengisi).
local function onGun(rig: Rig)
	local aim, reload = rig.Tracks.Aim, rig.Tracks.Reload
	if not aim or not reload then
		return
	end
	local phase = rig.Model:GetAttribute("Gun")
	local seconds = rig.Model:GetAttribute("GunSeconds")
	if phase == "Aim" then
		aim:Play(Fade.Aim)
	elseif aim.IsPlaying then
		aim:Stop(Fade.Reload)
	end
	if phase == "Reload" and type(seconds) == "number" and seconds > 0 then
		reload:Play(Fade.Reload, 1, Animations.ReloadClip / seconds)
	elseif reload.IsPlaying then
		reload:Stop(Fade.Reload)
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
		local now = os.clock()
		rattle(rig, now)
		if next(rig.Frozen) then
			if now < rig.FrozenUntil then
				rig.Last = rig.Root.Position
				continue
			end
			thaw(rig)
		end
		local position = rig.Root.Position
		local moved = (position - rig.Last) * Vector3.new(1, 0, 1)
		rig.Last = position
		rig.Velocity = rig.Velocity:Lerp(moved / dt, math.min(Animations.SpeedSmoothing * dt, 1))
		rig.Speed = rig.Velocity.Magnitude

		local speed = rig.Speed
		local gait = if speed < Animations.MoveSpeed then "Idle" elseif speed < rig.RunFrom then "Walk" else "Chase"
		setGait(rig, gait)
		-- Sudut arah jalan terhadap arah hadap. Jauh ke belakang = klip jalannya diputar terbalik.
		local angle = 0
		if gait ~= "Idle" and model:GetAttribute("Attacking") ~= true then
			local movement = rig.Root.CFrame:VectorToObjectSpace(rig.Velocity)
			angle = math.atan2(-movement.X, -movement.Z)
			local turn = Animations.Strafe.BackwardAngle
			if math.abs(angle) > (if rig.Direction > 0 then math.pi - turn else turn) then
				rig.Direction = -1
				angle = (angle + math.pi) % (2 * math.pi)
				angle = if angle > math.pi then angle - 2 * math.pi else angle
			else
				rig.Direction = 1
			end
		end
		if rig.Legs then
			LegTwist.aim(rig.Legs, angle, dt)
		end
		if gait ~= "Idle" then
			local natural = (if gait == "Walk" then Animations.WalkClipSpeed else Animations.ChaseClipSpeed) * rig.Scale
			local range = Animations.SpeedRange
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
	local rigHeight = Animations.RigHeights[definition.Species] or Animations.RigHeight
	local rig: Rig = {
		Model = model,
		Root = root :: BasePart,
		Tracks = tracks,
		Attacks = set.Attacks,
		HitTime = set.HitTime,
		Windup = definition.AttackWindup,
		Scale = (definition.Height or rigHeight) / rigHeight,
		RunFrom = definition.WalkSpeed * Animations.ChaseRatio,
		Gait = "Idle",
		Speed = 0,
		Velocity = Vector3.zero,
		Direction = 1,
		Legs = LegTwist.new(model),
		Last = (root :: BasePart).Position,
		Attack = nil,
		AttackAt = 0,
		Combo = 0,
		Dead = false,
		Frozen = {},
		FrozenUntil = 0,
		Rattle = nil,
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
	listen("Gun", function()
		onGun(rig)
	end)
	listen("Health", function()
		local value = (model:GetAttribute("Health") or 0) :: number
		-- Saat ancang-ancang pukulannya tetap terbaca: tidak ditimpa Hit.
		if value < health and value > 0 then
			if definition.Level >= HitFeedback.HeavyLevel then
				-- Musuh besar tidak tersentak tiap pukulan, hanya bergetar.
				if not rig.Rattle then
					rig.Rattle =
						{ From = os.clock(), Side = rig.Root.CFrame.RightVector, Studs = HitFeedback.HeavyRattle }
				end
			elseif model:GetAttribute("Attacking") ~= true then
				tracks.Hit:Play(Fade.Hit)
			end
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

-- Reaksi kena pukul: badan bergetar `studs` ke samping `direction` dan klipnya membeku `pause` detik. Hanya gambar.
-- Klip serangan tidak pernah dibekukan, supaya saat mengenainya tetap cocok dengan damage di server.
function EnemyAnimator.react(model: Model, direction: Vector3, studs: number, pause: number)
	local rig = rigs[model]
	if not rig or rig.Dead then
		return
	end
	local now = os.clock()
	rig.Rattle = { From = now, Side = direction:Cross(Vector3.yAxis), Studs = studs }
	if pause <= 0 or model:GetAttribute("Attacking") == true then
		return
	end
	thaw(rig)
	for _, track in rig.Tracks do
		if track.IsPlaying and track ~= rig.Attack then
			rig.Frozen[track] = track.Speed
			track:AdjustSpeed(0)
		end
	end
	rig.FrozenUntil = now + pause
end

-- Hentakan saat tembakan lepas (dipanggil EnemyShots). Pistol kembar: tembakan genap memakai tangan kiri (Shoot2).
function EnemyAnimator.shoot(model: Model, index: number)
	local rig = rigs[model]
	if not rig or not rig.Tracks.Shoot then
		return
	end
	local left = rig.Tracks.Shoot2
	local track = if left and index % 2 == 0 then left else rig.Tracks.Shoot
	for _, other in { rig.Tracks.Shoot, left } do
		if other ~= track then
			other:Stop(Fade.Shoot)
		end
	end
	track:Play(Fade.Shoot)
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
