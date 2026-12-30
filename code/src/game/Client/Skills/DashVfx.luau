--!strict
-- Efek visual skill dash satu pemain (dipanggil SkillRig; suara tetap di sana). Angka: ToolSkillsConfig.<Skill>.Vfx.
-- Menahan: goresan angin terhisap ke bilah & lampu tumbuh. Penuh: kilau. Melesat: jejak dua lapis, sabit, garis angin,
-- debu di belakang, lampu mengikuti bilah. Mendarat: semburan debu + goresan di tanah.

local Workspace = game:GetService("Workspace")

local Fx = require(script.Parent.Parent.Vfx.Fx)
local LightPool = require(script.Parent.Parent.Vfx.LightPool)
local BladeArc = require(script.Parent.Parent.Vfx.BladeArc)
local ThrustWind = require(script.Parent.Parent.Vfx.ThrustWind)

export type DashVfx = {
	Look: any,
	Calm: boolean,
	Character: Model?,
	Blade: BasePart?,
	Trails: { Trail },
	Gather: BasePart, -- bola tak terlihat di bilah; goresan angin terhisap dari permukaannya
	Pull: ParticleEmitter,
	Lamp: LightPool.Lamp?,
	NextWind: number,
	NextWake: number,
}

local UP = Vector3.yAxis

local DashVfx = {}

function DashVfx.create(look: any, calm: boolean): DashVfx
	local gather = Instance.new("Part")
	gather.Name = "DashGather"
	gather.Shape = Enum.PartType.Ball
	gather.Size = Vector3.one * look.Gather.Radius * 2
	gather.Transparency = 1
	gather.Anchored = true
	gather.CanCollide, gather.CanQuery, gather.CanTouch = false, false, false
	local props = BladeArc.lineProps(look.Gather.Lines)
	props.Shape = Enum.ParticleEmitterShape.Sphere
	props.ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward
	props.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	props.Rate = look.Gather.Rate
	-- Muncul pelan di luar, paling jelas saat sampai di bilah.
	props.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.6, look.Gather.Lines.Transparency),
		NumberSequenceKeypoint.new(1, 1),
	})
	return {
		Look = look,
		Calm = calm,
		Character = nil,
		Blade = nil,
		Trails = {},
		Gather = gather,
		Pull = Fx.emitter(gather, props, calm),
		Lamp = nil,
		NextWind = 0,
		NextWake = 0,
	}
end

local function bladeTip(blade: BasePart): Vector3
	return blade.CFrame:PointToWorldSpace(Vector3.new(0, 0, -blade.Size.Z / 2))
end

-- Model tool berganti tiap kali dipegang ulang, jadi jejaknya dipasang lagi.
local function attach(vfx: DashVfx, character: Model)
	local tool = character:FindFirstChild("EquippedTool")
	local blade = tool and tool:FindFirstChild("Blade")
	vfx.Character = character
	if not blade or not blade:IsA("BasePart") or blade == vfx.Blade then
		return
	end
	vfx.Blade = blade
	vfx.Trails = {}
	for _, layer in vfx.Look.Trails do
		local trail = Fx.trail(blade, {
			Color = ColorSequence.new(layer.Color),
			Transparency = NumberSequence.new(math.min(layer.Transparency + (if vfx.Calm then 0.3 else 0), 1), 1),
			Lifetime = layer.Lifetime,
			LightEmission = layer.Emission,
			WidthScale = NumberSequence.new(1, 0.15),
		}, layer.Portion)
		trail.Name = "DashTrail"
		table.insert(vfx.Trails, trail)
	end
end

local function dropLamp(vfx: DashVfx)
	if vfx.Lamp then
		vfx.Lamp.stop()
		vfx.Lamp = nil
	end
end

function DashVfx.charge(vfx: DashVfx, character: Model)
	attach(vfx, character)
	local blade = vfx.Blade
	if not blade then
		return
	end
	vfx.Gather.CFrame = blade.CFrame
	vfx.Gather.Parent = Workspace
	vfx.Pull.Enabled = true
	dropLamp(vfx)
	local light = vfx.Look.Light
	local lamp = LightPool.hold(bladeTip(blade), if vfx.Calm then light.Level - 1 else light.Level, light.Color)
	lamp.level(0)
	vfx.Lamp = lamp
end

-- Tahanan sudah penuh: kilau di ujung bilah.
function DashVfx.ready(vfx: DashVfx)
	local blade = vfx.Blade
	if not blade then
		return
	end
	local star = vfx.Look.Star
	for _, aim in { UP, Vector3.new(1, 0.001, 0) } do
		-- Dua goresan bersilang yang ikut layar = bintang empat ujung.
		Fx.burst(CFrame.new(bladeTip(blade)), 1, {
			Texture = BladeArc.Images[2],
			Color = ColorSequence.new(star.Color),
			Size = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0),
				NumberSequenceKeypoint.new(0.3, star.Size),
				NumberSequenceKeypoint.new(1, 0),
			}),
			Rotation = NumberRange.new(if aim == UP then 0 else 90),
			Lifetime = NumberRange.new(star.Life),
			Speed = NumberRange.new(0),
			LightEmission = 0.5,
			LightInfluence = 0,
			ZOffset = 1,
		}, vfx.Calm)
	end
end

function DashVfx.launch(vfx: DashVfx, root: BasePart)
	vfx.Pull.Enabled = false
	vfx.NextWind, vfx.NextWake = 0, 0
	ThrustWind.wake(
		root.Position,
		UP * 0.35 - root.CFrame.LookVector,
		vfx.Look.Launch,
		vfx.Calm,
		{ vfx.Character :: any }
	)
end

function DashVfx.trail(vfx: DashVfx)
	for _, trail in vfx.Trails do
		trail.Enabled = true
	end
end

function DashVfx.slash(vfx: DashVfx, root: BasePart)
	BladeArc.play(root, vfx.Look.Arc, vfx.Calm)
end

-- Tiap frame selama badan melesat.
function DashVfx.rush(vfx: DashVfx, root: BasePart, grounded: boolean)
	local now, look = os.clock(), vfx.Look
	local back = -root.CFrame.LookVector
	if now >= vfx.NextWind then
		vfx.NextWind = now + look.WindEvery
		-- Garis angin tertinggal di sekeliling jalur, bukan di tengah badan.
		local angle = math.random() * 2 * math.pi
		local ring = Vector3.new(math.cos(angle), math.sin(angle) * 0.8, 0) * look.WindRadius
		BladeArc.lines(CFrame.lookAlong(root.CFrame * ring, back), look.Wind, vfx.Calm)
	end
	if grounded and now >= vfx.NextWake then
		vfx.NextWake = now + look.WakeEvery
		ThrustWind.wake(root.Position, UP * 0.3 + back, look.Wake, vfx.Calm, { vfx.Character :: any })
	end
end

function DashVfx.land(vfx: DashVfx, root: BasePart)
	local look, forward = vfx.Look, root.CFrame.LookVector
	local ignore: { Instance } = { vfx.Character :: any }
	local front = root.Position + forward * look.LandAhead
	for _, turn in { -50, 0, 50 } do
		local aim = CFrame.Angles(0, math.rad(turn), 0) * forward
		ThrustWind.wake(front, aim + UP * 0.25, look.Land, vfx.Calm, ignore)
	end
	-- Goresannya serong seperti tebasannya: kanan ke kiri depan.
	BladeArc.scar(front, forward * 0.5 - root.CFrame.RightVector, look.Scar, ignore)
	dropLamp(vfx)
end

function DashVfx.calm(vfx: DashVfx)
	for _, trail in vfx.Trails do
		trail.Enabled = false
	end
end

-- `strength` = 0..1 terang lampu bilah.
function DashVfx.follow(vfx: DashVfx, strength: number)
	local blade = vfx.Blade
	if not blade then
		return
	end
	vfx.Gather.CFrame = blade.CFrame
	if vfx.Lamp then
		vfx.Lamp.move(bladeTip(blade) + UP * vfx.Look.Light.Lift)
		vfx.Lamp.level(strength)
	end
end

function DashVfx.hit(vfx: DashVfx, root: BasePart?, position: Vector3)
	local look = vfx.Look
	local forward = if root then root.CFrame.LookVector else Vector3.zAxis
	local right = if root then root.CFrame.RightVector else Vector3.xAxis
	BladeArc.cut(position, forward * 0.3 - right - UP * 0.8, look.Cut, vfx.Calm)
	Fx.sparks(position, UP - forward * 0.3, look.HitSparks, vfx.Calm)
end

-- Skill selesai atau batal di fase mana pun.
function DashVfx.stop(vfx: DashVfx)
	vfx.Pull.Enabled = false
	DashVfx.calm(vfx)
	dropLamp(vfx)
end

function DashVfx.destroy(vfx: DashVfx)
	DashVfx.stop(vfx)
	vfx.Gather:Destroy()
end

return DashVfx
