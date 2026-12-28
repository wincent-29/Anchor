--!nocheck
-- Perakit StarterGui.ShopMenu (Style C, mockup Figma "Lobby Panels" layar 01) + panggung greybox
-- ReplicatedStorage.Assets.ShopStage. Jalankan sekali di Studio mode Edit (command bar / MCP execute_luau);
-- hasilnya objek nyata yang tersimpan di place. Menjalankan ulang = rakit ulang (yang lama dihapus).
-- Kontrak nama dibaca oleh src/lobby/Client/Controllers/ShopController.luau.
-- Aturan: panel 9-slice (SliceCenter 56,56,944,704 @0.5), isi >= 44 px dari tepi panel (Asset_Pipeline B).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")

local IMG = {
	Panel = "rbxassetid://138569979275960",
	Plaque = "rbxassetid://77449558051351",
	Ribbon = "rbxassetid://123326295665765",
	ButtonRed = "rbxassetid://127854176708013",
	ButtonRedSmall = "rbxassetid://127854176708013",
	ButtonWood = "rbxassetid://86903001043041",
	SquareWood = "rbxassetid://136459737288529",
	CardDefault = "rbxassetid://82079903472045",
	CardSelected = "rbxassetid://70800966527915",
	CardLocked = "rbxassetid://133099756172819",
	Pearl = "rbxassetid://86573359882748",
	StainPanel = "rbxassetid://89838247083951",
	StainRow = "rbxassetid://118411565435869",
}
local COLOR = {
	Maroon = Color3.fromRGB(122, 23, 18),
	Brown = Color3.fromRGB(90, 58, 26),
	Cream = Color3.fromRGB(255, 243, 214),
	Dark = Color3.fromRGB(58, 36, 16),
	Chip = Color3.fromRGB(245, 230, 194),
}
local SERIF = "rbxasset://fonts/families/Merriweather.json"
local SANS = "rbxasset://fonts/families/Montserrat.json"

local function font(family, weight, italic)
	return Font.new(
		family,
		weight or Enum.FontWeight.Regular,
		if italic then Enum.FontStyle.Italic else Enum.FontStyle.Normal
	)
end

local function new(class, props, parent)
	local object = Instance.new(class)
	for key, value in props do
		object[key] = value
	end
	object.Parent = parent
	return object
end

local function frame(name, props, parent)
	props.Name = name
	if props.BackgroundTransparency == nil then
		props.BackgroundTransparency = 1
	end
	return new("Frame", props, parent)
end

local function image(name, asset, props, parent)
	props.Name = name
	props.Image = asset
	props.BackgroundTransparency = 1
	props.Size = props.Size or UDim2.fromScale(1, 1)
	return new("ImageLabel", props, parent)
end

-- Lapisan noda di atas kertas 9-slice; kepekatannya = ImageTransparency objek Stain.
local function stain(art, asset, inset)
	image("Stain", asset, {
		Position = UDim2.fromOffset(inset, inset),
		Size = UDim2.new(1, -2 * inset, 1, -2 * inset),
		ZIndex = art.ZIndex,
	}, art)
end

local function panelArt(parent)
	local art = image("Art", IMG.Panel, {
		ScaleType = Enum.ScaleType.Slice,
		SliceCenter = Rect.new(56, 56, 944, 704),
		SliceScale = 0.5,
		ZIndex = 0,
	}, parent)
	stain(art, IMG.StainPanel, 5)
	return art
end

local function label(name, text, props, parent)
	props.Name = name
	props.Text = text
	props.BackgroundTransparency = 1
	props.TextColor3 = props.TextColor3 or COLOR.Dark
	props.FontFace = props.FontFace or font(SERIF)
	props.TextSize = props.TextSize or 16
	return new("TextLabel", props, parent)
end

local function outline(parent, thickness, enabled)
	return new("UIStroke", {
		Name = "Outline",
		Color = COLOR.Dark,
		Thickness = thickness or 2,
		Enabled = enabled ~= false,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual,
	}, parent)
end

local function button(name, props, parent)
	props.Name = name
	props.BackgroundTransparency = 1
	props.Image = ""
	props.AutoButtonColor = false
	return new("ImageButton", props, parent)
end

local function px(x, y)
	return UDim2.fromOffset(x, y)
end

-- ===== Bersihkan versi lama =====
local old = StarterGui:FindFirstChild("ShopMenu")
if old then
	old:Destroy()
end

local gui = new("ScreenGui", {
	Name = "ShopMenu",
	ResetOnSpawn = false,
	IgnoreGuiInset = true,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
	DisplayOrder = 10, -- UiConfig.Layers.Modal
})

local shop = frame("Shop", { Size = UDim2.fromScale(1, 1), Visible = false }, gui)
shop:SetAttribute("KeepWorldVisible", true)

frame("DragArea", { Size = UDim2.fromScale(1, 1), ZIndex = 0 }, shop)

-- ===== Kiri atas: tutup (di bawah topbar Roblox 58 px; tombol menu Roblox ada di pojok kiri atas) =====
local topLeft = frame("TopLeft", { AnchorPoint = Vector2.new(0, 0), Position = px(22, 74), Size = px(60, 60) }, shop)
topLeft:SetAttribute("MotionEdge", "Top")
local close = button("CloseButton", { Size = UDim2.fromScale(1, 1) }, topLeft)
image("Art", IMG.SquareWood, { Size = UDim2.new(1, 12, 1, 12), Position = px(-6, -6) }, close)
local closeLabel = label("Label", "X", {
	Size = UDim2.fromScale(1, 1),
	TextColor3 = COLOR.Cream,
	FontFace = font(SERIF, Enum.FontWeight.Bold),
	TextSize = 26,
}, close)
outline(closeLabel, 2)

-- ===== Tengah atas: judul + tab =====
local topCenter = frame("TopCenter", {
	AnchorPoint = Vector2.new(0.5, 0),
	Position = UDim2.new(0.5, 0, 0, 4),
	Size = px(440, 160),
}, shop)
topCenter:SetAttribute("MotionEdge", "Top")
local plaque = frame(
	"TitlePlaque",
	{ AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 0), Size = px(360, 96) },
	topCenter
)
image("Art", IMG.Plaque, {}, plaque)
local title = label("Title", "SHOP", {
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.48),
	Size = UDim2.new(1, -60, 0, 44),
	TextColor3 = COLOR.Cream,
	FontFace = font(SERIF, Enum.FontWeight.Heavy),
	TextSize = 32,
}, plaque)
outline(title, 3)

local tabs = frame(
	"Tabs",
	{ AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 100), Size = px(420, 54) },
	topCenter
)
local ribbon = image(
	"Art",
	IMG.Ribbon,
	{ ScaleType = Enum.ScaleType.Slice, SliceCenter = Rect.new(40, 40, 680, 120), SliceScale = 0.4, ZIndex = 0 },
	tabs
)
stain(ribbon, IMG.StainRow, 4)
-- Tombol di frame "Row" supaya gambar pita tidak ikut disusun UIListLayout.
local row = frame("Row", { Size = UDim2.fromScale(1, 1) }, tabs)
new("UIListLayout", {
	FillDirection = Enum.FillDirection.Horizontal,
	HorizontalAlignment = Enum.HorizontalAlignment.Center,
	VerticalAlignment = Enum.VerticalAlignment.Center,
	Padding = UDim.new(0, 4),
	SortOrder = Enum.SortOrder.LayoutOrder,
}, row)
for index, tab in { "Ship", "Mystic", "Premium" } do
	local tabButton = button(tab .. "Tab", { Size = px(128, 40), LayoutOrder = index }, row)
	tabButton:SetAttribute("Tab", tab)
	image("Highlight", IMG.ButtonRedSmall, { Visible = index == 1 }, tabButton)
	local tabLabel = label("Label", tab, {
		Size = UDim2.fromScale(1, 1),
		TextColor3 = if index == 1 then COLOR.Cream else COLOR.Brown,
		FontFace = font(SERIF, Enum.FontWeight.Bold),
		TextSize = 18,
	}, tabButton)
	outline(tabLabel, 2, index == 1)
end

-- ===== Kanan atas: mata uang (salinan kapsul CurrencyHud agar tampilannya sama) =====
local topRight = frame(
	"TopRight",
	{ AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -22, 0, 18), Size = px(340, 56) },
	shop
)
topRight:SetAttribute("MotionEdge", "Top")
new("UIListLayout", {
	FillDirection = Enum.FillDirection.Horizontal,
	HorizontalAlignment = Enum.HorizontalAlignment.Right,
	VerticalAlignment = Enum.VerticalAlignment.Center,
	Padding = UDim.new(0, 12),
	SortOrder = Enum.SortOrder.LayoutOrder,
}, topRight)
local items = StarterGui.CurrencyHud.Container.Items
for index, pair in { { "PearlCard", "PearlLabel" }, { "BlackPearlCard", "BlackPearlLabel" } } do
	local card = items[pair[1]]:Clone()
	card.LayoutOrder = index
	card.Position = UDim2.new()
	card.AnchorPoint = Vector2.new()
	card[pair[2]].Name = "Amount"
	for _, object in card:GetDescendants() do
		if object:IsA("UIScale") then
			object:Destroy()
		end
	end
	card.Parent = topRight
end

-- ===== Panel kiri: kategori + grid =====
local MARGIN = 44
local PANEL = Vector2.new(360, 540)
local INNER = PANEL.X - MARGIN * 2

local list = frame(
	"ListPanel",
	{ AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 24, 0.5, 44), Size = px(PANEL.X, PANEL.Y) },
	shop
)
list:SetAttribute("MotionEdge", "Left")
panelArt(list)
local categories = frame("Categories", { Position = px(MARGIN, 38), Size = px(INNER, 72) }, list)
new("UIListLayout", {
	FillDirection = Enum.FillDirection.Horizontal,
	Wraps = true,
	Padding = UDim.new(0, 6),
	SortOrder = Enum.SortOrder.LayoutOrder,
}, categories)

local grid = new("ScrollingFrame", {
	Name = "ItemGrid",
	Position = px(MARGIN - 4, 116),
	Size = px(INNER + 8, PANEL.Y - 116 - MARGIN + 6),
	BackgroundTransparency = 1,
	BorderSizePixel = 0,
	CanvasSize = UDim2.new(),
	AutomaticCanvasSize = Enum.AutomaticSize.Y,
	ScrollingDirection = Enum.ScrollingDirection.Y,
	ScrollBarThickness = 5,
	ScrollBarImageColor3 = COLOR.Brown,
	ScrollBarImageTransparency = 0.3,
}, list)
new("UIGridLayout", {
	CellSize = px(126, 144),
	CellPadding = px(12, 14),
	SortOrder = Enum.SortOrder.LayoutOrder,
	HorizontalAlignment = Enum.HorizontalAlignment.Center,
}, grid)
new("UIPadding", { PaddingTop = UDim.new(0, 12), PaddingBottom = UDim.new(0, 8) }, grid)

label("TabSoon", "", {
	Position = px(MARGIN, 60),
	Size = px(INNER, PANEL.Y - 60 - MARGIN),
	TextWrapped = true,
	TextColor3 = COLOR.Brown,
	FontFace = font(SERIF, Enum.FontWeight.Regular, true),
	TextSize = 18,
	TextYAlignment = Enum.TextYAlignment.Center,
	Visible = false,
}, list)

-- ===== Panel kanan: detail =====
local detail = frame(
	"DetailPanel",
	{ AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -24, 0.5, 44), Size = px(PANEL.X, PANEL.Y) },
	shop
)
detail:SetAttribute("MotionEdge", "Right")
panelArt(detail)
label("ItemName", "Item", {
	Position = px(MARGIN, 40),
	Size = px(INNER, 34),
	TextColor3 = COLOR.Maroon,
	FontFace = font(SERIF, Enum.FontWeight.Heavy),
	TextSize = 26,
	TextXAlignment = Enum.TextXAlignment.Left,
	TextTruncate = Enum.TextTruncate.AtEnd,
}, detail)
label("ItemTags", "CANNON · TIER 1", {
	Position = px(MARGIN, 76),
	Size = px(INNER, 16),
	TextColor3 = COLOR.Brown,
	FontFace = font(SANS, Enum.FontWeight.Bold),
	TextSize = 12,
	TextXAlignment = Enum.TextXAlignment.Left,
}, detail)
label("Flavor", "", {
	Position = px(MARGIN, 98),
	Size = px(INNER, 40),
	TextWrapped = true,
	TextColor3 = COLOR.Brown,
	FontFace = font(SERIF, Enum.FontWeight.Regular, true),
	TextSize = 14,
	TextXAlignment = Enum.TextXAlignment.Left,
	TextYAlignment = Enum.TextYAlignment.Top,
}, detail)
local stats = frame("Stats", { Position = px(MARGIN, 150), Size = px(INNER, 170) }, detail)
new("UIListLayout", { Padding = UDim.new(0, 4), SortOrder = Enum.SortOrder.LayoutOrder }, stats)
label("Hint", "", {
	Position = px(MARGIN, 330),
	Size = px(INNER, 60),
	TextWrapped = true,
	TextColor3 = COLOR.Brown,
	FontFace = font(SERIF, Enum.FontWeight.Regular, true),
	TextSize = 14,
	TextXAlignment = Enum.TextXAlignment.Left,
	TextYAlignment = Enum.TextYAlignment.Bottom,
}, detail)
local buy = button("BuyButton", { Position = px(MARGIN, PANEL.Y - MARGIN - 66), Size = px(INNER, 66) }, detail)
image("Art", IMG.ButtonRed, {}, buy)
local buyLabel = label("Label", "OWNED", {
	Size = UDim2.fromScale(1, 1),
	TextColor3 = COLOR.Cream,
	FontFace = font(SERIF, Enum.FontWeight.Bold),
	TextSize = 24,
}, buy)
outline(buyLabel, 2.5)
image(
	"PriceIcon",
	IMG.Pearl,
	{ AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 14, 0.5, 0), Size = px(38, 38), Visible = false },
	buy
)

-- ===== Bawah tengah: ganti tampilan + petunjuk kontrol =====
local bottom = frame(
	"BottomCenter",
	{ AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, 1, -12), Size = px(320, 92) },
	shop
)
bottom:SetAttribute("MotionEdge", "Bottom")
local toggle = button(
	"ViewToggle",
	{ AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 0), Size = px(250, 58) },
	bottom
)
image("Art", IMG.ButtonWood, {}, toggle)
label("Label", "VIEW ON SHIP", {
	Size = UDim2.fromScale(1, 1),
	TextColor3 = COLOR.Cream,
	FontFace = font(SERIF, Enum.FontWeight.Heavy),
	TextSize = 20,
}, toggle)
local hint = label("ControlsHint", "Drag to rotate · Scroll to zoom", {
	AnchorPoint = Vector2.new(0.5, 1),
	Position = UDim2.new(0.5, 0, 1, 0),
	Size = px(320, 24),
	TextColor3 = COLOR.Cream,
	FontFace = font(SERIF, Enum.FontWeight.Regular, true),
	TextSize = 15,
}, bottom)
outline(hint, 1.5)

-- ===== Template =====
local templates = new("Folder", { Name = "Templates" }, gui)

local card = button("ItemCard", { Size = px(126, 144) }, templates)
card:SetAttribute("ArtDefault", IMG.CardDefault)
card:SetAttribute("ArtSelected", IMG.CardSelected)
image("Art", IMG.CardDefault, { ZIndex = 0 }, card)
new("ViewportFrame", {
	Name = "Preview",
	Position = px(10, 10),
	Size = px(106, 84),
	BackgroundTransparency = 1,
}, card)
label("NameLabel", "Item", {
	Position = px(8, 96),
	Size = px(110, 20),
	TextColor3 = COLOR.Maroon,
	FontFace = font(SERIF, Enum.FontWeight.Bold),
	TextSize = 14,
	TextTruncate = Enum.TextTruncate.AtEnd,
}, card)
label("SubLabel", "", {
	Position = px(8, 116),
	Size = px(110, 16),
	TextColor3 = COLOR.Brown,
	FontFace = font(SANS, Enum.FontWeight.Bold),
	TextSize = 12,
}, card)
local badge = frame("Badge", {
	AnchorPoint = Vector2.new(0.5, 0),
	Position = UDim2.new(0.5, 0, 0, -9),
	Size = px(84, 20),
	BackgroundTransparency = 0,
	BackgroundColor3 = COLOR.Maroon,
	Visible = false,
}, card)
new("UICorner", { CornerRadius = UDim.new(0, 10) }, badge)
label("Label", "EQUIPPED", {
	Size = UDim2.fromScale(1, 1),
	TextColor3 = COLOR.Cream,
	FontFace = font(SANS, Enum.FontWeight.ExtraBold),
	TextSize = 11,
}, badge)

local more = button("MoreCard", { Size = px(126, 144) }, templates)
image("Art", IMG.CardLocked, { ZIndex = 0 }, more)
label("NameLabel", "More soon", {
	Position = px(8, 86),
	Size = px(110, 20),
	TextColor3 = COLOR.Brown,
	FontFace = font(SERIF, Enum.FontWeight.Bold),
	TextSize = 14,
}, more)
label("SubLabel", "", {
	Position = px(8, 106),
	Size = px(110, 32),
	TextWrapped = true,
	TextColor3 = COLOR.Brown,
	FontFace = font(SERIF, Enum.FontWeight.Regular, true),
	TextSize = 11,
}, more)

local chip = new("TextButton", {
	Name = "Chip",
	AutomaticSize = Enum.AutomaticSize.X,
	Size = px(0, 30),
	AutoButtonColor = false,
	BackgroundColor3 = COLOR.Chip,
	Text = "Chip",
	TextColor3 = COLOR.Brown,
	FontFace = font(SERIF, Enum.FontWeight.Bold),
	TextSize = 14,
}, templates)
chip:SetAttribute("SelectedColor", COLOR.Maroon)
chip:SetAttribute("IdleColor", COLOR.Chip)
new("UICorner", { CornerRadius = UDim.new(0, 15) }, chip)
new("UIPadding", { PaddingLeft = UDim.new(0, 12), PaddingRight = UDim.new(0, 12) }, chip)
new("UIStroke", { Color = COLOR.Brown, Thickness = 1.5, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, chip)

local statRow = frame("StatRow", { Size = px(INNER, 30) }, templates)
label("Label", "Stat", {
	Size = UDim2.new(0.6, 0, 1, 0),
	TextColor3 = COLOR.Dark,
	TextSize = 15,
	TextXAlignment = Enum.TextXAlignment.Left,
}, statRow)
label("Value", "0", {
	AnchorPoint = Vector2.new(1, 0),
	Position = UDim2.fromScale(1, 0),
	Size = UDim2.new(0.4, 0, 1, 0),
	TextColor3 = COLOR.Maroon,
	FontFace = font(SANS, Enum.FontWeight.Bold),
	TextSize = 15,
	TextXAlignment = Enum.TextXAlignment.Right,
}, statRow)
frame("Divider", {
	AnchorPoint = Vector2.new(0, 1),
	Position = UDim2.fromScale(0, 1),
	Size = UDim2.new(1, 0, 0, 1),
	BackgroundTransparency = 0.75,
	BackgroundColor3 = COLOR.Brown,
	BorderSizePixel = 0,
}, statRow)

gui.Parent = StarterGui

-- ===== Panggung greybox (ganti dengan model Blender nanti; Design_Backlog LB-07) =====
local assets = ReplicatedStorage:FindFirstChild("Assets")
local oldStage = assets:FindFirstChild("ShopStage")
if oldStage then
	oldStage:Destroy()
end
local stage = Instance.new("Model")
stage.Name = "ShopStage"
local podium = new("Part", {
	Name = "Podium",
	Shape = Enum.PartType.Cylinder,
	Size = Vector3.new(2, 26, 26),
	CFrame = CFrame.new(0, -1, 0) * CFrame.Angles(0, 0, math.rad(90)),
	Anchored = true,
	CanCollide = false,
	CanQuery = false,
	CanTouch = false,
	Material = Enum.Material.WoodPlanks,
	Color = Color3.fromRGB(150, 104, 62),
}, stage)
new("PointLight", { Color = Color3.fromRGB(255, 222, 180), Brightness = 1.2, Range = 40 }, podium)
stage.WorldPivot = CFrame.new()
stage.Parent = assets

return "ShopMenu + ShopStage dirakit"
