--!strict
-- FortGuardService: guard yang sudah ikut kru. Berjaga di posnya, dan bersama-sama melawan musuh darat yang masuk
-- Fortress lewat otak kelompok yang sama dengan kru AI (Squad/Team, CrewAi/Duel). Angka: FortGuardsConfig.
-- Tumbang -> ditolong pemain / kru AI, atau kembali ke posnya setelah Life.RespawnSeconds.
-- Belum ada: menambal, menduduki meriam, menolong teman, naik level (vault Design/Entities_and_AI 1.2).
-- Kontrak: ReplicatedStorage.FortGuards > Configuration per guard (Name = GuardId, Attribute DisplayName, Island, Health,
--   MaxHealth, State (nil | "Downed" | "Dead"), StateEndsAt).
--   Workspace.World.FortGuard > Model "<GuardId>" (Tag "FortGuard", Attribute DisplayName, Health, MaxHealth, Post).
-- Tiap guard hanya sekali per sesi: Add mengembalikan false bila sudah ada.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local Body = require(script.Parent.Parent.CrewAi.Body)
local CrewTypes = require(script.Parent.Parent.CrewAi.Types)
local Duel = require(script.Parent.Parent.CrewAi.Duel)
local Places = require(script.Parent.Parent.CrewAi.Places)
local Vitals = require(script.Parent.Parent.CrewAi.Vitals)
local Targets = require(script.Parent.Parent.Enemies.Targets)
local Squad = require(script.Parent.Parent.Squad)
local Team = require(script.Parent.Parent.Squad.Team)
local CombatService = require(script.Parent.CombatService)
local WorldService = require(script.Parent.WorldService)

local GuardConfig = Config.FortGuards
local Posts = Config.IslandQuests.FortGuards.Posts

local TAG = "FortGuard"
local SQUAD_NAME = "FortGuards"
local TEST_PREFIX = "TestGuard"

type Guard = CrewTypes.Patient & {
	Id: string,
	Post: number,
	Fighter: Duel.Fighter,
	Fighting: boolean,
}

local FortGuardService = {}

local records: Folder
local guards: { [string]: Guard } = {}
local accumulator = 0

local function fortGround(): BasePart
	return WorldService:GetFortress().PrimaryPart :: BasePart
end

local function freePost(): number?
	local used: { [number]: boolean } = {}
	for _, guard in guards do
		used[guard.Post] = true
	end
	for index = 1, #Posts do
		if not used[index] then
			return index
		end
	end
	return nil
end

local function postPosition(post: number): Vector3
	return (WorldService:GetFortressTop() * CFrame.new(Posts[post])).Position
end

local function weaponDamage(): number
	local melee = Config.Tools.Tools[GuardConfig.Weapon].Melee
	return if melee then melee.Damage * GuardConfig.DamageRatio else 0
end

local function stopFighting(guard: Guard)
	if guard.Fighting then
		guard.Fighting = false
		Duel.stop(guard.Fighter)
		Body.stop(guard.Body)
	end
end

local function toPost(guard: Guard)
	Body.placeOnLand(guard.Body, fortGround(), postPosition(guard.Post))
end

local function damage(guard: Guard, amount: number, attacker: Model?)
	Squad.hit(guard.Fighter.Mind, amount / GuardConfig.MaxHealth, attacker, os.clock())
	if Vitals.damage(guard, amount) then
		stopFighting(guard)
	end
end

function FortGuardService:Has(guardId: string): boolean
	return records:FindFirstChild(guardId) ~= nil
end

function FortGuardService:Add(guardId: string, displayName: string, islandName: string): boolean
	local post = freePost()
	if FortGuardService:Has(guardId) then
		return false
	end
	local place = post or #Posts -- semua pos terisi: berbagi pos terakhir
	local color = GuardConfig.Colors[(place - 1) % #GuardConfig.Colors + 1]
	local body = Body.newOnLand(guardId, color, GuardConfig.WalkSpeed, TAG, fortGround(), postPosition(place))
	local model = body.Model
	model:SetAttribute("DisplayName", displayName)
	model:SetAttribute("Post", place)

	local record = Instance.new("Configuration")
	record.Name = guardId
	record:SetAttribute("DisplayName", displayName)
	record:SetAttribute("Island", islandName)
	-- Bar HP di atas kepala membaca Model.
	for _, name in { "Health", "MaxHealth" } do
		record:GetAttributeChangedSignal(name):Connect(function()
			model:SetAttribute(name, record:GetAttribute(name))
		end)
	end
	record:SetAttribute("MaxHealth", GuardConfig.MaxHealth)
	record:SetAttribute("Health", GuardConfig.MaxHealth)

	local guard: Guard
	guard = {
		Id = guardId,
		DisplayName = displayName,
		Body = body,
		Status = record,
		Health = GuardConfig.MaxHealth,
		State = nil,
		CombatAt = 0,
		Rules = {
			MaxHealth = GuardConfig.MaxHealth,
			Life = GuardConfig.Life,
			Say = function() end,
			Leave = function()
				toPost(guard)
			end,
		},
		Post = place,
		Fighter = {
			Body = body,
			Mind = Squad.member(model),
			Melee = Config.Tools.Tools[GuardConfig.Weapon],
			Reach = Duel.reach(Config.Tools.Tools[GuardConfig.Weapon]),
			WalkSpeed = GuardConfig.WalkSpeed,
			NextAttack = 0,
			MeleeDamage = weaponDamage,
		},
		Fighting = false,
	}
	guards[guardId] = guard
	record.Parent = records
	return true
end

-- Quest diulang dari panel DEV: guard-nya bisa diajak lagi.
function FortGuardService:Remove(guardId: string)
	local guard = guards[guardId]
	if guard then
		guards[guardId] = nil
		Vitals.forget(guard)
		guard.Body.Model:Destroy()
		guard.Status:Destroy()
		if next(guards) == nil then
			Team.submit(SQUAD_NAME, {})
		end
	end
end

-- Alat uji (DevService). false bila semua pos sudah terisi.
function FortGuardService:SetTest(add: boolean): boolean
	if not add then
		for id in guards do
			if id:sub(1, #TEST_PREFIX) == TEST_PREFIX then
				FortGuardService:Remove(id)
			end
		end
		return true
	end
	for _ = 1, GuardConfig.TestCount do
		local post = freePost()
		if not post then
			return false
		end
		FortGuardService:Add(`{TEST_PREFIX}{post}`, `Guard {post}`, "Dev")
	end
	return true
end

function FortGuardService:DamageAll(amount: number)
	for _, guard in guards do
		damage(guard, amount)
	end
end

-- Musuh darat yang ada di Fortress.
local function invaders(): { Squad.Foe }
	local ground = fortGround()
	local foes: { Squad.Foe } = {}
	for _, model in CombatService:GetModels("Enemy") do
		if CombatService:IsKind(model, "Land") and Places.ground(model:GetPivot().Position) == ground then
			table.insert(foes, Team.foe(model))
		end
	end
	return foes
end

local function standGuard(guard: Guard)
	stopFighting(guard)
	local post = postPosition(guard.Post)
	if Body.walkLand(guard.Body, post, GuardConfig.PostReach, GuardConfig.WalkSpeed) then
		-- Menghadap keluar dari tengah Fortress.
		local position = guard.Body.Root.Position
		local outward = (post - fortGround().Position) * Vector3.new(1, 0, 1)
		if guard.Body.Root.CFrame.LookVector:Dot(outward.Unit) < 0.9 then
			Body.face(guard.Body, position + outward)
		end
	end
end

local function act(guard: Guard)
	local target = guard.Fighter.Mind.Target
	if not target then
		standGuard(guard)
		return
	end
	guard.Fighting = true
	if Duel.step(guard.Fighter, target.Key :: Model) then
		guard.CombatAt = os.clock()
	end
end

local function thinkAll(dt: number)
	local foes = invaders()
	local ready: { Guard } = {}
	local entries: { Squad.Entry } = {}
	for _, guard in guards do
		Safe.call("FortGuard", Vitals.step, guard, dt)
		if guard.State then
			continue
		end
		table.insert(ready, guard)
		if #foes > 0 then
			table.insert(entries, {
				Member = guard.Fighter.Mind,
				Position = guard.Body.Root.Position,
				Foes = foes,
				Ground = fortGround(),
				Reach = guard.Fighter.Reach,
			})
		else
			Squad.leave(guard.Fighter.Mind)
		end
	end
	Safe.call("FortGuard", Team.submit, SQUAD_NAME, entries)
	for _, guard in ready do
		Safe.call("FortGuard", act, guard)
	end
end

-- Musuh darat boleh menyerang guard (EnemyService membacanya lewat Targets).
local function enemyTargets(): { Targets.Candidate }
	local list: { Targets.Candidate } = {}
	for _, guard in guards do
		if not guard.State then
			table.insert(list, {
				Key = guard.Body.Model,
				Root = guard.Body.Root,
				Humanoid = guard.Body.Humanoid,
				Damage = function(amount: number, attacker: Model?)
					damage(guard, amount, attacker)
				end,
			})
		end
	end
	return list
end

function FortGuardService:Init()
	records = Instance.new("Folder")
	records.Name = "FortGuards"
	records.Parent = ReplicatedStorage
	Targets.addSource(enemyTargets)
end

function FortGuardService:Start()
	RunService.Heartbeat:Connect(function(dt)
		if next(guards) == nil then
			return
		end
		for _, guard in guards do
			Safe.call("FortGuard", Body.step, guard.Body, dt)
		end
		accumulator += dt
		if accumulator >= GuardConfig.ThinkInterval then
			local elapsed = accumulator
			accumulator = 0
			Safe.call("FortGuard", thinkAll, elapsed)
		end
	end)
end

return FortGuardService
