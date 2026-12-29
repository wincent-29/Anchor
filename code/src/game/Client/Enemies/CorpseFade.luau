--!strict
-- Mayat musuh memudar; faksi The Fog larut menjadi gumpalan kabut yang naik lalu ikut hilang, Raiders lenyap di balik bom asap.
-- Angka: EnemiesConfig.LandDeath (per Species), DeathFog, & EscapeSmoke. Model dihapus server; gumpalannya milik klien, jadi tidak ikut terpotong.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Fx = require(script.Parent.Parent.Vfx.Fx)
local Enemies = require(ReplicatedStorage.Shared.Config).Enemies

local Fog = Enemies.DeathFog
local Smoke = Enemies.EscapeSmoke

local random = Random.new()

local CorpseFade = {}

local function bodyParts(model: Model): { BasePart }
	local parts = {}
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("BasePart") and descendant.Transparency < 1 then
			table.insert(parts, descendant)
		end
	end
	return parts
end

-- Satu gumpalan kabut di `position`; `size` dalam studs.
function CorpseFade.puff(position: Vector3, size: number)
	Fx.burst(CFrame.new(position), 1, {
		Texture = Fx.Smoke,
		Color = ColorSequence.new(Fog.Color),
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, size * 0.5),
			NumberSequenceKeypoint.new(1, size * 1.3),
		}),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.2, Fog.Transparency),
			NumberSequenceKeypoint.new(0.55, Fog.Transparency + (1 - Fog.Transparency) * 0.4),
			NumberSequenceKeypoint.new(1, 1),
		}),
		Lifetime = Fog.Lifetime,
		Speed = NumberRange.new(Fog.Rise * 0.4, Fog.Rise),
		SpreadAngle = Vector2.new(40, 40),
		EmissionDirection = Enum.NormalId.Top,
		Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(-20, 20),
		Drag = 0.6,
		LightInfluence = 1,
	})
end

-- Bom asap pecah di kaki musuh setinggi `height`: kilat, percikan, lalu kepulan pekat yang menutup seluruh badannya.
function CorpseFade.smokeBomb(model: Model, height: number)
	local pivot = model:GetPivot().Position
	local floor = Fx.ground(pivot, { model }) or pivot
	Fx.flash(floor + Vector3.yAxis, 2, Smoke.Light)
	Fx.sparks(floor + Vector3.yAxis * 0.3, Vector3.yAxis, 8)
	local size = height * Smoke.Size
	for _, level in { 0.15, 0.45, 0.75 } do -- kaki, pinggang, kepala
		Fx.burst(CFrame.new(floor + Vector3.yAxis * height * level), math.ceil(Smoke.Count / 3), {
			Texture = Fx.Smoke,
			Color = ColorSequence.new(Smoke.Color, Smoke.Color:Lerp(Color3.new(1, 1, 1), 0.25)),
			Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0, size * 0.35),
				NumberSequenceKeypoint.new(0.15, size * 0.9),
				NumberSequenceKeypoint.new(1, size * 1.4),
			}),
			Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, Smoke.Transparency),
				NumberSequenceKeypoint.new(0.4, Smoke.Transparency + 0.15),
				NumberSequenceKeypoint.new(1, 1),
			}),
			Lifetime = Smoke.Lifetime,
			Speed = Smoke.Speed,
			SpreadAngle = Vector2.new(180, 180),
			Rotation = NumberRange.new(0, 360),
			RotSpeed = NumberRange.new(-40, 40),
			Drag = 5,
			Acceleration = Vector3.yAxis * 1.5,
			LightInfluence = 1,
		})
	end
end

-- Dipanggil saat musuh mati; menunggu Delay lebih dulu.
function CorpseFade.play(model: Model)
	local definition = Enemies.Land[model:GetAttribute("EnemyId") :: string]
	local death = definition and Enemies.LandDeath[definition.Species]
	if not death then
		return
	end
	task.wait(death.Delay)
	if not model.Parent then
		return
	end
	if death.Smoke then
		CorpseFade.smokeBomb(model, definition.Height or definition.BodySize.Y)
	end
	local parts = bodyParts(model)
	local fade = TweenInfo.new(death.Fade * 0.9, Enum.EasingStyle.Sine, Enum.EasingDirection.In)
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("Light") then
			TweenService:Create(descendant, fade, { Brightness = 0 }):Play()
		end
	end
	for _, part in parts do
		part.CastShadow = false
		TweenService:Create(part, fade, { Transparency = 1 }):Play()
	end
	if not death.Fog or #parts == 0 then
		return
	end
	local size = (definition.Height or definition.BodySize.Y) * Fog.Size
	local finish = os.clock() + death.Fade * 0.8
	while os.clock() < finish and model.Parent do
		CorpseFade.puff(parts[random:NextInteger(1, #parts)].Position, size)
		task.wait(Fog.Interval)
	end
end

return CorpseFade
