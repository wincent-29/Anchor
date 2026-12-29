--!strict
-- Gambar tembakan musuh: kilat peringatan di ujung senjata, semburan saat lepas, peluru yang terbang, dan bekas kenanya.
-- Data: Attribute Model "Gun" & "GunSeconds" (Server/Enemies/Shooter) dan Remote "CombatEvent" EnemyShot / EnemyShotEnd
--   (Server/Enemies/Projectiles). Kena atau tidaknya hanya diputuskan server.
-- Anak panah = mesh "Wpn_<Senjata>_Bolt" di senjata musuhnya sendiri; harpun = seluruh senjatanya. Keduanya hilang dari
-- tangan sesudah lepas dan terlihat lagi menjelang selesai mengisi. Angka: Config.EnemyShots.Effects.

local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local EnemyAnimator = require(script.Parent.EnemyAnimator)
local Fx = require(script.Parent.Parent.Vfx.Fx)
local LightPool = require(script.Parent.Parent.Vfx.LightPool)

local ShotsConfig = Config.EnemyShots
local Effects = ShotsConfig.Effects

type Flight = {
	Body: BasePart, -- bagian utama; yang lain dilas padanya
	Model: Model,
	Tip: number, -- jarak pusat Body ke ujung depannya
	Origin: Vector3,
	Velocity: Vector3,
	Gravity: number,
	Offset: Vector3, -- ujung senjata yang terlihat dikurangi Origin; menyusut jadi nol
	Start: number,
	Lamp: LightPool.Lamp,
	Color: Color3,
	Sticks: boolean,
}

local EnemyShots = {}

local flights: { [number]: Flight } = {}
local folder: Folder

local function colorOf(model: Model): Color3
	local definition = Config.Enemies.Land[model:GetAttribute("EnemyId") :: string]
	return Effects.Colors[if definition then definition.Species else "Pirate"] or Effects.Colors.Pirate
end

local function shotOf(model: Model): any
	return ShotsConfig.Weapons[model:GetAttribute("EnemyId") :: string]
end

local function tooFar(position: Vector3): boolean
	local camera = Workspace.CurrentCamera
	return camera == nil or (camera.CFrame.Position - position).Magnitude > Effects.MaxDistance
end

-- Bagian senjata yang ikut terbang: anak panahnya, atau seluruh senjatanya. Yang terpanjang lebih dulu.
local function loaded(model: Model): { BasePart }
	local weapon = model:FindFirstChild("Weapon")
	local shot = shotOf(model)
	local parts: { BasePart } = {}
	if weapon and shot and shot.Visual ~= "Ball" then
		for _, part in weapon:GetChildren() do
			local bolt = part.Name:find("_Bolt") ~= nil
			if part:IsA("BasePart") and part.Name:match("^Wpn_") and (bolt or shot.Visual == "Throw") then
				table.insert(parts, part)
			end
		end
	end
	table.sort(parts, function(a, b)
		return a.Size.Z > b.Size.Z
	end)
	return parts
end

local function setLoaded(model: Model, visible: boolean)
	for _, part in loaded(model) do
		part.LocalTransparencyModifier = if visible then 0 else 1
	end
end

-- Ujung depan senjata yang terlihat sekarang. Pistol kembar bergantian (index).
local function muzzleOf(model: Model, index: number): Vector3?
	local weapon = model:FindFirstChild("Weapon")
	if not weapon then
		return nil
	end
	local guns: { BasePart } = {}
	for _, part in weapon:GetChildren() do
		if part:IsA("BasePart") and part.Name:match("^Wpn_") and not part.Name:match("_Glow$") then
			table.insert(guns, part)
		end
	end
	if #guns == 0 then
		return nil
	end
	table.sort(guns, function(a, b)
		return #a.Name < #b.Name -- "_Off" (tangan kiri) belakangan: sama dengan urutan klip Shoot & Shoot2
	end)
	local bolts = loaded(model)
	local gun = bolts[1] or guns[(index - 1) % #guns + 1]
	return (gun.CFrame * CFrame.new(0, 0, -gun.Size.Z / 2)).Position
end

-- ===== Peringatan & semburan =====

-- Bintang kecil yang membesar lalu hilang tepat saat tembakan lepas.
local function glint(model: Model)
	local position = muzzleOf(model, 1)
	if not position or tooFar(position) then
		return
	end
	local color = colorOf(model)
	local size = Effects.GlintSize
	local anchor = Fx.anchor(CFrame.new(position), Effects.Glint + 0.5)
	Fx.emitter(anchor, {
		Texture = Fx.Spark,
		Color = ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), 0.5), color),
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.35, size),
			NumberSequenceKeypoint.new(1, size * 0.2),
		}),
		Transparency = NumberSequence.new(0.1, 0.5),
		Lifetime = NumberRange.new(Effects.Glint),
		Speed = NumberRange.new(0),
		Rotation = NumberRange.new(0, 90),
		RotSpeed = NumberRange.new(120),
		LightEmission = 1,
		LightInfluence = 0,
		ZOffset = 0.5,
	}):Emit(1)
	Fx.flash(position, 1, color, false, Effects.Glint)
end

local function onGun(model: Model)
	local phase = model:GetAttribute("Gun")
	local seconds = (model:GetAttribute("GunSeconds") or 0) :: number
	if phase == "Aim" then
		setLoaded(model, true)
		task.delay(math.max(seconds - Effects.Glint, 0), function()
			if model.Parent and model:GetAttribute("Gun") == "Aim" then
				glint(model)
			end
		end)
	elseif phase == "Reload" then
		task.delay(seconds * Effects.ReloadedAt, function()
			if model.Parent then
				setLoaded(model, true)
			end
		end)
	end
end

-- Mesiu: lidah api, percikan, asap. Busur & lemparan: hembusan pendek.
local function blast(position: Vector3, direction: Vector3, visual: string, color: Color3)
	local cframe = CFrame.lookAlong(position, direction)
	if visual ~= "Ball" then
		Fx.burst(cframe, 5, {
			Texture = Fx.Smoke,
			Color = ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), 0.6)),
			Size = NumberSequence.new(0.3, 1.1),
			Transparency = NumberSequence.new(0.6, 1),
			Lifetime = NumberRange.new(0.15, 0.3),
			Speed = NumberRange.new(4, 9),
			SpreadAngle = Vector2.new(25, 25),
			Rotation = NumberRange.new(0, 360),
			Drag = 5,
		})
		Fx.flash(position, 1, color)
		return
	end
	Fx.burst(cframe, 3, {
		Texture = Fx.Spark,
		Color = ColorSequence.new(Color3.fromRGB(255, 246, 214), color),
		Size = NumberSequence.new(2.2, 0.4),
		Transparency = NumberSequence.new(0, 1),
		Lifetime = NumberRange.new(0.06, 0.12),
		Speed = NumberRange.new(4, 10),
		Rotation = NumberRange.new(0, 360),
		LightEmission = 1,
		LightInfluence = 0,
	})
	Fx.burst(cframe, 10, {
		Texture = Fx.Smoke,
		Color = ColorSequence.new(Color3.fromRGB(214, 208, 198), Color3.fromRGB(150, 146, 140)),
		Size = NumberSequence.new(0.5, 2.6),
		Transparency = NumberSequence.new(0.45, 1),
		Lifetime = NumberRange.new(0.5, 1),
		Speed = NumberRange.new(4, 13),
		SpreadAngle = Vector2.new(18, 18),
		Rotation = NumberRange.new(0, 360),
		Drag = 4,
		LightInfluence = 1,
	})
	Fx.flash(position, 2, color)
end

-- ===== Peluru =====

local function still(part: BasePart)
	part.Anchored = false
	part.CanCollide, part.CanTouch, part.CanQuery, part.CastShadow = false, false, false, false
	part.Massless = true
	part.LocalTransparencyModifier = 0
end

-- Badan peluru: salinan senjatanya, atau bola kecil menyala. Bagian pertama = induknya.
local function buildBody(shooter: Model?, color: Color3): (Model, BasePart)
	local model = Instance.new("Model")
	model.Name = "EnemyShot"
	local parts = if shooter then loaded(shooter) else {}
	if #parts == 0 then
		local ball = Instance.new("Part")
		ball.Shape = Enum.PartType.Ball
		ball.Size = Vector3.one * Effects.BallSize
		ball.Material = Enum.Material.Neon
		ball.Color = color:Lerp(Color3.new(1, 1, 1), 0.4)
		still(ball)
		ball.Anchored = true
		ball.Parent = model
		return model, ball
	end
	local main: BasePart? = nil
	for _, part in parts do
		local copy = part:Clone()
		for _, child in copy:GetChildren() do
			if child:IsA("JointInstance") or child:IsA("Light") then
				child:Destroy()
			end
		end
		still(copy)
		copy.Parent = model
		if main then
			local weld = Instance.new("Weld")
			weld.Part0, weld.Part1 = main, copy
			weld.C0 = parts[1].CFrame:ToObjectSpace(part.CFrame)
			weld.Parent = copy
		else
			copy.Anchored = true
			main = copy
		end
	end
	return model, main :: BasePart
end

local function addTrail(body: BasePart, visual: string, color: Color3)
	local info = Effects.Trail[visual]
	local top, bottom = Instance.new("Attachment"), Instance.new("Attachment")
	top.Position, bottom.Position = Vector3.new(0, info.Width / 2, 0), Vector3.new(0, -info.Width / 2, 0)
	top.Parent, bottom.Parent = body, body
	local trail = Instance.new("Trail")
	trail.Attachment0, trail.Attachment1 = top, bottom
	trail.Lifetime = info.Life
	trail.Color = ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), 0.5), color)
	trail.Transparency = NumberSequence.new(info.Transparency, 1)
	trail.WidthScale = NumberSequence.new(1, 0.1)
	trail.FaceCamera = true
	trail.LightEmission = 0.8
	trail.LightInfluence = 0
	trail.Parent = body
end

local function place(flight: Flight, now: number)
	local t = now - flight.Start
	local drop = Vector3.new(0, flight.Gravity * t * t / 2, 0)
	local catch = math.max(1 - t / Effects.Catch, 0)
	local tip = flight.Origin + flight.Velocity * t - drop + flight.Offset * catch
	local direction = flight.Velocity - Vector3.new(0, flight.Gravity * t, 0)
	flight.Body.CFrame = CFrame.lookAlong(tip, direction) * CFrame.new(0, 0, flight.Tip)
	flight.Lamp.move(tip)
end

local function remove(id: number, keepBody: boolean?)
	local flight = flights[id]
	if flight then
		flights[id] = nil
		flight.Lamp.stop()
		if not keepBody then
			flight.Model:Destroy()
		end
	end
end

local function onShot(data: any)
	local shooter = data.Shooter :: Model?
	local visual = data.Visual :: string
	local origin = data.Origin :: Vector3
	if tooFar(origin) then
		return
	end
	local color = Effects.Colors.Pirate
	local from = origin
	local shots = 1
	if shooter then
		color = colorOf(shooter)
		shots = ((shooter:GetAttribute("ShotsSeen") or 0) :: number) + 1
		shooter:SetAttribute("ShotsSeen", shots) -- hanya di klien ini: pistol kembar bergantian
		from = muzzleOf(shooter, shots) or origin
	end
	local now = os.clock()
	blast(from, (data.Shots[1].Velocity :: Vector3).Unit, visual, color)
	for index, entry in data.Shots do
		local model, body = buildBody(shooter, color)
		addTrail(body, visual, color)
		local flight: Flight = {
			Body = body,
			Model = model,
			Tip = body.Size.Z / 2,
			Origin = origin,
			Velocity = entry.Velocity,
			Gravity = data.Gravity,
			Offset = from - origin,
			Start = now,
			-- Butir blunderbuss berdekatan: satu lampu cukup.
			Lamp = if index == 1
				then LightPool.hold(from, Effects.LightLevel, color)
				else { move = function() end, level = function() end, stop = function() end },
			Color = color,
			Sticks = visual ~= "Ball",
		}
		flight.Lamp.level(Effects.LightStrength)
		place(flight, now)
		model.Parent = folder
		flights[entry.Id] = flight
	end
	if shooter then
		setLoaded(shooter, false)
		EnemyAnimator.shoot(shooter, shots)
	end
end

-- Menancap sebentar lalu memudar.
local function stick(flight: Flight, position: Vector3)
	local direction = flight.Body.CFrame.LookVector
	flight.Body.CFrame = CFrame.lookAlong(position + direction * Effects.StickDepth, direction)
		* CFrame.new(0, 0, flight.Tip)
	local fade = TweenInfo.new(0.5, Enum.EasingStyle.Linear, Enum.EasingDirection.Out, 0, false, Effects.StickSeconds)
	for _, part in flight.Model:GetChildren() do
		if part:IsA("BasePart") then
			TweenService:Create(part, fade, { Transparency = 1 }):Play()
		end
	end
	Debris:AddItem(flight.Model, Effects.StickSeconds + 0.6)
end

local function onEnd(data: any)
	local flight = flights[data.Id]
	if not flight then
		return
	end
	local position = data.Position :: Vector3
	local normal = data.Normal :: Vector3?
	if data.Body then
		Fx.sparks(position, -flight.Velocity.Unit, 8)
		Fx.flash(position, 1, flight.Color)
	elseif normal then
		Fx.dust(position + normal * 0.3, 5, 6, 1.4)
		Fx.sparks(position, normal, 4)
	end
	local sticks = normal ~= nil and flight.Sticks and not data.Body
	remove(data.Id, sticks)
	if sticks then
		stick(flight, position)
	end
end

-- Dipanggil EnemyController untuk tiap musuh darat.
function EnemyShots.track(model: Instance)
	if model:IsA("Model") and shotOf(model) then
		model:GetAttributeChangedSignal("Gun"):Connect(function()
			onGun(model)
		end)
	end
end

function EnemyShots.start()
	folder = Instance.new("Folder")
	folder.Name = "EnemyShots"
	folder.Parent = Workspace
	Net.event("CombatEvent").OnClientEvent:Connect(function(data: any)
		if type(data) ~= "table" then
			return
		end
		if data.Type == "EnemyShot" then
			onShot(data)
		elseif data.Type == "EnemyShotEnd" then
			onEnd(data)
		end
	end)
	RunService.PreRender:Connect(function()
		local now = os.clock()
		for id, flight in flights do
			if now - flight.Start > ShotsConfig.MaxFlight + 0.5 then
				remove(id)
			else
				place(flight, now)
			end
		end
	end)
end

return EnemyShots
