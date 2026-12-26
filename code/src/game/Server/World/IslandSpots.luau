--!strict
-- Titik spawn tetap per pulau (Tool, Container, Mark, Merchant, Enemy). Data: IslandLayoutsConfig, atau Attachment
-- "<Kind>Spot" di model pulau bila ada. Titik diubah sementara oleh SpotEditor (panel developer).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local LayoutTypes = require(ReplicatedStorage.Shared.Config.IslandLayoutsConfig)

local Surface = require(script.Parent.Surface)

local IslandSpots = {}

IslandSpots.Kinds = { "Tool", "Container", "Mark", "Merchant", "Enemy", "Guard", "FogSpawn" }

local random = Random.new()
local layouts: { [string]: LayoutTypes.Layout } = {} -- salinan yang boleh diubah, per PrefabId

local function prefabOf(island: Model): string
	return island:GetAttribute("PrefabId") :: string
end

-- Titik milik prefab pulau ini. Semua pulau dengan prefab yang sama berbagi daftar yang sama.
function IslandSpots.layout(island: Model): LayoutTypes.Layout
	local prefabId = prefabOf(island)
	local existing = layouts[prefabId]
	if existing then
		return existing
	end
	local source = Config.IslandLayouts[prefabId]
	if not source then
		warn(`[IslandSpots] {prefabId} belum punya titik di IslandLayoutsConfig`)
	end
	local copy: LayoutTypes.Layout = {}
	for _, kind in IslandSpots.Kinds do
		copy[kind] = if source and source[kind] then table.clone(source[kind]) else {}
	end
	layouts[prefabId] = copy
	return copy
end

local function attachments(island: Model, kind: string): { CFrame }
	local found: { CFrame } = {}
	for _, child in island:GetDescendants() do
		if child:IsA("Attachment") and child.Name == `{kind}Spot` then
			table.insert(found, child.WorldCFrame)
		end
	end
	return found
end

-- true bila titik jenis ini berasal dari Attachment di model (tidak bisa diubah lewat panel developer).
function IslandSpots.isFromModel(island: Model, kind: string): boolean
	return #attachments(island, kind) > 0
end

-- Posisi { X, Z } relatif pusat pulau.
function IslandSpots.toLocal(island: Model, position: Vector3): LayoutTypes.Spot
	local ground = island.PrimaryPart :: BasePart
	local point = ground.CFrame:PointToObjectSpace(position)
	return { math.round(point.X), math.round(point.Z) }
end

-- Semua titik jenis ini di dunia (Y = permukaan tanah), urutannya sama dengan daftar di layout.
function IslandSpots.list(island: Model, kind: string): { CFrame }
	local result = attachments(island, kind)
	if #result > 0 then
		return result
	end
	local ground = island.PrimaryPart :: BasePart
	local layered = island:FindFirstChild("Layout") ~= nil
	for _, spot in IslandSpots.layout(island)[kind] do
		local cframe = ground.CFrame * CFrame.new(spot[1], ground.Size.Y / 2, spot[2])
		if layered then -- naik ke teras di titik itu
			local height = spot[3] or 0 -- hanya titik dari Plan yang tahu tinggi lantainya
			cframe = cframe.Rotation + Surface.find(ground, (cframe * CFrame.new(0, height, 0)).Position)
		end
		table.insert(result, cframe)
	end
	return result
end

-- Bobot jenis container untuk satu titik: di bawah atap & di lantai buatan (dermaga) tidak ada pohon buah.
function IslandSpots.containerKinds(island: Model, spot: CFrame): { [string]: number }
	local content = Config.IslandContent
	local layout = island:FindFirstChild("Layout")
	if not layout then
		return content.ContainerKinds
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { layout }
	params.RespectCanCollide = true
	local roof = Workspace:Raycast(spot.Position + Vector3.yAxis, Vector3.yAxis * content.RoofCheckHeight, params)
	local floor = Workspace:Raycast(spot.Position + Vector3.yAxis, Vector3.yAxis * -4, params)
	local built = floor and content.BuiltFloors[floor.Instance.Name]
	return if roof or built then content.CoveredContainerKinds else content.ContainerKinds
end

-- Sama seperti `list`, tetapi urutan dan arah hadapnya diacak.
function IslandSpots.shuffled(island: Model, kind: string): { CFrame }
	local result = IslandSpots.list(island, kind)
	random:Shuffle(result)
	for index, spot in result do
		result[index] = spot * CFrame.Angles(0, random:NextNumber(0, 2 * math.pi), 0)
	end
	return result
end

return IslandSpots
