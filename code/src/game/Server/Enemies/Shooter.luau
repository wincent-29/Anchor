--!strict
-- Senjata jarak jauh satu musuh darat: siap -> membidik -> menembak (beruntun) -> mengisi -> siap.
-- Tempat berdiri & boleh tidaknya menembak dari otak kelompok (Squad/Shooters); LandBrain yang menggerakkan badannya.
-- Selama membidik ia diam dan arahnya terkunci `Lock` dtk terakhir: di situlah sasaran bisa menghindar.
--   Shooter.new(shot)                       data senjatanya
--   Shooter.think(owner, target, now)       tiap keputusan AI; hasilnya perintah gerak
--   Shooter.tick(owner, squad, now)         tiap frame: melepas tembakan & selesai mengisi tepat waktu
--   Shooter.cancel(owner, now)              tersentak, mati, atau kehilangan sasaran
-- Kontrak Model: Attribute "Gun" = "Aim" | "Reload" | nil dan "GunSeconds" = lamanya (dibaca klien untuk animasi & kilat).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local ShotTypes = require(ReplicatedStorage.Shared.Config.EnemyShotsConfig)
local Flat = require(ReplicatedStorage.Shared.Utils.Flat)
local Squad = require(script.Parent.Parent.Squad)
local Sight = require(script.Parent.Parent.World.Sight)
local Projectiles = require(script.Parent.Projectiles)
local Targets = require(script.Parent.Targets)

local ShotsConfig = Config.EnemyShots

export type Gun = {
	Shot: ShotTypes.Shot,
	Phase: "Ready" | "Aim" | "Burst" | "Reload",
	Until: number, -- akhir fase ini; di fase Ready: boleh membidik lagi
	Left: number, -- sisa tembakan beruntun
	Target: Targets.Candidate?,
	Point: Vector3?, -- arah yang sudah terkunci
}
export type Owner = {
	Model: Model,
	Root: BasePart,
	Mind: Squad.Member,
	Gun: Gun?,
	Definition: { Height: number? },
}
-- Hold = diam menghadap Face; Move = ke Mind.Goal sambil menghadap Face; Approach = mendekat lewat jalur biasa.
export type Order = { Kind: "Hold" | "Move" | "Approach", Face: Vector3 }

local random = Random.new()

local Shooter = {}

function Shooter.new(shot: ShotTypes.Shot): Gun
	return { Shot = shot, Phase = "Ready", Until = 0, Left = 0, Target = nil, Point = nil }
end

local function show(owner: Owner, phase: string?, seconds: number)
	owner.Model:SetAttribute("GunSeconds", seconds)
	owner.Model:SetAttribute("Gun", phase)
end

local function isBusy(gun: Gun): boolean
	return gun.Phase == "Aim" or gun.Phase == "Burst"
end

function Shooter.busy(owner: Owner): boolean
	return owner.Gun ~= nil and isBusy(owner.Gun)
end

-- Bidikan batal. Pengisian yang sedang berjalan tetap berjalan.
function Shooter.cancel(owner: Owner, now: number)
	local gun = owner.Gun
	if not gun or not isBusy(gun) then
		return
	end
	gun.Phase = "Ready"
	gun.Until = now + ShotsConfig.BrokenAim
	gun.Target, gun.Point = nil, nil
	owner.Mind.Busy = false
	show(owner, nil, 0)
end

-- Ujung senjata; ditarik ke badan bila menembus dinding.
local function muzzle(owner: Owner, shot: ShotTypes.Shot): Vector3
	local root = owner.Root
	local height = owner.Definition.Height or root.Size.Y / Config.Enemies.LandSpawn.RootSize.Y * 5
	local point = root.CFrame:PointToWorldSpace(shot.Muzzle * height)
	return if Sight.clear(root.Position, point) then point else root.Position
end

local function bodyPoint(target: Targets.Candidate): Vector3
	return target.Root.Position + Vector3.new(0, ShotsConfig.AimHeight, 0)
end

-- Titik yang dituju, mendahului gerak datar sasaran sebesar `lead`.
local function aimPoint(owner: Owner, target: Targets.Candidate, shot: ShotTypes.Shot, lead: number): Vector3
	local point = bodyPoint(target)
	if lead <= 0 then
		return point
	end
	local flight = (point - owner.Root.Position).Magnitude / shot.Speed + shot.Lock
	return point + Flat.vector(target.Root.AssemblyLinearVelocity) * flight * lead
end

-- Kecepatan awal supaya lengkungannya lewat di `point`, lalu meleset sedikit.
local function launch(origin: Vector3, point: Vector3, shot: ShotTypes.Shot): Vector3
	local offset = point - origin
	local time = math.max(offset.Magnitude / shot.Speed, 0.02)
	local velocity = offset / time + Vector3.new(0, shot.Gravity * time / 2, 0)
	local spread = math.rad(shot.Spread) * math.sqrt(random:NextNumber())
	local roll = random:NextNumber(0, 2 * math.pi)
	local aimed = CFrame.lookAlong(Vector3.zero, velocity) * CFrame.Angles(0, 0, roll) * CFrame.Angles(spread, 0, 0)
	return aimed.LookVector * velocity.Magnitude
end

local function release(owner: Owner, gun: Gun, point: Vector3)
	local shot = gun.Shot
	local origin = muzzle(owner, shot)
	local velocities = {}
	for _ = 1, shot.Pellets do
		table.insert(velocities, launch(origin, point, shot))
	end
	Projectiles.fire(owner.Model, shot, origin, velocities)
end

function Shooter.tick(owner: Owner, squad: Squad.Squad, now: number)
	local gun = owner.Gun
	if not gun or gun.Phase == "Ready" then
		return
	end
	local shot = gun.Shot
	if gun.Phase == "Reload" then
		if now >= gun.Until then
			gun.Phase = "Ready"
			show(owner, nil, 0)
		end
		return
	end
	local target = gun.Target
	if not target or not target.Root.Parent then
		Shooter.cancel(owner, now)
		return
	end
	if not gun.Point and now >= gun.Until - shot.Lock then
		if gun.Phase == "Aim" and not Sight.clear(owner.Root.Position, target.Root.Position) then
			Shooter.cancel(owner, now)
			return
		end
		gun.Point = aimPoint(owner, target, shot, squad.Side.Lead)
	end
	if now < gun.Until then
		return
	end
	release(owner, gun, gun.Point :: Vector3)
	gun.Point = nil
	gun.Left -= 1
	if gun.Left > 0 then
		gun.Phase = "Burst"
		gun.Until = now + shot.BurstInterval
		return
	end
	gun.Phase = "Reload"
	gun.Target = nil
	gun.Until = squad:Finished(owner.Mind, shot.Reload, now)
	owner.Mind.SpotUntil = 0 -- sesudah menembak: pindah tempat sambil mengisi
	owner.Mind.Restless = true
	show(owner, "Reload", gun.Until - now)
end

function Shooter.think(owner: Owner, target: Targets.Candidate, now: number): Order
	local gun = owner.Gun :: Gun
	local mind = owner.Mind
	local point = target.Root.Position
	if isBusy(gun) then
		return { Kind = "Hold", Face = gun.Point or point }
	end
	local position = owner.Root.Position
	local shot = gun.Shot
	local sees = Flat.distance(position, point) <= shot.Range and Sight.clear(position, point)
	if sees then
		mind.InReachAt = now
		local ready = gun.Phase == "Ready" and now >= gun.Until
		if ready and mind.State == "Shoot" and mind.Token and not mind.Blocked then
			gun.Phase = "Aim"
			gun.Until = now + shot.Aim
			gun.Left = shot.Burst
			gun.Target, gun.Point = target, nil
			mind.Busy = true
			show(owner, "Aim", shot.Aim)
			return { Kind = "Hold", Face = point }
		end
	end
	if mind.Goal then
		return { Kind = "Move", Face = point }
	end
	return { Kind = if sees or mind.State == "Recover" then "Hold" else "Approach", Face = point }
end

return Shooter
