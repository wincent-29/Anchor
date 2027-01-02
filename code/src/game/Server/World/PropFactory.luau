--!strict
-- Pembuat benda pulau GREYBOX (Design Backlog GM-08, GM-09, GM-12). Model final diletakkan di
-- ServerStorage.Assets.Props.<Kind> (Model dengan PrimaryPart "Root" di dasar benda); kode tidak perlu berubah.
-- Part bernama "Loot" disembunyikan saat isinya habis.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local AssetStore = require(ReplicatedStorage.Shared.Utils.AssetStore)

local PropFactory = {}

local WOOD = Color3.fromRGB(134, 94, 58)
local DARK_WOOD = Color3.fromRGB(96, 66, 42)
local IRON = Color3.fromRGB(70, 72, 78)
local GOLD = Color3.fromRGB(230, 186, 80)
local PAPER = Color3.fromRGB(232, 210, 160)
local LEAF = Color3.fromRGB(92, 150, 78)
local FRUIT = Color3.fromRGB(240, 170, 50)
local DIRT = Color3.fromRGB(140, 108, 72)
local RED = Color3.fromRGB(190, 40, 40)
local PURPLE = Color3.fromRGB(120, 72, 150)
local UPRIGHT = CFrame.Angles(0, 0, math.rad(90)) -- silinder Part memanjang di sumbu X

local Material = Enum.Material

type SignStyle = { Size: UDim2, Height: number, MaxDistance: number }
local MERCHANT_SIGN: SignStyle = { Size = UDim2.fromScale(8, 2), Height = 4.5, MaxDistance = 250 }
local VILLAGER_SIGN: SignStyle = { Size = UDim2.fromScale(5, 1), Height = 3.6, MaxDistance = 60 }
local TOOL_SIGN: SignStyle = { Size = UDim2.fromScale(5, 1), Height = 2, MaxDistance = 45 }

local function part(name: string, size: Vector3, offset: CFrame, color: Color3, material: Enum.Material): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = size
	p.CFrame = offset
	p.Color = color
	p.Material = material
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	return p
end

local function cylinder(name: string, height: number, width: number, y: number, color: Color3): Part
	local size = Vector3.new(height, width, width)
	local p = part(name, size, CFrame.new(0, y, 0) * UPRIGHT, color, Material.WoodPlanks)
	p.Shape = Enum.PartType.Cylinder
	return p
end

-- Pohon rindang (cetakan ServerStorage.Assets.Fortress.Decor) yang dikecilkan; hanya batangnya yang berkolisi.
local TREE = { Template = "AO_CanopyTree", Height = 15, TrunkWidth = 1.8, TrunkHeight = 7, FruitSize = 0.9 }
local FRUITS = { -- letak buah di bawah tajuk, terbagi tinggi pohon
	Vector3.new(0.2, 0.5, 0.1),
	Vector3.new(-0.17, 0.47, 0.18),
	Vector3.new(-0.1, 0.52, -0.22),
	Vector3.new(0.12, 0.46, -0.16),
	Vector3.new(0.02, 0.5, 0.26),
}

local function leafyTree(): { Instance }?
	local fortress = AssetStore.find("Fortress")
	local decor = fortress and fortress:FindFirstChild("Decor")
	local template = decor and decor:FindFirstChild(TREE.Template)
	if not template or not template:IsA("Model") then
		return nil
	end
	local look = template:Clone()
	look.Name = "Look"
	look:ScaleTo(look:GetScale() * TREE.Height / look:GetExtentsSize().Y)
	look:PivotTo(CFrame.identity)
	for _, child in look:GetDescendants() do
		if child:IsA("BasePart") then
			child.CanCollide = false
		end
	end
	local size = Vector3.new(TREE.TrunkWidth, TREE.TrunkHeight, TREE.TrunkWidth)
	local trunk = part("Trunk", size, CFrame.new(0, TREE.TrunkHeight / 2, 0), DARK_WOOD, Material.Wood)
	trunk.Transparency = 1
	local parts: { Instance } = { look, trunk }
	for _, offset in FRUITS do
		local fruit =
			part("Loot", Vector3.one * TREE.FruitSize, CFrame.new(offset * TREE.Height), FRUIT, Material.SmoothPlastic)
		fruit.Shape = Enum.PartType.Ball
		table.insert(parts, fruit)
	end
	return parts
end

local function fruitTree(): { Instance }
	local leafy = leafyTree()
	if leafy then
		return leafy
	end
	local parts: { Instance } = {
		part("Trunk", Vector3.new(1.4, 9, 1.4), CFrame.new(0, 4.5, 0), DARK_WOOD, Material.Wood),
		part("Leaves", Vector3.new(8, 4, 8), CFrame.new(0, 10, 0), LEAF, Material.Grass),
	}
	for _, offset in { Vector3.new(2.6, 7.6, 1), Vector3.new(-2, 7.6, 2.4), Vector3.new(-1, 7.6, -2.8) } do
		local fruit = part("Loot", Vector3.one * 1.2, CFrame.new(offset), FRUIT, Material.SmoothPlastic)
		fruit.Shape = Enum.PartType.Ball
		table.insert(parts, fruit)
	end
	return parts
end

local function mapItem(): { Part }
	local paper = part("Paper", Vector3.new(0.6, 0.6, 2.2), CFrame.new(0, 0.5, 0), PAPER, Material.Fabric)
	-- Kilau tipis sebagai petunjuk dari dekat.
	local glint = Instance.new("ParticleEmitter")
	glint.Name = "Glint"
	glint.Color = ColorSequence.new(Color3.fromRGB(255, 226, 140))
	glint.LightEmission = 0.8
	glint.Size = NumberSequence.new(0.35, 0)
	glint.Lifetime = NumberRange.new(0.8, 1.4)
	glint.Rate = 3
	glint.Speed = NumberRange.new(1, 2)
	glint.SpreadAngle = Vector2.new(40, 40)
	glint.Parent = paper
	return { paper }
end

local function treasureMark(): { Part }
	local base = CFrame.new(0, 0.2, 0)
	local parts = {
		part("Dirt", Vector3.new(7, 0.2, 7), CFrame.new(0, 0.05, 0), DIRT, Material.Ground),
		part("Stroke", Vector3.new(6, 0.2, 1), base * CFrame.Angles(0, math.rad(45), 0), RED, Material.SmoothPlastic),
		part("Stroke", Vector3.new(6, 0.21, 1), base * CFrame.Angles(0, math.rad(-45), 0), RED, Material.SmoothPlastic),
	}
	for _, p in parts do
		p.CanCollide = false
	end
	return parts
end

-- Tulisan melayang di atas benda.
local function sign(text: string, style: SignStyle, color: Color3?): BillboardGui
	local gui = Instance.new("BillboardGui")
	gui.Name = "Sign"
	gui.Size = style.Size
	gui.StudsOffset = Vector3.new(0, style.Height, 0)
	gui.MaxDistance = style.MaxDistance
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Text = text
	label.TextColor3 = color or GOLD
	label.TextStrokeTransparency = 0.3
	label.Font = Enum.Font.GothamBold
	label.TextScaled = true
	label.Parent = gui
	return gui
end

-- Balok berwarna + tulisan; cukup dikenali.
local function merchant(): { Part }
	local body = part("Body", Vector3.new(3, 6, 3), CFrame.new(0, 3, 0), PURPLE, Material.SmoothPlastic)
	sign("Merchant", MERCHANT_SIGN).Parent = body
	return { body }
end

local BUILDERS: { [string]: () -> { any } } = {
	Barrel = function()
		return {
			cylinder("Body", 3.4, 2.6, 1.7, WOOD),
			cylinder("Band", 0.4, 2.75, 2.6, IRON),
			cylinder("Band", 0.4, 2.75, 0.8, IRON),
		}
	end,
	Crate = function()
		return {
			part("Body", Vector3.new(3, 2.6, 3), CFrame.new(0, 1.3, 0), WOOD, Material.WoodPlanks),
			part("Lid", Vector3.new(3.3, 0.4, 3.3), CFrame.new(0, 2.7, 0), DARK_WOOD, Material.WoodPlanks),
		}
	end,
	TreasureChest = function()
		return {
			part("Body", Vector3.new(4, 2, 2.6), CFrame.new(0, 1, 0), DARK_WOOD, Material.WoodPlanks),
			part("Lid", Vector3.new(4.2, 0.9, 2.8), CFrame.new(0, 2.4, 0), WOOD, Material.WoodPlanks),
			part("Lock", Vector3.new(0.8, 1, 0.3), CFrame.new(0, 1.9, -1.45), GOLD, Material.Metal),
		}
	end,
	FruitTree = fruitTree,
	EnemyDrop = function()
		return { part("Body", Vector3.new(1.6, 1.4, 1.6), CFrame.new(0, 0.7, 0), PAPER, Material.Fabric) }
	end,
	Wreckage = function()
		return { part("Body", Vector3.new(4, 2, 4), CFrame.new(0, 0, 0), DARK_WOOD, Material.WoodPlanks) }
	end,
	TreasureMapItem = mapItem,
	TreasureMark = treasureMark,
	Merchant = merchant,
	Blacksmith = function()
		local body = part("Body", Vector3.new(2.2, 4, 1.5), CFrame.new(0, 2, 0), IRON, Material.SmoothPlastic)
		local head = part("Head", Vector3.new(1.4, 1.4, 1.4), CFrame.new(0, 4.7, 0), GOLD, Material.SmoothPlastic)
		local apron = part("Apron", Vector3.new(2.25, 2.4, 0.2), CFrame.new(0, 1.5, -0.75), DARK_WOOD, Material.Fabric)
		sign("Blacksmith", MERCHANT_SIGN).Parent = body
		return { body, head, apron }
	end,
	ToolPickup = function()
		return { part("Body", Vector3.new(1.6, 0.6, 1.6), CFrame.new(0, 0.3, 0), IRON, Material.Metal) }
	end,
}

-- Model siap pakai di `cframe` (dasar benda menempel di titik itu), belum diberi Parent.
function PropFactory.build(kind: string, cframe: CFrame): Model
	local template = AssetStore.find("Props", kind)
	if template then
		local clone = template:Clone()
		clone:PivotTo(cframe)
		return clone
	end

	local builder = BUILDERS[kind]
	assert(builder, `[PropFactory] Jenis tidak dikenal: {kind}`)
	local model = Instance.new("Model")
	model.Name = kind
	local root = part("Root", Vector3.new(1, 0.2, 1), CFrame.identity, WOOD, Material.SmoothPlastic)
	root.Transparency = 1
	root.CanCollide = false
	root.CanQuery = false
	root.Parent = model
	for _, piece in builder() do
		piece.Parent = model
	end
	model.PrimaryPart = root
	model:PivotTo(cframe)
	return model
end

-- Warga desa greybox: badan & kepala sederhana, warna baju bergantian, nama pekerjaan di atasnya.
local SHIRTS = {
	Color3.fromRGB(86, 122, 152),
	Color3.fromRGB(172, 120, 72),
	Color3.fromRGB(110, 138, 88),
	Color3.fromRGB(158, 92, 80),
}
local SKIN = Color3.fromRGB(226, 182, 142)
function PropFactory.villager(text: string, index: number, cframe: CFrame): Model
	local model = Instance.new("Model")
	model.Name = "Villager"
	local shirt = SHIRTS[(index - 1) % #SHIRTS + 1]
	local body = part("Body", Vector3.new(2, 4, 1.4), CFrame.new(0, 2, 0), shirt, Material.SmoothPlastic)
	part("Head", Vector3.new(1.3, 1.3, 1.3), CFrame.new(0, 4.65, 0), SKIN, Material.SmoothPlastic).Parent = model
	sign(text, VILLAGER_SIGN).Parent = body
	body.Parent = model
	model.PrimaryPart = body
	model:PivotTo(cframe * CFrame.new(0, 2, 0))
	return model
end

-- Tool tergeletak: kotak kecil + nama tool. Model final: ServerStorage.Assets.Props.ToolPickup.
function PropFactory.toolPickup(text: string, color: Color3, cframe: CFrame): Model
	local model = PropFactory.build("ToolPickup", cframe)
	local root = model.PrimaryPart :: BasePart
	sign(text, TOOL_SIGN, color).Parent = root
	return model
end

-- Barrel stok kapal (unanchored; StorageService yang mengelas ke lambung).
function PropFactory.shipBarrel(): Part
	local barrel = cylinder("StorageBarrel", 3.4, 2.8, 0, WOOD)
	barrel.Anchored = false
	barrel.Massless = true
	return barrel
end

-- Barrel stok Fortress. Model final: ServerStorage.Assets.FortBarrel (titik asal = dasar); Part-nya lalu jadi kolisi saja.
-- `base` = titik di lantai.
function PropFactory.fortBarrel(base: CFrame, height: number, diameter: number, color: Color3): Part
	local barrel = cylinder("FortBarrel", height, diameter, 0, color)
	barrel.CFrame = base * CFrame.new(0, height / 2, 0) * barrel.CFrame.Rotation
	local model = AssetStore.find("FortBarrel")
	if model then
		local look = model:Clone()
		look.Name = "Look"
		look:PivotTo(base)
		look.Parent = barrel
		barrel.Transparency = 1
		barrel.CastShadow = false
	end
	return barrel
end

-- Gabungkan semua part ke "Root" tanpa kolisi & tanpa massa, agar bisa dibawa atau menempel di kapal.
function PropFactory.makeCarriable(model: Model)
	local root = model.PrimaryPart :: BasePart
	for _, child in model:GetDescendants() do
		if child:IsA("BasePart") then
			child.CanCollide = false
			child.CanTouch = false
			child.CanQuery = false
			child.Massless = true
			if child ~= root then
				local weld = Instance.new("WeldConstraint")
				weld.Part0 = root
				weld.Part1 = child
				weld.Parent = child
				child.Anchored = false
			end
		end
	end
end

-- Tampilkan / sembunyikan Part "Loot" (mis. buah di pohon). Benda lain tetap terlihat walau kosong.
function PropFactory.setFilled(model: Model, filled: boolean)
	for _, child in model:GetDescendants() do
		if child:IsA("BasePart") and child.Name == "Loot" then
			child.Transparency = if filled then 0 else 1
			child.CanCollide = filled
			child.CanQuery = filled
		end
	end
end

return PropFactory
