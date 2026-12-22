--!strict
-- Kabut tipe 2: kubah berlapis yang menyelimuti pulau di layer terbuka selama Beacon-nya belum menyala. Kubah
-- dan gumpalannya larut saat pemain mendekat, digantikan kabut udara FogController (InsideIsland), supaya kapal yang
-- bersandar tidak terpotong tepi kubah. Dari jauh tebal, dari dalam musuh & loot terlihat. Beacon menyala = terdorong keluar
-- bersama gelombang cahayanya (Client/Beacons).
-- Data dari Attribute Model pulau (Center, Size, Layer, Lit), jadi tetap benar saat pulaunya belum ter-streaming.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local FogPart = require(script.Parent.FogPart)

local WorldConfig = Config.World
local CLEAR_SECONDS = Config.Beacon.Burst.Delay + Config.Beacon.Wave.Seconds
local DomeConfig = WorldConfig.Fog.Island

type Dome = { Shells: { Part }, Puffs: ParticleEmitter, Center: Vector3, Radius: number, Alpha: number, Near: number }

local IslandFog = {}

local root: Folder
local domes: { [Model]: Dome } = {}

function IslandFog.start(parent: Instance)
	root = Instance.new("Folder")
	root.Name = "IslandFog"
	root.Parent = parent
end

-- Semua Model pulau (tanpa Fortress).
function IslandFog.islands(): { Model }
	local list: { Model } = {}
	local world = Workspace:FindFirstChild("World")
	local landmasses = world and world:FindFirstChild("Landmasses")
	if landmasses then
		for _, land in landmasses:GetChildren() do
			if land:IsA("Model") and land:GetAttribute("Center") and land:GetAttribute("Size") then
				table.insert(list, land)
			end
		end
	end
	return list
end

-- Jari-jari kubah terdalam: pulau + beting + jarak.
local function radiusOf(island: Model): number
	local size = island:GetAttribute("Size") :: Vector3
	return math.sqrt(size.X ^ 2 + size.Z ^ 2) / 2 + WorldConfig.ShoalWidth + DomeConfig.Margin
end

local function build(island: Model): Dome
	local radius = radiusOf(island)
	local center = island:GetAttribute("Center") :: Vector3
	local folder = Instance.new("Folder")
	folder.Name = island.Name
	local shells: { Part } = {}
	for index in DomeConfig.ShellScales do
		local shell = FogPart.create("IslandFogDome", Vector3.one, folder)
		local mesh = Instance.new("SpecialMesh")
		mesh.MeshType = Enum.MeshType.Sphere
		mesh.Parent = shell
		shells[index] = shell
	end
	-- Cincin gumpalan di kaki kubah.
	local source = FogPart.create("IslandFogPuffs", Vector3.new(radius * 2, DomeConfig.PuffHeight, radius * 2), folder)
	source.CFrame = CFrame.new(center + Vector3.new(0, DomeConfig.PuffHeight / 2, 0))
	local puffs = FogPart.addPuffs(source, DomeConfig.PuffRate)
	puffs.Shape = Enum.ParticleEmitterShape.Cylinder
	puffs.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	folder.Parent = root
	return { Shells = shells, Puffs = puffs, Center = center, Radius = radius, Alpha = 0, Near = -1 }
end

local function remove(island: Model)
	local dome = domes[island]
	if dome then
		local folder = dome.Shells[1].Parent
		if folder then
			folder:Destroy()
		end
		domes[island] = nil
	end
end

local function draw(dome: Dome)
	local scale = DomeConfig.ClearedScale + (1 - DomeConfig.ClearedScale) * dome.Alpha
	for index, shell in dome.Shells do
		local radius = dome.Radius * DomeConfig.ShellScales[index] * scale
		shell.Size = Vector3.new(radius * 2, radius * 2 * DomeConfig.HeightRatio, radius * 2)
		shell.CFrame = CFrame.new(dome.Center)
		FogPart.fade(shell, DomeConfig.Transparency, dome.Alpha * dome.Near)
	end
end

-- Jari-jari kubah terluar.
local function outerRadius(dome: Dome): number
	return dome.Radius * DomeConfig.ShellScales[#DomeConfig.ShellScales]
end

-- Tepi luar kabut pulau ini; gelombang Beacon berhenti di sana.
function IslandFog.reach(island: Model): number
	return radiusOf(island) * DomeConfig.ShellScales[#DomeConfig.ShellScales]
end

-- `viewer` = posisi karakter pemain.
function IslandFog.step(dt: number, unlocked: number, viewer: Vector3)
	for _, island in IslandFog.islands() do
		local covered = (island:GetAttribute("Layer") :: number) <= unlocked and island:GetAttribute("Lit") ~= true
		local dome = domes[island]
		if covered and not dome then
			dome = build(island)
			domes[island] = dome
		end
		if dome then
			local target = if covered then 1 else 0
			if dome.Alpha ~= target then
				local step = dt / (if covered then DomeConfig.AppearSeconds else CLEAR_SECONDS)
				dome.Alpha = if covered then math.min(dome.Alpha + step, 1) else math.max(dome.Alpha - step, 0)
				dome.Near = -1
			end
			local distance = ((dome.Center - viewer) * Vector3.new(1, 0, 1)).Magnitude
			local near = math.clamp((distance - outerRadius(dome)) / DomeConfig.ApproachDistance, 0, 1)
			if near ~= dome.Near then
				dome.Near = near
				draw(dome)
			end
			dome.Puffs.Enabled = covered and near > 0.3 and distance < dome.Radius + DomeConfig.PuffDistance
			if target == 0 and dome.Alpha <= 0 then
				remove(island)
			end
		end
	end
	for island in domes do
		if not island.Parent then
			remove(island)
		end
	end
end

-- Lingkaran kubah (dengan jarak aman kamera) yang tidak memuat `viewer`; dipakai FogCamera.
function IslandFog.domesOutside(viewer: Vector3): { { Center: Vector3, Radius: number } }
	local list = {}
	for island, dome in domes do
		if island:GetAttribute("Lit") ~= true then
			local distance = ((dome.Center - viewer) * Vector3.new(1, 0, 1)).Magnitude
			local outer = outerRadius(dome)
			if distance > outer then
				-- Pemain di sela jarak aman tetap punya kamera.
				table.insert(list, {
					Center = dome.Center,
					Radius = math.min(outer + WorldConfig.Fog.Camera.DomeMargin, distance - 0.01),
				})
			end
		end
	end
	return list
end

-- Seberapa pekat kubah pulau ini terlihat oleh pemain (0 = tidak ada atau sudah larut).
function IslandFog.visibility(island: Model): number
	local dome = domes[island]
	return if dome then dome.Alpha * math.max(dome.Near, 0) else 0
end

-- Pulau berkabut yang memuat titik ini.
function IslandFog.covers(position: Vector3): boolean
	for island, dome in domes do
		if island:GetAttribute("Lit") ~= true then
			if ((dome.Center - position) * Vector3.new(1, 0, 1)).Magnitude <= outerRadius(dome) then
				return true
			end
		end
	end
	return false
end

return IslandFog
