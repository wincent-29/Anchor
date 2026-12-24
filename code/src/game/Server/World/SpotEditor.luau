--!strict
-- Alat developer (Studio) untuk menata titik spawn pulau langsung di dalam game.
-- Perubahan hanya hidup selama sesi: cetak hasilnya dengan `print`, lalu tempel ke IslandLayoutsConfig.

local Workspace = game:GetService("Workspace")

local IslandSpots = require(script.Parent.IslandSpots)

local COLORS: { [string]: Color3 } = {
	Tool = Color3.fromRGB(80, 170, 255),
	Container = Color3.fromRGB(190, 130, 70),
	Mark = Color3.fromRGB(230, 60, 60),
	Merchant = Color3.fromRGB(180, 100, 220),
	Enemy = Color3.fromRGB(240, 240, 230),
	Guard = Color3.fromRGB(110, 230, 110),
	FogSpawn = Color3.fromRGB(170, 200, 255),
}
local MARKER_SIZE = Vector3.new(0.6, 12, 0.6)

local SpotEditor = {}

local folder: Folder? = nil
local shownIslands: { Model } = {}

local function marker(kind: string, index: number, spot: CFrame): Part
	local pole = Instance.new("Part")
	pole.Name = `{kind}{index}`
	pole.Anchored = true
	pole.CanCollide = false
	pole.CanQuery = false
	pole.CanTouch = false
	pole.CastShadow = false
	pole.Material = Enum.Material.Neon
	pole.Color = COLORS[kind]
	pole.Transparency = 0.3
	pole.Size = MARKER_SIZE
	pole.CFrame = spot * CFrame.new(0, MARKER_SIZE.Y / 2, 0)
	local gui = Instance.new("BillboardGui")
	gui.Size = UDim2.fromOffset(110, 20)
	gui.StudsOffset = Vector3.new(0, MARKER_SIZE.Y / 2 + 1, 0)
	gui.AlwaysOnTop = true
	gui.MaxDistance = 180
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Text = `{kind} {index}`
	label.TextColor3 = COLORS[kind]
	label.TextStrokeTransparency = 0
	label.Font = Enum.Font.SourceSansBold
	label.TextSize = 16
	label.Parent = gui
	gui.Parent = pole
	return pole
end

local function draw()
	if folder then
		folder:Destroy()
		folder = nil
	end
	if #shownIslands == 0 then
		return
	end
	local new = Instance.new("Folder")
	new.Name = "SpawnPoints"
	for _, island in shownIslands do
		for _, kind in IslandSpots.Kinds do
			for index, spot in IslandSpots.list(island, kind) do
				marker(kind, index, spot).Parent = new
			end
		end
	end
	new.Parent = Workspace
	folder = new
end

-- Tampilkan titik di semua pulau dalam daftar; daftar kosong = sembunyikan.
function SpotEditor.show(islands: { Model })
	shownIslands = islands
	draw()
end

function SpotEditor.add(island: Model, kind: string, position: Vector3): (boolean, string?)
	if IslandSpots.isFromModel(island, kind) then
		return false, "SpotsInModel"
	end
	table.insert(IslandSpots.layout(island)[kind], IslandSpots.toLocal(island, position))
	draw()
	return true, nil
end

-- Hapus titik jenis ini yang paling dekat dengan `position`.
function SpotEditor.removeNearest(island: Model, kind: string, position: Vector3): (boolean, string?)
	if IslandSpots.isFromModel(island, kind) then
		return false, "SpotsInModel"
	end
	local best: number? = nil
	local bestDistance = math.huge
	for index, spot in IslandSpots.list(island, kind) do
		local distance = (spot.Position - position).Magnitude
		if distance < bestDistance then
			best, bestDistance = index, distance
		end
	end
	if not best then
		return false, "NoSpot"
	end
	table.remove(IslandSpots.layout(island)[kind], best)
	draw()
	return true, nil
end

-- Cetak titik prefab pulau ini ke Output, siap ditempel ke IslandLayoutsConfig.
function SpotEditor.print(island: Model)
	local lines = { `\t{island:GetAttribute("PrefabId")} = \{` }
	local layout = IslandSpots.layout(island)
	for _, kind in IslandSpots.Kinds do
		if #layout[kind] > 0 then
			table.insert(lines, `\t\t{kind} = \{`)
			for _, spot in layout[kind] do
				table.insert(lines, `\t\t\t\{ {spot[1]}, {spot[2]} \},`)
			end
			table.insert(lines, "\t\t},")
		end
	end
	table.insert(lines, "\t},")
	print("[SpotEditor] Tempel ke IslandLayoutsConfig:\n" .. table.concat(lines, "\n"))
end

return SpotEditor
