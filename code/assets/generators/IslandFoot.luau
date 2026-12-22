-- Perakit kaki pulau (GM-28). Dijalankan di mode Edit pada Main Game, sesudah aset "IslandFoot" (127662699548005)
-- dimasukkan ke Workspace. Bukan skrip game. Hasil:
--   ServerStorage.Assets.IslandFoot (Model, PrimaryPart "Root" = pusat pulau di permukaan laut) -> Server/World/Seabed
--     anak: Foot (pasir), FootRock (batu), FootCoral (karang)

local ChangeHistoryService = game:GetService("ChangeHistoryService")
local ServerStorage = game:GetService("ServerStorage")

-- Pusat mesh dari titik asal (keluaran source/island_foot.py).
local PARTS = {
	{ From = "FootSand", To = "Foot", Center = Vector3.new(-0.1250, -21.5636, 5.4441), Solid = true },
	{ From = "FootRocks", To = "FootRock", Center = Vector3.new(-18.0914, -16.2112, -4.3170), Solid = true },
	{
		From = "FootCoral",
		To = "FootCoral",
		Center = Vector3.new(6.0447, -4.9325, -3.9622),
		Solid = false,
		Tint = Color3.fromRGB(255, 150, 125),
	},
}

local kit = assert(workspace:FindFirstChild("IslandFoot"), "Masukkan aset IslandFoot ke Workspace dulu")

local model = Instance.new("Model")
model.Name = "IslandFoot"
local root = Instance.new("Part")
root.Name = "Root"
root.Size = Vector3.one * 0.1
root.Transparency = 1
root.Anchored = true
root.CanCollide, root.CanQuery, root.CanTouch = false, false, false
root.CFrame = CFrame.identity
root.Parent = model
model.PrimaryPart = root

for _, entry in PARTS do
	local part = kit:FindFirstChild(entry.From, true):Clone() :: MeshPart
	part.Name = entry.To
	part.TextureID = ""
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = entry.Solid, entry.Solid, false
	part.CollisionFidelity = if entry.Solid
		then Enum.CollisionFidelity.PreciseConvexDecomposition
		else Enum.CollisionFidelity.Box
	part.CastShadow = false
	part.Material = if entry.To == "Foot" then Enum.Material.Sand else Enum.Material.Slate
	local surface = part:FindFirstChildOfClass("SurfaceAppearance")
	if surface then
		if entry.To == "Foot" then
			-- Pasir hanya tampil benar tanpa RoughnessMap, jadi SurfaceAppearance-nya dibuat baru dari dua peta lain.
			local color, normal = surface.ColorMap, surface.NormalMap
			surface:Destroy()
			surface = Instance.new("SurfaceAppearance")
			surface.ColorMap, surface.NormalMap = color, normal
			surface.Parent = part
		else
			surface.MetalnessMap = ""
		end
		if entry.Tint then
			surface.Color = entry.Tint
		end
	end
	part.CFrame = CFrame.new(entry.Center) * CFrame.Angles(0, math.pi, 0)
	part.Parent = model
end

local old = ServerStorage.Assets:FindFirstChild("IslandFoot")
if old then
	old:Destroy()
end
model.Parent = ServerStorage.Assets
kit:Destroy()
ChangeHistoryService:SetWaypoint("Build IslandFoot")
