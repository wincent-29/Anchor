--!strict
-- Klien quest pulau: memilih kartu tujuan yang tampil, penanda dunia, tulisan besar, dan pesan guard.
-- Data: ReplicatedStorage.IslandQuests (dibuat server, bisa datang belakangan) > satu Configuration per kartu, Attribute
--   QuestId ("Main" = misi pulau), Title, Step, StepCount, Objective, Progress, Goal, Marker, EndsAt, Center, Size, State
--   (pembuatnya Server/Quests/QuestContext:Card). Semua isian boleh kosong dan entri boleh hilang kapan saja.
-- GameNotify: QuestBanner { Text }, QuestTell { Text }, GuardJoined { Name }.
-- Tampilannya: Ui/QuestCards, Ui/QuestMarker, Ui/QuestBanner (kontrak UI di Ui/QuestGui). Angka: Config.GameHud.Quest.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local LocalCharacter = require(script.Parent.Parent.LocalCharacter)
local Text = require(script.Parent.Parent.Text)
local Cursor = require(script.Parent.Parent.Ui.Cursor)
local Feed = require(script.Parent.Parent.Ui.Feed)
local Hud = require(script.Parent.Parent.Ui.Hud)
local QuestBanner = require(script.Parent.Parent.Ui.QuestBanner)
local QuestCards = require(script.Parent.Parent.Ui.QuestCards)
local QuestMarker = require(script.Parent.Parent.Ui.QuestMarker)

local QuestConfig = Config.GameHud.Quest
local VISIT_DISTANCE = Config.IslandQuests.Shared.VisitDistance
local FOLDER = "IslandQuests"
local MAIN = "Main"

type Quest = {
	Entry: Instance,
	State: any,
	ChangedAt: number,
	DoneAt: number, -- saat klien melihatnya selesai; -math.huge bila sudah selesai sejak awal
	Connection: RBXScriptConnection?,
}

local QuestController = {}

local quests: { [Instance]: Quest } = {}
local shownMain: Quest? = nil
local shownSide: Quest? = nil
local sideShownAt = -math.huge
local queued = false

-- Isian dengan jenis yang benar, atau nil.
local function read(quest: Quest, name: string, kind: string): any
	local value = quest.Entry:GetAttribute(name)
	return if typeof(value) == kind then value else nil
end

-- ===== Memilih kartu =====

-- Jarak mendatar ke tepi kotak pulau (0 = di dalam) dan ke pusatnya; nil bila bukan di ketinggian pulau itu.
local function distanceTo(quest: Quest, position: Vector3): (number?, number)
	local center: CFrame? = read(quest, "Center", "CFrame")
	local size: Vector3? = read(quest, "Size", "Vector3")
	if not center or not size then
		return nil, math.huge
	end
	local offset = center:PointToObjectSpace(position)
	if math.abs(offset.Y) >= QuestConfig.IslandHeight then
		return nil, math.huge
	end
	local outside = math.max(math.abs(offset.X) - size.X / 2, math.abs(offset.Z) - size.Z / 2, 0)
	return outside, Vector2.new(offset.X, offset.Z).Magnitude
end

local function isShowable(quest: Quest, now: number): boolean
	return quest.State == "Active" or (quest.State == "Done" and now - quest.DoneAt < QuestConfig.DoneSeconds)
end

-- Misi pulau terdekat. Pulau yang misinya sudah selesai tetap dihitung, supaya misi pulau tetangga tidak menggantikannya.
local function pickMain(position: Vector3, now: number): Quest?
	local best: Quest?, bestOutside, bestCenter = nil, math.huge, math.huge
	for _, quest in quests do
		if read(quest, "QuestId", "string") ~= MAIN then
			continue
		end
		local outside, toCenter = distanceTo(quest, position)
		local limit = QuestConfig.ApproachDistance + (if quest == shownMain then QuestConfig.LeaveMargin else 0)
		if
			outside
			and outside <= limit
			and (outside < bestOutside or (outside == bestOutside and toCenter < bestCenter))
		then
			best, bestOutside, bestCenter = quest, outside, toCenter
		end
	end
	return if best and isShowable(best, now) then best else nil
end

-- Quest sampingan yang paling baru berubah di pulau yang didatangi.
local function pickSide(position: Vector3, now: number): Quest?
	local best: Quest? = nil
	for _, quest in quests do
		local id = read(quest, "QuestId", "string")
		if not id or id == MAIN or not isShowable(quest, now) then
			continue
		end
		local outside = distanceTo(quest, position)
		local limit = VISIT_DISTANCE + (if quest == shownSide then QuestConfig.LeaveMargin else 0)
		if not outside or outside > limit then
			continue
		end
		-- Yang sedang tampil tidak langsung diganti: dua pemain bisa mengerjakan dua quest sekaligus.
		if quest == shownSide and (quest.State == "Done" or now - sideShownAt < QuestConfig.SideHold) then
			return quest
		end
		if not best or quest.ChangedAt > best.ChangedAt then
			best = quest
		end
	end
	return best
end

-- ===== Isi kartu =====

local function viewOf(quest: Quest): QuestCards.View
	local done = quest.State == "Done"
	local step: number?, count: number? = read(quest, "Step", "number"), read(quest, "StepCount", "number")
	local goal: number? = read(quest, "Goal", "number")
	local endsAt: number? = read(quest, "EndsAt", "number")
	local left = if endsAt and not done then math.max(math.ceil(endsAt - Workspace:GetServerTimeNow()), 0) else 0
	return {
		Entry = quest.Entry,
		Title = read(quest, "Title", "string") or read(quest, "Island", "string") or "",
		Step = if step and count and count > 1 and not done then Text.Quest.Step:format(step, count) else "",
		Objective = if done then Text.Quest.Complete else read(quest, "Objective", "string") or "",
		Progress = if goal and not done
			then Text.Quest.Progress:format(math.floor(read(quest, "Progress", "number") or 0), math.floor(goal))
			else "",
		Time = if left > 0 then Text.Quest.Time:format(left // 60, left % 60) else "",
		Urgent = left <= QuestConfig.UrgentSeconds,
		Done = done,
	}
end

local function show(name: string, quest: Quest?)
	QuestCards.set(name, if quest then viewOf(quest) else nil)
	QuestMarker.set(name, if quest and quest.State == "Active" then read(quest, "Marker", "Vector3") else nil)
end

local function render()
	local root = LocalCharacter.alive()
	local now = os.clock()
	local main = if root then pickMain(root.Position, now) else nil
	local side = if root then pickSide(root.Position, now) else nil
	if side ~= shownSide then
		sideShownAt = now
	end
	shownMain, shownSide = main, side
	show("Main", main)
	show("Side", side)
end

-- Satu langkah mengubah beberapa Attribute sekaligus: gambar sekali saja.
local function queueRender()
	if not queued then
		queued = true
		task.defer(function()
			queued = false
			render()
		end)
	end
end

-- ===== Data dari server =====

local function removeQuest(entry: Instance)
	local quest = quests[entry]
	if quest then
		if quest.Connection then
			quest.Connection:Disconnect()
		end
		quests[entry] = nil
		queueRender()
	end
end

local function addQuest(entry: Instance)
	if quests[entry] or not entry:IsA("Configuration") then
		return
	end
	local quest: Quest = {
		Entry = entry,
		State = entry:GetAttribute("State"),
		ChangedAt = os.clock(),
		DoneAt = -math.huge,
		Connection = nil,
	}
	quest.Connection = entry.AttributeChanged:Connect(function(name)
		quest.ChangedAt = os.clock()
		if name == "State" then
			local state = entry:GetAttribute("State")
			if state == "Done" and quest.State == "Active" then
				quest.DoneAt = os.clock()
			end
			quest.State = state
		end
		queueRender()
	end)
	quests[entry] = quest
	queueRender()
end

local function watchFolder(folder: Instance)
	if folder.Name ~= FOLDER then
		return
	end
	folder.ChildAdded:Connect(addQuest)
	folder.ChildRemoved:Connect(removeQuest)
	for _, entry in folder:GetChildren() do
		addQuest(entry)
	end
end

local function onNotify(data: any)
	if type(data) ~= "table" then
		return
	end
	if data.Type == "QuestBanner" and type(data.Text) == "string" then
		QuestBanner.push(data.Text)
	elseif data.Type == "QuestTell" and type(data.Text) == "string" then
		Feed.push(data.Text)
	elseif data.Type == "GuardJoined" and type(data.Name) == "string" then
		Feed.push(Text.Quest.GuardJoined:format(data.Name), QuestConfig.Colors.Done)
	end
end

function QuestController:Start()
	QuestCards.start()
	QuestMarker.start()
	QuestBanner.start()
	Net.event("GameNotify").OnClientEvent:Connect(onNotify)

	ReplicatedStorage.ChildAdded:Connect(watchFolder)
	local folder = ReplicatedStorage:FindFirstChild(FOLDER)
	if folder then
		watchFolder(folder)
	end

	RunService.RenderStepped:Connect(function(dt)
		local covered = Cursor.isNeeded()
		local hidden = covered or Hud.isCrowded()
		QuestCards.setHidden(hidden)
		QuestBanner.setHidden(hidden)
		QuestMarker.step(dt, hidden)
	end)
	while true do
		render()
		task.wait(QuestConfig.UpdateInterval)
	end
end

return QuestController
