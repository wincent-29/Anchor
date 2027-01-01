-- Perakit Livery (cat & ornamen lambung). Dijalankan di mode Edit di Main Game, sesudah aset "Livery_<set>_<ShipId>"
-- dimasukkan ke Workspace; semua yang ada di sana dirakit sekaligus. Bukan skrip game. Bentuk: source/ship_livery.py.
-- Hasil: ServerStorage.Assets.ShipComponents.<LiveryId>.<ShipId>, pivot = pusat Part "Hull". Kontrak: World/ShipParts.
-- Livery atau kapal baru: tambah barisnya di sini. Setiap Livery wajib ada untuk SEMUA kapal (vault Ship_and_Fortress 1.4).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local ChangeHistoryService = game:GetService("ChangeHistoryService")

local ShipAura = require(ReplicatedStorage.Shared.Config.ShipAuraConfig)

local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat
-- Warna ornamen per set: menahan pantulan biru langit (besi & cat navy jadi biru menyala tanpa ini).
local TINTS = { ironbound = Color3.fromRGB(215, 175, 135), marlin = Color3.fromRGB(235, 200, 165) }
local LIVERIES = {
	ironbound = "IronboundLivery",
	navalbrass = "NavalBrassLivery",
	gilded = "GildedLivery",
	marlin = "MarlinLivery",
	turtle = "IronshellLivery",
	ram = "RamhornLivery",
	lion = "LionheartLivery",
	eagle = "SeaEagleLivery",
	shark = "ReefsharkLivery",
	bull = "EmberBullLivery",
	lantern = "LanternMaidenLivery",
}
local AURAS = { bull = "Ember", lantern = "Lantern" } -- set yang punya bagian menyala

-- Asset = ID model; Hull / Trim = pusat mesh relatif Part "Hull" (Livery_<set>_<ShipId>.json di folder kerja).
local HULLS = {
	StarterShip = Vector3.new(0.1073, 10.9625, -1.8875),
	Wavebreaker = Vector3.new(0, 18.075, -8.8999),
}
local KITS = {
	bull = {
		StarterShip = {
			Asset = "105548495236201",
			Trim = Vector3.new(0, 3.6933, -2.6856),
			Glow = Vector3.new(-0.07, 2.7411, -1.8613),
		},
		Wavebreaker = {
			Asset = "98863359769482",
			Trim = Vector3.new(0, 3.6201, -3.3726),
			Glow = Vector3.new(-0.0365, 2.1485, -2.3823),
		},
	},
	lantern = {
		StarterShip = {
			Asset = "121765058890905",
			Trim = Vector3.new(0, 3.7182, -2.6856),
			Glow = Vector3.new(0, 2.3596, -0.1705),
		},
		Wavebreaker = {
			Asset = "105809471978324",
			Trim = Vector3.new(0, 3.6484, -3.3726),
			Glow = Vector3.new(0, 2.2158, -2.2255),
		},
	},
	ironbound = {
		StarterShip = { Asset = "105000127928727", Trim = Vector3.new(0, 2.0919, -5.5956) },
		Wavebreaker = { Asset = "105094283444794", Trim = Vector3.new(0, 2.2385, -12.9928) },
	},
	navalbrass = {
		StarterShip = { Asset = "76883713806681", Trim = Vector3.new(0, 5.0962, -3.1595) },
		Wavebreaker = { Asset = "81191871609978", Trim = Vector3.new(0, 4.9859, -3.7162) },
	},
	gilded = {
		StarterShip = { Asset = "101559411596459", Trim = Vector3.new(0, 5.0962, -2.6856) },
		Wavebreaker = { Asset = "107524405426235", Trim = Vector3.new(0, 3.8934, -3.3726) },
	},
	marlin = {
		StarterShip = { Asset = "120340169775805", Trim = Vector3.new(0, 3.6857, -2.6856) },
		Wavebreaker = { Asset = "133458233582623", Trim = Vector3.new(0, 3.6159, -3.3726) },
	},
	turtle = {
		StarterShip = { Asset = "77115451916597", Trim = Vector3.new(0, 3.8673, -2.6856) },
		Wavebreaker = { Asset = "134321084920125", Trim = Vector3.new(0, 3.7949, -3.3726) },
	},
	ram = {
		StarterShip = { Asset = "133946224948890", Trim = Vector3.new(0, 3.862, -2.6856) },
		Wavebreaker = { Asset = "105560642984210", Trim = Vector3.new(0, 3.7898, -3.3726) },
	},
	shark = {
		StarterShip = { Asset = "107399753082423", Trim = Vector3.new(0, 3.6857, -2.6856) },
		Wavebreaker = { Asset = "116357459541158", Trim = Vector3.new(0, 3.6159, -3.3726) },
	},
	eagle = {
		StarterShip = { Asset = "87153057476248", Trim = Vector3.new(0.2438, 4.0131, -2.6856) },
		Wavebreaker = { Asset = "136322591172178", Trim = Vector3.new(-0.0002, 3.8884, -3.3726) },
	},
	lion = {
		StarterShip = { Asset = "81410464097894", Trim = Vector3.new(0, 3.7182, -2.6856) },
		Wavebreaker = { Asset = "115774349719176", Trim = Vector3.new(0, 3.6484, -3.3726) },
	},
}

local function mesh(kit: Instance, name: string, center: Vector3, parent: Instance): MeshPart
	local part = assert(kit:FindFirstChild(name, true), name):Clone() :: MeshPart
	part.CFrame = CFrame.new(center) * FLIP
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.CollisionFidelity = Enum.CollisionFidelity.Box
	part.Massless = true
	part.Anchored = false
	local surface = part:FindFirstChildOfClass("SurfaceAppearance")
	if surface then
		surface.MetalnessMap = "" -- importir mengisinya putih; sesudahnya tekstur butuh ±1-5 menit untuk muncul (BUG-012)
	end
	part.Parent = parent
	return part
end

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

local components = ServerStorage.Assets.ShipComponents
for set, ships in KITS do
	for shipId, data in ships do
		local kit = workspace:FindFirstChild(`Livery_{set}_{shipId}`)
		if kit then
			local folder = components:FindFirstChild(LIVERIES[set])
			if not folder then
				folder = Instance.new("Folder")
				folder.Name = LIVERIES[set]
				folder.Parent = components
			end
			local old = folder:FindFirstChild(shipId)
			if old then
				old:Destroy()
			end
			local model = Instance.new("Model")
			model.Name = shipId
			local hull = mesh(kit, "LiveryHull", HULLS[shipId], model)
			local trim = mesh(kit, "LiveryTrim", data.Trim, model)
			if data.Glow then
				setGlow(mesh(kit, "LiveryGlow", data.Glow, model), AURAS[set], "Livery", data.Glow)
			end
			local metal = trim:FindFirstChildOfClass("SurfaceAppearance")
			if metal and TINTS[set] then
				metal.Color = TINTS[set]
			end
			hull.PivotOffset = hull.CFrame:Inverse()
			model.PrimaryPart = hull
			model.Parent = folder
			kit:Destroy()
		end
	end
end
ChangeHistoryService:SetWaypoint("Pasang Livery")
