--!strict
-- Perakit model tool: hasil insert_asset (mesh) -> ServerStorage.Assets.Tools.<Tool>, sesuai kontrak ToolFactory.
-- Jalankan di Studio mode Edit: require(modul).build(container, spec). Isi `spec` disalin dari
-- assets/models/<Tool>.tool.json. Impor menggeser titik asal dan memutar mesh 180 derajat, jadi tiap mesh
-- diletakkan memakai pusatnya di manifest (ruang Handle: -Z = ujung).

local ServerStorage = game:GetService("ServerStorage")

export type Spec = {
	Name: string,
	Blade: { Size: Vector3, Position: Vector3 }?, -- Part tak terlihat tempat jejak; sumbu panjang = Z
	Attachments: { [string]: Vector3 }?,
	Metal: { [string]: boolean }?, -- nama mesh yang tetap memakai MetalnessMap
	Bore: { Position: Vector3, Length: number, Radius: number }?, -- sumbat hitam di lubang laras (dinding dalam mesh tidak digambar)
	Pair: boolean?, -- gandakan ke tangan kiri (Model "OffHand")
	Centers: { [string]: Vector3 }, -- pusat kotak tiap mesh di ruang Handle
}

local Tools = {}

local function ghost(name: string, size: Vector3, position: Vector3): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.CFrame = CFrame.new(position)
	part.Transparency = 1
	part.CanCollide, part.CanQuery, part.CanTouch, part.Massless = false, false, false, true
	part.CastShadow = false
	return part
end

local function assemble(source: Instance, spec: Spec, handleName: string): Model
	local model = Instance.new("Model")
	local handle = ghost(handleName, Vector3.new(0.3, 0.3, 0.3), Vector3.zero)
	handle.Parent = model
	model.PrimaryPart = handle
	local function attach(part: BasePart)
		local weld = Instance.new("WeldConstraint")
		weld.Part0, weld.Part1 = handle, part
		weld.Parent = part
		part.Parent = model
	end
	for _, item in source:GetDescendants() do
		if item:IsA("MeshPart") then
			local mesh = item:Clone()
			mesh.Anchored = false
			mesh.CanCollide, mesh.CanQuery, mesh.CanTouch, mesh.Massless = false, false, false, true
			mesh.CFrame = CFrame.new(spec.Centers[mesh.Name]) * CFrame.Angles(0, math.pi, 0)
			local surface = mesh:FindFirstChildOfClass("SurfaceAppearance")
			if surface and not (spec.Metal and spec.Metal[mesh.Name]) then
				surface.MetalnessMap = ""
			end
			if mesh.Name == "Blade" then
				mesh.Name = "BladeMesh" -- nama "Blade" milik Part tempat jejak
			end
			attach(mesh)
		end
	end
	if spec.Blade then
		attach(ghost("Blade", spec.Blade.Size, spec.Blade.Position))
	end
	if spec.Bore then
		local bore =
			ghost("Bore", Vector3.new(spec.Bore.Length, spec.Bore.Radius * 2, spec.Bore.Radius * 2), spec.Bore.Position)
		bore.Shape = Enum.PartType.Cylinder
		bore.CFrame *= CFrame.Angles(0, math.pi / 2, 0)
		bore.Transparency = 0
		bore.Color = Color3.fromRGB(12, 11, 11)
		bore.Material = Enum.Material.SmoothPlastic
		attach(bore)
	end
	for name, position in spec.Attachments or {} do
		local attachment = Instance.new("Attachment")
		attachment.Name = name
		attachment.Position = position
		attachment.Parent = handle
	end
	return model
end

function Tools.build(source: Instance, spec: Spec): Model
	local model = assemble(source, spec, "Handle")
	model.Name = spec.Name
	if spec.Pair then
		local off = assemble(source, spec, "OffHandle")
		off.Name = "OffHand"
		off.Parent = model
	end
	local assets = ServerStorage:FindFirstChild("Assets") :: Instance
	local folder = assets:FindFirstChild("Tools")
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = "Tools"
		folder.Parent = assets
	end
	local old = (folder :: Instance):FindFirstChild(spec.Name)
	if old then
		old:Destroy()
	end
	model.Parent = folder
	return model
end

return Tools
