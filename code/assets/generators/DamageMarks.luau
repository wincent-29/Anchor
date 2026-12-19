-- Perakit tanda kerusakan (GM-15). Dijalankan di mode Edit pada Main Game, sesudah aset "DamageMarks" (110451756085099)
-- dimasukkan ke Workspace. Bukan skrip game. Hasil: ServerStorage.Assets.DamageMarks.<L1..L5> (Model, PrimaryPart
-- "Root" di titik asal; anak Dark & Edge). +X = keluar dari permukaan, Y = atas. Pemakai: Server/World/DamageMark.

local ChangeHistoryService = game:GetService("ChangeHistoryService")
local ServerStorage = game:GetService("ServerStorage")

local FLIP = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat
local EDGE_COLOR = Color3.fromRGB(255, 246, 228)
local EDGE_TRANSPARENCY = 0.58 -- bibir pucat tembus pandang, jadi warnanya ikut bahan di bawahnya

-- Pusat mesh dari titik asalnya (keluaran source/damage_mark.py -- export).
local CENTERS = {
	Vector3.new(0.05, 0.1839, 0.3648),
	Vector3.new(0.05, 0.1888, 0.2927),
	Vector3.new(0.05, 0.1785, 0.1822),
	Vector3.new(0.05, 0.1689, 0.1752),
	Vector3.new(0.05, 0.1932, 0.1677),
}

local kit = assert(workspace:FindFirstChild("DamageMarks"), "Masukkan aset DamageMarks ke Workspace dulu")
local assets = ServerStorage.Assets
local old = assets:FindFirstChild("DamageMarks")
if old then
	old:Destroy()
end
local folder = Instance.new("Folder")
folder.Name = "DamageMarks"
for level, center in CENTERS do
	local model = Instance.new("Model")
	model.Name = `L{level}`
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = Vector3.one * 0.1
	root.Transparency = 1
	root.Anchored = true
	root.CFrame = CFrame.identity
	root.Parent = model
	model.PrimaryPart = root
	for _, name in { "Dark", "Edge" } do
		local part = kit:FindFirstChild(`Mark{level}_{name}`, true):Clone() :: MeshPart
		part.Name = name
		part.CFrame = CFrame.new(center) * FLIP
		part.Anchored = true
		part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
		part.CollisionFidelity = Enum.CollisionFidelity.Box
		part.CastShadow = false
		part.Material = Enum.Material.Sand -- tidak memantulkan langit (bahan licin membuat lubang kebiruan)
		local surface = part:FindFirstChildOfClass("SurfaceAppearance")
		if name == "Edge" then
			if surface then
				surface:Destroy()
			end
			part.TextureID = ""
			part.Color = EDGE_COLOR
			part.Transparency = EDGE_TRANSPARENCY
		elseif surface then
			surface.MetalnessMap = "" -- importir mengisinya putih
		end
		part.Parent = model
	end
	model.Parent = folder
end
folder.Parent = assets
kit:Destroy()
ChangeHistoryService:SetWaypoint("Build DamageMarks")
