-- Perakit model pulau (semua pulau ber-Plan). Dijalankan di mode Edit pada Main Game, sesudah aset hasil
-- source/island_model.py dimasukkan ke Workspace dengan nama "IslandKit". Ganti PREFAB dulu.
-- Bukan skrip game. Hasil: ServerStorage.Assets["Island_<PREFAB>"] (titik asal = pusat permukaan tanah pulau) -> World/IslandLayout.
-- Mesh hanya tampilan; kolisi tetap balok Plan. Tekstur: ID yang sudah diunggah (Asset_Pipeline bagian D).

local ChangeHistoryService = game:GetService("ChangeHistoryService")
local ServerStorage = game:GetService("ServerStorage")

local PREFAB = "T1_MossyHollow"
local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat
-- Angka ANCHOR_CENTER tiap pulau: T1_Palms (5.968, -0.59, 4.827), T1_MossyHollow (-0.621, -0.59, 0.636).
-- Pusat mesh lantai pasir dari titik asal pulau (angka ANCHOR_CENTER yang dicetak island_model.py); mesh lain mengikutinya.
local ANCHOR, ANCHOR_CENTER = "Ground_Sand", Vector3.new(-0.621, -0.59, 0.636)

-- { Color, Normal, Roughness, Tint }
local TEXTURES = {
	Rock = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(255, 248, 234) }, -- hangat, sama dengan Lobby
	RockDark = { 100250709840703, 94969937811970, 114637141570340, Color3.fromRGB(214, 208, 196) },
	Grass = { 96724590523996, 108198770368489, 102565049097012 },
	Sand = { 107473163571743, 85268349853635, 118798683037709 }, -- Beach_*: pasir tanpa riak (riak di sisi tegak terbaca kayu)
	Bark = { 108308676190901, 75960553778234, 119303606450232 },
	Fronds = { 84604243429934, 117159273647315, 123081844929184 },
}
-- Tema pulau; sama dengan THEMES di source/island_model.py. Yang tidak ditulis memakai TEXTURES.
local THEMES = {
	T1_MossyHollow = { -- Hutan Berkabut: batu berlumut (Fortress), kulit kayu AO_CanopyTree, semuanya lebih gelap
		Rock = { 93553574792889, 94969937811970, 114637141570340, Color3.fromRGB(250, 255, 255) },
		RockDark = { 93553574792889, 94969937811970, 114637141570340, Color3.fromRGB(194, 204, 204) },
		Grass = { 96724590523996, 108198770368489, 102565049097012, Color3.fromRGB(204, 204, 184) },
		Sand = { 107473163571743, 85268349853635, 118798683037709, Color3.fromRGB(214, 209, 199) },
		Bark = { 99688564306332, 77187807015695, 85844579319027, Color3.fromRGB(158, 153, 148) },
	},
}
for material, maps in THEMES[PREFAB] or {} do
	TEXTURES[material] = maps
end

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
	part.Parent = model
end

-- Pohon tema gelap = AO_CanopyTree yang lebih tinggi & gelap; mesh & teksturnya sama, jadi tidak ada unggahan baru.
local templates = ServerStorage.Assets.Fortress.Decor
if not templates:FindFirstChild("AO_MistTree") then
	local STRETCH, TINT = Vector3.new(0.95, 1.13, 0.95), Color3.fromRGB(160, 172, 164)
	local tree = templates.AO_CanopyTree:Clone()
	tree.Name = "AO_MistTree"
	local base = tree:GetPivot()
	for _, part in tree:GetDescendants() do
		if part:IsA("MeshPart") then
			local offset = base:ToObjectSpace(part.CFrame)
			part.Size *= STRETCH
			part.CFrame = base * CFrame.new(offset.Position * STRETCH) * offset.Rotation
			local surface = part:FindFirstChildOfClass("SurfaceAppearance")
			if surface then
				surface.Color = TINT
			end
		end
	end
	tree.Parent = templates
end

local old = ServerStorage.Assets:FindFirstChild(model.Name)
if old then
	old:Destroy()
end
model.Parent = ServerStorage.Assets
kit:Destroy()
ChangeHistoryService:SetWaypoint(`Pasang {PREFAB}`)
