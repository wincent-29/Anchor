-- Perakit dasar laut pulau berlubang (IslandPlansConfig.Hollow). Mode Edit di Main Game, sesudah aset hasil
-- source/island_foot_hollow.py dimasukkan ke Workspace dengan nama "FootKit". Bukan skrip game.
-- Hasil: ServerStorage.Assets["IslandFoot_<PREFAB>"], pusatnya = pusat pulau di permukaan laut -> Server/World/Seabed.
-- Lerengnya berupa ubin supaya kolisinya mengikuti cekungan laguna; semuanya bernama "Foot" (kontrak Seabed & ShoreFoam).

local ChangeHistoryService = game:GetService("ChangeHistoryService")
local ServerStorage = game:GetService("ServerStorage")

local PREFAB = "DS1_SignalCove"
-- Pulau baru: JANGAN diisi, SurfaceAppearance bawaan .glb dipakai apa adanya. Gambar yang diunggah terpisah sering tidak
-- pernah siap dan tampil kelabu (BUG-012; terulang di Signal Cove 2026-12-28). Yang di bawah = pulau lama yang sudah tampil benar.
local TEXTURES = {
	T2_Harbor = { 130027193350313, 84543308297946 },
	T3_CorsairsHollow = { 80405167852756, 111226428753198 },
	T3_TimberfallChute = { 97741665588485, 131688867370059 },
	T3_FloodgateValley = { 139143747462323, 100409591771523 },
	T3_PinewatchFort = { 119491850542659, 94565927067647 },
}
local own = TEXTURES[PREFAB]
-- Pusat mesh "FootRocks" (baris terakhir yang dicetak island_foot_hollow.py); ubin lain mengikutinya.
local ANCHOR_CENTERS = {
	T2_Harbor = Vector3.new(-9.718, -19.529, -5.927),
	T3_CorsairsHollow = Vector3.new(18.486, -19.153, 0.403),
	T3_TimberfallChute = Vector3.new(-3.749, -20.018, 2.588),
	T3_FloodgateValley = Vector3.new(-0.559, -19.965, -0.398),
	T3_PinewatchFort = Vector3.new(8.787, -18.964, 0.998),
	DS1_SignalCove = Vector3.new(-8.945, -20.341, 2.81),
	DS2_Havenbrook = Vector3.new(8.781, -19.248, 0.998),
	DS3_RedtideHold = Vector3.new(6.376, -19.914, -6.364),
}
local ANCHOR_CENTER = ANCHOR_CENTERS[PREFAB]
local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat

local kit = assert(workspace:FindFirstChild("FootKit"), "Masukkan aset FootKit ke Workspace dulu")
local model = Instance.new("Model")
model.Name = `IslandFoot_{PREFAB}`
local root = Instance.new("Part") -- AssetStore hanya mengenal Model ber-PrimaryPart
root.Name = "Root"
root.Size = Vector3.one * 0.1
root.Transparency = 1
root.Anchored = true
root.CanCollide, root.CanQuery, root.CanTouch = false, false, false
root.CFrame = CFrame.identity
root.Parent = model
model.PrimaryPart = root

local anchor = kit:FindFirstChild("FootRocks", true) :: MeshPart
local toIsland = CFrame.new(ANCHOR_CENTER) * FLIP * anchor.CFrame:Inverse()
for _, source in kit:GetDescendants() do
	if not source:IsA("MeshPart") then
		continue
	end
	local isRock = source == anchor
	local part = source:Clone()
	part.Name = if isRock then "FootRock" else "Foot"
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = true, true, false
	part.CollisionFidelity = Enum.CollisionFidelity.PreciseConvexDecomposition
	part.CastShadow = false
	part.TextureID = ""
	part.Material = if isRock then Enum.Material.Slate else Enum.Material.Sand
	local surface = part:FindFirstChildOfClass("SurfaceAppearance")
	if surface and own and not isRock then
		-- Pasir hanya tampil benar tanpa RoughnessMap (sama dengan generators/IslandFoot.luau).
		surface:Destroy()
		surface = Instance.new("SurfaceAppearance")
		surface.ColorMap, surface.NormalMap = `rbxassetid://{own[1]}`, `rbxassetid://{own[2]}`
		surface.Parent = part
	elseif surface and isRock then
		surface.MetalnessMap = ""
	end
	part.CFrame = toIsland * source.CFrame
	part.Parent = model
end

local old = ServerStorage.Assets:FindFirstChild(model.Name)
if old then
	old:Destroy()
end
model.Parent = ServerStorage.Assets
kit:Destroy()
ChangeHistoryService:SetWaypoint(`Pasang dasar laut {PREFAB}`)
