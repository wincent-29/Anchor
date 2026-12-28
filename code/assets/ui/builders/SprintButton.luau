--!nocheck
-- Perakit tombol Sprint HP (Design Backlog LB-20) di StarterGui.LobbyHud. Jalankan di Studio mode Edit
-- (command bar / MCP execute_luau); hasilnya objek nyata yang tersimpan di place. Menjalankan ulang = rakit ulang.
-- Kontrak nama dibaca oleh src/lobby/Client/Controllers/SprintController.luau (posisi & ukuran diatur kode
-- mengikuti tombol Jump bawaan; nilai di sini hanya cadangan).
-- Gaya: medallion kuningan yang sama dengan tombol menu kiri (Style C) + tulisan, tanpa ikon (greybox cukup tulisan).

local StarterGui = game:GetService("StarterGui")

local IMG_MEDALLION = "rbxassetid://129785343273664"
local CREAM = Color3.fromRGB(255, 243, 214)
local STROKE = Color3.fromRGB(58, 36, 16)
local GLOW = Color3.fromRGB(255, 243, 214)
local SERIF = "rbxasset://fonts/families/Merriweather.json"

local function new(class, props, parent)
	local object = Instance.new(class)
	for key, value in props do
		object[key] = value
	end
	object.Parent = parent
	return object
end

local hud = StarterGui:WaitForChild("LobbyHud")
local old = hud:FindFirstChild("SprintControl")
if old then
	old:Destroy()
end

local control = new("Frame", {
	Name = "SprintControl",
	AnchorPoint = Vector2.new(1, 0.5),
	Position = UDim2.new(1, -110, 1, -130),
	Size = UDim2.fromOffset(70, 70),
	BackgroundTransparency = 1,
	Visible = false, -- kode menampilkannya hanya untuk pemain HP
}, nil)

local button = new("ImageButton", {
	Name = "SprintButton",
	Size = UDim2.fromScale(1, 1),
	BackgroundTransparency = 1,
	Image = "",
	AutoButtonColor = false,
}, control)

-- Lingkaran emas di belakang medallion saat lari menyala.
local glow = new("Frame", {
	Name = "ActiveGlow",
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromScale(1.5, 1.5), -- lebih besar dari bingkai medallion (1.32) agar cincinnya terlihat
	BackgroundColor3 = GLOW,
	BackgroundTransparency = 0.15,
	Visible = false,
	ZIndex = 0,
}, button)
new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, glow)

local medallion = new("Frame", {
	Name = "Medallion",
	Size = UDim2.fromScale(1, 1),
	BackgroundTransparency = 1,
}, button)
new("ImageLabel", {
	Name = "Art",
	Image = IMG_MEDALLION,
	BackgroundTransparency = 1,
	-- Sama seperti medallion menu: gambar 24 px lebih besar dari kotak 76 px (bingkai keluar sedikit).
	Position = UDim2.fromScale(-0.16, -0.16),
	Size = UDim2.fromScale(1.32, 1.32),
}, medallion)

local label = new("TextLabel", {
	Name = "Label",
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromScale(0.78, 0.3),
	BackgroundTransparency = 1,
	Text = "SPRINT",
	TextScaled = true,
	TextColor3 = CREAM,
	FontFace = Font.new(SERIF, Enum.FontWeight.Bold),
	ZIndex = 2,
}, button)
new("UIStroke", { Color = STROKE, Thickness = 2 }, label)

control.Parent = hud
return "SprintControl dirakit"
