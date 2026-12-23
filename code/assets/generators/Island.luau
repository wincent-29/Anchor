-- Perakit model pulau (semua pulau ber-Plan). Dijalankan di mode Edit pada Main Game, sesudah aset hasil
-- source/island_model.py dimasukkan ke Workspace dengan nama "IslandKit". Ganti PREFAB dulu.
-- Bukan skrip game. Hasil: ServerStorage.Assets["Island_<PREFAB>"] (titik asal = pusat permukaan tanah pulau) -> World/IslandLayout.
-- Mesh "P<nomor>_<bahan>" = potongan satu balok, masuk Folder "Pieces" (World/PieceParts); sisanya (Ground, Path) diam.
-- Mesh hanya tampilan; kolisi tetap balok Plan. Tekstur: ID yang sudah diunggah (Asset_Pipeline bagian D).

local ChangeHistoryService = game:GetService("ChangeHistoryService")
local ServerStorage = game:GetService("ServerStorage")

local PREFAB, PLAN = "T1_Palms", "ThreePalmsPlan"
local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat
-- Lantai batu berpusat di titik asal pulau: letak mesh lain mengikutinya.
local ANCHOR, ANCHOR_CENTER = "Ground_Rock", Vector3.new(0, -0.29, 0)

-- { Color, Normal, Roughness, Tint }
local TEXTURES = {
	Rock = { 100250709840703, 94969937811970, 114637141570340 },
	RockDark = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(214, 214, 210) },
	Grass = { 96724590523996, 108198770368489, 102565049097012 },
	Sand = { 87541085824770, 100047097317076, 126387264551243 },
	Bark = { 108308676190901, 75960553778234, 119303606450232 },
	Fronds = { 84604243429934, 117159273647315, 123081844929184 },
}

local kit = assert(workspace:FindFirstChild("IslandKit"), "Masukkan aset IslandKit ke Workspace dulu")
local anchor = kit:FindFirstChild(ANCHOR, true) :: MeshPart
local toIsland = CFrame.new(ANCHOR_CENTER) * FLIP * anchor.CFrame:Inverse()

local function passive(part: BasePart)
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
end

local model = Instance.new("Model")
model.Name = `Island_{PREFAB}`
local origin = Instance.new("Part")
origin.Name = "Origin"
origin.Size = Vector3.one * 0.2
origin.Transparency = 1
origin.CFrame = CFrame.identity
passive(origin)
origin.Parent = model
model.PrimaryPart = origin

-- Balok asal tiap potongan (yang pertama di Plan = tempat meshnya menempel).
local plan = (require :: any)(game.ReplicatedStorage.Shared.Config.Plans[PLAN]:Clone())
local anchors = {}
for _, block in plan.Blocks do
	if block.Piece and not anchors[block.Piece] then
		anchors[block.Piece] = block
	end
end
local pieces = Instance.new("Folder")
pieces.Name = "Pieces"
pieces.Parent = model
local function pieceOf(id: string): Instance
	local found = pieces:FindFirstChild(id)
	if found then
		return found
	end
	local block = assert(anchors[id], `Potongan {id} tidak ada di {PLAN}`)
	local piece = Instance.new("Model")
	piece.Name = id
	piece:SetAttribute("Anchor", block.Name)
	local base = Instance.new("Part")
	base.Name = "Block"
	base.Size = block.Size
	base.Transparency = 1
	base.CFrame = CFrame.identity
	passive(base)
	base.Parent = piece
	piece.PrimaryPart = base
	piece.Parent = pieces
	return piece
end

for _, source in kit:GetDescendants() do
	if not source:IsA("MeshPart") then
		continue
	end
	local material = source.Name:match("_(%a+)%.?%d*$")
	local maps = assert(TEXTURES[material], `Bahan tidak dikenal: {source.Name}`)
	local part = source:Clone()
	part:ClearAllChildren()
	part.CFrame = toIsland * source.CFrame
	passive(part)
	part.TextureID = ""
	part.Color = Color3.new(1, 1, 1)
	part.CollisionFidelity = Enum.CollisionFidelity.Box
	part.RenderFidelity = Enum.RenderFidelity.Precise -- penyederhanaan jarak jauh menembus intinya
	part.CastShadow = material ~= "Sand"
	part.DoubleSided = material == "Fronds"
	local surface = Instance.new("SurfaceAppearance")
	surface.ColorMap = `rbxassetid://{maps[1]}`
	surface.NormalMap = `rbxassetid://{maps[2]}`
	surface.RoughnessMap = `rbxassetid://{maps[3]}`
	if maps[4] then
		surface.Color = maps[4]
	end
	if material == "Fronds" then
		surface.AlphaMode = Enum.AlphaMode.Transparency
	end
	surface.Parent = part
	local id = source.Name:match("^(P%d+)")
	part.Parent = if id then pieceOf(id) else model
end

local old = ServerStorage.Assets:FindFirstChild(model.Name)
if old then
	old:Destroy()
end
model.Parent = ServerStorage.Assets
kit:Destroy()
ChangeHistoryService:SetWaypoint(`Pasang {PREFAB}`)
