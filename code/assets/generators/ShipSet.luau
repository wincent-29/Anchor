-- Perakit satu set komponen kapal (Sail, Cannon, Helm, Figurehead). Dijalankan sekali di mode Edit di Main Game, sesudah
-- aset "ShipSet_<set>" dimasukkan ke Workspace. Bukan skrip game. Bentuk: source/ship_set.py + ship_sets_*.py.
-- Hasil: ServerStorage.Assets.ShipComponents.<Id>. Kontrak: World/ShipParts (Sail, Helm, Figurehead) & CannonFactory.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local ChangeHistoryService = game:GetService("ChangeHistoryService")

local SET = "marlin" -- ganti untuk set lain: "ironbound", "navalbrass", "gilded", "marlin", "turtle", "ram", "shark", "eagle", "lion", "bull", "lantern"

local ShipAura = require(ReplicatedStorage.Shared.Config.ShipAuraConfig)

local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat
-- Badan yang menghalangi pemain & titik peluru: sama dengan StarterCannon (ShipCannon.luau).
local BASE_SIZE = Vector3.new(3.4, 2.2, 3.3)
local BASE_Z = -0.2
local MUZZLE = CFrame.new(0, 2.3, -4.55)

-- Asset = ID model; Centers = pusat mesh relatif titik asal komponennya (ShipSet_<set>.json).
-- SailId / HelmId / CannonId / FigureheadId: isi nama kontrak ShipPartsConfig (nil = tidak ada slot itu, mis. Bridging tanpa Figurehead).
local KITS = {
	bull = {
		Name = "EmberBull",
		SailId = "EmberBullSail",
		HelmId = "EmberBullWheel",
		CannonId = "EmberBullCannon",
		FigureheadId = "EmberBullFigurehead",
		Aura = "Ember",
		Asset = "109331610711955",
		Centers = {
			CannonBarrel_Glow = Vector3.new(0, 2.897, -1.7977),
			CannonBarrel_Paint = Vector3.new(0, 2.5405, -1.225),
			CannonBase_Glow = Vector3.new(0, 0.8602, -0.0173),
			CannonBase_Paint = Vector3.new(0, 1.345, -0.015),
			Cannonball_Glow = Vector3.new(0.0843, 0.0283, 0.0249),
			Cannonball_Paint = Vector3.new(0, 0, 0),
			Figurehead_Glow = Vector3.new(0, 1.1934, -2.8561),
			Figurehead_Paint = Vector3.new(0, 0.016, -1.9459),
			HelmBase_Glow = Vector3.new(0, 1.599, 0.2395),
			HelmBase_Paint = Vector3.new(0, 1.7, 0.1),
			HelmWheel_Glow = Vector3.new(0, 3.802, 1.055),
			HelmWheel_Paint = Vector3.new(0, 3.1945, 0.7476),
			JibW_Jib = Vector3.new(-0.5102, 19.8, -19.3),
			JibW_Paint = Vector3.new(0.003, 19.074, -16.3154),
			SailS_Flag = Vector3.new(-0.0073, 14.7269, -2.2782),
			SailS_Glow = Vector3.new(0, 15.5497, -2.1838),
			SailS_Paint = Vector3.new(0, 15.3533, 1.9),
			SailW_Flag = Vector3.new(-0.0155, 22.4706, -2.9729),
			SailW_Glow = Vector3.new(0, 23.4759, -2.8776),
			SailW_Paint = Vector3.new(0, 23.2671, 2.4514),
			ScrollS_Paint = Vector3.new(0, -1.7827, 1.9759),
			ScrollW_Paint = Vector3.new(0, -1.7837, 1.9748),
		},
	},
	lantern = {
		Name = "LanternMaiden",
		SailId = "LanternMaidenSail",
		HelmId = "LanternMaidenWheel",
		CannonId = "LanternMaidenCannon",
		FigureheadId = "LanternMaidenFigurehead",
		Aura = "Lantern",
		Asset = "74436419071729",
		Centers = {
			CannonBarrel_Glow = Vector3.new(0, 2.3, -1.77),
			CannonBarrel_Paint = Vector3.new(0, 2.3, -1.225),
			CannonBase_Glow = Vector3.new(0, 1.62, 1.52),
			CannonBase_Paint = Vector3.new(0, 1.345, -0.015),
			Cannonball_Glow = Vector3.new(0, 0, 0),
			Cannonball_Paint = Vector3.new(0, 0, 0),
			Figurehead_Glow = Vector3.new(0, 1.7773, -3.5885),
			Figurehead_Paint = Vector3.new(0, -0.0548, -1.6616),
			HelmBase_Paint = Vector3.new(0, 1.7, 0.1),
			HelmWheel_Glow = Vector3.new(0, 3.1, 1.1),
			HelmWheel_Paint = Vector3.new(0, 3.1, 0.705),
			JibW_Jib = Vector3.new(-0.5102, 19.8, -19.3),
			JibW_Paint = Vector3.new(0.003, 19.074, -16.3154),
			SailS_Flag = Vector3.new(-0, 14.6101, -2.2714),
			SailS_Glow = Vector3.new(0, 15.2661, -2.0695),
			SailS_Paint = Vector3.new(0, 15.3527, 1.6439),
			SailW_Flag = Vector3.new(0, 22.3101, -2.9658),
			SailW_Glow = Vector3.new(0, 23.2259, -2.7403),
			SailW_Paint = Vector3.new(0, 23.2666, 2.0752),
			ScrollS_Paint = Vector3.new(0, -1.7827, 1.9759),
			ScrollW_Paint = Vector3.new(0, -1.7837, 1.9748),
		},
	},
	lion = {
		Name = "Lionheart",
		SailId = "LionheartSail",
		HelmId = "LionheartWheel",
		CannonId = "LionheartCannon",
		FigureheadId = "LionheartFigurehead",
		Asset = "76118555078509",
		Centers = {
			CannonBarrel_Paint = Vector3.new(0, 2.2845, -1.225),
			CannonBase_Paint = Vector3.new(0, 1.345, -0.015),
			Cannonball_Paint = Vector3.new(0, 0, 0),
			Figurehead_Paint = Vector3.new(0, 0.0433, -1.9807),
			HelmBase_Paint = Vector3.new(0, 1.7, 0.1),
			HelmWheel_Paint = Vector3.new(0, 3.1, 0.8505),
			JibW_Jib = Vector3.new(-0.5102, 19.8, -19.3),
			JibW_Paint = Vector3.new(0.003, 19.074, -16.3154),
			SailS_Flag = Vector3.new(-0, 14.6101, -2.2714),
			SailS_Paint = Vector3.new(0, 15.3527, 1.6439),
			SailW_Flag = Vector3.new(0, 22.3101, -2.9658),
			SailW_Paint = Vector3.new(0, 23.2666, 2.0752),
			ScrollS_Paint = Vector3.new(0, -1.7827, 1.9759),
			ScrollW_Paint = Vector3.new(0, -1.7837, 1.9748),
		},
	},
	eagle = {
		Name = "SeaEagle",
		SailId = "SeaEagleSail",
		HelmId = "SeaEagleWheel",
		CannonId = "SeaEagleCannon",
		FigureheadId = "SeaEagleFigurehead",
		Asset = "127807915576577",
		Centers = {
			CannonBarrel_Paint = Vector3.new(0, 2.4472, -1.5381),
			CannonBase_Paint = Vector3.new(0, 2.1069, -0.015),
			Cannonball_Paint = Vector3.new(0, 0, 0),
			Figurehead_Paint = Vector3.new(0, -0.0483, -1.9382),
			HelmBase_Paint = Vector3.new(0, 2.845, 0.1),
			HelmWheel_Paint = Vector3.new(0, 3.1, 0.725),
			JibW_Jib = Vector3.new(-0.5102, 19.8, -19.3),
			JibW_Paint = Vector3.new(0.003, 19.074, -16.3154),
			SailS_Flag = Vector3.new(-0.0008, 14.7258, -2.2767),
			SailS_Paint = Vector3.new(0, 15.3561, 1.9),
			SailW_Flag = Vector3.new(-0.0008, 22.4726, -2.9708),
			SailW_Paint = Vector3.new(0, 23.2696, 2.4532),
			ScrollS_Paint = Vector3.new(0, -0.9591, 2.1534),
			ScrollW_Paint = Vector3.new(0, -0.96, 2.1414),
		},
	},
	shark = {
		Name = "Reefshark",
		SailId = "ReefsharkSail",
		HelmId = "ReefsharkWheel",
		CannonId = "ReefsharkCannon",
		FigureheadId = "ReefsharkFigurehead",
		Asset = "82854340224783",
		Centers = {
			CannonBarrel_Paint = Vector3.new(0, 2.8731, -1.5279),
			CannonBase_Paint = Vector3.new(0, 1.345, 0.175),
			Cannonball_Paint = Vector3.new(0, 0, 0),
			Figurehead_Paint = Vector3.new(0, 0.1261, -2.3282),
			HelmBase_Paint = Vector3.new(0, 1.7, 0.1),
			HelmWheel_Paint = Vector3.new(0, 3.1, 0.66),
			JibW_Jib = Vector3.new(-0.5102, 19.8, -19.3),
			JibW_Paint = Vector3.new(0.003, 19.074, -16.3154),
			SailS_Flag = Vector3.new(0.0006, 14.6396, -2.2771),
			SailS_Paint = Vector3.new(0, 15.3528, 1.9),
			SailW_Flag = Vector3.new(0.0012, 22.3502, -2.9714),
			SailW_Paint = Vector3.new(0, 23.2667, 2.4511),
			ScrollS_Paint = Vector3.new(0, -1.7827, 1.9759),
			ScrollW_Paint = Vector3.new(0, -1.7837, 1.9748),
		},
	},
	turtle = {
		Name = "Ironshell",
		SailId = "IronshellSail",
		HelmId = "IronshellWheel",
		CannonId = "IronshellCannon",
		FigureheadId = "IronshellFigurehead",
		Asset = "118230119782686",
		Centers = {
			CannonBarrel_Paint = Vector3.new(0, 2.3108, -1.225),
			CannonBase_Paint = Vector3.new(0, 1.345, -0.015),
			Cannonball_Paint = Vector3.new(0.0015, 0, 0),
			Figurehead_Paint = Vector3.new(0, 0.2424, -2.6688),
			HelmBase_Paint = Vector3.new(0, 1.7, 0.1),
			HelmWheel_Paint = Vector3.new(0, 3.1, 0.73),
			JibW_Jib = Vector3.new(-0.5102, 19.8, -19.3),
			JibW_Paint = Vector3.new(0.003, 19.074, -16.3154),
			SailS_Flag = Vector3.new(0, 14.6101, -2.2714),
			SailS_Paint = Vector3.new(0, 15.3527, 1.6439),
			SailW_Flag = Vector3.new(0, 22.3101, -2.9658),
			SailW_Paint = Vector3.new(0, 23.2666, 2.0752),
			ScrollS_Paint = Vector3.new(0, -1.7827, 1.9759),
			ScrollW_Paint = Vector3.new(0, -1.7837, 1.9748),
		},
	},
	ram = {
		Name = "Ramhorn",
		SailId = "RamhornSail",
		HelmId = "RamhornWheel",
		CannonId = "RamhornCannon",
		FigureheadId = "RamhornFigurehead",
		Asset = "74661705001945",
		Centers = {
			CannonBarrel_Paint = Vector3.new(0, 2.3, -1.015),
			CannonBase_Paint = Vector3.new(0, 1.5078, -0.015),
			Cannonball_Paint = Vector3.new(0, 0, 0),
			Figurehead_Paint = Vector3.new(0, 0.1622, -1.9223),
			HelmBase_Paint = Vector3.new(0, 1.76, 0),
			HelmWheel_Paint = Vector3.new(0, 3.1, 0),
			JibW_Jib = Vector3.new(-0.5102, 19.8, -19.3),
			JibW_Paint = Vector3.new(0.003, 19.074, -16.3154),
			SailS_Flag = Vector3.new(0, 14.6101, -2.2714),
			SailS_Paint = Vector3.new(0, 15.3527, 1.6439),
			SailW_Flag = Vector3.new(0, 22.3101, -2.9658),
			SailW_Paint = Vector3.new(0, 23.2666, 2.0752),
			ScrollS_Paint = Vector3.new(0, -1.7827, 1.9759),
			ScrollW_Paint = Vector3.new(0, -1.7837, 1.9748),
		},
	},
	marlin = {
		Name = "Marlin",
		SailId = "MarlinSail",
		HelmId = "MarlinWheel",
		CannonId = "MarlinCannon",
		FigureheadId = "MarlinFigurehead",
		Asset = "128038640724216",
		Centers = {
			Cannonball_Paint = Vector3.new(0, 0, 0),
			CannonBarrel_Paint = Vector3.new(0, 2.8631, -1.225),
			CannonBase_Paint = Vector3.new(0, 1.345, -0.015),
			Figurehead_Paint = Vector3.new(0, 0.5461, -3.4445),
			HelmBase_Paint = Vector3.new(0, 1.7, 0.1),
			HelmWheel_Paint = Vector3.new(0, 3.1, 0.66),
			JibW_Jib = Vector3.new(-0.5102, 19.8, -19.3),
			JibW_Paint = Vector3.new(0.003, 19.074, -16.3154),
			SailS_Flag = Vector3.new(0, 14.6101, -2.2714),
			SailS_Paint = Vector3.new(0, 15.3527, 1.6439),
			SailW_Flag = Vector3.new(0, 22.3101, -2.9658),
			SailW_Paint = Vector3.new(0, 23.2666, 2.0752),
			ScrollS_Paint = Vector3.new(0, -1.7827, 1.9759),
			ScrollW_Paint = Vector3.new(0, -1.7837, 1.9748),
		},
	},
	ironbound = {
		Name = "Ironbound",
		SailId = "ReinforcedSail",
		HelmId = "IronboundHelm",
		CannonId = "IronboundCannon",
		Asset = "98099644752073",
		Centers = {
			Cannonball_Paint = Vector3.new(0, 0, 0),
			CannonBarrel_Paint = Vector3.new(0, 2.3, -1.225),
			CannonBase_Paint = Vector3.new(0, 1.345, -0.015),
			HelmBase_Paint = Vector3.new(0, 1.7, 0.1),
			HelmWheel_Paint = Vector3.new(0, 3.1, 0.66),
			JibW_Jib = Vector3.new(-0.5102, 19.8, -19.3),
			JibW_Paint = Vector3.new(0.003, 19.074, -16.3154),
			SailS_Flag = Vector3.new(0, 14.6101, -2.2714),
			SailS_Paint = Vector3.new(0, 15.3527, 1.6439),
			SailW_Flag = Vector3.new(0, 22.3101, -2.9658),
			SailW_Paint = Vector3.new(0, 23.2666, 2.0752),
		},
	},
	navalbrass = {
		Name = "NavalBrass",
		SailId = "NavalSail",
		HelmId = "NavalBrassHelm",
		CannonId = "NavalBrassCannon",
		Asset = "97999593431269",
		Centers = {
			Cannonball_Paint = Vector3.new(0, 0, 0),
			CannonBarrel_Paint = Vector3.new(0, 2.3585, -1.225),
			CannonBase_Paint = Vector3.new(0, 1.4, -0.015),
			HelmBase_Paint = Vector3.new(0, 1.78, 0.1),
			HelmWheel_Paint = Vector3.new(0, 3.1, 0.66),
			JibW_Jib = Vector3.new(-0.5102, 19.8, -19.3),
			JibW_Paint = Vector3.new(0.003, 19.074, -16.3154),
			SailS_Flag = Vector3.new(0, 14.6101, -2.2714),
			SailS_Paint = Vector3.new(0, 15.3527, 1.6439),
			SailW_Flag = Vector3.new(0, 22.3101, -2.9658),
			SailW_Paint = Vector3.new(0, 23.2666, 2.0752),
		},
	},
	gilded = {
		Name = "Gilded",
		SailId = "GildedSail",
		HelmId = "GildedHelm",
		CannonId = "GildedCannon",
		Asset = "138282767487366",
		Centers = {
			Cannonball_Paint = Vector3.new(0, 0, 0),
			CannonBarrel_Paint = Vector3.new(0, 2.3585, -1.225),
			CannonBase_Paint = Vector3.new(0, 1.4, -0.015),
			HelmBase_Paint = Vector3.new(0, 1.78, 0.1),
			HelmWheel_Paint = Vector3.new(0, 3.1, 0.66),
			JibW_Jib = Vector3.new(-0.5102, 19.8, -19.3),
			JibW_Paint = Vector3.new(0.003, 19.074, -16.3154),
			SailS_Flag = Vector3.new(0, 14.6101, -2.2714),
			SailS_Paint = Vector3.new(0, 15.8377, 1.6439),
			SailW_Flag = Vector3.new(0, 22.3101, -2.9658),
			SailW_Paint = Vector3.new(0, 23.8486, 2.0752),
		},
	},
}
local KIT = KITS[SET]
local kit = assert(workspace:FindFirstChild(`ShipSet_{SET}`), `Masukkan aset ShipSet_{SET} ke Workspace dulu`)

-- Bagian menyala (<Bagian>_Glow, tanpa tekstur) -> Neon ber-Tag "ShipGlow". Warna, denyut, partikel, & lampunya: Config.ShipAura.
local function setGlow(part: MeshPart, aura: string, slot: string, center: Vector3)
	part.Material = Enum.Material.Neon
	part.Color = ShipAura.Auras[aura].Color
	part.CastShadow = false
	part:SetAttribute("Aura", aura)
	part:SetAttribute("Slot", slot)
	part:SetAttribute("Center", center) -- pusat mesh relatif titik asal komponen
	part:AddTag("ShipGlow")
end
local GLOW_SLOTS = {
	CannonBarrel = "Cannon",
	CannonBase = "Carriage",
	Figurehead = "Figurehead",
	HelmBase = "HelmPost",
	HelmWheel = "Helm",
	SailS = "Sail",
	SailW = "Sail",
}

local function mesh(name: string, parent: Instance, rename: string?): MeshPart
	local part = assert(kit:FindFirstChild(name, true), name):Clone() :: MeshPart
	part.Name = rename or name
	part.CFrame = CFrame.new(KIT.Centers[name]) * FLIP
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.CollisionFidelity = Enum.CollisionFidelity.Box
	part.Massless = true
	part.Anchored = false
	local surface = part:FindFirstChildOfClass("SurfaceAppearance")
	if surface then
		surface.MetalnessMap = "" -- importir mengisinya putih
	end
	local slot = GLOW_SLOTS[name:match("^(.-)_Glow$")]
	if slot then
		setGlow(part, KIT.Aura, slot, KIT.Centers[name])
	end
	if name:match("_Flag$") or name:match("_Jib$") then
		part.CastShadow = false -- kain tipis membayangi dirinya sendiri
	end
	part.Parent = parent
	return part
end

-- Model berpivot di titik asal komponen (titik slot).
local function model(name: string, prefixes: { string }, parent: Instance): Model
	local result = Instance.new("Model")
	result.Name = name
	for _, prefix in prefixes do
		for meshName in KIT.Centers do
			if meshName:match(`^{prefix}_`) then
				local part = mesh(meshName, result, if meshName == "HelmWheel_Paint" then "Wheel" else nil)
				result.PrimaryPart = result.PrimaryPart or part
			end
		end
	end
	local primary = assert(result.PrimaryPart, name)
	primary.PivotOffset = primary.CFrame:Inverse()
	result.Parent = parent
	return result
end

local components = ServerStorage.Assets.ShipComponents
local function fresh(id: string, className: string): Instance
	local old = components:FindFirstChild(id)
	if old then
		old:Destroy()
	end
	local item = Instance.new(className)
	item.Name = id
	return item
end

-- Komponen ber-Model per kapal: "<ShipId>" bila bentuknya mengikuti kapal, "Default" bila sama untuk semua.
local sail = fresh(KIT.SailId, "Folder")
model("StarterShip", { "SailS" }, sail)
model("Wavebreaker", { "SailW", "JibW" }, sail)
sail.Parent = components

local helm = fresh(KIT.HelmId, "Folder")
model("Default", { "HelmBase", "HelmWheel" }, helm)
helm.Parent = components

if KIT.FigureheadId then
	local figurehead = fresh(KIT.FigureheadId, "Folder")
	model("StarterShip", { "Figurehead", "ScrollS" }, figurehead)
	model("Wavebreaker", { "Figurehead", "ScrollW" }, figurehead)
	figurehead.Parent = components
end

-- Kontrak CannonService: PrimaryPart "Base" (arah -Z = laras), "Barrel" > Attachment "Muzzle". Pivot = lantai.
local cannon = fresh(KIT.CannonId, "Model") :: Model
local base = Instance.new("Part")
base.Name = "Base"
base.Size = BASE_SIZE
base.CFrame = CFrame.new(0, BASE_SIZE.Y / 2, BASE_Z)
base.PivotOffset = CFrame.new(0, -BASE_SIZE.Y / 2, -BASE_Z)
base.Transparency = 1
base.CastShadow = false
base.CanTouch = false
base.Massless = true
base.Parent = cannon
cannon.PrimaryPart = base
mesh("CannonBase_Paint", cannon, "Carriage")
local barrel = mesh("CannonBarrel_Paint", cannon, "Barrel")
if KIT.Centers.CannonBarrel_Glow then
	mesh("CannonBase_Glow", cannon)
	mesh("CannonBarrel_Glow", cannon)
end
local muzzle = Instance.new("Attachment")
muzzle.Name = "Muzzle"
muzzle.CFrame = barrel.CFrame:ToObjectSpace(MUZZLE)
muzzle.Parent = barrel
cannon.Parent = components

-- Bola peluru khusus untuk CannonballController (ReplicatedStorage.Assets.Cannonballs.<CannonId>).
if KIT.Centers.Cannonball_Paint then
	local repAssets = ReplicatedStorage:FindFirstChild("Assets")
	if not repAssets then
		repAssets = Instance.new("Folder")
		repAssets.Name = "Assets"
		repAssets.Parent = ReplicatedStorage
	end
	local ballsFolder = repAssets:FindFirstChild("Cannonballs")
	if not ballsFolder then
		ballsFolder = Instance.new("Folder")
		ballsFolder.Name = "Cannonballs"
		ballsFolder.Parent = repAssets
	end
	local oldBall = ballsFolder:FindFirstChild(KIT.CannonId)
	if oldBall then
		oldBall:Destroy()
	end
	local ball = mesh("Cannonball_Paint", ballsFolder, KIT.CannonId)
	ball.Anchored = true
	ball.CastShadow = false
	if KIT.Centers.Cannonball_Glow then -- bagian menyala ikut lewat las; ukurannya disamakan CannonballController
		local glow = mesh("Cannonball_Glow", ball, "Glow")
		glow.Material = Enum.Material.Neon
		glow.Color = ShipAura.Auras[KIT.Aura].Color
		glow.CastShadow = false
		local weld = Instance.new("Weld")
		weld.Part0, weld.Part1 = ball, glow
		weld.C0 = ball.CFrame:ToObjectSpace(glow.CFrame)
		weld.Parent = glow
	end
end

kit:Destroy()
ChangeHistoryService:SetWaypoint(`Pasang ShipSet {SET}`)
