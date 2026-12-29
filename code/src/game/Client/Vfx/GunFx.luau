--!strict
-- Suara & efek bersama senjata api (Client/Moves/<senjata api>): mangkuk mesiu, letusan + lampu, butir menyebar, asap, isi ulang, kena.
-- GunFx.new(Config.Moves.<Tool>.Effects) -> fungsi untuk Cues, plus Stop, Hit, & Assets (kontrak: MoveEffectController).

local Debris = game:GetService("Debris")
local Workspace = game:GetService("Workspace")

local SpatialAudio = require(script.Parent.Parent.SpatialAudio)
local CameraKick = require(script.Parent.CameraKick)
local Fx = require(script.Parent.Fx)
local Pellets = require(script.Parent.Pellets)

local RELOAD_CLEANUP = 3 -- dtk sampai titik suara isi ulang dihapus

local GunFx = {}

function GunFx.new(Effects: any)
	local function pick(name: string): any
		local cues = Effects.Sounds[name]
		return cues[math.random(#cues)]
	end

	local function aimOf(context: any): Vector3
		local aim = context.State.Aim
		return if aim.Magnitude > 0.5 then aim.Unit else context.State.Direction
	end

	-- Titik bernama di model senapan ("Muzzle", "Pan"); di depan badan bila model belum punya.
	local function pointOf(context: any, name: string): Vector3
		local model: Instance? = context.Tool
		local point = model and model:FindFirstChild(name, true)
		if point and point:IsA("Attachment") then
			return point.WorldPosition
		end
		return context.Root.Position + aimOf(context) * Effects.MuzzleFallback
	end

	local function puff(context: any, name: string, point: string)
		local info = Effects[name]
		Fx.burst(CFrame.new(pointOf(context, point)), info.Count, info.Props, context.Calm)
	end

	-- Garis peluru: dari moncong ke titik pertama yang tertembak (hanya gambar; kena atau tidak ditentukan server).
	local function tracer(context: any, muzzle: Vector3, info: any)
		local origin = context.Root.Position + Vector3.yAxis * info.Height
		local path = aimOf(context) * info.Range
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = { context.Character }
		params.IgnoreWater = true
		local result = Workspace:Raycast(origin, path, params)
		Fx.tracer(muzzle, if result then result.Position else origin + path, info.Width, info.Life)
	end

	local function fire(context: any)
		local shot = Effects.Shots[context.State.Id]
		local aim = aimOf(context)
		local muzzle = pointOf(context, "Muzzle")
		local cframe = CFrame.lookAlong(muzzle, aim)
		for _, layer in shot.Layers do
			Fx.burst(cframe, layer.Count, layer.Props, context.Calm)
		end
		local lamp = muzzle + aim * Effects.LightAhead + Vector3.new(0, Effects.LightLift, 0)
		Fx.flash(lamp, shot.Light, Effects.Color, context.Calm)
		local ground = Fx.ground(muzzle, { context.Character })
		if ground then
			Fx.glow(ground, shot.Glow.Size, Effects.Color, shot.Glow.Life, context.Calm)
		end
		Fx.sound(muzzle, pick(shot.Sound), shot.Range, Effects.Pitch)
		if shot.Tracer then
			tracer(context, muzzle, shot.Tracer)
		end
		if shot.Pellets then
			local hit = context.State.Move.Hits[1] -- kerucut damage-nya sendiri, jadi gambar & kenyataan selalu sama lebar
			Pellets.fire(muzzle, context.Root.Position, aim, hit, shot.Pellets, context.Calm, { context.Character })
		end
		if shot.Fov and not context.Calm then
			CameraKick.fov(shot.Fov[1], shot.Fov[2])
		end
	end

	local function shake(context: any)
		if not context.Calm then
			local info = Effects.Shots[context.State.Id].Shake
			CameraKick.shake(info[1], info[2])
		end
	end

	-- Bunyi isi ulang menempel di badan & disimpan, supaya berhenti bila dipotong Powder Kick.
	local function reload(context: any)
		local anchor = Instance.new("Attachment")
		anchor.Name = "Reload"
		anchor.Parent = context.Root
		Debris:AddItem(anchor, RELOAD_CLEANUP)
		local player = SpatialAudio.sound(pick("Reload"), SpatialAudio.speaker(anchor, Effects.ReloadRange))
		SpatialAudio.play(player, 0)
		context.Data.Reload = anchor
	end

	local function wisp(context: any)
		puff(context, "Wisp", "Muzzle")
	end

	local function pan(context: any)
		puff(context, "Pan", "Pan")
		Fx.flash(pointOf(context, "Pan"), 1, Effects.Color, context.Calm)
	end

	-- Jurus: bunyi mengokang, lalu kilau di moncong sebagai aba-aba sebelum meletus.
	local function ready(context: any)
		Fx.sound(pointOf(context, "Pan"), pick("Ready"), Effects.ReloadRange, Effects.Pitch)
	end

	local function glint(context: any)
		puff(context, "Glint", "Muzzle")
		Fx.flash(pointOf(context, "Muzzle"), 1, Effects.Color, context.Calm)
	end

	-- Lampu tembakan padam sendiri; yang bisa tertinggal hanya bunyi isi ulang.
	local function stop(context: any)
		local anchor = context.Data.Reload
		if anchor then
			context.Data.Reload = nil
			anchor:Destroy()
		end
	end

	local function hit(context: any, data: any)
		local away = data.Position - context.Root.Position
		local direction = if away.Magnitude > 0.1 then -away.Unit else Vector3.yAxis
		Fx.sparks(data.Position, direction, Effects.HitSparks[data.MoveId] or 1, context.Calm)
		if data.Order <= Effects.HitSounds then
			Fx.sound(data.Position, pick("Hit"), Effects.HitRange, Effects.Pitch)
		end
	end

	local assets: { string } = {}
	for _, cues in Effects.Sounds do
		for _, cue in cues do
			table.insert(assets, cue.Asset)
		end
	end

	return {
		pan = pan,
		fire = fire,
		shake = shake,
		wisp = wisp,
		reload = reload,
		ready = ready,
		glint = glint,
		Stop = stop,
		Hit = hit,
		Assets = assets,
	}
end

return GunFx
