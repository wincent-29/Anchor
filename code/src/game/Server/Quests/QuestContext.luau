--!strict
-- Alat bersama untuk alur quest satu pulau (Server/Quests/<Pulau>). Semua yang dibuat di sini dibersihkan, dan semua Part
-- yang dicatat Keep dikembalikan ke keadaan awal, saat quest diulang.
--   ctx.Island, ctx.PrefabId, ctx.Config (Config.IslandQuests.Islands[...]), ctx.Text, ctx.Top (pusat permukaan tanah), ctx.Beacon,
--   ctx.Random, ctx.IsShowcase (contoh di bawah laut: tidak ada laut sungguhan, jangan memunculkan kapal)
-- Titik & benda (posisi Plan = relatif ctx.Top; pulau di peta diputar, jadi jangan memakai koordinat dunia):
--   ctx:At(vector) -> CFrame dunia       ctx:Place("Beacon") / ctx:Spot("Enemy", "E01") -> CFrame dunia
--   ctx:Blocks("Wedge") -> balok kolisi  ctx:BlockNear("Wedge", vector) -> yang terdekat
--   ctx:Meshes("Wedge1") -> mesh Wedge1_* (kosong bila modelnya tidak terpasang; alur wajib tetap jalan)
--   ctx:Keep(part) sebelum mengubah CFrame / Transparency / CanCollide / CanQuery / Color; ctx:Hide(part) = Keep + hilang
-- Umur: ctx:Add(Instance | koneksi | thread | fungsi), ctx:Every(detik, fungsi(dt)), ctx:Delay(detik, fungsi), ctx:Spawn(fungsi),
--   ctx:Tween(part, TweenInfo, tujuan) (sudah Keep), ctx:Folder() = tempat Instance baru
-- Pemain: ctx:Nearby(position, distance) -> { Player }, ctx:Visitors() (di pulau atau VisitDistance dari tepinya)
-- Tombol: ctx:Prompt(cframe, { Action, Object, Hold?, Distance? }, fungsi(player)) -> ProximityPrompt; sudah divalidasi server.
--   Matikan & nyalakan lewat prompt.Enabled. ctx:Press(prompt, player) = tekan lewat kode (alat DEV), tanpa syarat jarak.
-- Kartu tujuan: local card = ctx:Card("Main", "Timberfall Chute", 4)
--   card:Set({ Step, Objective, Progress?, Goal?, Marker? (Vector3 dunia), EndsAt? (Workspace:GetServerTimeNow() + detik) })
--   (isian yang kosong terhapus), card:Done(), card:Hide()
-- Pesan: ctx:Banner(teks) (tulisan besar, semua pengunjung), ctx:Tell(player, teks) (pesan kecil)
-- Musuh: ctx:Release("Gate") muncul saat pemain mendekat; ctx:Release("Boss", { Hunt = true }) = langsung mengejar;
--   ctx:Count("Gate") -> kalah, jumlah; ctx:OnProgress("Gate", fungsi(kalah, jumlah)) tiap satu kalah; ctx:Enemy("E01") -> Model?
--   ctx:AddGroup("Tomb", { { Id = "T1", EnemyId = "FogCaptain", CFrame = ... } }) = kelompok yang letaknya diundi
--   Config `Minibosses` = { E14 = { HealthScale = 2.5, DisplayName = "..." } } : musuh di titik itu lebih tebal & bernama sendiri
--   Config `CrewExtra` = nama kelompok yang musuhnya bertambah menurut ukuran kru
-- Guard: local guard = ctx:Guard("SawyerBram"); guard.Prompt, guard:OnTalk(fungsi(player)), guard:Say(teks), guard:Recruit(), guard:Talk(player) (alat DEV)
-- Beacon: ctx:LockBeacon(), ctx:UnlockBeacon(), ctx:OnLit(fungsi) (juga saat dipaksa menyala dari panel DEV)
-- Hadiah: ctx:Reward(cframe) memunculkan senjata legendary pulau ini (sekali), ctx:Chest("OldChest", cframe) peti Treasure
-- Alat DEV: ctx:OnSkip(fungsi(player) -> boolean) per side quest: selesaikan satu langkahnya; false = sudah selesai

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local Safe = require(ReplicatedStorage.Shared.Utils.Safe)
local CrewScaling = require(script.Parent.Parent.CrewScaling)
local Interaction = require(script.Parent.Parent.Interaction)
local BeaconService = require(script.Parent.Parent.Services.BeaconService)
local EnemyService = require(script.Parent.Parent.Services.EnemyService)
local FortGuardService = require(script.Parent.Parent.Services.FortGuardService)
local GameSessionService = require(script.Parent.Parent.Services.GameSessionService)
local ToolPickupService = require(script.Parent.Parent.Services.ToolPickupService)
local TreasureItemService = require(script.Parent.Parent.Services.TreasureItemService)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local PropFactory = require(script.Parent.Parent.World.PropFactory)
local WorldLabel = require(script.Parent.Parent.World.WorldLabel)

local Shared = Config.IslandQuests.Shared
local FOLDER = "IslandQuests"
local ENEMY_SPOTS = { "Enemy", "ShipEnemy", "ShipBoss" } -- jenis titik Plan yang boleh dipakai Groups
local GUARD_INDEX_OFFSET = 1 -- warna baju guard berbeda per titik

export type CardState = {
	Step: number,
	Objective: string,
	Progress: number?,
	Goal: number?,
	Marker: Vector3?,
	EndsAt: number?,
}
export type Card = { Set: (Card, CardState) -> (), Done: (Card) -> (), Hide: (Card) -> () }
export type Guard = {
	Model: Model,
	Prompt: ProximityPrompt,
	OnTalk: (Guard, (player: Player) -> ()) -> (),
	Say: (Guard, text: string) -> (),
	Recruit: (Guard) -> (),
	Talk: (Guard, player: Player) -> (),
}
export type GroupEntry = { Id: string, EnemyId: string, CFrame: CFrame }
export type PromptText = { Action: string, Object: string, Hold: number?, Distance: number? }
type Kept = { CFrame: CFrame, Transparency: number, CanCollide: boolean, CanQuery: boolean, Color: Color3 }
type Spot = { Id: string, EnemyId: string, CFrame: CFrame, Model: Model?, Dead: boolean }
type Group = { Spots: { Spot }, Released: boolean, Hunt: boolean, Watchers: { (dead: number, total: number) -> () } }

local QuestContext = {}
QuestContext.__index = QuestContext

local function rootFolder(): Folder
	local existing = ReplicatedStorage:FindFirstChild(FOLDER)
	if existing then
		return existing :: Folder
	end
	local folder = Instance.new("Folder")
	folder.Name = FOLDER
	folder.Parent = ReplicatedStorage
	return folder
end

local function enemySpot(ctx: any, id: string): CFrame
	for _, kind in ENEMY_SPOTS do
		if ctx.Plan[kind] and ctx.Plan[kind][id] then
			return ctx:Spot(kind, id)
		end
	end
	error(`[Quest] {ctx.PrefabId}: titik musuh {id} tidak ada di Plan`)
end

local function newGroup(entries: { GroupEntry }): Group
	local spots: { Spot } = {}
	for _, entry in entries do
		table.insert(
			spots,
			{ Id = entry.Id, EnemyId = entry.EnemyId, CFrame = entry.CFrame, Model = nil, Dead = false }
		)
	end
	table.sort(spots, function(a, b)
		return a.Id < b.Id
	end)
	return { Spots = spots, Released = false, Hunt = false, Watchers = {} }
end

-- Kru besar: musuh tambahan berdiri di samping titik yang sudah ada.
local function addCrewExtra(ctx: any, group: Group, total: number)
	local extra = CrewScaling.extraEnemies(ctx.Random, total, GameSessionService:GetCrewSize(), Config.CrewScaling)
	local base = #group.Spots
	for index = 1, extra do
		local source = group.Spots[(index - 1) % base + 1]
		table.insert(group.Spots, {
			Id = `{source.Id}+{index}`,
			EnemyId = source.EnemyId,
			CFrame = source.CFrame * CFrame.new(Shared.ExtraSpacing, 0, 0),
			Model = nil,
			Dead = false,
		})
	end
end

local function buildGroups(ctx: any): { [string]: Group }
	local groups: { [string]: Group } = {}
	local total = 0
	for name, entries in ctx.Config.Groups do
		local list: { GroupEntry } = {}
		for id, enemyId in entries do
			table.insert(list, { Id = id, EnemyId = enemyId, CFrame = enemySpot(ctx, id) })
		end
		total += #list
		groups[name] = newGroup(list)
	end
	if ctx.Config.CrewExtra then
		addCrewExtra(ctx, groups[ctx.Config.CrewExtra], total)
	end
	return groups
end

function QuestContext.new(island: Model, prefabId: string)
	local ground = island.PrimaryPart :: BasePart
	local folder = Instance.new("Folder")
	folder.Name = "Quest"
	local self = setmetatable({
		Island = island,
		PrefabId = prefabId,
		Name = Config.IslandPlans.Names[prefabId] or prefabId,
		Config = Config.IslandQuests.Islands[prefabId],
		Text = Config.IslandQuests.Islands[prefabId].Text,
		Plan = Config.IslandPlans.Plans[prefabId],
		Ground = ground,
		Top = ground.CFrame * CFrame.new(0, ground.Size.Y / 2, 0),
		Beacon = island:FindFirstChild("Beacon") :: BasePart,
		IsShowcase = island:GetAttribute("Kind") == "Showcase",
		Random = Random.new(),
		Destroyed = false,
		_folder = folder,
		_trash = {} :: { any },
		_kept = {} :: { [BasePart]: Kept },
		_groups = {} :: { [string]: Group },
		_presses = {} :: { [ProximityPrompt]: (player: Player) -> () },
		_skips = {} :: { (player: Player) -> boolean },
		_rewarded = false,
	}, QuestContext)
	self._groups = buildGroups(self)
	folder.Parent = island
	if self.Beacon:GetAttribute("Showcase") == true and self.Beacon:GetAttribute("Lit") == true then
		BeaconService:Extinguish(self.Beacon)
	end

	self:Add(EnemyService.Died:Connect(function(info: EnemyService.DeathInfo)
		if info.Island == island then
			self:_onDied(info)
		end
	end))
	self:Every(Shared.TickInterval, function()
		self:_spawnReleased()
	end)
	return self
end

export type Context = typeof(QuestContext.new(nil :: any, ""))

-- ===== Umur =====

function QuestContext:Add(item: any): any
	table.insert(self._trash, item)
	return item
end

function QuestContext:Folder(): Folder
	return self._folder
end

function QuestContext:Destroy()
	self.Destroyed = true
	for index = #self._trash, 1, -1 do
		local item = self._trash[index]
		local kind = typeof(item)
		if kind == "Instance" then
			if item:IsA("Tween") then
				item:Cancel()
			end
			item:Destroy()
		elseif kind == "RBXScriptConnection" then
			item:Disconnect()
		elseif kind == "thread" then
			if coroutine.status(item) == "suspended" then
				pcall(task.cancel, item)
			end
		elseif kind == "function" then
			Safe.call("QuestCleanup", item)
		end
	end
	table.clear(self._trash)
	for _, group in self._groups do
		for _, spot in group.Spots do
			if spot.Model then
				EnemyService:Remove(spot.Model)
			end
		end
	end
	for part, state in self._kept do
		for key, value in state :: any do
			(part :: any)[key] = value
		end
	end
	table.clear(self._kept)
	self._folder:Destroy()
	self.Beacon:SetAttribute("MissionLocked", nil)
end

function QuestContext:Spawn(callback: () -> ())
	return self:Add(task.spawn(function()
		task.wait() -- supaya thread tercatat dulu, jadi bisa dihentikan
		if not self.Destroyed then
			callback()
		end
	end))
end

function QuestContext:Every(interval: number, callback: (dt: number) -> ())
	return self:Spawn(function()
		local last = os.clock()
		while not self.Destroyed do
			local now = os.clock()
			Safe.call(`Quest {self.PrefabId}`, callback, now - last)
			last = now
			task.wait(interval)
		end
	end)
end

function QuestContext:Delay(seconds: number, callback: () -> ())
	return self:Add(task.delay(seconds, function()
		if not self.Destroyed then
			callback()
		end
	end))
end

-- ===== Titik & benda =====

function QuestContext:At(position: Vector3): CFrame
	return self.Top * CFrame.new(position)
end

function QuestContext:Spot(kind: string, name: string): CFrame
	local spot = self.Plan[kind] and self.Plan[kind][name]
	assert(spot, `[Quest] {self.PrefabId}: titik {kind}.{name} tidak ada di Plan`)
	return self:At(spot.Position)
end

function QuestContext:Place(name: string): CFrame
	return self:Spot("Places", name)
end

function QuestContext:Blocks(name: string): { BasePart }
	local list: { BasePart } = {}
	local layout = self.Island:FindFirstChild("Layout")
	for _, part in if layout then layout:GetChildren() else {} do
		if part.Name == name and part:IsA("BasePart") then
			table.insert(list, part)
		end
	end
	return list
end

function QuestContext:BlockNear(name: string, position: Vector3): BasePart?
	local point = self:At(position).Position
	local best: BasePart?, bestDistance = nil, math.huge
	for _, part in self:Blocks(name) do
		local distance = (part.Position - point).Magnitude
		if distance < bestDistance then
			best, bestDistance = part, distance
		end
	end
	return best
end

function QuestContext:Meshes(prefix: string): { BasePart }
	local list: { BasePart } = {}
	local visual = self.Island:FindFirstChild("Model")
	for _, part in if visual then visual:GetChildren() else {} do
		if part:IsA("BasePart") and part.Name:sub(1, #prefix + 1) == `{prefix}_` then
			table.insert(list, part)
		end
	end
	return list
end

function QuestContext:Keep(part: BasePart)
	if not self._kept[part] then
		self._kept[part] = {
			CFrame = part.CFrame,
			Transparency = part.Transparency,
			CanCollide = part.CanCollide,
			CanQuery = part.CanQuery,
			Color = part.Color,
		}
	end
end

function QuestContext:Hide(part: BasePart)
	self:Keep(part)
	part.Transparency = 1
	part.CanCollide = false
	part.CanQuery = false
end

function QuestContext:Tween(part: BasePart, info: TweenInfo, goal: { [string]: any }): Tween
	self:Keep(part)
	local tween = self:Add(TweenService:Create(part, info, goal))
	tween:Play()
	return tween
end

-- ===== Pemain, tombol, pesan =====

function QuestContext:Nearby(position: Vector3, distance: number): { Player }
	local list: { Player } = {}
	for _, player in GameSessionService:GetMembers() do
		if CharacterCheck.isNear(player, position, distance) then
			table.insert(list, player)
		end
	end
	return list
end

function QuestContext:Visitors(): { Player }
	local list: { Player } = {}
	local half = self.Ground.Size / 2 + Vector3.one * Shared.VisitDistance
	for _, player in GameSessionService:GetMembers() do
		local root = CharacterCheck.aliveRoot(player)
		local offset = root and self.Top:PointToObjectSpace(root.Position)
		if offset and math.abs(offset.X) <= half.X and math.abs(offset.Z) <= half.Z and math.abs(offset.Y) < 250 then
			table.insert(list, player)
		end
	end
	return list
end

function QuestContext:Prompt(cframe: CFrame, text: PromptText, callback: (player: Player) -> ()): ProximityPrompt
	local distance = text.Distance or Shared.PromptDistance
	local anchor = Instance.new("Part")
	anchor.Name = "QuestPrompt"
	anchor.Anchored = true
	anchor.CanCollide, anchor.CanQuery, anchor.CanTouch = false, false, false
	anchor.Transparency = 1
	anchor.Size = Vector3.one
	anchor.CFrame = cframe
	anchor.Parent = self._folder
	local prompt: ProximityPrompt
	prompt = Prompts.create(anchor, {
		Name = "QuestPrompt",
		ActionText = text.Action,
		ObjectText = text.Object,
		HoldDuration = text.Hold or 0,
		MaxActivationDistance = distance,
	}, function(player)
		if not self.Destroyed and prompt.Enabled and Interaction.canUse(player, anchor.Position, distance) then
			callback(player)
		end
	end)
	self._presses[prompt] = callback
	return prompt
end

function QuestContext:Press(prompt: ProximityPrompt, player: Player)
	if prompt.Enabled then
		self._presses[prompt](player)
	end
end

function QuestContext:OnSkip(callback: (player: Player) -> boolean)
	table.insert(self._skips, callback)
end

-- Satu langkah side quest pertama yang belum selesai; false = semuanya selesai.
function QuestContext:SkipSide(player: Player): boolean
	for _, skip in self._skips do
		if skip(player) then
			return true
		end
	end
	return false
end

function QuestContext:Banner(text: string)
	for _, player in self:Visitors() do
		Net.event("GameNotify"):FireClient(player, { Type = "QuestBanner", Text = text })
	end
end

function QuestContext:Tell(player: Player, text: string)
	Net.event("GameNotify"):FireClient(player, { Type = "QuestTell", Text = text })
end

function QuestContext:Card(id: string, title: string, stepCount: number): Card
	local entry = Instance.new("Configuration")
	entry.Name = `{self.Island.Name}_{id}`
	entry:SetAttribute("QuestId", id)
	entry:SetAttribute("Island", self.Name)
	entry:SetAttribute("Title", title)
	entry:SetAttribute("StepCount", stepCount)
	entry:SetAttribute("Center", self.Top)
	entry:SetAttribute("Size", self.Ground.Size)
	entry:SetAttribute("State", "Hidden")
	entry.Parent = rootFolder()
	self:Add(entry)
	local card = {} :: any
	function card.Set(_: Card, state: CardState)
		entry:SetAttribute("Step", state.Step)
		entry:SetAttribute("Objective", state.Objective)
		entry:SetAttribute("Progress", state.Progress)
		entry:SetAttribute("Goal", state.Goal)
		entry:SetAttribute("Marker", state.Marker)
		entry:SetAttribute("EndsAt", state.EndsAt)
		entry:SetAttribute("State", "Active")
	end
	function card.Done(_: Card)
		entry:SetAttribute("Marker", nil)
		entry:SetAttribute("EndsAt", nil)
		entry:SetAttribute("State", "Done")
	end
	function card.Hide(_: Card)
		entry:SetAttribute("State", "Hidden")
	end
	return card
end

-- ===== Musuh =====

function QuestContext:_group(name: string): Group
	local group = self._groups[name]
	assert(group, `[Quest] {self.PrefabId}: kelompok musuh "{name}" tidak ada di Config`)
	return group
end

function QuestContext:AddGroup(name: string, entries: { GroupEntry })
	self._groups[name] = newGroup(entries)
end

function QuestContext:Release(name: string, options: { Hunt: boolean? }?)
	local group = self:_group(name)
	group.Released = true
	group.Hunt = options ~= nil and options.Hunt == true
end

function QuestContext:Count(name: string): (number, number)
	local group = self:_group(name)
	local dead = 0
	for _, spot in group.Spots do
		if spot.Dead then
			dead += 1
		end
	end
	return dead, #group.Spots
end

function QuestContext:OnProgress(name: string, callback: (dead: number, total: number) -> ())
	table.insert(self:_group(name).Watchers, callback)
end

function QuestContext:Enemy(spotId: string): Model?
	for _, group in self._groups do
		for _, spot in group.Spots do
			if spot.Id == spotId and not spot.Dead then
				return spot.Model
			end
		end
	end
	return nil
end

function QuestContext:_onDied(info: EnemyService.DeathInfo)
	for name, group in self._groups do
		for _, spot in group.Spots do
			if spot.Id == info.SpotId and spot.Model == info.Model and not spot.Dead then
				spot.Dead = true
				spot.Model = nil
				local dead, total = self:Count(name)
				for _, watcher in group.Watchers do
					Safe.call(`Quest {self.PrefabId}`, watcher, dead, total)
				end
			end
		end
	end
end

-- Alat DEV: anggap satu kelompok sudah kalah semua (yang hidup dihapus tanpa hadiah).
function QuestContext:DefeatGroup(name: string)
	local group = self:_group(name)
	group.Released = true
	for _, spot in group.Spots do
		if spot.Model then
			EnemyService:Remove(spot.Model)
		end
		spot.Model, spot.Dead = nil, true
	end
	for _, watcher in group.Watchers do
		Safe.call(`Quest {self.PrefabId}`, watcher, #group.Spots, #group.Spots)
	end
end

function QuestContext:_spawnReleased()
	for _, group in self._groups do
		if not group.Released then
			continue
		end
		for _, spot in group.Spots do
			if spot.Model and not spot.Model.Parent then
				spot.Model = nil -- terhapus tanpa kalah (panel DEV): dibuat lagi
			end
			if spot.Dead or spot.Model or #self:Nearby(spot.CFrame.Position, Shared.ReleaseDistance) == 0 then
				continue
			end
			local special = (self.Config.Minibosses or {})[spot.Id] or {}
			spot.Model = EnemyService:Spawn(spot.EnemyId, spot.CFrame, self.Island, {
				SpotId = spot.Id,
				OneTime = true,
				Hunt = group.Hunt,
				HealthScale = special.HealthScale,
				DisplayName = special.DisplayName,
			})
			task.wait(Shared.SpawnInterval)
			if self.Destroyed then
				return
			end
		end
	end
end

-- ===== Guard =====

function QuestContext:Guard(guardId: string): Guard
	local info = self.Config.Guards[guardId]
	assert(info, `[Quest] {self.PrefabId}: guard "{guardId}" tidak ada di Config`)
	FortGuardService:Remove(guardId)
	local spot = self:Spot("Guard", info.Spot)
	local index = (tonumber(info.Spot:match("%d+")) or 0) + GUARD_INDEX_OFFSET
	local model = PropFactory.villager(info.Name, index, spot)
	model.Name = guardId
	model.Parent = self._folder
	local body = model.PrimaryPart :: BasePart
	local prompt = Prompts.create(body, {
		Name = "GuardPrompt",
		ActionText = "Talk",
		ObjectText = info.Name,
		MaxActivationDistance = Shared.GuardPromptDistance,
	})
	local speech: TextLabel? = nil
	local speechId = 0
	local gone = false
	local listeners: { (player: Player) -> () } = {}

	local guard = { Model = model, Prompt = prompt } :: any
	function guard.Talk(_: Guard, player: Player)
		for _, listener in listeners do
			listener(player)
		end
	end
	function guard.OnTalk(_: Guard, callback: (player: Player) -> ())
		table.insert(listeners, callback)
		prompt.Triggered:Connect(function(player)
			if not gone and Interaction.canUse(player, body.Position, Shared.GuardPromptDistance) then
				callback(player)
			end
		end)
	end
	function guard.Say(_: Guard, text: string)
		if not speech then
			speech =
				WorldLabel.create(body, "", { Height = 6, MaxDistance = Shared.SpeechDistance, Lines = 2, Width = 16 })
		end
		local label = speech :: TextLabel
		speechId += 1
		local id = speechId
		label.Text = text
		label.TextWrapped = true
		self:Delay(Shared.SpeechSeconds, function()
			if speechId == id then
				label.Text = ""
			end
		end)
	end
	function guard.Recruit(_: Guard)
		if gone then
			return
		end
		gone = true
		prompt.Enabled = false
		FortGuardService:Add(guardId, info.Name, self.Name)
		for _, player in GameSessionService:GetMembers() do
			Net.event("GameNotify"):FireClient(player, { Type = "GuardJoined", Name = info.Name })
		end
		self:Delay(Shared.GuardLeave.Wave, function()
			for _, part in model:GetChildren() do
				if part:IsA("BasePart") then
					self:Add(TweenService:Create(part, TweenInfo.new(Shared.GuardLeave.Fade), { Transparency = 1 }))
						:Play()
				end
			end
			self:Delay(Shared.GuardLeave.Fade, function()
				model:Destroy()
			end)
		end)
	end
	return guard
end

-- ===== Beacon & hadiah =====

function QuestContext:LockBeacon()
	if self.Beacon:GetAttribute("Lit") ~= true then
		BeaconService:SetLocked(self.Beacon, true)
	end
end

function QuestContext:UnlockBeacon()
	BeaconService:SetLocked(self.Beacon, false)
end

function QuestContext:OnLit(callback: () -> ())
	local fired = false
	local function check()
		if not fired and self.Beacon:GetAttribute("Lit") == true then
			fired = true
			callback()
		end
	end
	self:Add(self.Beacon:GetAttributeChangedSignal("Lit"):Connect(check))
	self:Spawn(check)
end

function QuestContext:Reward(cframe: CFrame)
	if self._rewarded then
		return
	end
	self._rewarded = true
	local pickup = ToolPickupService:Spawn(self.Config.Reward.ToolId, cframe)
	self:Add(pickup)
end

-- Peti Treasure hadiah side quest. Hilang saat quest diulang, kecuali sudah diamankan kru.
function QuestContext:Chest(treasureId: string, cframe: CFrame)
	local item = TreasureItemService:Spawn(treasureId, cframe)
	self:Add(function()
		TreasureItemService:Discard(item)
	end)
end

-- Waktu server untuk `EndsAt` di kartu.
function QuestContext:In(seconds: number): number
	return Workspace:GetServerTimeNow() + seconds
end

return QuestContext
