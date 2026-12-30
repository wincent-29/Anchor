--!strict
-- Suara & ketukan skill dash satu pemain: satu Part tak terlihat di kakinya memutar suara, efeknya di DashVfx. Semuanya
-- milik klien; keadaan skill dibaca dari Attribute (DashSkillSimulation).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local DashSkillSimulation = require(ReplicatedStorage.GameShared.DashSkillSimulation)
local SpatialAudio = require(script.Parent.Parent.SpatialAudio)
local DashVfx = require(script.Parent.DashVfx)

export type Rig = {
	Root: Part,
	Skill: any,
	Charge: AudioPlayer,
	Dash: { AudioPlayer },
	Hit: { AudioPlayer },
	Vfx: DashVfx.DashVfx,
	Body: BasePart?, -- HumanoidRootPart pemiliknya
	Phase: string, -- yang terakhir ditampilkan
	Time: number, -- detik phase "Dash" yang terakhir ditampilkan
	Ready: boolean, -- kilau "sudah penuh" sudah tampil
}

local SkillRig = {}

-- `calm` = milik pemain lain: efeknya lebih tenang.
function SkillRig.create(skill: any, parent: Instance, calm: boolean): Rig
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

	local rig: Rig = {
		Root = root,
		Skill = skill,
		Charge = SpatialAudio.sound(skill.Sound.Charge, speaker),
		Dash = sounds(skill.Sound.Dash),
		Hit = sounds(skill.Sound.Hit),
		Vfx = DashVfx.create(skill.Vfx, calm),
		Body = nil,
		Phase = "",
		Time = 0,
		Ready = false,
	}
	root.Parent = parent
	return rig
end

function SkillRig.destroy(rig: Rig)
	DashVfx.destroy(rig.Vfx)
	rig.Root:Destroy()
end

local function stopCharge(rig: Rig)
	if rig.Charge.IsPlaying then
		TweenService:Create(rig.Charge, TweenInfo.new(rig.Skill.Sound.ChargeFade), { Volume = 0 }):Play()
	end
end

local function enter(rig: Rig, phase: string, character: Model)
	if phase == "Charge" then
		rig.Ready = false
		rig.Charge.Volume = rig.Skill.Sound.Charge.Volume
		SpatialAudio.play(rig.Charge, rig.Skill.Sound.PitchVariation)
		DashVfx.charge(rig.Vfx, character)
	else
		stopCharge(rig)
		if phase == "" then
			DashVfx.stop(rig.Vfx)
		end
	end
	rig.Phase, rig.Time = phase, -1
end

local function updateDash(rig: Rig, elapsed: number, root: BasePart, humanoid: Humanoid)
	local skill, vfx = rig.Skill, rig.Vfx
	-- Koreksi server bisa memundurkan waktu; tiap ketukan tetap sekali.
	local before, now = rig.Time, math.max(elapsed, rig.Time)
	rig.Time = now
	local function passed(at: number): boolean
		return before < at and now >= at
	end
	local dashEnd = skill.DashDelay + skill.DashTime
	if passed(skill.DashDelay) then
		SpatialAudio.play(rig.Dash[math.random(#rig.Dash)], skill.Sound.PitchVariation)
		DashVfx.launch(vfx, root)
	end
	if passed(skill.Vfx.SlashAt) then
		DashVfx.slash(vfx, root)
	end
	if passed(skill.Vfx.TrailAt) then
		DashVfx.trail(vfx)
	end
	if passed(dashEnd) then
		DashVfx.land(vfx, root)
	end
	if passed(dashEnd + skill.Vfx.TrailLinger) then
		DashVfx.calm(vfx)
	end
	if now >= skill.DashDelay and now < dashEnd then
		DashVfx.rush(vfx, root, humanoid.FloorMaterial ~= Enum.Material.Air)
	end
	DashVfx.follow(vfx, if now >= skill.DashDelay then 1 else skill.Vfx.Light.Charged)
end

-- Cocokkan tampilan dengan keadaan pemain; dipanggil tiap frame.
function SkillRig.update(rig: Rig, character: Model, root: BasePart, humanoid: Humanoid)
	local skill = rig.Skill
	local phase = (root:GetAttribute("SkillPhase") or "") :: string
	local elapsed = time() - ((root:GetAttribute("SkillStartAt") or 0) :: number)
	rig.Body = root
	if phase ~= rig.Phase then
		enter(rig, phase, character)
	end
	rig.Root.CFrame = CFrame.new(root.Position - Vector3.new(0, root.Size.Y / 2 + humanoid.HipHeight, 0))
	if phase == "Charge" then
		if not rig.Ready and elapsed >= skill.ChargeTime then
			rig.Ready = true
			DashVfx.ready(rig.Vfx)
		end
		DashVfx.follow(rig.Vfx, skill.Vfx.Light.Charged * math.clamp(elapsed / skill.ChargeTime, 0, 1))
	elseif phase == "Dash" then
		updateDash(rig, elapsed, root, humanoid)
	end
end

-- `order` = musuh ke berapa dalam dash ini; nadanya makin naik.
function SkillRig.hit(rig: Rig, order: number, position: Vector3)
	SpatialAudio.play(rig.Hit[math.min(order, #rig.Hit)], rig.Skill.Sound.PitchVariation)
	DashVfx.hit(rig.Vfx, rig.Body, position)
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
