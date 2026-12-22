--!strict
-- Ikon GREYBOX berupa miniatur 3D (ViewportFrame) untuk resource, tool, dan kapal (Design Backlog GM-11).
-- Ikon final: isi IMAGES dengan ID gambar; pemanggil tidak perlu berubah.

local Icons = {}

local IMAGES: { [string]: string } = {
	Blunderbuss = "rbxassetid://74035769490344",
	BoardingAxe = "rbxassetid://104431362504807",
	BoardingPike = "rbxassetid://102651854038151",
	CaptainsGreatsword = "rbxassetid://134946439844075",
	DualDagger = "rbxassetid://122976632868350",
}

local WOOD = Color3.fromRGB(176, 122, 72)
local DARK_WOOD = Color3.fromRGB(120, 82, 52)
local IRON = Color3.fromRGB(95, 102, 116)
local CANVAS = Color3.fromRGB(240, 232, 212)

type Piece = { Shape: Enum.PartType, Size: Vector3, CFrame: CFrame, Color: Color3 }

local Block, Ball, Cylinder = Enum.PartType.Block, Enum.PartType.Ball, Enum.PartType.Cylinder

local function piece(shape: Enum.PartType, size: Vector3, cframe: CFrame, color: Color3): Piece
	return { Shape = shape, Size = size, CFrame = cframe, Color = color }
end

local UPRIGHT = CFrame.Angles(0, 0, math.rad(90))

-- Semua miniatur muat dalam bola berdiameter ±4 stud di titik nol.
local MODELS: { [string]: { Piece } } = {
	Wood = {
		piece(Cylinder, Vector3.new(3.4, 1.1, 1.1), CFrame.new(0, -0.6, 0.6), WOOD),
		piece(Cylinder, Vector3.new(3.4, 1.1, 1.1), CFrame.new(0, -0.6, -0.6), DARK_WOOD),
		piece(Cylinder, Vector3.new(3.4, 1.1, 1.1), CFrame.new(0, 0.4, 0), WOOD),
	},
	Food = {
		piece(Ball, Vector3.one * 2.6, CFrame.new(0, -0.2, 0), Color3.fromRGB(240, 170, 50)),
		piece(Block, Vector3.new(0.25, 0.9, 0.25), CFrame.new(0, 1.3, 0), DARK_WOOD),
		piece(Block, Vector3.new(1, 0.12, 0.5), CFrame.new(0.6, 1.5, 0), Color3.fromRGB(92, 150, 78)),
	},
	Cannonball = { piece(Ball, Vector3.one * 2.9, CFrame.identity, IRON) },
	Bullet = {
		piece(Ball, Vector3.one * 1.3, CFrame.new(-0.8, -0.5, 0.2), Color3.fromRGB(205, 160, 90)),
		piece(Ball, Vector3.one * 1.3, CFrame.new(0.8, -0.5, 0.2), Color3.fromRGB(205, 160, 90)),
		piece(Ball, Vector3.one * 1.3, CFrame.new(0, 0.7, 0), Color3.fromRGB(205, 160, 90)),
	},
	Shovel = {
		piece(Block, Vector3.new(0.3, 2.6, 0.3), CFrame.new(0, 0.4, 0), WOOD),
		piece(Block, Vector3.new(1, 0.3, 0.3), CFrame.new(0, 1.8, 0), WOOD),
		piece(Block, Vector3.new(1.1, 1.3, 0.2), CFrame.new(0, -1.4, 0), IRON),
	},
	Flintlock = {
		piece(Block, Vector3.new(1.5, 0.6, 0.4), CFrame.new(-0.7, 0.4, 0), WOOD),
		piece(Block, Vector3.new(0.45, 1.2, 0.4), CFrame.new(-1.1, -0.3, 0) * CFrame.Angles(0, 0, math.rad(15)), WOOD),
		piece(Cylinder, Vector3.new(2.4, 0.38, 0.38), CFrame.new(0.9, 0.45, 0), IRON),
	},
	Cutlass = {
		piece(Block, Vector3.new(0.4, 2.7, 0.15), CFrame.new(0, 0.6, 0), IRON),
		piece(Block, Vector3.new(1.3, 0.25, 0.35), CFrame.new(0, -0.85, 0), Color3.fromRGB(230, 186, 80)),
		piece(Block, Vector3.new(0.35, 0.9, 0.3), CFrame.new(0, -1.4, 0), WOOD),
	},
	Backpack = {
		piece(Block, Vector3.new(2.4, 2.4, 1.2), CFrame.new(0, -0.2, 0), DARK_WOOD),
		piece(Block, Vector3.new(2.6, 0.9, 1.4), CFrame.new(0, 0.9, 0), WOOD),
		piece(Block, Vector3.new(0.5, 0.5, 0.2), CFrame.new(0, 0.3, 0.8), Color3.fromRGB(230, 186, 80)),
	},
	Ship = {
		piece(Block, Vector3.new(3.4, 0.9, 1.2), CFrame.new(0, -1.2, 0), WOOD),
		piece(Cylinder, Vector3.new(2.6, 0.22, 0.22), CFrame.new(0, 0.3, 0) * UPRIGHT, DARK_WOOD),
		piece(Block, Vector3.new(2, 1.6, 0.15), CFrame.new(0, 0.6, 0.2), CANVAS),
	},
}

function Icons.create(kind: string, props: { [string]: any }?, parent: Instance?): GuiObject
	local icon: GuiObject
	if IMAGES[kind] then
		local image = Instance.new("ImageLabel")
		image.Image = IMAGES[kind]
		image.ScaleType = Enum.ScaleType.Fit
		icon = image
	else
		local viewport = Instance.new("ViewportFrame")
		viewport.Ambient = Color3.fromRGB(170, 170, 170)
		viewport.LightColor = Color3.fromRGB(255, 250, 235)
		viewport.LightDirection = Vector3.new(-1, -2, -1.5)
		for _, info in MODELS[kind] or {} do
			local part = Instance.new("Part")
			part.Shape = info.Shape
			part.Size = info.Size
			part.CFrame = info.CFrame
			part.Color = info.Color
			part.Material = Enum.Material.SmoothPlastic
			part.Parent = viewport
		end
		local camera = Instance.new("Camera")
		camera.FieldOfView = 30
		camera.CFrame = CFrame.lookAt(Vector3.new(3, 2.4, 7), Vector3.zero)
		camera.Parent = viewport
		viewport.CurrentCamera = camera
		icon = viewport
	end
	icon.Name = "Icon"
	icon.BackgroundTransparency = 1
	icon.Active = false
	for key, value in props or {} do
		(icon :: any)[key] = value
	end
	icon.Parent = parent
	return icon
end

return Icons
