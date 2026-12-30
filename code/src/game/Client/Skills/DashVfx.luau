--!strict
-- Efek visual skill dash satu pemain (dipanggil SkillRig; suara tetap di sana). Angka: ToolSkillsConfig.<Skill>.Vfx.
-- Gayanya sama dengan jurus Dual Dagger: lampu mengikuti bilah, satu sabit singkat, jejak tipis, garis angin, debu.
-- Menahan: lampu tumbuh. Penuh: kilau di ujung bilah.

local Fx = require(script.Parent.Parent.Vfx.Fx)
local BladeFx = require(script.Parent.Parent.Vfx.BladeFx)
local LightPool = require(script.Parent.Parent.Vfx.LightPool)
local SlashArc = require(script.Parent.Parent.Vfx.SlashArc)

export type DashVfx = {
	Look: any,
	Calm: boolean,
	Character: Model?,
	Blade: BasePart?,
	Trail: Trail?,
	Lamp: LightPool.Lamp?,
	Hits: number,
}

local DashVfx = {}

function DashVfx.create(look: any, calm: boolean): DashVfx
	return { Look = look, Calm = calm, Character = nil, Blade = nil, Trail = nil, Lamp = nil, Hits = 0 }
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
	local trail = Fx.trail(blade, vfx.Look.Trail.Info, vfx.Look.Trail.Portion)
	trail.Name = "DashTrail"
	vfx.Trail = trail
end

local function dropLamp(vfx: DashVfx)
	if vfx.Lamp then
		vfx.Lamp.stop()
		vfx.Lamp = nil
	end
end

local function dust(vfx: DashVfx, root: BasePart, name: string)
	local look = vfx.Look.Dust[name]
	Fx.dust(root.Position, look.Count, look.Speed, look.Size, vfx.Calm, { vfx.Character :: any })
end

function DashVfx.charge(vfx: DashVfx, character: Model)
	attach(vfx, character)
	local blade = vfx.Blade
	if not blade then
		return
	end
	dropLamp(vfx)
	local light = vfx.Look.Light
	local lamp = LightPool.hold(bladeTip(blade), if vfx.Calm then light.Level - 1 else light.Level, light.Color)
	lamp.level(0)
	vfx.Lamp = lamp
end

-- Tahanan sudah penuh.
function DashVfx.ready(vfx: DashVfx)
	if vfx.Blade then
		BladeFx.glint(bladeTip(vfx.Blade), vfx.Look.Glint, vfx.Calm)
	end
end

function DashVfx.launch(vfx: DashVfx, root: BasePart)
	vfx.Hits = 0
	dust(vfx, root, "Dash")
	BladeFx.wind(root.Position, root.CFrame.LookVector, vfx.Look.Wind, vfx.Calm)
end

function DashVfx.slash(vfx: DashVfx, root: BasePart)
	local look = vfx.Look.Arc
	local offset = CFrame.new(0, look.Lift, -look.Ahead) * CFrame.Angles(0, 0, math.rad(look.Tilt))
	SlashArc.play(root.CFrame * offset, look, vfx.Calm, root)
end

function DashVfx.trail(vfx: DashVfx)
	if vfx.Trail then
		vfx.Trail.Enabled = true
	end
end

function DashVfx.land(vfx: DashVfx, root: BasePart)
	dust(vfx, root, "Skid")
	local glow = vfx.Look.Glow
	local ahead = root.Position + root.CFrame.LookVector * glow.Ahead
	local point = Fx.ground(ahead, { vfx.Character :: any })
	if point then
		Fx.glow(point, glow.Size, glow.Color, glow.Life, vfx.Calm)
	end
	dropLamp(vfx)
end

function DashVfx.calm(vfx: DashVfx)
	if vfx.Trail then
		vfx.Trail.Enabled = false
	end
end

-- `strength` = 0..1 terang lampu bilah.
function DashVfx.follow(vfx: DashVfx, strength: number)
	if vfx.Blade and vfx.Lamp then
		vfx.Lamp.move(bladeTip(vfx.Blade) + Vector3.new(0, vfx.Look.Light.Lift, 0))
		vfx.Lamp.level(strength)
	end
end

function DashVfx.hit(vfx: DashVfx, position: Vector3)
	local look = vfx.Look
	vfx.Hits += 1
	BladeFx.cut(position, if vfx.Hits % 2 == 0 then -look.Cut.Tilt else look.Cut.Tilt, look.Cut, vfx.Calm)
	Fx.flash(position, look.Light.Level, look.Light.Color, vfx.Calm)
end

-- Skill selesai atau batal di fase mana pun.
function DashVfx.stop(vfx: DashVfx)
	DashVfx.calm(vfx)
	dropLamp(vfx)
end

return DashVfx
