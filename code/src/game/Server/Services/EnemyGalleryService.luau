--!strict
-- Galeri musuh untuk panel DEV: semua musuh darat (EnemiesConfig.Land) berdiri sebagai patung berlabel di samping boneka
-- setinggi pemain, jauh di bawah laut. Lantai di depannya = lapangan uji: tombol spawn di panel DEV berfungsi di sana.
-- Dibuat saat pertama kali dibuka, jadi server biasa tidak pernah memuatnya. Angka: EnemiesConfig.Gallery.
-- Kontrak: Workspace.World.EnemyGallery (Attribute Kind = "Showcase", Layer 1, PrimaryPart "Ground").

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Places = require(script.Parent.Parent.CrewAi.Places)
local EnemyFactory = require(script.Parent.Parent.Enemies.EnemyFactory)

local Gallery = Config.Enemies.Gallery
local Land = Config.Enemies.Land

local EnemyGalleryService = {}

local land: Model? = nil

local function block(name: string, size: Vector3, position: Vector3, color: Color3, parent: Instance): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.Size = size
	part.Position = position
	part.Color = color
	part.Material = Enum.Material.SmoothPlastic
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.Parent = parent
	return part
end

-- Alas berlabel; mengembalikan titik berdiri di atasnya.
local function plinth(model: Model, column: number, columns: number, rowIndex: number, text: string): Vector3
	local ground = model.PrimaryPart :: BasePart
	local rise = Gallery.PlinthSize.Y + (rowIndex - 1) * Gallery.RowRise
	local size = Vector3.new(Gallery.PlinthSize.X, rise, Gallery.PlinthSize.Z)
	local x = (column - (columns + 1) / 2) * Gallery.Spacing
	local z = Gallery.RowZ - (rowIndex - 1) * Gallery.RowGap
	local base = ground.Position + Vector3.new(x, ground.Size.Y / 2, z)
	local part = block("Plinth", size, base + Vector3.new(0, rise / 2, 0), Gallery.PlinthColor, model)
	-- Tulisan di sisi depan alas, supaya tidak menutup patungnya.
	local gui = Instance.new("SurfaceGui")
	gui.Name = "NamePlate"
	gui.Face = Enum.NormalId.Back -- sisi +Z = arah datang pemain
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = Gallery.LabelPixels
	gui.LightInfluence = 0
	gui.MaxDistance = Gallery.LabelDistance
	local label = Instance.new("TextLabel")
	label.Name = "Text"
	label.Size = UDim2.new(1, 0, 0, Gallery.PlinthSize.Y * Gallery.LabelPixels)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.GothamBold
	label.TextScaled = true
	label.TextColor3 = Color3.new(1, 1, 1)
	label.Text = text
	label.Parent = gui
	gui.Parent = part
	return base + Vector3.new(0, rise, 0)
end

local function freeze(statue: Model)
	for _, descendant in statue:GetDescendants() do
		if descendant:IsA("BasePart") then
			descendant.Anchored = true
			descendant.CanCollide = false
			descendant.CanQuery = false
		elseif descendant:IsA("Humanoid") then
			descendant:Destroy() -- patung: tanpa AI, tanpa bar HP
		end
	end
end

local function statue(enemyId: string, point: Vector3, parent: Instance)
	local definition = Land[enemyId]
	local model = EnemyFactory.land(enemyId, definition, point, math.pi, definition.Health, 1)
	model:RemoveTag(EnemyFactory.LandTag)
	freeze(model)
	model:PivotTo(model:GetPivot() - Vector3.new(0, Config.Enemies.LandSpawn.SpawnLift, 0))
	model.Parent = parent
end

-- Boneka pembanding setinggi pemain (badan R15 standar 5,46 stud).
local function playerDummy(point: Vector3, parent: Instance)
	local model = Instance.new("Model")
	model.Name = "PlayerScale"
	local function add(size: Vector3, offset: Vector3)
		block("Block", size, point + offset, Gallery.PlayerColor, model).CanCollide = false
	end
	for _, side in { -1, 1 } do
		add(Vector3.new(0.95, 2.2, 0.95), Vector3.new(0.5 * side, 1.1, 0))
		add(Vector3.new(0.95, 2.1, 0.95), Vector3.new(1.5 * side, 3.25, 0))
	end
	add(Vector3.new(1.95, 2.1, 1), Vector3.new(0, 3.25, 0))
	add(Vector3.new(1.16, 1.16, 1.16), Vector3.new(0, 4.88, 0))
	model.Parent = parent
end

local function sortedIds(ranged: boolean): { string }
	local ids: { string } = {}
	for enemyId, definition in Land do
		if (definition.Ranged == true) == ranged then
			table.insert(ids, enemyId)
		end
	end
	table.sort(ids, function(a, b)
		local first, second = Land[a], Land[b]
		if first.Species ~= second.Species then
			return first.Species > second.Species
		end
		return first.Level < second.Level
	end)
	return ids
end

local function build(): Model
	EnemyFactory.ensureCollisionGroups()
	local model = Instance.new("Model")
	model.Name = "EnemyGallery"
	model:SetAttribute("Kind", "Showcase")
	model:SetAttribute("Layer", 1)
	local ground = block("Ground", Gallery.GroundSize, Gallery.Origin, Gallery.GroundColor, model)
	model.PrimaryPart = ground

	local front = sortedIds(false)
	local columns = #front + 1
	playerDummy(plinth(model, 1, columns, 1, "Player"), model)
	for rowIndex, ids in { front, sortedIds(true) } do
		for index, enemyId in ids do
			local definition = Land[enemyId]
			local text = `d{definition.Level} {definition.DisplayName}`
			statue(enemyId, plinth(model, index + 1, columns, rowIndex, text), model)
		end
	end
	model.Parent = Workspace:WaitForChild("World")
	Places.addTestGround(ground) -- kru AI bisa ikut bertarung di sini
	return model
end

-- Titik datang di depan barisan patung (galeri dibuat bila belum ada).
function EnemyGalleryService:Open(): Vector3
	local model = land or build()
	land = model
	local ground = model.PrimaryPart :: BasePart
	return ground.Position + Vector3.new(0, ground.Size.Y / 2, Gallery.ArrivalZ)
end

-- Daratan galeri untuk alat uji; nil bila belum pernah dibuka.
function EnemyGalleryService:GetLand(): Model?
	return land
end

return EnemyGalleryService
