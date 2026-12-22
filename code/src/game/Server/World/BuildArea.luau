--!strict
-- Area terbuka Fortress yang dibeli (Barracks, Workshop). Isinya bertambah: level 2 menampilkan L1 + L2.
-- Model final: ServerStorage.Assets.FortAreas.<Build>.<L1|L2|L3>, titik asal = titik bangun. Belum ada = lantai polos.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local AssetStore = require(ReplicatedStorage.Shared.Utils.AssetStore)

local BuildArea = {}

local function plainFloor(size: Vector3, color: Color3): Model
	local model = Instance.new("Model")
	local floor = Instance.new("Part")
	floor.Name = "Floor"
	floor.Anchored = true
	floor.Size = size
	floor.Color = color
	floor.Material = Enum.Material.SmoothPlastic
	floor.PivotOffset = CFrame.new(0, -size.Y / 2, 0)
	floor.Parent = model
	model.PrimaryPart = floor
	return model
end

-- `name` = kunci Builds; `base` = titik bangun di permukaan lantai.
function BuildArea.create(name: string, level: number, base: CFrame, size: Vector3, color: Color3): Model
	local area = Instance.new("Model")
	area.Name = name
	for index = 1, level do
		local asset = AssetStore.find("FortAreas", name, `L{index}`)
		local piece = if asset then asset:Clone() elseif index == 1 then plainFloor(size, color) else nil
		if piece then
			piece.Name = `L{index}`
			piece:PivotTo(base)
			piece.Parent = area
		end
	end
	return area
end

return BuildArea
