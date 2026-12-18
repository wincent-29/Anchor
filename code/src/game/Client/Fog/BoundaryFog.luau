--!strict
-- Kabut tipe 3: dinding berlapis di tepi layer terbuka yang menutupi semua layer terkunci. Dorongan fisiknya ada di
-- ShipSimulation (Server Authority), ini hanya visual. Dari jauh pekat; dari dekat menipis sedikit sehingga siluet
-- pulau di baliknya samar terlihat. Saat layer terbuka, dinding lama mundur & memudar sementara dinding baru muncul.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local HexGrid = require(ReplicatedStorage.GameShared.HexGrid)
local FogPart = require(script.Parent.FogPart)

local WorldConfig = Config.World
local FogConfig = WorldConfig.Fog
local WallConfig = FogConfig.Boundary

local SUNK = 12 -- bagian dinding di bawah permukaan laut (studs)

type Side = { Parts: { Part }, Bases: { CFrame }, Puffs: ParticleEmitter, Center: CFrame }
type Wall = { Folder: Folder, Sides: { Side }, Alpha: number, Target: number }

local BoundaryFog = {}

local root: Folder
local walls: { Wall } = {}

local function buildSide(folder: Folder, center: Vector3, neighbor: Vector3, radius: number): Side
	local outward = (neighbor - center).Unit
	local middle = (center + neighbor) / 2
	local position = Vector3.new(middle.X, WorldConfig.SeaLevel - SUNK, middle.Z)
	local base = CFrame.lookAt(position, position + outward)
	local parts: { Part } = {}
	local bases: { CFrame } = {}
	for index, layer in WallConfig.Layers do
		-- Sisi hex pointy-top sepanjang R; lapis luar sedikit lebih panjang agar sudutnya tertutup.
		local size = Vector3.new(radius + 4 + layer.Offset * 1.2, layer.Height, 1)
		parts[index] = FogPart.create("BoundaryFogWall", size, folder)
		bases[index] = base * CFrame.new(0, layer.Height / 2, -layer.Offset)
		parts[index].CFrame = bases[index]
	end
	-- Gumpalan mengambang rendah di dekat permukaan laut.
	local source =
		FogPart.create("BoundaryFogPuffs", Vector3.new(radius, WallConfig.PuffHeight, WallConfig.PuffDepth), folder)
	source.CFrame = CFrame.lookAt(
		Vector3.new(middle.X, WorldConfig.SeaLevel + WallConfig.PuffHeight / 2, middle.Z),
		Vector3.new(middle.X, WorldConfig.SeaLevel + WallConfig.PuffHeight / 2, middle.Z) + outward
	)
	return { Parts = parts, Bases = bases, Puffs = FogPart.addPuffs(source, WallConfig.PuffRate), Center = base }
end

function BoundaryFog.start(parent: Instance)
	root = Instance.new("Folder")
	root.Name = "BoundaryFog"
	root.Parent = parent
end

-- Pasang dinding di tepi `unlocked`; dinding sebelumnya memudar.
function BoundaryFog.setLayer(unlocked: number, layerCount: number, radius: number)
	for _, wall in walls do
		wall.Target = 0
	end
	local folder = Instance.new("Folder")
	folder.Name = `Layer{unlocked + 1}`
	local sides: { Side } = {}
	-- Cincin terluar yang terbuka; sel di luar peta juga ditutup kabut.
	for _, cell in HexGrid.ring(math.clamp(unlocked, 1, layerCount) - 1) do
		local center = HexGrid.toWorld(cell.Q, cell.R, radius)
		for _, n in HexGrid.neighbors(cell.Q, cell.R) do
			if HexGrid.layerOf(n.Q, n.R) > unlocked then
				table.insert(sides, buildSide(folder, center, HexGrid.toWorld(n.Q, n.R, radius), radius))
			end
		end
	end
	folder.Parent = root
	-- Dinding pertama langsung tampil; berikutnya muncul bersamaan dengan memudarnya yang lama.
	table.insert(walls, { Folder = folder, Sides = sides, Alpha = if #walls == 0 then 1 else 0, Target = 1 })
end

function BoundaryFog.step(dt: number, radius: number)
	local camera = Workspace.CurrentCamera
	if not camera then
		return
	end
	local eye = camera.CFrame.Position
	for index = #walls, 1, -1 do
		local wall = walls[index]
		local change = dt / FogConfig.TransitionSeconds
		wall.Alpha = math.clamp(wall.Alpha + (if wall.Target > wall.Alpha then change else -change), 0, 1)
		if wall.Target == 1 and wall.Alpha > 1 - change then
			wall.Alpha = 1
		elseif wall.Target == 0 and wall.Alpha <= 0 then
			wall.Folder:Destroy()
			table.remove(walls, index)
			continue
		end
		local recede = if wall.Target == 0 then (1 - wall.Alpha) * WallConfig.RecedeDistance else 0
		for _, side in wall.Sides do
			local point = side.Center:PointToObjectSpace(eye)
			local aside = math.max(math.abs(point.X) - radius / 2, 0)
			local distance = math.sqrt(aside * aside + point.Z * point.Z)
			local near = 1
				- math.clamp(
					(distance - WallConfig.NearDistance) / (WallConfig.FarDistance - WallConfig.NearDistance),
					0,
					1
				)
			local transparency = WallConfig.FarTransparency
				+ (WallConfig.NearTransparency - WallConfig.FarTransparency) * near
			-- +Z = sisi laut terbuka. FogCamera menahan kamera di sisi ini; dinding hanya larut bila pemain sendiri
			-- berada di baliknya (mis. terbang dengan panel developer).
			local passing =
				math.clamp(1 + math.max(point.Z, aside - WallConfig.PassDistance) / WallConfig.PassDistance, 0, 1)
			for layer, part in side.Parts do
				FogPart.fade(part, transparency, wall.Alpha * passing)
				if recede > 0 then
					part.CFrame = side.Bases[layer] * CFrame.new(0, 0, -recede)
				end
			end
			side.Puffs.Enabled = wall.Target == 1 and distance < WallConfig.PuffDistance
		end
	end
end

return BoundaryFog
