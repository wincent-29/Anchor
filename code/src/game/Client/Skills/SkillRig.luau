--!strict
-- Suara & efek skill dash satu pemain: satu Part tak terlihat di kakinya (pemutar suara, debu, percikan) + jejak di
-- bilah tool yang sedang dipegang. Semuanya milik klien; keadaan skill dibaca dari Attribute (DashSkillSimulation).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local DashSkillSimulation = require(ReplicatedStorage.GameShared.DashSkillSimulation)
local SpatialAudio = require(script.Parent.Parent.SpatialAudio)

local STEEL = Color3.fromRGB(236, 242, 250)
local SPARK = Color3.fromRGB(255, 226, 170)
local DUST = Color3.fromRGB(206, 190, 160)

export type Rig = {
	Root: Part,
	Skill: any,
	Charge: AudioPlayer,
	Dash: { AudioPlayer },
	Hit: { AudioPlayer },
	Dust: ParticleEmitter,
	Sparks: ParticleEmitter,
	SparkPoint: Attachment,
	Trail: Trail?,
	Blade: BasePart?,
	Phase: string, -- yang terakhir ditampilkan
	Ready: boolean, -- kilau "sudah penuh" sudah tampil
	Dashed: boolean, -- suara & debu dash sudah mulai
	Landed: boolean,
}

local SkillRig = {}

local function emitter(parent: Instance, name: string, props: { [string]: any }): ParticleEmitter
	local result = Instance.new("ParticleEmitter")
	result.Name = name
	result.Enabled = false
	for key, value in props do
		(result :: any)[key] = value
	end
	result.Parent = parent
	return result
end

function SkillRig.create(skill: any, parent: Instance): Rig
	local root = Instance.new("Part")
	root.Name = "SkillRig"
	root.Anchored = true
	root.CanCollide, root.CanQuery, root.CanTouch = false, false, false
	root.Transparency = 1
	root.Size = Vector3.new(2, 0.2, 2)

	local speaker = SpatialAudio.speaker(root, skill.Sound.Range)
	local function sounds(cues: { any }): { AudioPlayer }
		local list = {}
		for _, cue in cues do
			table.insert(list, SpatialAudio.sound(cue, speaker))
		end
		return list
	end

	local sparkPoint = Instance.new("Attachment")
	sparkPoint.Parent = root
	local rig: Rig = {
		Root = root,
		Skill = skill,
		Charge = SpatialAudio.sound(skill.Sound.Charge, speaker),
		Dash = sounds(skill.Sound.Dash),
		Hit = sounds(skill.Sound.Hit),
		Dust = emitter(root, "Dust", {
			Texture = "rbxasset://textures/particles/smoke_main.dds",
			Color = ColorSequence.new(DUST),
			Rate = skill.Vfx.DustRate,
			Lifetime = NumberRange.new(0.35, 0.7),
			Speed = NumberRange.new(2, 5),
			SpreadAngle = Vector2.new(60, 60),
			Drag = 4,
			Rotation = NumberRange.new(0, 360),
			Size = NumberSequence.new(0.8, 2.2),
			Transparency = NumberSequence.new(0.65, 1),
		}),
		Sparks = emitter(sparkPoint, "Sparks", {
			Texture = "rbxasset://textures/particles/sparkles_main.dds",
			Color = ColorSequence.new(SPARK),
			Lifetime = NumberRange.new(0.12, 0.28),
			Speed = NumberRange.new(12, 24),
			SpreadAngle = Vector2.new(180, 180),
			Drag = 5,
			LightEmission = 0.7,
			LightInfluence = 0,
			Size = NumberSequence.new(0.45, 0),
		}),
		SparkPoint = sparkPoint,
		Trail = nil,
		Blade = nil,
		Phase = "",
		Ready = false,
		Dashed = false,
		Landed = false,
	}
	root.Parent = parent
	return rig
end

-- Pasang jejak di Part "Blade" tool yang sekarang dipegang (modelnya berganti tiap kali tool dipegang ulang).
local function attachTrail(rig: Rig, character: Model)
	local tool = character:FindFirstChild("EquippedTool")
	local blade = tool and tool:FindFirstChild("Blade")
	if not blade or not blade:IsA("BasePart") or blade == rig.Blade then
		return
	end
	local near, tip = Instance.new("Attachment"), Instance.new("Attachment")
	near.Position = Vector3.new(0, 0, blade.Size.Z * (rig.Skill.Vfx.TrailWidth - 0.5))
	tip.Position = Vector3.new(0, 0, -blade.Size.Z / 2)
	near.Parent, tip.Parent = blade, blade
	local trail = Instance.new("Trail")
	trail.Name = "SlashTrail"
	trail.Attachment0, trail.Attachment1 = tip, near
	trail.Color = ColorSequence.new(STEEL)
	trail.Transparency = NumberSequence.new(rig.Skill.Vfx.TrailTransparency, 1)
	trail.Lifetime = rig.Skill.Vfx.TrailLifetime
	trail.MinLength = 0.05
	trail.LightEmission = 0.35
	trail.Enabled = false
	trail.Parent = blade
	rig.Blade, rig.Trail = blade, trail
end

local function sparkAt(rig: Rig, position: Vector3, count: number)
	rig.SparkPoint.WorldPosition = position
	rig.Sparks:Emit(count)
end

local function stopCharge(rig: Rig)
	if rig.Charge.IsPlaying then
		TweenService:Create(rig.Charge, TweenInfo.new(rig.Skill.Sound.ChargeFade), { Volume = 0 }):Play()
	end
end

-- Cocokkan tampilan dengan keadaan pemain; dipanggil tiap frame.
function SkillRig.update(rig: Rig, character: Model, root: BasePart, humanoid: Humanoid)
	local skill = rig.Skill
	local phase = (root:GetAttribute("SkillPhase") or "") :: string
	local elapsed = time() - ((root:GetAttribute("SkillStartAt") or 0) :: number)
	if phase ~= rig.Phase then
		if phase == "Charge" then
			attachTrail(rig, character)
			rig.Ready, rig.Dashed, rig.Landed = false, false, false
			rig.Charge.Volume = skill.Sound.Charge.Volume
			SpatialAudio.play(rig.Charge, skill.Sound.PitchVariation)
		else
			stopCharge(rig)
		end
		rig.Phase = phase
	end
	rig.Root.CFrame = CFrame.new(root.Position - Vector3.new(0, root.Size.Y / 2 + humanoid.HipHeight, 0))

	local blade = rig.Blade
	if phase == "Charge" and not rig.Ready and elapsed >= skill.ChargeTime then
		rig.Ready = true
		if blade then
			sparkAt(rig, (blade.CFrame * CFrame.new(0, 0, -blade.Size.Z / 2)).Position, skill.Vfx.ReadySparks)
		end
	end
	if phase == "Dash" and not rig.Dashed and elapsed >= skill.DashDelay then
		rig.Dashed = true
		SpatialAudio.play(rig.Dash[math.random(#rig.Dash)], skill.Sound.PitchVariation)
	end
	local dashEnd = skill.DashDelay + skill.DashTime
	if phase == "Dash" and not rig.Landed and elapsed >= dashEnd then
		rig.Landed = true
		rig.Dust:Emit(skill.Vfx.DustLand)
	end
	rig.Dust.Enabled = phase == "Dash"
		and elapsed >= skill.DashDelay
		and elapsed < dashEnd
		and humanoid.FloorMaterial ~= Enum.Material.Air
	if rig.Trail then
		rig.Trail.Enabled = phase == "Dash" and elapsed < dashEnd + skill.Vfx.TrailLinger
	end
end

-- `order` = musuh ke berapa dalam dash ini; nadanya makin naik.
function SkillRig.hit(rig: Rig, order: number, position: Vector3)
	SpatialAudio.play(rig.Hit[math.min(order, #rig.Hit)], rig.Skill.Sound.PitchVariation)
	sparkAt(rig, position, rig.Skill.Vfx.HitSparks)
end

-- 0..1 seberapa kuat dash terasa sekarang (dipakai kamera): 1 saat melesat, 0 di luar itu.
function SkillRig.rush(skill: any, root: BasePart): number
	if root:GetAttribute("SkillPhase") ~= "Dash" then
		return 0
	end
	local elapsed = time() - (root:GetAttribute("SkillStartAt") :: number)
	local travelled = DashSkillSimulation.travel(skill, elapsed)
	return if travelled > 0 and travelled < skill.Distance then 1 else 0
end

return SkillRig
