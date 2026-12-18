--!strict
-- ShipPreviewService: menyalin kapal dari ServerStorage.Assets.Ships ke ReplicatedStorage.<Shop.Preview.FolderName>
-- agar klien bisa menampilkannya di panggung Shop & kartu ViewportFrame. Salinan hanya berisi tampilan
-- (collider, penanda letak, dan skrip dibuang), jadi selalu sama dengan model kapal yang dipakai di game.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local PreviewConfig = Config.Shop.Preview

local ShipPreviewService = {}

local function strip(model: Model)
	for _, name in PreviewConfig.StripNames do
		for _, object in model:GetDescendants() do
			if object.Name == name and object.Parent then
				object:Destroy()
			end
		end
	end
	for _, object in model:GetDescendants() do
		if object:IsA("BaseScript") or object:IsA("ModuleScript") then
			object:Destroy()
		elseif object:IsA("BasePart") then
			if PreviewConfig.StripInvisibleParts and object.Transparency >= 1 and object ~= model.PrimaryPart then
				object:Destroy()
			else
				object.Anchored = true
				object.CanCollide = false
				object.CanQuery = false
				object.CanTouch = false
			end
		end
	end
end

function ShipPreviewService:Init()
	local folder = Instance.new("Folder")
	folder.Name = PreviewConfig.FolderName

	local assets = ServerStorage:FindFirstChild("Assets")
	local ships = assets and assets:FindFirstChild("Ships")
	if ships then
		for _, ship in ships:GetChildren() do
			if ship:IsA("Model") then
				local copy = ship:Clone()
				strip(copy)
				copy.Parent = folder
			end
		end
	else
		warn("[ShipPreview] ServerStorage.Assets.Ships tidak ditemukan")
	end

	folder.Parent = ReplicatedStorage
end

return ShipPreviewService
