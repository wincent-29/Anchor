--!strict
-- ToolDropService: memunculkan tool pulau saat kru pertama kali mendekatinya (vault Design/Map_and_Exploration 4.2).
-- Jumlah & titiknya sudah ditentukan IslandContentService; tier-nya diundi di sini menurut urutan kunjungan.
-- Kontrak: Attribute Model pulau "VisitOrder" (1 = pulau pertama yang didatangi), dikunci sekali per pembagian isi.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local ToolRoller = require(script.Parent.Parent.World.ToolRoller)
local GameSessionService = require(script.Parent.GameSessionService)
local ToolPickupService = require(script.Parent.ToolPickupService)

local ContentConfig = Config.IslandContent
local DropsConfig = ContentConfig.ToolDrops

local ToolDropService = {}

local random = Random.new()
local waiting: { [Model]: { CFrame } } = {} -- pulau yang belum dikunjungi & titik tool-nya
local total = 0
local visited = 0

-- Jarak datar pemain ke tepi pulau (0 = di atasnya).
local function gap(island: Model, position: Vector3): number
	local ground = island.PrimaryPart :: BasePart
	local point = ground.CFrame:PointToObjectSpace(position)
	local half = ground.Size / 2
	return Vector2.new(math.max(math.abs(point.X) - half.X, 0), math.max(math.abs(point.Z) - half.Z, 0)).Magnitude
end

local function open(island: Model, spots: { CFrame })
	waiting[island] = nil
	visited += 1
	island:SetAttribute("VisitOrder", visited)
	local islandType = island:GetAttribute("IslandType") :: string
	local stage = ToolRoller.stage(visited, total, islandType == "Final", DropsConfig)
	local found: { string } = {}
	for _, spot in spots do
		local toolId = ToolRoller.roll(random, ContentConfig.Types[islandType].ToolLoot, stage, DropsConfig)
		if toolId then
			ToolPickupService:Spawn(toolId, spot)
			table.insert(found, toolId)
		end
	end
	print(`[ToolDrop] Pulau ke-{visited}/{total} {island.Name} ({stage}): {table.concat(found, ", ")}`)
end

local function check()
	for _, player in GameSessionService:GetMembers() do
		local root = CharacterCheck.aliveRoot(player)
		if not root then
			continue
		end
		for island, spots in waiting do
			if gap(island, root.Position) <= DropsConfig.VisitDistance then
				open(island, spots)
				break -- `waiting` baru saja berubah; pulau lain diperiksa di putaran berikutnya
			end
		end
	end
end

-- ===== API Publik (server) =====

-- Daftarkan pulau beserta titik tool-nya (boleh kosong: pulau zonk tetap dihitung sebagai kunjungan).
function ToolDropService:Plan(island: Model, spots: { CFrame })
	island:SetAttribute("VisitOrder", nil)
	waiting[island] = spots
	total += 1
end

-- Pulau yang diganti lewat panel DEV tidak dihitung lagi.
function ToolDropService:Prune()
	for island in table.clone(waiting) do
		if not island.Parent then
			waiting[island] = nil
			total -= 1
		end
	end
end

-- Sebelum isi semua pulau dibagi ulang.
function ToolDropService:Clear()
	table.clear(waiting)
	total, visited = 0, 0
end

function ToolDropService:Start()
	task.spawn(function()
		while true do
			task.wait(DropsConfig.CheckInterval)
			check()
		end
	end)
end

return ToolDropService
