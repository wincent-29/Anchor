--!nocheck
-- Perakit seluruh HUD Main Game di StarterGui (Figma "Main Game HUD"): kertas bertepi terbakar & kayu tua dari
-- assets/ui/renders/frame_kit.py. Warna emas hanya untuk barang berharga (Gold, Tier 4), bukan hiasan. Jalankan di Studio mode Edit (command
-- bar / MCP execute_luau); hasilnya objek nyata yang tersimpan di place. Menjalankan ulang = rakit ulang.
-- Nama objek = kontrak yang dibaca src/game/Client. Angka = piksel di layar acuan 1280x720; Ui/Hud yang menskalakan.
-- Attribute yang dibaca Ui/Hud:
--   Fit = ikut skala layar (elemen terluar); BaseScale / CompactScale = skala tambahan PC / HP (acuan 812x375);
--   CompactPosition, CompactAnchor, CompactSize, CompactVisible, CompactTextSize = nilai pengganti di HP;
--   KeyCap = hanya tampil saat memakai keyboard; ImageSelected = gambar saat tombol terpilih (Hud.setSelected).

local StarterGui = game:GetService("StarterGui")

local function asset(id)
	return "rbxassetid://" .. id
end
local IMG = {
	Panel = asset("138569979275960"),
	Plaque = asset("77449558051351"),
	Currency = asset("100230175507227"),
	Medallion = asset("81418291611098"),
	Row = asset("123326295665765"),
	RedWide = asset("106914505874067"),
	Red = asset("127854176708013"),
	Wood = asset("86903001043041"),
	SquareWood = asset("136459737288529"),
	Card = asset("82079903472045"),
	CardSelected = asset("122565389811749"),
	SlotEmpty = asset("117990936179376"),
	SlotAura = asset("122396444663568"),
	Bag = asset("93936029184804"),
	Wheel = asset("127072317080932"),
	WheelRim = asset("101276577693755"),
	Cutlass = asset("129966655918172"),
	Food = asset("101653651176269"),
	Cannonball = asset("79400461345609"),
	Gold = asset("116807747227425"),
	Compass = asset("82050341537578"),
	CrossedCannons = asset("118420592391421"),
	SlashDash = asset("76785326381897"),
	CrewHat = asset("108923564770175"),
	Portrait = asset("87454171390903"),
	FortTower = asset("128942858880025"),
	ChartShip = asset("138297955864271"),
	ChartTreasure = asset("138545489177529"),
	ChartMark = asset("100415074885546"),
	ChartBeacon = asset("116974287360555"),
	ChartBeaconLit = asset("136666208973529"),
	ChartFog = asset("127358828242644"),
	ChartRose = asset("80511968892566"),
	ChartPaper = asset("126930465772190"),
	Ship = asset("102506741369654"),
	Barrel = asset("86216989212304"),
	Chest = asset("97079161694121"),
}

local function hex(value)
	return Color3.fromHex(value)
end
local MAROON, BROWN, DARK, CREAM = hex("731f14"), hex("5a3a1a"), hex("2b1a0d"), hex("fff3d6")
local GOLD, RED, GREEN, TRACK = hex("d8a23c"), hex("b5342b"), hex("6fa544"), hex("3a2617")
local ICON, WHITE = hex("42281a"), Color3.new(1, 1, 1) -- siluet di atas perkamen; gambar berwarna
local OLD_WOOD = hex("4a3122")
local SERIF = "rbxasset://fonts/families/Merriweather.json"
local SANS = "rbxasset://fonts/families/Montserrat.json"
local FONTS = {
	Title = Font.new(SERIF, Enum.FontWeight.Heavy),
	Serif = Font.new(SERIF, Enum.FontWeight.Bold),
	Body = Font.new(SERIF, Enum.FontWeight.Regular),
	Italic = Font.new(SERIF, Enum.FontWeight.Regular, Enum.FontStyle.Italic),
	Number = Font.new(SANS, Enum.FontWeight.ExtraBold),
	Small = Font.new(SANS, Enum.FontWeight.Bold),
}
local LEFT, RIGHT = Enum.TextXAlignment.Left, Enum.TextXAlignment.Right
local offset, udim = UDim2.fromOffset, UDim2.new

-- ===== Alat bantu =====

local function new(class, name, parent, props)
	local object = Instance.new(class)
	object.Name = name
	if object:IsA("GuiObject") then
		object.BackgroundTransparency = 1
		object.BorderSizePixel = 0
	end
	for key, value in props or {} do
		object[key] = value
	end
	object.Parent = parent
	return object
end

local function attributes(object, values)
	for name, value in values do
		object:SetAttribute(name, value)
	end
	return object
end

local function frame(name, parent, x, y, w, h, props)
	local object = new("Frame", name, parent, { Position = offset(x, y), Size = offset(w, h) })
	for key, value in props or {} do
		object[key] = value
	end
	return object
end

-- Elemen terluar yang ikut skala layar.
local function root(object, position, anchor, compact)
	object.Position = position
	object.AnchorPoint = anchor
	object:SetAttribute("Fit", true)
	return attributes(object, compact or {})
end

local function image(name, parent, id, x, y, w, h, props)
	local object =
		new("ImageLabel", name, parent, { Image = id, Position = offset(x, y), Size = offset(w, h), Active = false })
	for key, value in props or {} do
		object[key] = value
	end
	return object
end

local function icon(name, parent, id, x, y, size, props)
	local object = image(name, parent, id, x, y, size, size, { ImageColor3 = ICON }) -- siluet putih yang diwarnai
	object.ScaleType = Enum.ScaleType.Fit
	for key, value in props or {} do
		object[key] = value
	end
	return object
end

local SLICES = {
	[IMG.Row] = { Rect.new(40, 40, 680, 120), 0.4 },
	[IMG.Currency] = { Rect.new(52, 43, 748, 77), 0.42 },
	[IMG.RedWide] = { Rect.new(40, 40, 680, 110), 0.4 },
	[IMG.Panel] = { Rect.new(56, 56, 944, 704), 0.5 },
}
-- Lapisan noda di atas kertas 9-slice: gambar, jarak dari tepi. Kepekatannya = ImageTransparency objek Stain.
local STAINS = {
	[IMG.Panel] = { asset("89838247083951"), 5 },
	[IMG.Row] = { asset("118411565435869"), 4 },
	[IMG.Currency] = { asset("118411565435869"), 4 },
}
local function slice(name, parent, id, props)
	local info = SLICES[id]
	local object = image(name, parent, id, 0, 0, 0, 0, {
		Size = UDim2.fromScale(1, 1),
		ScaleType = Enum.ScaleType.Slice,
		SliceCenter = info[1],
		SliceScale = info[2],
		ZIndex = 0,
	})
	for key, value in props or {} do
		object[key] = value
	end
	local stain = STAINS[id]
	if stain then
		local inset = stain[2]
		image("Stain", object, stain[1], inset, inset, 0, 0, {
			Size = UDim2.new(1, -2 * inset, 1, -2 * inset),
			ZIndex = object.ZIndex,
		})
	end
	return object
end

local function corner(parent, radius)
	new("UICorner", "Corner", parent, { CornerRadius = radius or UDim.new(0.5, 0) })
end

local function border(parent, color, thickness, name)
	return new("UIStroke", name or "Border", parent, {
		Color = color,
		Thickness = thickness,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
	})
end

-- `props.Stroke` = tebal garis tepi huruf; `props.Fit` = ukuran terbesar, mengecil bila tidak muat.
local function text(name, parent, value, x, y, w, h, size, font, color, props)
	local object = new("TextLabel", name, parent, {
		Text = value,
		Position = offset(x, y),
		Size = offset(w, h),
		TextSize = size,
		FontFace = FONTS[font],
		TextColor3 = color,
		ZIndex = 3,
	})
	local extra = table.clone(props or {})
	if extra.Stroke then
		new("UIStroke", "Stroke", object, { Color = DARK, Thickness = extra.Stroke })
		extra.Stroke = nil
	end
	if extra.Fit then
		object.TextScaled = true
		object.TextWrapped = true
		new("UITextSizeConstraint", "Limit", object, { MaxTextSize = size, MinTextSize = 7 })
		extra.Fit = nil
	end
	for key, val in extra do
		object[key] = val
	end
	return object
end

local function keyCap(parent, key, x, y, size)
	local cap = frame("Key", parent, x, y, size, size, {
		BackgroundColor3 = DARK,
		BackgroundTransparency = 0,
		ZIndex = 5,
	})
	corner(cap, UDim.new(0, 5))
	border(cap, BROWN, 1.5)
	text("KeyLabel", cap, key, 0, 0, size, size, math.round(size * 0.58), "Number", CREAM)
	cap:SetAttribute("KeyCap", true)
	return cap
end

local function disc(name, parent, x, y, w, h, color, zIndex, transparency)
	local object = frame(name, parent, x, y, w, h, {
		BackgroundColor3 = color,
		BackgroundTransparency = transparency or 0,
		ZIndex = zIndex or 1,
	})
	corner(object)
	return object
end

local function button(name, parent, kind, label, x, y, w, h, size)
	local object = new("ImageButton", name, parent, {
		Image = IMG[kind],
		Position = offset(x, y),
		Size = offset(w, h),
		AutoButtonColor = false,
		ZIndex = 2,
	})
	object:SetAttribute("ImageSelected", IMG.Red)
	text("Label", object, label, 0, 0, 0, 0, size, "Title", CREAM, {
		Position = UDim2.fromScale(0.06, 0.1),
		Size = UDim2.fromScale(0.88, 0.74),
		Stroke = 2.5,
		Fit = true,
	})
	return object
end

local function closeButton(parent, compactOffset)
	local object = new("ImageButton", "CloseButton", parent, {
		Image = IMG.SquareWood,
		Position = udim(1, -38, 0, -14),
		Size = offset(52, 52),
		AutoButtonColor = false,
		ZIndex = 8,
	})
	for _, angle in { 45, -45 } do
		for index, info in { { 32, 8, DARK }, { 28, 4, CREAM } } do
			local bar = frame("Cross", object, 0, 0, info[1], info[2], {
				AnchorPoint = Vector2.new(0.5, 0.5),
				Position = UDim2.fromScale(0.5, 0.5),
				Rotation = angle,
				BackgroundColor3 = info[3],
				BackgroundTransparency = 0,
				ZIndex = index,
			})
			corner(bar, UDim.new(0, 2))
		end
	end
	return attributes(object, {
		CompactPosition = compactOffset or udim(1, -34, 0, -10),
		CompactSize = offset(48, 48),
	})
end

local function plaque(name, parent, value, x, y, w, h, size, compact)
	local object = image(name, parent, IMG.Plaque, x, y, w, h, { ZIndex = 4 })
	text("Label", object, value, 0, 0, 0, 0, size, "Title", CREAM, {
		Position = UDim2.fromScale(0.12, 0.14),
		Size = UDim2.fromScale(0.76, 0.66),
		Stroke = 3,
		Fit = true,
	})
	return attributes(object, compact or {})
end

-- Bar isi: Frame > Fill (lebar = nilai) + kilau tipis.
local function bar(name, parent, x, y, w, h, color)
	local object = frame(name, parent, x, y, w, h, { BackgroundColor3 = TRACK, BackgroundTransparency = 0, ZIndex = 2 })
	local radius = UDim.new(0, math.floor(h / 2.6))
	corner(object, radius)
	border(object, DARK, if h > 14 then 2.5 else 1.5)
	local fill = frame("Fill", object, 0, 0, 0, 0, {
		Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = color,
		BackgroundTransparency = 0,
	})
	corner(fill, radius)
	local shine = frame("Shine", fill, 0, 0, 0, 0, {
		Size = UDim2.fromScale(1, 0.4),
		BackgroundColor3 = Color3.new(1, 1, 1),
		BackgroundTransparency = 0.82,
	})
	corner(shine, radius)
	return object
end

local function screen(name, order)
	local old = StarterGui:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	return new("ScreenGui", name, nil, {
		ResetOnSpawn = false,
		DisplayOrder = order or 0,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling,
		ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets,
	})
end

local function roundButton(name, parent, iconId, size, iconRatio)
	local object = new("ImageButton", name, parent, {
		Image = IMG.Medallion,
		Size = offset(size, size * 1.02),
		AutoButtonColor = false,
	})
	icon("Icon", object, iconId, 0, 0, 0, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.49),
		Size = UDim2.fromScale(iconRatio, iconRatio),
		ZIndex = 2,
	})
	return object
end

-- Tombol bulat merah untuk HP (Attack, Fire).
local function redRound(name, parent, label, iconId, size, textSize)
	local object = new("ImageButton", name, parent, { Size = offset(size, size), AutoButtonColor = false })
	disc("Edge", object, 0, 0, size, size, DARK, 1)
	disc("Rim", object, 2, 2, size - 4, size - 4, OLD_WOOD, 1)
	local face = disc("Face", object, 6, 6, size - 12, size - 12, hex("96231c"), 1)
	border(face, DARK, 1.5)
	icon("Icon", object, iconId, size * 0.27, size * 0.1, size * 0.46, { ZIndex = 2, ImageColor3 = CREAM })
	text("Label", object, label, 2, size * 0.56, size - 4, size * 0.28, textSize, "Title", CREAM, {
		Stroke = 2.5,
		Fit = true,
	})
	return object
end

local CENTER, TOP, BOTTOM = Vector2.new(0.5, 0.5), Vector2.new(0.5, 0), Vector2.new(0.5, 1)
local TOP_RIGHT, BOTTOM_RIGHT, BOTTOM_LEFT = Vector2.new(1, 0), Vector2.one, Vector2.new(0, 1)
local screens = {}

-- ===== Bar atas =====
do
	local gui = screen("TopBar")
	local container = root(frame("Bar", gui, 0, 0, 400, 54), udim(0.5, 0, 0, 6), TOP, { CompactScale = 0.72 })
	slice("Art", container, IMG.Currency)
	icon("CrewIcon", container, IMG.CrewHat, 24, 9, 36)
	text("Crew", container, "1/4", 66, 14, 52, 26, 18, "Number", DARK, { TextXAlignment = LEFT })
	icon("GoldIcon", container, IMG.Gold, 134, 11, 32, { ImageColor3 = WHITE })
	text("Gold", container, "0", 172, 14, 74, 26, 18, "Number", DARK, { TextXAlignment = LEFT, Fit = true })
	icon("ShipIcon", container, IMG.Ship, 260, 10, 34)
	text("Ship", container, "0 kn", 298, 14, 88, 26, 16, "Number", DARK, { TextXAlignment = LEFT, Fit = true })
	for _, x in { 120, 250 } do
		frame("Divider", container, x, 15, 2, 24, { BackgroundColor3 = hex("a98f68"), BackgroundTransparency = 0 })
	end
	root(
		text("Warning", gui, "", 0, 0, 520, 26, 17, "Serif", hex("ffd98a"), { Stroke = 2.5, Fit = true }),
		udim(0.5, 0, 0, 152),
		TOP,
		{ CompactPosition = udim(0.5, 0, 0, 108), CompactScale = 0.8 }
	)
	table.insert(screens, gui)
end

-- ===== Peta =====
do
	local gui = screen("MapHud", 5)
	local minimap = new("ImageButton", "Minimap", gui, { Size = offset(168, 172), AutoButtonColor = false })
	root(minimap, udim(1, -10, 0, 60), TOP_RIGHT, { CompactPosition = udim(1, -12, 0, 56), CompactScale = 0.57 })
	disc("Edge", minimap, 18, 18, 132, 134, DARK, 1)
	-- CanvasGroup: memotong isi menjadi lingkaran, termasuk objek yang diputar.
	local canvas = new("CanvasGroup", "Canvas", minimap, {
		Position = offset(25, 26),
		Size = offset(118, 118),
		BackgroundColor3 = hex("96bab4"),
		BackgroundTransparency = 0,
		Interactable = false,
		ZIndex = 4, -- di atas medali: tengah gambarnya tidak berlubang
	})
	corner(canvas)
	image("Rim", minimap, IMG.Medallion, 0, 0, 168, 172, { ZIndex = 3 })
	keyCap(minimap, "M", 72, 150, 24)

	table.insert(screens, gui)
end

-- ===== Sea Chart (peta layar penuh) =====
do
	-- Laut & pulau sampai tepi layar; isinya digambar Ui/ChartGrid & Ui/MapView.
	local sea = screen("SeaChart", 20)
	sea.ScreenInsets = Enum.ScreenInsets.None
	sea.Enabled = false
	image("Paper", sea, IMG.ChartPaper, 0, 0, 0, 0, { Size = UDim2.fromScale(1, 1), ZIndex = 0 })
	frame("Chart", sea, 0, 0, 0, 0, { Size = UDim2.fromScale(1, 1), ClipsDescendants = true })
	table.insert(screens, sea)

	local gui = screen("SeaChartHud", 21)
	gui.Enabled = false
	root(
		plaque("Title", gui, "SEA CHART", 0, 0, 280, 66, 24),
		udim(0.5, 0, 0, 6),
		TOP,
		{ CompactScale = 0.62, CompactPosition = udim(0.5, 0, 0, 2) }
	)
	local close = closeButton(gui)
	close:SetAttribute("CompactPosition", nil)
	close:SetAttribute("CompactSize", nil)
	root(close, udim(1, -16, 0, 16), TOP_RIGHT, { CompactPosition = udim(1, -10, 0, 8), CompactScale = 0.9 })
	root(
		image("Rose", gui, IMG.ChartRose, 0, 0, 132, 132, { ImageTransparency = 0.1 }),
		udim(0, 18, 0, 70),
		Vector2.zero,
		{ CompactVisible = false }
	)

	local zoom = frame("Zoom", gui, 0, 0, 52, 176)
	root(zoom, udim(1, -16, 0.5, -20), Vector2.new(1, 0.5), {
		CompactPosition = udim(1, -10, 0.5, -26),
		CompactScale = 0.86,
	})
	for index, info in { { "ZoomIn", "+" }, { "ZoomOut", "-" }, { "FindShip", "" } } do
		local object = new("ImageButton", info[1], zoom, {
			Image = IMG.SquareWood,
			Position = offset(0, (index - 1) * 60),
			Size = offset(52, 52),
			AutoButtonColor = false,
		})
		for turn = 0, if info[2] == "+" then 1 elseif info[2] == "-" then 0 else -1 do
			frame("Bar", object, 0, 0, 24, 5, {
				AnchorPoint = Vector2.new(0.5, 0.5),
				Position = UDim2.fromScale(0.5, 0.5),
				Rotation = turn * 90,
				BackgroundColor3 = CREAM,
				BackgroundTransparency = 0,
				ZIndex = 2,
			})
		end
		if info[2] == "" then
			icon("Icon", object, IMG.Ship, 9, 8, 34, { ImageColor3 = CREAM, ZIndex = 2 })
		end
	end

	-- Legend: judulnya tombol lipat, isinya menumpuk ke atas dari pojok kiri bawah.
	local legend = frame("Legend", gui, 0, 0, 178, 256)
	root(legend, udim(0, 14, 1, -14), BOTTOM_LEFT, { CompactPosition = udim(0, 8, 1, -8), CompactScale = 0.72 })
	button("Toggle", legend, "Wood", "Legend  +", 0, 212, 150, 44, 16)
	local body = frame("Body", legend, 0, 0, 178, 206)
	slice("Art", body, IMG.Row)
	for index, info in
		{
			{ "Your ship", IMG.ChartShip },
			{ "Your mark", IMG.ChartMark },
			{ "Treasure", IMG.ChartTreasure },
			{ "Beacon lit", IMG.ChartBeaconLit },
			{ "Beacon unlit", IMG.ChartBeacon },
			{ "Uncharted", IMG.ChartFog },
		}
	do
		local y = 12 + (index - 1) * 30
		icon("Symbol", body, info[2], 14, y, 28, { ImageColor3 = Color3.new(1, 1, 1), ZIndex = 2 })
		text("Name", body, info[1], 52, y + 1, 118, 26, 14, "Serif", BROWN, { TextXAlignment = LEFT })
	end

	-- Kartu tanda di pojok kanan bawah; tombolnya di atas kartu dan hanya tampil saat ada tanda.
	local mark = frame("Mark", gui, 0, 0, 236, 176)
	root(mark, udim(1, -14, 1, -14), BOTTOM_RIGHT, { CompactPosition = udim(1, -8, 1, -8), CompactScale = 0.74 })
	button("SailButton", mark, "Red", "Sail to Mark", 0, 0, 236, 52, 18)
	button("RemoveMark", mark, "Wood", "Remove Mark", 0, 54, 236, 44, 15)
	local card = frame("MarkCard", mark, 0, 102, 236, 74)
	slice("Art", card, IMG.Row)
	text("Title", card, "", 14, 8, 208, 24, 17, "Title", MAROON, { TextXAlignment = LEFT, Fit = true })
	text("Detail", card, "", 14, 33, 208, 34, 12, "Small", BROWN, {
		TextXAlignment = LEFT,
		TextYAlignment = Enum.TextYAlignment.Top,
		TextWrapped = true,
	})

	-- Titik tengah untuk gamepad: tanda dipasang di sini.
	local cross = root(frame("Crosshair", gui, 0, 0, 28, 28, { Visible = false }), UDim2.fromScale(0.5, 0.5), CENTER)
	for turn = 0, 1 do
		frame("Bar", cross, 0, 0, 28, 3, {
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Rotation = turn * 90,
			BackgroundColor3 = RED,
			BackgroundTransparency = 0,
		})
	end
	table.insert(screens, gui)
end

-- ===== HP kapal =====
do
	local gui = screen("ShipHealthHud")
	local ship = root(frame("Ship", gui, 0, 0, 88, 132, { Visible = false }), udim(1, -184, 0, 66), TOP_RIGHT, {
		CompactPosition = udim(1, -114, 0, 58),
		CompactScale = 0.72,
		-- Dipakai saat minimap disembunyikan (meriam, tumbang).
		AlonePosition = udim(1, -16, 0, 66),
		CompactAlonePosition = udim(1, -14, 0, 58),
	})
	local ring = frame("Ring", ship, 4, 0, 80, 80)
	disc("Back", ring, 0, 0, 80, 80, DARK, 1)
	local center = disc("Center", ring, 13, 13, 54, 54, hex("f5e5c2"), 4)
	border(center, BROWN, 2.5)
	icon("Icon", center, IMG.Ship, 5, 5, 44)
	text("Amount", ship, "", 0, 82, 88, 22, 18, "Number", CREAM, { Stroke = 3 })
	local leaks = image("Leaks", ship, IMG.Red, 0, 106, 88, 26, { Visible = false })
	text("Label", leaks, "", 6, 2, 76, 20, 13, "Number", CREAM, { Fit = true })
	text("Recovering", ship, "", -10, 106, 108, 20, 13, "Number", hex("a5e08c"), { Stroke = 2.5 })
	table.insert(screens, gui)
end

-- ===== HP pemain & makan cepat =====
do
	local gui = screen("PlayerHud")
	local health = root(frame("PlayerHealth", gui, 0, 0, 290, 78), udim(0, 14, 1, -10), BOTTOM_LEFT, {
		CompactPosition = offset(12, 58),
		CompactAnchor = Vector2.zero,
		CompactSize = offset(176, 24),
	})
	attributes(
		bar("Health", health, 58, 24, 226, 30, RED),
		{ CompactPosition = offset(0, 0), CompactSize = offset(176, 24) }
	)
	attributes(image("Rim", health, IMG.Medallion, 0, 0, 76, 78, { ZIndex = 3 }), { CompactVisible = false })
	attributes(icon("Portrait", health, IMG.Portrait, 13, 12, 50, { ZIndex = 4 }), { CompactVisible = false })
	attributes(text("Amount", health, "100 / 100", 74, 26, 206, 26, 17, "Number", CREAM, { Stroke = 2.5 }), {
		CompactPosition = offset(0, 0),
		CompactSize = offset(176, 24),
		CompactTextSize = 13,
	})
	local food =
		new("ImageButton", "FoodButton", gui, { Image = IMG.Card, Size = offset(62, 64), AutoButtonColor = false })
	root(food, udim(0, 316, 1, -14), BOTTOM_LEFT)
	icon("Icon", food, IMG.Food, 12, 8, 38)
	keyCap(food, "F", -6, -6, 22)
	text("Count", food, "0", 26, 40, 30, 20, 15, "Number", DARK, { TextXAlignment = RIGHT })
	table.insert(screens, gui)
end

-- ===== Wave & HP Fortress =====
do
	local gui = screen("WaveHud", 7)
	local alert = frame("Alert", gui, 0, 0, 400, 48, { Visible = false })
	root(alert, udim(0.5, 0, 0, 60), TOP, {
		CompactPosition = udim(0.5, 0, 0, 46),
		CompactScale = 0.7,
		-- Selama ada panel terbuka: menggantikan bar atas supaya judul panel tetap terbaca.
		PanelPosition = udim(0.5, 0, 0, 9),
		CompactPanelPosition = udim(0.5, 0, 0, 4),
	})
	slice("Art", alert, IMG.RedWide)
	text("Label", alert, "", 22, 8, 356, 30, 21, "Title", CREAM, { Stroke = 2.5, Fit = true })
	local fortress = frame("Fortress", gui, 0, 0, 382, 40, { Visible = false })
	root(fortress, udim(0.5, 0, 0, 108), TOP, { CompactPosition = udim(0.5, 0, 0, 80), CompactScale = 0.7 })
	icon("Icon", fortress, IMG.FortTower, 0, 0, 40, { ZIndex = 4 })
	bar("Bar", fortress, 44, 9, 330, 22, GREEN)
	text("Amount", fortress, "", 44, 9, 330, 22, 14, "Number", CREAM, { Stroke = 2.5 })
	table.insert(screens, gui)
end

-- ===== Pesan singkat =====
do
	local gui = screen("FeedHud", 8) -- di atas panel supaya pesan error tetap terbaca
	local list = frame("List", gui, 0, 0, 320, 130)
	root(list, udim(1, -12, 0, 246), TOP_RIGHT, {
		CompactPosition = udim(1, -12, 0, 158),
		CompactScale = 0.72,
		-- Selama ada panel terbuka.
		PanelPosition = udim(0.5, 0, 1, -86),
		PanelAnchor = BOTTOM,
		CompactPanelPosition = udim(0.5, 0, 0, 6),
		CompactPanelAnchor = TOP,
	})
	new("UIListLayout", "Layout", list, {
		Padding = UDim.new(0, 4),
		HorizontalAlignment = Enum.HorizontalAlignment.Center,
		SortOrder = Enum.SortOrder.LayoutOrder,
	})
	local entry = new("CanvasGroup", "EntryTemplate", list, { Size = offset(320, 38), Visible = false })
	slice("Art", entry, IMG.Row)
	local rarity = frame("Accent", entry, 9, 9, 4, 20, { BackgroundTransparency = 0, Visible = false, ZIndex = 2 })
	corner(rarity, UDim.new(0, 2))
	text("Label", entry, "", 18, 4, 284, 30, 14, "Serif", BROWN, { Fit = true })
	table.insert(screens, gui)
end

-- ===== Hotbar & Bag =====
do
	local gui = screen("InventoryHud")
	local hotbar = frame("Hotbar", gui, 0, 0, 290, 68)
	root(hotbar, udim(0.5, 0, 1, -12), BOTTOM, { CompactPosition = udim(0.5, 0, 1, -8), CompactScale = 0.735 })
	new("UIListLayout", "Layout", hotbar, {
		FillDirection = Enum.FillDirection.Horizontal,
		HorizontalAlignment = Enum.HorizontalAlignment.Center,
		Padding = UDim.new(0, 6),
		SortOrder = Enum.SortOrder.LayoutOrder,
	})
	-- Alat uji "Unlimited Slots": slot tambahan di atas Hotbar.
	local extra = frame("ExtraSlots", gui, 0, 0, 740, 68)
	root(
		extra,
		udim(0.5, 0, 1, -196),
		BOTTOM,
		{ BaseScale = 0.6, CompactPosition = udim(0.5, 0, 1, -120), CompactScale = 0.5 }
	)
	new("UIGridLayout", "Layout", extra, {
		CellSize = offset(68, 68),
		CellPadding = offset(6, 6),
		FillDirectionMaxCells = 10,
		HorizontalAlignment = Enum.HorizontalAlignment.Center,
		VerticalAlignment = Enum.VerticalAlignment.Bottom,
		SortOrder = Enum.SortOrder.LayoutOrder,
	})
	local slot =
		new("ImageButton", "SlotTemplate", gui, { Size = offset(68, 68), AutoButtonColor = false, Visible = false })
	local empty = frame("Empty", slot, 0, 0, 68, 70)
	corner(
		frame("Backing", empty, 3, 3, 62, 62, { BackgroundColor3 = DARK, BackgroundTransparency = 0.6 }),
		UDim.new(0, 4)
	)
	image("Art", empty, IMG.SlotEmpty, 0, 0, 68, 70, { ImageTransparency = 0.4 })
	local filled = frame("Filled", slot, 0, 0, 68, 70, { Visible = false })
	image("Art", filled, IMG.Card, 0, 0, 68, 70)
	-- Aura tier (Ui/TierAura): "Aura" berpendar keluar dari slot, "Glow" > "Shape" mengikuti bentuk tool-nya.
	image("Aura", filled, IMG.SlotAura, -23, -22, 114, 114, { ZIndex = 0 })
	local glow = frame("Glow", filled, 6, 7, 56, 56, { ClipsDescendants = true, ZIndex = 2 })
	image("Shape", glow, "", -6, -6, 68, 68)
	icon("Icon", filled, "", 7, 8, 54, { ImageColor3 = WHITE, ZIndex = 3 })
	text("Ammo", filled, "", 7, 45, 54, 18, 14, "Number", CREAM, { TextXAlignment = RIGHT, Stroke = 2.5, ZIndex = 4 })
	text(
		"Upgrades",
		filled,
		"",
		7,
		3,
		54,
		18,
		13,
		"Number",
		CREAM,
		{ TextXAlignment = RIGHT, Stroke = 2.5, ZIndex = 4 }
	)
	local held = frame("Held", slot, 0, 0, 68, 70, { Visible = false, ZIndex = 4 })
	corner(held, UDim.new(0, 6))
	border(held, hex("c4241b"), 4)
	keyCap(slot, "1", -5, -5, 20)

	local bag = roundButton("BagButton", gui, IMG.Bag, 84, 0.62)
	root(
		bag,
		udim(1, -14, 1, -10),
		BOTTOM_RIGHT,
		{ CompactPosition = udim(1, -20, 1, -105), CompactScale = 0.667, JumpSide = "Above" }
	)
	keyCap(bag, "Q", 31, -9, 22)
	local count = attributes(
		frame("Count", bag, 8, -36, 68, 24),
		{ CompactPosition = offset(6, 66), CompactSize = offset(72, 26) }
	)
	slice("Art", count, IMG.Row)
	text("Label", count, "0 / 20", 0, 0, 0, 0, 13, "Number", DARK, { Size = UDim2.fromScale(1, 1) })
	table.insert(screens, gui)
end

-- ===== Skill & tombol layar sentuh =====
do
	local gui = screen("ToolSkillHud")
	local skill = roundButton("SkillButton", gui, IMG.SlashDash, 72, 0.6)
	skill.Visible = false
	root(
		skill,
		udim(1, -112, 1, -10),
		BOTTOM_RIGHT,
		{ CompactPosition = udim(1, -104, 1, -92), CompactScale = 0.778, JumpSide = "Left" }
	)
	local cooldown = disc("Cooldown", skill, 9, 9, 54, 55, hex("1a0f08"), 3, 0.32)
	new("UIGradient", "Sweep", cooldown, {
		Rotation = 90,
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.499, 0),
			NumberSequenceKeypoint.new(0.501, 1),
			NumberSequenceKeypoint.new(1, 1),
		}),
	})
	text("Time", skill, "", 0, 20, 72, 32, 22, "Number", CREAM, { Stroke = 3, ZIndex = 4 })
	keyCap(skill, "R", 25, -9, 22)
	table.insert(screens, gui)

	gui = screen("WeaponHud")
	local attack = redRound("AttackButton", gui, "Attack", IMG.Cutlass, 74, 14)
	attack.Visible = false
	attack.Icon.ImageColor3 = WHITE -- gambar tool yang dipegang
	root(
		attack,
		udim(1, -186, 1, -104),
		BOTTOM_RIGHT,
		{ BaseScale = 1.3, CompactPosition = udim(1, -98, 1, -11), JumpSide = "Left" }
	)
	table.insert(screens, gui)

	gui = screen("CrosshairHud")
	gui.ScreenInsets = Enum.ScreenInsets.None -- koordinat sama dengan posisi pointer
	local crosshair = disc("Crosshair", gui, 0, 0, 6, 6, Color3.new(1, 1, 1))
	crosshair.AnchorPoint = CENTER
	crosshair.Visible = false
	border(crosshair, Color3.new(), 1)
	table.insert(screens, gui)

	gui = screen("SprintHud")
	local sprint = button("SprintButton", gui, "Wood", "Run", 0, 0, 58, 48, 15)
	sprint.Visible = false
	root(
		sprint,
		udim(1, -296, 1, -104),
		BOTTOM_RIGHT,
		{ BaseScale = 1.3, CompactPosition = udim(1, -180, 1, -11), JumpSide = "Left" }
	)
	table.insert(screens, gui)

	gui = screen("AimHud")
	local aim = button("AimButton", gui, "Wood", "Aim", 0, 0, 58, 48, 15)
	aim.Visible = false
	root(
		aim,
		udim(1, -296, 1, -176),
		BOTTOM_RIGHT,
		{ BaseScale = 1.3, CompactPosition = udim(1, -180, 1, -65), JumpSide = "Left" }
	)
	table.insert(screens, gui)

	gui = screen("DigHud")
	for _, name in { "DigButton", "PlaceButton" } do
		local action = button(name, gui, "Wood", "", 0, 0, 124, 56, 18)
		action.Visible = false
		root(
			action,
			udim(1, -200, 1, -20),
			BOTTOM_RIGHT,
			{ CompactPosition = udim(1, -98, 1, -16), CompactScale = 0.9, JumpSide = "Left" }
		)
	end
	table.insert(screens, gui)
end

-- ===== Kemudi kapal =====
do
	local gui = screen("ShipHud")
	local controls = frame("HelmControls", gui, 0, 0, 0, 0, { Size = UDim2.fromScale(1, 1), Visible = false })
	local function square(name, position, anchor, compactX)
		local object = new("ImageButton", name, controls, {
			Image = IMG.SquareWood,
			Size = offset(86, 86),
			AutoButtonColor = false,
		})
		return root(object, position, anchor, { CompactPosition = compactX })
	end
	for _, info in
		{
			{ "SteerLeftButton", udim(0, 12, 1, -110), udim(0, 12, 1, -12), -90 },
			{ "SteerRightButton", udim(0, 108, 1, -110), udim(0, 108, 1, -12), 90 },
		}
	do
		local object = square(info[1], info[2], BOTTOM_LEFT, info[3])
		-- Panah dari dua batang (tanpa gambar baru).
		local arrow = frame("Arrow", object, 0, 0, 40, 40, {
			AnchorPoint = CENTER,
			Position = UDim2.fromScale(0.5, 0.48),
			Rotation = info[4],
		})
		for _, side in { -1, 1 } do
			for index, look in { { 34, 16, DARK }, { 29, 9, CREAM } } do
				local stick = frame("Stick", arrow, 20 + side * 9, 20, look[1], look[2], {
					AnchorPoint = CENTER,
					Rotation = side * 45,
					BackgroundColor3 = look[3],
					BackgroundTransparency = 0,
					ZIndex = index,
				})
				corner(stick, UDim.new(0, 4))
			end
		end
	end
	for _, info in
		{
			{ "SailDownButton", "-", udim(1, -108, 1, -110), udim(1, -108, 1, -12) },
			{ "SailUpButton", "+", udim(1, -12, 1, -110), udim(1, -12, 1, -12) },
		}
	do
		local object = square(info[1], info[3], BOTTOM_RIGHT, info[4])
		text("Label", object, "Speed", 4, 12, 78, 26, 17, "Title", CREAM, { Stroke = 2.5 })
		text("Sign", object, info[2], 4, 32, 78, 40, 36, "Number", CREAM, { Stroke = 2.5 })
	end
	root(button("LeaveHelmButton", controls, "Red", "Leave Helm", 0, 0, 140, 48, 16), udim(0.5, 0, 1, -9), BOTTOM)
	root(text("Hint", controls, "", 0, 0, 640, 24, 14, "Serif", CREAM, { Stroke = 2.5 }), udim(0.5, 0, 1, -14), BOTTOM)
	table.insert(screens, gui)
end

-- ===== Captain's Wheel =====
do
	local gui = screen("ShipWheelHud", 3)
	local idle = new("ImageButton", "Idle", gui, {
		Image = IMG.Medallion,
		Size = offset(88, 90),
		AutoButtonColor = false,
		Visible = false,
	})
	icon("Icon", idle, IMG.Wheel, 18, 18, 52, { ZIndex = 2 })
	root(idle, udim(0.5, 0, 1, -164), CENTER, {
		CompactPosition = udim(0.5, 0, 1, -117),
		CompactScale = 0.82,
	})
	text("Status", idle, "", -86, 88, 260, 22, 15, "Title", CREAM, { Stroke = 3 })

	local open = root(frame("Wheel", gui, 0, 0, 360, 360, { Visible = false }), udim(0.5, 0, 1, -286), CENTER, {
		CompactPosition = udim(0.5, 0, 0.5, 12),
		CompactScale = 0.778,
	})
	for _, side in { "Left", "Right" } do
		local face = disc(side .. "Side", open, 43, 43, 274, 274, hex("f0dcb0"), 1)
		local first, last = 0, 1
		if side == "Right" then
			first, last = 1, 0
		end
		new("UIGradient", "Half", face, {
			Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, first),
				NumberSequenceKeypoint.new(0.4999, first),
				NumberSequenceKeypoint.new(0.5001, last),
				NumberSequenceKeypoint.new(1, last),
			}),
		})
	end
	frame("Split", open, 178, 45, 4, 270, { BackgroundColor3 = DARK, BackgroundTransparency = 0, ZIndex = 2 })
	image("Rim", open, IMG.WheelRim, 0, 0, 360, 360, { ImageColor3 = hex("a08a80"), ZIndex = 4 })
	image("Hub", open, IMG.Medallion, 150, 149, 60, 62, { ZIndex = 5 })
	for _, info in { { "LeftOption", 52, IMG.Compass, 24 }, { "RightOption", 190, IMG.CrossedCannons, 6 } } do
		local option = frame(info[1], open, info[2], 62, 118, 240, { ZIndex = 3 })
		icon("Icon", option, info[3], 28, 14, 62)
		text("Title", option, "", 6, 106, 106, 52, 20, "Title", BROWN, { Fit = true })
		text("Detail", option, "", info[4], 160, 88, 34, 13, "Small", BROWN, { Fit = true })
	end
	text("Hint", open, "", -20, 362, 400, 24, 15, "Serif", CREAM, { Stroke = 2.5 })
	table.insert(screens, gui)
end

-- ===== Meriam =====
do
	local gui = screen("CannonHud")
	gui.Enabled = false
	local timing = root(frame("TimingBar", gui, 0, 0, 436, 42), udim(0.5, 0, 1, -88), BOTTOM, {
		CompactPosition = udim(0.5, 0, 1, -58),
		CompactScale = 0.76,
	})
	local back =
		frame("Frame", timing, 0, 0, 436, 42, { BackgroundColor3 = OLD_WOOD, BackgroundTransparency = 0, ZIndex = 1 })
	corner(back, UDim.new(0, 9))
	border(back, DARK, 2.5)
	local track = frame("Track", timing, 6, 6, 424, 30, {
		BackgroundColor3 = hex("6b4a2e"),
		BackgroundTransparency = 0,
		ZIndex = 2,
	})
	corner(track, UDim.new(0, 4))
	for index, info in { { "Normal", GOLD }, { "Perfect", GREEN } } do
		frame(info[1], track, 0, 0, 0, 0, {
			AnchorPoint = TOP,
			Position = UDim2.fromScale(0.5, 0),
			Size = UDim2.fromScale(0.3, 1),
			BackgroundColor3 = info[2],
			BackgroundTransparency = 0,
			ZIndex = index,
		})
	end
	frame(
		"Shine",
		track,
		0,
		0,
		424,
		10,
		{ BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.84, ZIndex = 3 }
	)
	local marker = frame("Marker", track, 0, 0, 9, 50, {
		AnchorPoint = CENTER,
		BackgroundColor3 = CREAM,
		BackgroundTransparency = 0,
		ZIndex = 4,
	})
	corner(marker, UDim.new(0, 4))
	border(marker, DARK, 2)
	text("Status", track, "", 0, 0, 424, 30, 16, "Title", CREAM, { Stroke = 2.5, Visible = false, ZIndex = 5 })
	icon("AmmoIcon", timing, IMG.Cannonball, 180, -46, 36, { ImageColor3 = CREAM })
	text("Ammo", timing, "0", 222, -44, 70, 32, 24, "Number", CREAM, { Stroke = 3, TextXAlignment = LEFT })
	text("Hint", timing, "", -82, 52, 600, 24, 14, "Serif", CREAM, { Stroke = 2.5 })
	root(
		text("Result", gui, "", 0, 0, 500, 80, 60, "Title", hex("ffd34d"), { Stroke = 6 }),
		udim(0.5, 0, 0, 244),
		CENTER,
		{
			CompactPosition = udim(0.5, 0, 0, 114),
			CompactScale = 0.67,
		}
	)
	root(redRound("FireButton", gui, "Fire", IMG.Cannonball, 112, 26), udim(1, -14, 1, -110), BOTTOM_RIGHT, {
		CompactPosition = udim(1, -14, 1, -15),
	})
	root(button("LeaveButton", gui, "Wood", "Leave", 0, 0, 112, 48, 17), udim(1, -14, 1, -236), BOTTOM_RIGHT, {
		CompactPosition = udim(1, -14, 1, -139),
	})
	table.insert(screens, gui)
end

-- ===== Kru AI =====
do
	local gui = screen("CrewAiHud")
	local crew = root(frame("Crew", gui, 0, 0, 196, 240, { Visible = false }), offset(16, 336), Vector2.zero, {
		CompactPosition = offset(12, 90),
	})
	attributes(button("AllAboard", crew, "Wood", "All Aboard", 0, 0, 196, 46, 17), { CompactSize = offset(72, 48) })
	local list = attributes(
		new("ScrollingFrame", "List", crew, {
			Position = offset(0, 52),
			Size = offset(196, 186),
			CanvasSize = UDim2.new(),
			ScrollBarThickness = 4,
			ScrollBarImageColor3 = BROWN,
			ScrollingDirection = Enum.ScrollingDirection.Y,
		}),
		{ CompactPosition = offset(0, 0) }
	)
	new("UIListLayout", "Layout", list, { Padding = UDim.new(0, 3), SortOrder = Enum.SortOrder.LayoutOrder })
	local card = attributes(
		new("ImageButton", "CardTemplate", gui, { Size = offset(192, 60), AutoButtonColor = false, Visible = false }),
		{ CompactSize = offset(48, 52) }
	)
	attributes(slice("Art", card, IMG.Row), { CompactVisible = false })
	attributes(
		image("Ring", card, IMG.Medallion, 5, 6, 46, 47),
		{ CompactPosition = offset(0, 0), CompactSize = offset(48, 49) }
	)
	attributes(icon("Icon", card, IMG.Barrel, 14, 15, 28, { ZIndex = 2 }), { CompactPosition = offset(10, 10) })
	attributes(
		text("CrewName", card, "", 56, 6, 128, 21, 15, "Title", MAROON, { TextXAlignment = LEFT, Fit = true }),
		{ CompactVisible = false }
	)
	attributes(
		text("CrewStatus", card, "", 56, 26, 128, 16, 11, "Small", BROWN, { TextXAlignment = LEFT, Fit = true }),
		{ CompactVisible = false }
	)
	text("ShortStatus", card, "", -4, 32, 56, 18, 12, "Number", CREAM, { Stroke = 2.5, ZIndex = 5 })
	attributes(
		bar("CrewHealth", card, 57, 45, 124, 6, GREEN),
		{ CompactPosition = offset(6, 46), CompactSize = offset(36, 5) }
	)

	local menu = frame("OrderMenu", gui, 0, 0, 360, 292, { Visible = false, Active = true })
	root(menu, offset(222, 322), Vector2.zero, { CompactPosition = udim(0.5, 0, 0.5, 20), CompactAnchor = CENTER })
	slice("Art", menu, IMG.Panel)
	image("Ring", menu, IMG.Medallion, 28, 24, 48, 49)
	icon("Icon", menu, IMG.Barrel, 37, 33, 30, { ZIndex = 2 })
	text("Title", menu, "", 86, 24, 200, 28, 20, "Title", MAROON, { TextXAlignment = LEFT, Fit = true })
	text("Ability", menu, "", 86, 51, 236, 28, 13, "Small", BROWN, {
		TextXAlignment = LEFT,
		TextYAlignment = Enum.TextYAlignment.Top,
		Fit = true,
	})
	closeButton(menu, udim(1, -38, 0, -14))
	local buttons = frame("Buttons", menu, 28, 86, 304, 160)
	for index, name in { "Follow", "Guard", "Loot", "Return" } do
		button(name, buttons, "Wood", name, ((index - 1) % 2) * 154, math.floor((index - 1) / 2) * 54, 150, 48, 15)
	end
	for index, info in { { "OpenBag", IMG.Bag }, { "Feed", IMG.Food } } do
		local action = new("ImageButton", info[1], buttons, {
			Position = offset((index - 1) * 154, 110),
			Size = offset(150, 48),
			AutoButtonColor = false,
		})
		slice("Art", action, IMG.Row)
		icon("Icon", action, info[2], 10, 9, 30)
		text("Label", action, info[1], 44, 8, 96, 30, 15, "Title", MAROON, { Fit = true })
	end
	table.insert(screens, gui)
end

-- ===== Panel item =====
do
	local gui = screen("InventoryPanel", 6)
	local panel = frame("Panel", gui, 0, 0, 756, 506, { Visible = false, Active = true })
	root(panel, udim(0.5, 0, 0.5, -21), CENTER, {
		CompactSize = offset(632, 318),
		CompactPosition = udim(0.5, 0, 0.5, 21),
		-- Hanya Backpack: panel sempit di kanan (PC) / tengah (HP).
		SingleSize = offset(406, 506),
		SinglePosition = udim(1, -220, 0.5, -21),
		CompactSingleSize = offset(326, 318),
	})
	slice("Art", panel, IMG.Panel)
	closeButton(panel)
	attributes(frame("Divider", panel, 377, 54, 2, 400, { BackgroundColor3 = BROWN, BackgroundTransparency = 0.75 }), {
		CompactPosition = offset(315, 42),
		CompactSize = offset(2, 234),
	})
	for index, name in { "Backpack", "Source" } do
		local section = attributes(frame(name, panel, 50 + (index - 1) * 350, 0, 312, 506), {
			CompactPosition = offset(34 + (index - 1) * 306, 0),
			CompactSize = offset(264, 318),
			SinglePosition = offset(50, 0),
			CompactSinglePosition = offset(34, 0),
		})
		plaque("Title", section, name, 8, -22, 290, 62, 22, {
			CompactPosition = offset(14, -16),
			CompactSize = offset(230, 46),
		})
		local slots = attributes(
			new("ScrollingFrame", "Slots", section, {
				Position = offset(0, 50),
				Size = offset(312, 348),
				CanvasSize = UDim2.new(),
				AutomaticCanvasSize = Enum.AutomaticSize.Y,
				ScrollBarThickness = 5,
				ScrollBarImageColor3 = BROWN,
				ScrollingDirection = Enum.ScrollingDirection.Y,
			}),
			{ CompactPosition = offset(0, 40), CompactSize = offset(264, 190) }
		)
		attributes(
			new("UIGridLayout", "Layout", slots, {
				CellSize = offset(72, 72),
				CellPadding = offset(6, 6),
				SortOrder = Enum.SortOrder.LayoutOrder,
			}),
			{ CompactCellSize = offset(60, 60) }
		)
		local all =
			button("AllButton", section, if name == "Source" then "Red" else "Wood", "Take All", 0, 410, 306, 54, 20)
		attributes(all, { CompactPosition = offset(0, 236), CompactSize = offset(258, 48) })
	end
	local source = panel.Source
	local goldRow = attributes(frame("GoldRow", source, 0, 410, 306, 54, { Visible = false }), {
		CompactPosition = offset(0, 236),
		CompactSize = offset(258, 48),
	})
	local give = button("GiveTemplate", goldRow, "Red", "", 0, 0, 98, 54, 15)
	give.Visible = false
	attributes(
		text("Hint", panel.Backpack, "Tap Food to eat", 0, 462, 306, 20, 14, "Italic", BROWN),
		{ CompactPosition = offset(0, 262), CompactSize = offset(258, 20) }
	)
	local slot =
		new("ImageButton", "SlotTemplate", gui, { Size = offset(72, 72), AutoButtonColor = false, Visible = false })
	image("Empty", slot, IMG.SlotEmpty, 0, 0, 0, 0, { Size = UDim2.fromScale(1, 1), ImageTransparency = 0.45 })
	image("Filled", slot, IMG.Card, 0, 0, 0, 0, { Size = UDim2.fromScale(1, 1), Visible = false })
	icon("Icon", slot, "", 0, 0, 0, {
		AnchorPoint = CENTER,
		Position = UDim2.fromScale(0.5, 0.4),
		Size = UDim2.fromScale(0.62, 0.62),
		ZIndex = 2,
	})
	text("Amount", slot, "", 0, 0, 0, 0, 13, "Number", DARK, {
		Position = UDim2.fromScale(0.08, 0.68),
		Size = UDim2.fromScale(0.84, 0.24),
		Fit = true,
	})
	table.insert(screens, gui)
end

-- ===== Merchant =====
do
	local gui = screen("MerchantPanel", 6)
	local panel = frame("Panel", gui, 0, 0, 756, 488, { Visible = false, Active = true })
	root(panel, udim(0.5, 0, 0.5, -12), CENTER, {
		CompactSize = offset(632, 318),
		CompactPosition = udim(0.5, 0, 0.5, 21),
		SingleSize = offset(406, 488), -- pedagang yang tidak membeli Treasure
		CompactSingleSize = offset(326, 318),
	})
	slice("Art", panel, IMG.Panel)
	closeButton(panel)
	local title = plaque("Title", panel, "MERCHANT", 0, 0, 340, 80, 28, {
		CompactPosition = udim(0.5, 0, 0, -20),
		CompactSize = offset(230, 48),
	})
	title.AnchorPoint = TOP
	title.Position = udim(0.5, 0, 0, -34)
	attributes(frame("Divider", panel, 377, 60, 2, 380, { BackgroundColor3 = BROWN, BackgroundTransparency = 0.75 }), {
		CompactPosition = offset(315, 42),
		CompactSize = offset(2, 234),
	})
	for index, info in { { "Sell", "Sell Treasure" }, { "Buy", "Buy Supplies" } } do
		local section = attributes(frame(info[1], panel, 50 + (index - 1) * 350, 0, 312, 488), {
			CompactPosition = offset(34 + (index - 1) * 306, 0),
			CompactSize = offset(264, 318),
			SinglePosition = offset(50, 0),
			CompactSinglePosition = offset(34, 0),
		})
		attributes(text("Title", section, info[2], 0, 54, 300, 26, 18, "Title", MAROON, { TextXAlignment = LEFT }), {
			CompactPosition = offset(0, 27),
			CompactTextSize = 14,
		})
		attributes(
			new("ScrollingFrame", "List", section, {
				Position = offset(0, 88),
				Size = offset(312, 264),
				CanvasSize = UDim2.new(),
				AutomaticCanvasSize = Enum.AutomaticSize.Y,
				ScrollBarThickness = 5,
				ScrollBarImageColor3 = BROWN,
				ScrollingDirection = Enum.ScrollingDirection.Y,
			}),
			{ CompactPosition = offset(0, 54), CompactSize = offset(264, 156) }
		)
		new(
			"UIListLayout",
			"Layout",
			section.List,
			{ Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder }
		)
	end
	attributes(
		text("Note", panel.Sell, "", 0, 356, 306, 26, 13, "Italic", hex("a3201a"), { Fit = true }),
		{ CompactPosition = offset(0, 212), CompactSize = offset(258, 22) }
	)
	attributes(button("SellAllButton", panel.Sell, "Red", "Sell All", 0, 386, 306, 56, 20), {
		CompactPosition = offset(0, 237),
		CompactSize = offset(258, 48),
	})
	local gold = attributes(frame("Gold", panel.Buy, 0, 388, 160, 52), {
		CompactPosition = offset(0, 239),
		CompactSize = offset(130, 44),
	})
	slice("Art", gold, IMG.Currency)
	icon("Icon", gold, IMG.Gold, 14, 0, 32, {
		AnchorPoint = Vector2.new(0, 0.5),
		Position = udim(0, 14, 0.5, 0),
		ImageColor3 = WHITE,
	})
	text("Label", gold, "0", 0, 0, 0, 0, 19, "Number", DARK, {
		Position = udim(0, 52, 0.2, 0),
		Size = udim(1, -68, 0.6, 0),
		TextXAlignment = LEFT,
		Fit = true,
	})
	attributes(text("Restock", panel.Buy, "", 166, 400, 140, 28, 13, "Small", BROWN, { Fit = true }), {
		CompactPosition = offset(134, 248),
		CompactSize = offset(124, 26),
	})

	local function row(name)
		local object = frame(name, gui, 0, 0, 306, 60, { Size = udim(1, -6, 0, 60), Visible = false })
		slice("Art", object, IMG.Row)
		icon("Icon", object, IMG.Chest, 8, 8, 44)
		return object
	end
	local function labels(object, reserved)
		for _, info in { { "ItemName", 9, 22, 15, "Title", MAROON }, { "Detail", 31, 18, 12, "Small", BROWN } } do
			text(info[1], object, "", 0, 0, 0, 0, info[4], info[5], info[6], {
				Position = offset(58, info[2]),
				Size = udim(1, -58 - reserved, 0, info[3]),
				TextXAlignment = LEFT,
				Fit = true,
			})
		end
	end
	local sell = row("SellTemplate")
	labels(sell, 98)
	local sellButton = button("SellButton", sell, "Red", "Sell", 0, 0, 82, 46, 16)
	sellButton.Position = udim(1, -92, 0, 7)
	local buy = row("BuyTemplate")
	labels(buy, 120)
	button("BuyButton", buy, "Wood", "x1", 0, 7, 52, 46, 15) -- disalin per jumlah di MerchantConfig.BuyAmounts
	table.insert(screens, gui)
end

-- ===== Tumbang =====
do
	local tint = screen("DownedTint", -1) -- di belakang HUD supaya HP tetap terbaca
	tint.ScreenInsets = Enum.ScreenInsets.None -- sampai ke tepi layar, termasuk area kamera HP
	local vignette = frame("Vignette", tint, 0, 0, 0, 0, { Size = UDim2.fromScale(1, 1), Visible = false, ZIndex = 0 })
	for _, info in
		{
			{ UDim2.fromScale(0, 0), UDim2.fromScale(1, 0.4), 90 },
			{ UDim2.fromScale(0, 0.6), UDim2.fromScale(1, 0.4), -90 },
			{ UDim2.fromScale(0, 0), UDim2.fromScale(0.3, 1), 0 },
			{ UDim2.fromScale(0.7, 0), UDim2.fromScale(0.3, 1), 180 },
		}
	do
		local edge = frame("Edge", vignette, 0, 0, 0, 0, {
			Position = info[1],
			Size = info[2],
			BackgroundColor3 = hex("660505"),
			BackgroundTransparency = 0,
		})
		new("UIGradient", "Fade", edge, { Rotation = info[3], Transparency = NumberSequence.new(0.5, 1) })
	end
	table.insert(screens, tint)

	local gui = screen("LifeHud", 9)
	local panel = frame("Panel", gui, 0, 0, 420, 232, { Visible = false, Active = true })
	root(panel, udim(0.5, 0, 1, -12), BOTTOM, { CompactScale = 0.9, CompactPosition = udim(0.5, 0, 1, -6) })
	slice("Art", panel, IMG.Panel)
	plaque("Title", panel, "YOU'RE DOWN!", 50, -32, 320, 74, 25)
	text("Timer", panel, "", 40, 44, 340, 28, 20, "Title", hex("a3201a"))
	bar("TimerBar", panel, 50, 76, 320, 12, RED)
	text("Hint", panel, "", 34, 94, 352, 36, 14, "Body", BROWN, { Fit = true })
	button("GiveUp", panel, "Wood", "Give Up", 80, 136, 260, 56, 20)
	local marker =
		image("MarkerTemplate", gui, IMG.Red, 0, 0, 156, 40, { Size = UDim2.fromScale(1, 1), Visible = false })
	text("Label", marker, "", 0, 0, 0, 0, 14, "Number", CREAM, {
		Position = UDim2.fromScale(0.05, 0.12),
		Size = UDim2.fromScale(0.9, 0.7),
		Fit = true,
	})
	table.insert(screens, gui)
end

-- ===== Kabar besar (kabut terangkat, Beacon menyala) =====
do
	local gui = screen("FogHud", 1)
	local toast = text("Toast", gui, "", 0, 0, 800, 54, 38, "Title", CREAM, { Stroke = 5, Fit = true, Visible = false })
	root(toast, udim(0.5, 0, 0, 208), CENTER, { CompactPosition = udim(0.5, 0, 0, 150), CompactScale = 0.6 })
	table.insert(screens, gui)
end

local total = 0
for _, gui in screens do
	gui.Parent = StarterGui
	total += #gui:GetDescendants()
end
return `{#screens} layar, {total} objek`
