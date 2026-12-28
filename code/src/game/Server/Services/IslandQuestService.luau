--!strict
-- IslandQuestService: memasang & mengulang quest pulau. Pulau yang punya quest terdaftar di Config.IslandQuests.Islands;
-- alurnya satu modul per pulau di Server/Quests:
--   Module.start(ctx: QuestContext.Context) -> { Skip: (() -> boolean)? }   (Skip = selesaikan langkah utama sekarang, alat DEV;
--   side quest mendaftarkan miliknya sendiri lewat ctx:OnSkip)
-- Semua yang dibuat atau diubah alur wajib lewat ctx (Quests/QuestContext) supaya bisa diulang dari awal.
-- Quest pulau dipasang saat peta siap (dipanggil IslandContentService) dan saat contoh pulau dibuka (ShowcaseService).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local QuestContext = require(script.Parent.Parent.Quests.QuestContext)
local BeaconService = require(script.Parent.BeaconService)

local Islands = Config.IslandQuests.Islands

type Running = { Context: QuestContext.Context, Skip: (() -> boolean)? }

local IslandQuestService = {}

local running: { [Model]: Running } = {}

function IslandQuestService:HasQuest(prefabId: string): boolean
	return Islands[prefabId] ~= nil
end

function IslandQuestService:Install(island: Model)
	local prefabId = island:GetAttribute("PrefabId") :: string
	local info = Islands[prefabId]
	if not info then
		return
	end
	local previous = running[island]
	if previous then
		running[island] = nil
		previous.Context:Destroy()
	end
	local ctx = QuestContext.new(island, prefabId)
	-- Quest yang gagal dipasang tidak boleh mengunci Beacon atau mematikan pulau lain.
	local ok, result = xpcall(function()
		return (require(script.Parent.Parent.Quests:FindFirstChild(info.Module)) :: any).start(ctx)
	end, function(err)
		return debug.traceback(tostring(err), 2)
	end)
	if not ok then
		warn(`[IslandQuest] {prefabId} gagal dipasang: {result}`)
		ctx:Destroy()
		return
	end
	running[island] = { Context = ctx, Skip = if type(result) == "table" then result.Skip else nil }
	print(`[IslandQuest] {prefabId} terpasang di {island.Name}`)
end

-- Hentikan quest pulau yang sudah diganti lewat panel DEV.
function IslandQuestService:Prune()
	for island, quest in table.clone(running) do
		if not island.Parent then
			running[island] = nil
			quest.Context:Destroy()
		end
	end
end

-- Quest semua pulau peta dari awal. Contoh pulau yang sedang terbuka ikut diulang.
function IslandQuestService:Restart(islands: { Model })
	IslandQuestService:Prune()
	local list = table.clone(islands)
	for island in running do
		if not table.find(list, island) then
			table.insert(list, island)
		end
	end
	for _, island in list do
		IslandQuestService:Install(island)
	end
end

-- Alat DEV: ulang quest pulau ini dari awal, termasuk Beacon yang sudah menyala.
function IslandQuestService:Reset(island: Model)
	BeaconService:Extinguish(island:FindFirstChild("Beacon") :: BasePart)
	IslandQuestService:Install(island)
end

-- Alat DEV: selesaikan satu langkah: misi utama -> menyalakan Beacon -> side quest berurutan. false bila semua selesai.
function IslandQuestService:Skip(island: Model, player: Player): boolean
	local quest = running[island]
	if not quest then
		return false
	end
	local beacon = quest.Context.Beacon
	if beacon:GetAttribute("Lit") ~= true then
		if not (quest.Skip and quest.Skip()) then
			quest.Context:UnlockBeacon()
			BeaconService:Light(beacon)
		end
		return true
	end
	return quest.Context:SkipSide(player)
end

return IslandQuestService
