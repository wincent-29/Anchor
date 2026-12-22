--!strict
-- Charge Forth: musuh yang tertangkap terbawa di ujung tombak selama berlari, lalu didorong lepas. Mastery (WallTier):
-- menabrak dinding = damage tambahan. Angka: Config.Moves.BoardingPike.Extra. Kontrak modul: MoveHitService.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage.Shared.Net)
local CombatService = require(script.Parent.Parent.Services.CombatService)

local BoardingPike = {}

-- Dipanggil Knock saat badan musuh berhenti di dinding; bisa terjadi setelah geraknya selesai.
local function onWall(context: any, model: Model): (() -> ())?
	local extra = context.Set.Extra
	if context.Tool.Tier < extra.WallTier then
		return nil
	end
	return function()
		local body = model.PrimaryPart
		if context.Data.Walled[model] or not body or not context.Player.Parent then
			return
		end
		if not CombatService:IsTarget(model, "Enemy") then
			return
		end
		context.Data.Walled[model] = true
		local position = body.Position
		local _, killed = CombatService:Damage(
			model,
			context.Damage * extra.WallDamage,
			{ Position = position, Attacker = context.Player }
		)
		if not killed then
			CombatService:Push(model, { Stagger = extra.WallStagger })
		end
		Net.event("CombatEvent"):FireAllClients({
			Type = "MoveHit",
			Attacker = context.Player,
			Set = context.State.Set,
			MoveId = context.State.Id,
			HitIndex = extra.WallHitIndex,
			Order = context.Count,
			Position = position,
			Killed = killed == true,
		})
	end
end

function BoardingPike.OnStart(context: any)
	context.Data.Carried = {}
	context.Data.Walled = {}
end

function BoardingPike.OnHit(context: any, model: Model, hit: any, _point: Vector3, killed: boolean)
	local hits, extra, data = context.State.Move.Hits, context.Set.Extra, context.Data
	if killed or not context.State.IsSkill then
		return
	end
	if hit == hits[extra.CarryHit] then
		if #data.Carried < extra.CarryMax then
			table.insert(data.Carried, model)
		end
	elseif hit == hits[extra.ShoveHit] then
		CombatService:Push(model, {
			Direction = context.State.Direction,
			Distance = extra.ShovePush,
			Time = extra.ShoveTime,
			Stagger = extra.ShoveStagger,
			OnWall = onWall(context, model),
		})
	end
end

function BoardingPike.OnStep(context: any)
	local state, extra = context.State, context.Set.Extra
	if not state.IsSkill or state.Time >= state.Move.Hits[extra.ShoveHit].From then
		return
	end
	local motion = state.Move.Motion[1]
	local runSpeed = motion.Distance / (motion.To - motion.From)
	for _, model in context.Data.Carried do
		local body = model.PrimaryPart
		if not body or not CombatService:IsTarget(model, "Enemy") then
			continue -- mati atau hilang di tengah jalan
		end
		local ahead = (body.Position - context.Root.Position):Dot(state.Direction)
		local speed = math.clamp(runSpeed + (extra.CarryAhead - ahead) * extra.CarryPull, 0, extra.CarryMaxSpeed)
		CombatService:Push(model, {
			Direction = state.Direction,
			-- Knock mulai dari 2x kecepatan rata-rata, jadi jaraknya setengah supaya kecepatan awalnya = speed.
			Distance = speed * extra.CarryTime / 2,
			Time = extra.CarryTime,
			OnWall = onWall(context, model),
		})
	end
end

return BoardingPike
