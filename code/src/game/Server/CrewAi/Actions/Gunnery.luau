--!strict
-- Tembakkan meriam kosong ke kapal musuh yang sudah menyerang (bagian dari DeckWork). Semua Role bisa; ability
-- FreeCannonballChance bisa menghemat peluru. Meriam yang diduduki pemain langsung ditinggalkan.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CannonService = require(script.Parent.Parent.Parent.Services.CannonService)
local EnemyShipService = require(script.Parent.Parent.Parent.Services.EnemyShipService)
local Bag = require(script.Parent.Parent.Bag)
local Body = require(script.Parent.Parent.Body)
local Crew = require(script.Parent.Parent.Crew)
local Deck = require(script.Parent.Parent.Deck)
local Strength = require(script.Parent.Parent.Strength)
local Supply = require(script.Parent.Parent.Supply)
local Types = require(script.Parent.Parent.Types)

local CrewConfig = Config.AICrew
local GunConfig = CrewConfig.Cannon
local CannonConfig = Config.Combat.Cannon
local BALL = "Cannonball"

local random = Random.new()

local Gunnery = {}

-- Meriam kosong yang menjangkau musuh terdekat. Meriam yang sudah dipegang AI ini didahulukan.
local function pick(crew: Types.Crew): (Model?, BasePart?)
	local hostile = EnemyShipService:GetHostile()
	if #hostile == 0 then
		return nil, nil
	end
	local bestCannon: Model? = nil
	local bestTarget: BasePart? = nil
	local bestDistance = math.huge
	for _, cannon in CannonService:GetCannons() do
		if CannonService:IsVacant(cannon) and Crew.isFree(crew, cannon) then
			local held = if Crew.holds(crew, cannon) then GunConfig.HeldBonus else 0
			for _, hull in hostile do
				local distance = (hull.Position - cannon:GetPivot().Position).Magnitude
				if
					distance <= GunConfig.Range
					and distance - held < bestDistance
					and CannonService:CanReach(cannon, hull.Position)
				then
					bestCannon, bestTarget, bestDistance = cannon, hull, distance - held
				end
			end
		end
	end
	return bestCannon, bestTarget
end

-- Titik bidik: posisi musuh saat peluru tiba, sedikit meleset.
local function aimAt(cannon: Model, target: BasePart): Vector3
	local velocity = target.AssemblyLinearVelocity * Vector3.new(1, 0, 1)
	local flight = (target.Position - cannon:GetPivot().Position).Magnitude / Config.Combat.Cannonball.Speed
	local angle = random:NextNumber(0, 2 * math.pi)
	local scatter = GunConfig.Spread * math.sqrt(random:NextNumber())
	return target.Position + velocity * flight + Vector3.new(math.cos(angle), 0, math.sin(angle)) * scatter
end

-- true bila sedang mengurus meriam.
function Gunnery.step(crew: Types.Crew): boolean
	local hull = Deck.hull()
	local cannon, target = pick(crew)
	if not hull or not cannon or not target then
		return false
	end
	Crew.claim(crew, cannon)
	local supply = Supply.ensure(crew, BALL, CannonConfig.AmmoPerShot)
	if supply == "Empty" then
		Crew.say(crew, "NoCannonball", CrewConfig.Supply.AskSeconds)
		return false
	elseif supply == "Fetching" then
		return true
	end
	Crew.show(crew, "Gunning")
	local stand = hull.CFrame:PointToObjectSpace(CannonService:GetStand(cannon))
	if not Body.walkDeck(crew.Body, stand, CrewConfig.Stats.WalkSpeed) then
		return true
	end
	Body.face(crew.Body, target.Position)
	if
		CannonService:IsReady(cannon)
		and Crew.work(crew, cannon, GunConfig.AimSeconds)
		and CannonService:FireFor(cannon, aimAt(cannon, target), GunConfig.DamageRatio)
	then
		if Strength.savesCannonball(crew.Ability, random:NextNumber()) then
			Crew.say(crew, "SavedCannonball")
		else
			Bag.take(crew, BALL, CannonConfig.AmmoPerShot)
		end
	end
	return true
end

return Gunnery
