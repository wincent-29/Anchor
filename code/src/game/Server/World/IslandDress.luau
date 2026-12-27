--!strict
-- Pulau yang punya dua wujud, seperti Fortress (World/FortRestore): rusak, lalu dibangun lagi. Data: IslandPlansConfig.Dress.
--   IslandDress.install(island, prefabId, top, tones)   -- dipanggil IslandLayout; tidak berbuat apa-apa bila pulaunya satu wujud
--   IslandDress.isRebuilt(island)
-- Attribute di Model pulau:
--   Restored (boolean?) : diisi quest / panel DEV. nil = ikut Beacon (`Lit`). Desa kalah = false, jadi tetap rusak walau Beacon menyala.
--   Villagers (number?) : warga yang selamat; 1 NPC mewakili `PeoplePerNpc` orang.
-- Hiasannya tanpa tabrakan & tidak terkena raycast: pertukaran wujud tidak menjebak pemain dan tidak mengubah jalur musuh.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PlansConfig = require(ReplicatedStorage.Shared.Config).IslandPlans
local PlanBlocks = require(script.Parent.PlanBlocks)
local PropFactory = require(script.Parent.PropFactory)

local IslandDress = {}

function IslandDress.isRebuilt(island: Model): boolean
	local restored = island:GetAttribute("Restored")
	if restored ~= nil then
		return restored == true
	end
	return island:GetAttribute("Lit") == true
end

local function decorate(blocks: { any }, name: string, top: CFrame, tones: { [string]: Color3 }): Folder
	local folder = Instance.new("Folder")
	folder.Name = name
	for _, block in blocks do
		local part = PlanBlocks.create(block, top, tones, true)
		part.CanCollide = false
		part.CanQuery = false
		part.CanTouch = false
		part.Parent = folder
	end
	return folder
end

local function addVillagers(island: Model, dress: any, top: CFrame, parent: Instance)
	local people = island:GetAttribute("Villagers") or dress.People
	local ids: { string } = {}
	for id in dress.Rebuilt.Villagers do
		table.insert(ids, id)
	end
	table.sort(ids)
	for index = 1, math.min(#ids, math.ceil(people / dress.PeoplePerNpc)) do
		local spot = dress.Rebuilt.Villagers[ids[index]]
		local cframe = top * CFrame.new(spot.Position) * CFrame.Angles(0, math.rad(spot.Yaw or 0), 0)
		PropFactory.villager(spot.Label, index, cframe).Parent = parent
	end
end

function IslandDress.install(island: Model, prefabId: string, top: CFrame, tones: { [string]: Color3 })
	local dress = PlansConfig.Dress[prefabId]
	if not dress then
		return
	end
	local current: Folder? = nil
	local function update()
		local rebuilt = IslandDress.isRebuilt(island)
		if current then
			current:Destroy()
		end
		local folder = decorate(
			if rebuilt then dress.Rebuilt.Blocks else dress.Ruin.Blocks,
			if rebuilt then "Rebuilt" else "Ruin",
			top,
			tones
		)
		if rebuilt then
			addVillagers(island, dress, top, folder)
		end
		folder.Parent = island
		current = folder
	end
	local last = IslandDress.isRebuilt(island)
	local function check()
		local rebuilt = IslandDress.isRebuilt(island)
		if rebuilt ~= last then
			last = rebuilt
			update()
		end
	end
	island:GetAttributeChangedSignal("Restored"):Connect(check)
	island:GetAttributeChangedSignal("Lit"):Connect(check)
	island:GetAttributeChangedSignal("Villagers"):Connect(function()
		if last then
			update()
		end
	end)
	update()
end

return IslandDress
