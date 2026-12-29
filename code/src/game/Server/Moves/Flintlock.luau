--!strict
-- Ricochet Shot: peluru yang mengenai musuh memantul berturut-turut ke musuh terdekat berikutnya (tiap musuh kena sekali,
-- tertahan dinding, kapal tidak dihitung). Angka: Config.Moves.Flintlock.Extra. Kontrak modul: MoveHitService.
-- Siaran pantulan = "MoveHit" biasa + `From` (titik asal pantulan, untuk garis pelurunya).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ModelReach = require(ReplicatedStorage.GameShared.ModelReach)
local Net = require(ReplicatedStorage.Shared.Net)
local CombatService = require(script.Parent.Parent.Services.CombatService)
local ShotCast = require(script.Parent.Parent.World.ShotCast)

local Flintlock = {}

local function nearest(from: Vector3, range: number, struck: { [Model]: boolean }): (Model?, Vector3?)
	local best: Model? = nil
	local bestPoint: Vector3? = nil
	local bestDistance = range
	for _, model in CombatService:GetModels("Enemy") do
		if struck[model] or CombatService:IsKind(model, "Ship") then
			continue
		end
		local point, distance = ModelReach.closest(model, from)
		if point and distance <= bestDistance and not ShotCast.covered(from, point) then
			best, bestPoint, bestDistance = model, point, distance
		end
	end
	return best, bestPoint
end

local function bounce(context: any)
	local extra, data = context.Set.Extra, context.Data
	local from: Vector3 = data.From
	local model, point = nearest(from, extra.BounceRange, data.Struck)
	if not model or not point then
		data.Next = nil
		return
	end
	-- Kena di tengah badan, bukan di tepi terdekatnya, supaya garis pantulannya terbaca.
	local body = model.PrimaryPart
	local target = if body then body.Position else point
	data.Struck[model] = true
	data.Bounces += 1
	context.Count += 1
	local damage = context.Damage * extra.BounceDamage
	local _, killed = CombatService:Damage(model, damage, { Position = target, Attacker = context.Player })
	if not killed then
		CombatService:Push(model, { Stagger = extra.BounceStagger })
	end
	Net.event("CombatEvent"):FireAllClients({
		Type = "MoveHit",
		Attacker = context.Player,
		Set = context.State.Set,
		MoveId = context.State.Id,
		HitIndex = 1,
		Order = context.Count,
		Position = target,
		From = from,
		Killed = killed == true,
	})
	data.From = target
	data.Next = if data.Bounces < extra.Bounces then context.State.Time + extra.BounceDelay else nil
end

function Flintlock.OnHit(context: any, model: Model, _hit: any, point: Vector3, _killed: boolean)
	if not context.State.IsSkill then
		return
	end
	local data = context.Data
	data.Struck = { [model] = true }
	data.Bounces = 0
	data.From = point
	data.Next = context.State.Time + context.Set.Extra.BounceDelay
end

function Flintlock.OnStep(context: any)
	local at = context.Data.Next
	if at and context.State.Time >= at then
		bounce(context)
	end
end

return Flintlock
