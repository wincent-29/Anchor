-- Perakit monolith Beacon (GM-06). Dijalankan di mode Edit pada Main Game, sesudah aset "Monolith" (86547415005225)
-- dimasukkan ke Workspace. Bukan skrip game. Hasil:
--   ServerStorage.Assets.Monolith (Model, PrimaryPart "Root" = kaki; anak MonolithStone) -> Server/World/Monolith
--   ReplicatedStorage.Assets.BeaconRing (MeshPart)                                      -> Client/Beacons/BeaconWave
-- Teksturnya memakai ulang "Rock" Lobby; warnanya diatur BeaconConfig.StoneTint / FortressTint.

local ChangeHistoryService = game:GetService("ChangeHistoryService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local CENTER = Vector3.new(0, 12.15, 0) -- pusat mesh dari kakinya (keluaran source/monolith.py)
local COLOR, NORMAL, ROUGHNESS = 100250709840703, 94969937811970, 114637141570340

local kit = assert(workspace:FindFirstChild("Monolith"), "Masukkan aset Monolith ke Workspace dulu")

local function take(name: string): MeshPart
	local part = kit:FindFirstChild(name, true):Clone() :: MeshPart
	for _, child in part:GetChildren() do
		child:Destroy()
	end
	part.Name = name
	part.TextureID = ""
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.CollisionFidelity = Enum.CollisionFidelity.Box
	return part
end

local function replace(parent: Instance, name: string, instance: Instance)
	local old = parent:FindFirstChild(name)
	if old then
		old:Destroy()
	end
	instance.Name = name
	instance.Parent = parent
end

local model = Instance.new("Model")
local root = Instance.new("Part")
root.Name = "Root"
root.Size = Vector3.one * 0.1
root.Transparency = 1
root.Anchored = true
root.CanCollide, root.CanQuery, root.CanTouch = false, false, false
root.CFrame = CFrame.identity
root.Parent = model
model.PrimaryPart = root

local stone = take("MonolithStone")
stone.CFrame = CFrame.new(CENTER)
stone.Material = Enum.Material.Slate
local surface = Instance.new("SurfaceAppearance")
surface.ColorMap = `rbxassetid://{COLOR}`
surface.NormalMap = `rbxassetid://{NORMAL}`
surface.RoughnessMap = `rbxassetid://{ROUGHNESS}`
surface.Parent = stone
stone.Parent = model
replace(ServerStorage.Assets, "Monolith", model)

local ring = take("MonolithRing")
ring.CFrame = CFrame.identity
ring.Material = Enum.Material.Neon
ring.CastShadow = false
replace(ReplicatedStorage.Assets, "BeaconRing", ring)

kit:Destroy()
ChangeHistoryService:SetWaypoint("Build Monolith")
