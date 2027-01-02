--!strict
-- CrewAiService: Ship Crew AI (vault Design/Entities_and_AI 1.1; peta file & sisa pekerjaan di
-- Architecture/Dynamic_Algorithms 4.7). Memunculkan kru, menjalankan otaknya, dan menerima perintah pemain.
-- Alur tiap ThinkInterval: Perception (lihat) -> Brain (pilih aksi) -> Squad/Team (yang bertarung: lawan, giliran, tempat)
-- -> Actions (kerjakan) -> Body (bergerak tiap frame).
-- Kru AI tidak menambah ukuran kru: GameSessionService:GetCrewSize() tidak disentuh.
-- Kontrak:
--   ReplicatedStorage > Folder "CrewAi" > Configuration "<Id>" (nama sama dengan Model-nya di Workspace.World.CrewAi).
--     Attribute RoleId, DisplayName, Index, Health, MaxHealth, State (nil | "Downed" | "Dead"), StateEndsAt,
--     Order, Status (kunci teks), Say & SayCount (ucapan), Mode ("Ship" | "Land" | "Transit"),
--     Item_<Resource> & Slots (isi tas; dipindahkan lewat Remote "InventoryAction" > Transfer, Target = Model AI).
--   Remote "CrewAiAction" (order: "Follow" | "Guard" | "Loot" | "Return", id: string? (nil = semua AI)).

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local Stacks = require(ReplicatedStorage.Shared.Utils.Stacks)
local ActionServer = require(script.Parent.Parent.ActionServer)
local CrewAi = script.Parent.Parent.CrewAi
local Bag = require(CrewAi.Bag)
local Body = require(CrewAi.Body)
local Brain = require(CrewAi.Brain)
local Crew = require(CrewAi.Crew)
local Deck = require(CrewAi.Deck)
local Perception = require(CrewAi.Perception)
local Places = require(CrewAi.Places)
local Strength = require(CrewAi.Strength)
local Types = require(CrewAi.Types)
local Vitals = require(CrewAi.Vitals)
local Fight = require(CrewAi.Actions.Fight)
local HaulCarry = require(CrewAi.Actions.HaulCarry)
local HelmDuty = require(CrewAi.HelmDuty)
local Order = require(CrewAi.Actions.Order)
local Revive = require(CrewAi.Actions.Revive)
local Survive = require(CrewAi.Actions.Survive)
local Targets = require(script.Parent.Parent.Enemies.Targets)
local Squad = require(script.Parent.Parent.Squad)
local Team = require(script.Parent.Parent.Squad.Team)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local CarryService = require(script.Parent.CarryService)
local ShipService = require(script.Parent.ShipService)

local CrewConfig = Config.AICrew
local ORDERS: { Types.Order } = { "Follow", "Guard", "Loot", "Return" }

-- Nama dari Brain.Order -> modul aksi.
local ACTIONS: { [string]: Types.Action } = {
	Survive = Survive,
	Revive = Revive,
	Protect = Fight.Protect,
	Fight = Fight.Fight,
	Order = Order,
}

local CrewAiService = {}

local folder: Folder
local crews: { Types.Crew } = {}
local spawned = 0
local accumulator = 0

local function stopAction(crew: Types.Crew)
	local action = if crew.Action then ACTIONS[crew.Action] else nil
	if action and action.stop then
		action.stop(crew)
	end
	crew.Action = nil
	Crew.release(crew)
end

type Plan = { Crew: Types.Crew, View: Types.View }

-- Pilih aksi; nil = sedang tidak bisa berbuat apa-apa.
local function choose(crew: Types.Crew, scene: Perception.Scene): Plan?
	if crew.State or crew.Body.Mode == "Transit" then
		return nil
	end
	local view, situation = Perception.view(crew, scene)
	local chosen = Brain.decide(situation, CrewConfig.Brain)
	if chosen ~= crew.Action then
		stopAction(crew)
		crew.Action = chosen
	end
	return { Crew = crew, View = view }
end

-- Yang bertarung di darat dibagi lawan, giliran, dan tempat oleh otak kelompok.
local function coordinate(plans: { Plan })
	local entries: { Squad.Entry } = {}
	local wards: { Squad.Ward } = {}
	for _, plan in plans do
		local crew, view = plan.Crew, plan.View
		local body = crew.Body
		local foes: { Squad.Foe } = {}
		if crew.Action == "Fight" then
			for _, model in view.Enemies do
				table.insert(foes, Team.foe(model))
			end
		elseif crew.Action == "Protect" and view.Downed and view.Downed.Threat then
			table.insert(foes, Team.foe(view.Downed.Threat))
		elseif crew.Action == "Revive" then
			table.insert(wards, { Key = crew, Position = body.Root.Position })
		end
		if body.Ground and #foes > 0 then
			table.insert(entries, {
				Member = crew.Fighter.Mind,
				Position = body.Root.Position,
				Foes = foes,
				Ground = body.Ground,
				Reach = crew.Fighter.Reach,
			})
		else
			Squad.leave(crew.Fighter.Mind)
		end
	end
	for _, player in Players:GetPlayers() do
		local root, humanoid = CharacterCheck.aliveRoot(player)
		if root and humanoid and humanoid.Health < humanoid.MaxHealth * Config.Squad.Ward.PlayerHealthRatio then
			table.insert(wards, { Key = player, Position = root.Position })
		end
	end
	Team.submit("CrewAi", entries, wards)
end

local function act(plan: Plan)
	local crew, view = plan.Crew, plan.View
	local target = crew.Fighter.Mind.Target
	if target then
		view.Enemy = target.Key :: Model
	end
	ACTIONS[crew.Action :: string].step(crew, view)
	crew.Status:SetAttribute("Mode", crew.Body.Mode)
end

local function thinkAll(dt: number)
	local scene = Perception.scan()
	local plans: { Plan } = {}
	for _, crew in crews do
		Safe.call("CrewAi", function()
			Vitals.step(crew, dt)
			local plan = choose(crew, scene)
			if plan then
				table.insert(plans, plan)
			else
				crew.Status:SetAttribute("Mode", crew.Body.Mode)
			end
		end)
	end
	Safe.call("CrewAi", coordinate, plans)
	for _, plan in plans do
		Safe.call("CrewAi", act, plan)
	end
end

local function damage(crew: Types.Crew, amount: number, attacker: Model?)
	Squad.hit(crew.Fighter.Mind, amount / CrewConfig.Stats.MaxHealth, attacker, os.clock())
	if Vitals.damage(crew, amount) then
		HaulCarry.cancel(crew)
		stopAction(crew)
	end
end

-- Musuh darat boleh menyerang kru AI yang ada di darat (EnemyService membacanya lewat Targets).
local function enemyTargets(): { Targets.Candidate }
	local list: { Targets.Candidate } = {}
	for _, crew in crews do
		if not crew.State and crew.Body.Mode == "Land" then
			table.insert(list, {
				Key = crew.Body.Model,
				Root = crew.Body.Root,
				Humanoid = crew.Body.Humanoid,
				Damage = function(amount: number, attacker: Model?)
					damage(crew, amount, attacker)
				end,
			})
		end
	end
	return list
end

-- ===== API Publik (server) =====

-- `beside` = true: langsung berdiri di samping `leader` bila ia di darat (alat uji); kalau tidak, muncul di dek.
function CrewAiService:Spawn(roleId: string, leader: Player?, beside: boolean?): (boolean, string?)
	local role = CrewConfig.Roles[roleId]
	if not role then
		return false, "Invalid"
	end
	if #crews >= CrewConfig.MaxCrew then
		return false, "CrewFull"
	end
	local id = `{roleId}_{spawned + 1}`
	local body = Body.new(id, role.Color, CrewConfig.Stats.WalkSpeed)
	if not body then
		return false, "NoShip"
	end
	spawned += 1
	local ability = Strength.ability(CrewConfig, role)

	local status = Instance.new("Configuration")
	status.Name = id
	status:SetAttribute("RoleId", roleId)
	status:SetAttribute("DisplayName", role.DisplayName)
	status:SetAttribute("Index", spawned)
	status:SetAttribute("Health", CrewConfig.Stats.MaxHealth)
	status:SetAttribute("MaxHealth", CrewConfig.Stats.MaxHealth)
	status:SetAttribute("Mode", body.Mode)
	local crew = {
		Id = id,
		Index = spawned,
		DisplayName = role.DisplayName,
		Role = role,
		Ability = ability,
		Melee = Config.Tools.Tools[CrewConfig.Kit.Melee],
		Ranged = Config.Tools.Tools[CrewConfig.Kit.Ranged],
		Body = body,
		Status = status,
		Health = CrewConfig.Stats.MaxHealth,
		State = nil,
		Order = "Follow",
		Leader = leader,
		LootPoint = nil,
		Delivering = false,
		Bag = {},
		Haul = {},
		BagSlots = Strength.bagSlots(CrewConfig, ability),
		Action = nil,
		CombatAt = 0,
		Work = nil,
		RoamPoint = nil,
		RoamAt = 0,
		AttendSince = nil,
		SaidAt = {},
	} :: Types.Crew
	crew.Fighter = Fight.fighter(crew)
	crew.Rules = {
		MaxHealth = CrewConfig.Stats.MaxHealth,
		Life = CrewConfig.Life,
		Say = function(key, cooldown)
			Crew.say(crew, key, cooldown)
		end,
		Leave = function()
			Bag.empty(crew)
			local spot = Deck.random()
			if spot then
				Body.placeOnDeck(body, spot)
			end
		end,
	}
	Bag.attach(crew)
	Crew.setOrder(crew, "Follow")
	Crew.show(crew, "OnDeck")
	status.Parent = folder
	table.insert(crews, crew)
	local root = if beside and leader then CharacterCheck.aliveRoot(leader) else nil
	local place = if root then Places.at(root.Position) else nil
	if root and place and place.Ground then
		local side = root.CFrame.RightVector * CrewConfig.Follow.Distance * (if spawned % 2 == 0 then 1 else -1)
		Body.placeOnLand(body, place.Ground, Places.beside(place.Ground, root.Position, side))
	end
	return true, nil
end

function CrewAiService:Clear()
	for _, crew in crews do
		HaulCarry.cancel(crew)
		stopAction(crew)
		Bag.detach(crew)
		Vitals.forget(crew)
		crew.Body.Model:Destroy()
		crew.Status:Destroy()
	end
	table.clear(crews)
	Team.submit("CrewAi", {})
end

-- `id` = satu AI; nil = semua.
function CrewAiService:Command(player: Player, order: Types.Order, id: string?): (boolean, string?)
	local root = CharacterCheck.aliveRoot(player)
	local lootPoint: Vector3? = nil
	if order == "Loot" then
		if not root or Deck.contains(root.Position) or not Places.ground(root.Position) then
			return false, "NotOnLand"
		end
		lootPoint = root.Position
	end
	local found = false
	for _, crew in crews do
		if id == nil or crew.Id == id then
			found = true
			stopAction(crew)
			crew.Leader = player
			crew.LootPoint = lootPoint
			Crew.setOrder(crew, order)
			if not crew.State then
				Crew.say(crew, order)
			end
		end
	end
	return found, "NoCrew"
end

local function findByModel(model: Instance): Types.Crew?
	for _, crew in crews do
		if crew.Body.Model == model then
			return crew
		end
	end
	return nil
end

-- Tas AI ini untuk TransferService; nil bila bukan kru AI atau sedang menunggu muncul lagi.
function CrewAiService:GetBag(model: Instance): Stacks.Endpoint?
	local crew = findByModel(model)
	return if crew and crew.State ~= "Dead" then Bag.endpoint(crew) else nil
end

-- Kru AI yang sehat dan sedang di kapal (bisa memegang kemudi).
function CrewAiService:CountAboard(): number
	local count = 0
	for _, crew in crews do
		if not crew.State and crew.Body.Mode == "Ship" then
			count += 1
		end
	end
	return count
end

-- Diberi makan pemain. Biaya & jarak diurus FoodService.
function CrewAiService:Feed(model: Instance, amount: number): (boolean, string?)
	local crew = findByModel(model)
	if not crew or crew.State then
		return false, "Unavailable"
	end
	if not Vitals.heal(crew, amount) then
		return false, "CrewFullHealth"
	end
	Crew.say(crew, "Fed", 0)
	return true, nil
end

-- Suruh satu kru AI terdekat yang senggang mengambil Treasure (ke kapal) atau Quest Key Item (ikut pemain).
function CrewAiService:OrderCarry(player: Player, model: Model): (boolean, string?)
	local item = CarryService:FindByModel(model)
	if not item or item.Holder or item.NpcHolder or not item.Options.Prompt.Enabled then
		return false, "Unavailable"
	end
	local playerRoot = CharacterCheck.aliveRoot(player)
	if not playerRoot or (playerRoot.Position - model:GetPivot().Position).Magnitude > item.Options.Distance + 6 then
		return false, "TooFar"
	end
	for _, crew in crews do
		if crew.CarryTask and crew.CarryTask.Item == item then
			return true, nil -- sudah ada kru yang sedang menuju benda ini
		end
	end
	local best: Types.Crew? = nil
	local bestDist = math.huge
	local itemPos = model:GetPivot().Position
	for _, crew in crews do
		if not crew.State and not crew.CarryTask and not HelmDuty.isFor(crew) then
			local dist = (crew.Body.Root.Position - itemPos).Magnitude
			if dist < bestDist then
				best, bestDist = crew, dist
			end
		end
	end
	if not best then
		return false, "NoCrew"
	end
	local kind: "Treasure" | "Quest" = if CollectionService:HasTag(model, "Treasure") then "Treasure" else "Quest"
	best.CarryTask = { Item = item, Kind = kind, Leader = player, Holding = false }
	best.Leader = player
	Crew.say(best, "Loot")
	return true, nil
end

-- Alat uji (DevService).
function CrewAiService:DamageAll(amount: number)
	for _, crew in crews do
		damage(crew, amount)
	end
end

function CrewAiService:Init()
	folder = Instance.new("Folder")
	folder.Name = "CrewAi"
	folder.Parent = ReplicatedStorage
	Targets.addSource(enemyTargets)
end

function CrewAiService:Start()
	local handlers: { [string]: ActionServer.Handler } = {}
	for _, order in ORDERS do
		handlers[order] = function(player, id)
			if id ~= nil and type(id) ~= "string" then
				return false, "Invalid"
			end
			return CrewAiService:Command(player, order, id)
		end
	end
	ActionServer.bind("CrewAiAction", handlers)
	Players.PlayerRemoving:Connect(function(player)
		for _, crew in crews do
			if crew.Leader == player then
				crew.Leader = nil
			end
		end
	end)

	RunService.Heartbeat:Connect(function(dt)
		for _, crew in crews do
			Safe.call("CrewAi", Body.step, crew.Body, dt)
		end
		accumulator += dt
		if accumulator >= CrewConfig.ThinkInterval then
			local elapsed = accumulator
			accumulator = 0
			if #crews > 0 then
				Safe.call("CrewAi", thinkAll, elapsed)
			end
		end
	end)

	ShipService.Replaced:Connect(function()
		for _, crew in crews do
			if crew.Body.Mode == "Ship" then
				stopAction(crew)
				Deck.hull() -- memindai dek yang baru
				Body.placeOnDeck(crew.Body, Deck.random() or Vector3.zero)
			end
		end
	end)

	if #CrewConfig.StartingCrew > 0 then
		ShipService:WaitForShip()
		for _, roleId in CrewConfig.StartingCrew do
			CrewAiService:Spawn(roleId, nil)
		end
	end
end

return CrewAiService
