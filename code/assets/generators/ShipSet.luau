-- Perakit satu set komponen kapal (Sail, Cannon, Helm, Figurehead). Dijalankan sekali di mode Edit di Main Game, sesudah
-- aset "ShipSet_<set>" dimasukkan ke Workspace. Bukan skrip game. Bentuk: source/ship_set.py + ship_sets_*.py.
-- Hasil: ServerStorage.Assets.ShipComponents.<Id>. Kontrak: World/ShipParts (Sail, Helm, Figurehead) & CannonFactory.

local ServerStorage = game:GetService("ServerStorage")
local ChangeHistoryService = game:GetService("ChangeHistoryService")

local SET = "marlin" -- ganti untuk set lain

local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat
-- Badan yang menghalangi pemain & titik peluru: sama dengan StarterCannon (ShipCannon.luau).
local BASE_SIZE = Vector3.new(3.4, 2.2, 3.3)
local BASE_Z = -0.2
local MUZZLE = CFrame.new(0, 2.3, -4.55)

-- Asset = ID model; Centers = pusat mesh relatif titik asal komponennya (ShipSet_<set>.json).
local KITS = {
	marlin = {
		Name = "Marlin",
		Asset = "109129664620468",
		Centers = {
			CannonBarrel_Paint = Vector3.new(0, 2.8662, -1.225),
			CannonBase_Paint = Vector3.new(0, 1.4, -0.015),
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
}
local KIT = KITS[SET]
local kit = assert(workspace:FindFirstChild(`ShipSet_{SET}`), `Masukkan aset ShipSet_{SET} ke Workspace dulu`)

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
				local part = mesh(meshName, result, if prefix == "HelmWheel" then "Wheel" else nil)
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
local sail = fresh(`{KIT.Name}Sail`, "Folder")
model("StarterShip", { "SailS" }, sail)
model("Wavebreaker", { "SailW", "JibW" }, sail)
sail.Parent = components

local helm = fresh(`{KIT.Name}Wheel`, "Folder")
model("Default", { "HelmBase", "HelmWheel" }, helm)
helm.Parent = components

local figurehead = fresh(`{KIT.Name}Figurehead`, "Folder")
model("StarterShip", { "Figurehead", "ScrollS" }, figurehead)
model("Wavebreaker", { "Figurehead", "ScrollW" }, figurehead)
figurehead.Parent = components

-- Kontrak CannonService: PrimaryPart "Base" (arah -Z = laras), "Barrel" > Attachment "Muzzle". Pivot = lantai.
local cannon = fresh(`{KIT.Name}Cannon`, "Model") :: Model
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
local muzzle = Instance.new("Attachment")
muzzle.Name = "Muzzle"
muzzle.CFrame = barrel.CFrame:ToObjectSpace(MUZZLE)
muzzle.Parent = barrel
cannon.Parent = components

kit:Destroy()
ChangeHistoryService:SetWaypoint(`Pasang ShipSet {SET}`)
