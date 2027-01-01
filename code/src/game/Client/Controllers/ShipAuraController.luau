--!strict
-- Menghidupkan bagian kapal yang menyala (MeshPart ber-Tag "ShipGlow"): denyut warna Neon, partikel, lampu, dan kilat panas
-- saat meriamnya menembak. Semua angka & titiknya di Config.ShipAura. Jauh dari kamera = partikel & lampu dimatikan.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local ShipAuraConfig = require(ReplicatedStorage.Shared.Config.ShipAuraConfig)
local Net = require(ReplicatedStorage.Shared.Net)
local Fx = require(script.Parent.Parent.Vfx.Fx)

local AuraConfig = Config.ShipAura
local TAG = "ShipGlow"
local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh impor terputar 180 derajat terhadap titik asal komponen
local HIDDEN = 0.5 -- layar yang dipudarkan SailFade melewati angka ini tidak mengeluarkan partikel

type Stream = { Emitter: ParticleEmitter, Puff: { Every: number, Count: number }?, Next: number }
type Glow = {
	Aura: ShipAuraConfig.Aura,
	Slot: string,
	Streams: { Stream },
	Lights: { [PointLight]: number }, -- lampu -> terang dasarnya
	Points: { Attachment },
	Seed: number,
	Heat: number, -- 1 = baru menembak, 0 = dingin
	Active: boolean,
}

local ShipAuraController = {}

local glows: { [MeshPart]: Glow } = {}

local function isTouch(): boolean
	return UserInputService.PreferredInput == Enum.PreferredInput.Touch
end

local function particleScale(): number
	return if isTouch() then Config.Vfx.TouchParticleScale else 1
end

-- Titik `at` (relatif titik asal komponen) di part menyala, sumbu depannya ke `direction`.
local function point(glow: Glow, part: MeshPart, at: Vector3, direction: Vector3): Attachment
	local center = part:GetAttribute("Center") :: Vector3
	local up = if math.abs(direction.Unit.Y) > 0.95 then Vector3.xAxis else Vector3.yAxis
	local attachment = Instance.new("Attachment")
	attachment.Name = "Aura"
	attachment.CFrame = (CFrame.new(center) * FLIP):ToObjectSpace(CFrame.lookAlong(at, direction, up))
	attachment.Parent = part
	table.insert(glow.Points, attachment)
	return attachment
end

local function addLight(glow: Glow, parent: Attachment, range: number, brightness: number)
	local light = Instance.new("PointLight")
	light.Color = glow.Aura.LightColor
	light.Range = range
	light.Brightness = brightness
	light.Shadows = false
	light.Enabled = false
	light.Parent = parent
	glow.Lights[light] = brightness
end

local function add(instance: Instance)
	local aura = AuraConfig.Auras[instance:GetAttribute("Aura")]
	if not aura or not instance:IsA("MeshPart") or not instance:IsDescendantOf(Workspace) or glows[instance] then
		return
	end
	local slot = instance:GetAttribute("Slot") :: string
	local glow: Glow = {
		Aura = aura,
		Slot = slot,
		Streams = {},
		Lights = {},
		Points = {},
		Seed = math.random() * 100,
		Heat = 0,
		Active = false,
	}
	for _, info in aura.Emitters[slot] or {} do
		local direction = info.Direction or Vector3.yAxis
		local parents: { Instance } = {}
		for _, at in info.At or {} do
			table.insert(parents, point(glow, instance, at, direction))
		end
		if not info.At then
			table.insert(parents, instance)
		end
		for _, parent in parents do
			local emitter = Fx.emitter(parent, info.Props)
			emitter.Rate *= particleScale()
			if not info.At then
				emitter.EmissionDirection = Enum.NormalId.Top
			end
			table.insert(glow.Streams, { Emitter = emitter, Puff = info.Puff, Next = 0 })
		end
	end
	if not isTouch() or AuraConfig.TouchLightSlots[slot] then
		for _, info in aura.Lights[slot] or {} do
			addLight(glow, point(glow, instance, info.At, Vector3.yAxis), info.Range, info.Brightness)
		end
		if slot == "Livery" then
			local look = AuraConfig.Livery
			local center = instance:GetAttribute("Center") :: Vector3
			for _, side in { -1, 1 } do
				for _, along in { -look.Along, look.Along } do
					local offset = Vector3.new(side * (instance.Size.X / 2 + look.Out), 0, along * instance.Size.Z)
					addLight(glow, point(glow, instance, center + offset, Vector3.yAxis), look.Range, look.Brightness)
				end
			end
		end
	end
	glows[instance] = glow
end

local function remove(instance: Instance)
	local glow = glows[instance :: MeshPart]
	if glow then
		glows[instance :: MeshPart] = nil
		for _, stream in glow.Streams do
			stream.Emitter:Destroy()
		end
		for _, attachment in glow.Points do
			attachment:Destroy()
		end
	end
end

-- 0..1: napas teratur bercampur kelip acak menurut Pulse.Noise.
local function pulse(aura: ShipAuraConfig.Aura, now: number, seed: number): number
	local info = aura.Pulse
	local breath = 0.5 + 0.5 * math.sin(now / info.Period * math.pi * 2)
	local flicker = math.clamp(0.6 + math.noise(now * 3 / info.Period, seed), 0, 1)
	return math.lerp(breath, flicker, info.Noise)
end

local function update(part: MeshPart, glow: Glow, cameraPosition: Vector3, now: number, dt: number)
	local distance = (part.Position - cameraPosition).Magnitude - part.Size.Magnitude / 2
	local active = distance < AuraConfig.ParticleDistance and part.LocalTransparencyModifier < HIDDEN
	local lit = distance < AuraConfig.LightDistance
	if active ~= glow.Active then
		glow.Active = active
		for _, stream in glow.Streams do
			stream.Emitter.Enabled = active and stream.Puff == nil
		end
	end
	for light in glow.Lights do
		light.Enabled = lit
	end
	if distance > AuraConfig.ParticleDistance then
		return
	end
	local aura = glow.Aura
	glow.Heat = math.max(glow.Heat - dt / AuraConfig.Fire.Cool, 0)
	local level, heat = pulse(aura, now, glow.Seed), glow.Heat * glow.Heat
	part.Color = aura.Dim:Lerp(aura.Color, level):Lerp(aura.Hot, heat)
	local strength = 1 - AuraConfig.LightPulse * (1 - level) + AuraConfig.Fire.Boost * heat
	for light, brightness in glow.Lights do
		light.Brightness = brightness * strength
	end
	for _, stream in glow.Streams do
		local puff = stream.Puff
		if puff and active and now >= stream.Next then
			stream.Next = (math.floor(now / puff.Every) + 1) * puff.Every
			stream.Emitter:Emit(math.max(1, math.round(puff.Count * particleScale())))
		end
	end
end

-- Meriam yang moncongnya paling dekat dengan titik tembak memanas sesaat.
local function onFired(origin: Vector3)
	local best: Glow? = nil
	local bestDistance = AuraConfig.Fire.MatchDistance
	for part, glow in glows do
		local distance = (part.Position - origin).Magnitude
		if glow.Slot == "Cannon" and distance < bestDistance then
			best, bestDistance = glow, distance
		end
	end
	if best then
		best.Heat = 1
		for _, stream in best.Streams do
			if best.Active then
				stream.Emitter:Emit(math.round(AuraConfig.Fire.Embers * particleScale()))
			end
		end
	end
end

function ShipAuraController:Start()
	CollectionService:GetInstanceAddedSignal(TAG):Connect(add)
	CollectionService:GetInstanceRemovedSignal(TAG):Connect(remove)
	for _, instance in CollectionService:GetTagged(TAG) do
		add(instance)
	end
	Net.event("CombatEvent").OnClientEvent:Connect(function(data: any)
		if type(data) == "table" and data.Type == "Cannonball" then
			onFired(data.Origin)
		end
	end)

	local elapsed = 0
	RunService.Heartbeat:Connect(function(dt)
		elapsed += dt
		local camera = Workspace.CurrentCamera
		if elapsed < 1 / AuraConfig.StepRate or not camera then
			return
		end
		local now = os.clock()
		for part, glow in glows do
			update(part, glow, camera.CFrame.Position, now, elapsed)
		end
		elapsed = 0
	end)
end

return ShipAuraController
