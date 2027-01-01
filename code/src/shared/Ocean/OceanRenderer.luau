--!strict
-- Renderer laut di klien, dipakai Lobby & Main Game:
--   * 2x2 ubin Skinned Mesh `ReplicatedStorage.Assets.OceanPatch` dengan ombak Gerstner (WaveMath).
--   * Cincin ubin datar bertekstur, lalu bidang horizon tanpa pola.
--   * Bidang laut dalam yang gelap bila permukaannya tembus pandang (kesan kedalaman).
--   * Tint bawah air saat kamera menyelam.
--
-- Laut mengikuti pemain tanpa tekstur terlihat bergeser karena:
--   * Ubin hanya melompat kelipatan TextureRepeat, jadi pola tekstur jatuh tepat di tempat yang sama.
--     Aliran riak = geseran halus kisi ubin; tinggi ombak tetap dihitung dari posisi dunia.
--   * Peredaman tepi ombak dihitung dari posisi pemain (kontinu), bukan dari posisi ubin yang melompat.

local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(script.Parent.Parent.Config)
local WaveMath = require(script.Parent.WaveMath)

local OceanConfig = Config.Waves.Ocean
local SeaLevel = Config.World.SeaLevel

local TEMPLATE_TIMEOUT = 15
local DEEP_THICKNESS = 1
local DRY_BELOW = Config.Waves.DryBelow
local UNDERWATER_MARGIN = 0.35
local MAX_PART_SIZE = 2048 -- batas ukuran Part Roblox

type BoneEntry = {
	Bone: Bone,
	LocalX: number,
	LocalZ: number,
	InvRot: CFrame,
	Resting: boolean,
}

type WaveTile = {
	Mesh: MeshPart,
	OffsetX: number,
	OffsetZ: number,
	Bones: { BoneEntry },
}

type Follower = {
	Part: BasePart,
	Offset: Vector3,
}

local OceanRenderer = {}

local started = false
local surfaceTransparency = OceanConfig.SurfaceTransparency
local surfaceColor = OceanConfig.SurfaceColor
local waveTiles: { WaveTile } = {}
local followers: { Follower } = {}
local parts: { BasePart } = {}
local cframes: { CFrame } = {}
local underwaterEffect: ColorCorrectionEffect? = nil
local underwater = false
local nearTransparency: number? = nil
local hidden = false
local behindGlass = false
local lastBaseX = math.huge
local lastBaseZ = math.huge

-- ===== Bangun visual =====

local function multiplyColor(a: Color3, b: Color3): Color3
	return Color3.new(a.R * b.R, a.G * b.G, a.B * b.B)
end

local function addFollower(part: BasePart, offset: Vector3)
	table.insert(followers, { Part = part, Offset = offset })
	table.insert(parts, part)
	table.insert(cframes, CFrame.new(offset))
end

local function prepare(part: BasePart)
	part.Anchored = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.CastShadow = false
end

local function cloneSurface(template: MeshPart, name: string): MeshPart
	local mesh = template:Clone()
	mesh.Name = name
	prepare(mesh)
	mesh.DoubleSided = true
	mesh.Transparency = surfaceTransparency
	mesh.Reflectance = OceanConfig.SurfaceReflectance
	mesh.CFrame = CFrame.new(0, SeaLevel, 0)
	local surface = mesh:FindFirstChildOfClass("SurfaceAppearance")
	if surface then
		surface.Color = surfaceColor
	end
	return mesh
end

local function removeBones(mesh: MeshPart)
	for _, child in mesh:GetChildren() do
		if child:IsA("Bone") then
			child:Destroy()
		end
	end
end

local function collectBones(mesh: MeshPart): { BoneEntry }
	local bones: { BoneEntry } = {}
	for _, desc in mesh:GetDescendants() do
		if desc:IsA("Bone") then
			local rest = mesh.CFrame:PointToObjectSpace(desc.WorldPosition)
			table.insert(bones, {
				Bone = desc,
				LocalX = rest.X,
				LocalZ = rest.Z,
				InvRot = desc.WorldCFrame.Rotation:Inverse(),
				Resting = false,
			})
		end
	end
	return bones
end

local function buildTiles(template: MeshPart, folder: Folder): number
	local patch = OceanConfig.PatchSize
	local rings = OceanConfig.StaticRings
	local perSide = OceanConfig.TilesPerSide + rings * 2
	local half = perSide * patch / 2
	for iz = 1, perSide do
		for ix = 1, perSide do
			local offsetX = -half + (ix - 0.5) * patch
			local offsetZ = -half + (iz - 0.5) * patch
			local isWave = ix > rings and ix <= perSide - rings and iz > rings and iz <= perSide - rings
			local mesh = cloneSurface(template, if isWave then "WaveTile" else "FlatTile")
			if isWave then
				table.insert(
					waveTiles,
					{ Mesh = mesh, OffsetX = offsetX, OffsetZ = offsetZ, Bones = collectBones(mesh) }
				)
			else
				removeBones(mesh)
			end
			mesh.Parent = folder
			addFollower(mesh, Vector3.new(offsetX, SeaLevel, offsetZ))
		end
	end
	return half
end

-- Dari jarak ini riak sudah rata oleh mipmap, jadi horizon dibuat tanpa pola (tak ada yang bisa terlihat bergeser).
local function buildHorizon(template: MeshPart, folder: Folder, innerHalf: number)
	local depth = OceanConfig.HorizonSize / 2 - innerHalf
	if depth <= 0 then
		return
	end
	local center = innerHalf + depth / 2
	for iz = -1, 1 do
		for ix = -1, 1 do
			if ix ~= 0 or iz ~= 0 then
				local mesh = cloneSurface(template, "Horizon")
				removeBones(mesh)
				local surface = mesh:FindFirstChildOfClass("SurfaceAppearance")
				if surface then
					surface:Destroy()
				end
				mesh.Material = Enum.Material.SmoothPlastic
				mesh.Color = multiplyColor(surfaceColor, OceanConfig.AverageTint)
				mesh.Size = Vector3.new(
					if ix == 0 then innerHalf * 2 else depth,
					mesh.Size.Y,
					if iz == 0 then innerHalf * 2 else depth
				)
				mesh.Parent = folder
				addFollower(mesh, Vector3.new(ix * center, SeaLevel, iz * center))
			end
		end
	end
end

local function buildDeep(folder: Folder)
	local size = math.min(OceanConfig.HorizonSize / 2, MAX_PART_SIZE)
	for iz = -1, 1, 2 do
		for ix = -1, 1, 2 do
			local part = Instance.new("Part")
			part.Name = "Deep"
			prepare(part)
			part.Material = Enum.Material.SmoothPlastic
			part.Color = OceanConfig.DeepColor
			part.Size = Vector3.new(size, DEEP_THICKNESS, size)
			part.Parent = folder
			addFollower(part, Vector3.new(ix * size / 2, SeaLevel + OceanConfig.DeepOffset, iz * size / 2))
		end
	end
end

local function buildUnderwaterEffect()
	local effect = Instance.new("ColorCorrectionEffect")
	effect.Name = "UnderwaterCorrection"
	effect.TintColor = OceanConfig.UnderwaterTint
	effect.Contrast = 0.05
	effect.Saturation = -0.05
	effect.Enabled = false
	effect.Parent = Lighting
	underwaterEffect = effect
end

local function build(): boolean
	local assets = ReplicatedStorage:WaitForChild("Assets", TEMPLATE_TIMEOUT)
	local model = assets and assets:WaitForChild("OceanPatch", TEMPLATE_TIMEOUT)
	local template = model and model:FindFirstChildWhichIsA("MeshPart", true)
	if not template then
		warn("[Ocean] MeshPart di ReplicatedStorage.Assets.OceanPatch tidak ditemukan")
		return false
	end
	local folder = Instance.new("Folder")
	folder.Name = "OceanVisuals"
	local innerHalf = buildTiles(template, folder)
	buildHorizon(template, folder, innerHalf)
	if surfaceTransparency > 0 then
		buildDeep(folder)
	end
	folder.Parent = Workspace
	buildUnderwaterEffect()
	return true
end

-- ===== Loop RenderStepped =====

local function focusPosition(): Vector3
	local character = Players.LocalPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		return root.Position
	end
	local camera = Workspace.CurrentCamera
	return if camera then camera.CFrame.Position else Vector3.zero
end

-- Titik kisi terdekat ke pemain; kisinya sendiri mengalir pelan mengikuti arus.
local function latticePoint(focus: number, velocity: number, now: number): number
	local spacing = OceanConfig.TextureRepeat
	local drift = (velocity * now) % spacing
	return math.round((focus - drift) / spacing) * spacing + drift
end

local function moveParts(baseX: number, baseZ: number)
	if baseX == lastBaseX and baseZ == lastBaseZ then
		return
	end
	lastBaseX, lastBaseZ = baseX, baseZ
	local base = Vector3.new(baseX, 0, baseZ)
	for i, follower in followers do
		cframes[i] = CFrame.new(base + follower.Offset)
	end
	Workspace:BulkMoveTo(parts, cframes, Enum.BulkMoveMode.FireCFrameChanged)
end

local function stepWaves(focus: Vector3, baseX: number, baseZ: number, now: number, intensity: number)
	-- Ubin bisa meleset maks. setengah TextureRepeat dari pemain; ombak harus sudah 0 sebelum tepi terdekat.
	local halfSpan = OceanConfig.TilesPerSide * OceanConfig.PatchSize / 2
	local fadeEnd = halfSpan - OceanConfig.TextureRepeat / 2
	local fadeStart = fadeEnd * OceanConfig.FadeStartRatio
	local fadeSpan = math.max(fadeEnd - fadeStart, 1)

	for _, tile in waveTiles do
		local tileX = baseX + tile.OffsetX
		local tileZ = baseZ + tile.OffsetZ
		for _, entry in tile.Bones do
			local x = tileX + entry.LocalX
			local z = tileZ + entry.LocalZ
			local distance = math.max(math.abs(x - focus.X), math.abs(z - focus.Z))
			if distance >= fadeEnd then
				if not entry.Resting then
					entry.Resting = true
					entry.Bone.Transform = CFrame.identity
				end
				continue
			end
			entry.Resting = false
			local fade = 1
			if distance > fadeStart then
				local u = (fadeEnd - distance) / fadeSpan
				fade = u * u * (3 - 2 * u)
			end
			local dx, dy, dz = WaveMath.getDisplacement(x, z, now, intensity)
			entry.Bone.Transform =
				CFrame.new(entry.InvRot:VectorToWorldSpace(Vector3.new(dx * fade, dy * fade, dz * fade)))
		end
	end
end

local function step()
	local now = time()
	local intensity = WaveMath.getIntensity()
	local focus = focusPosition()
	local velocity = OceanConfig.CurrentVelocity
	local baseX = latticePoint(focus.X, velocity.X, now)
	local baseZ = latticePoint(focus.Z, velocity.Y, now)
	moveParts(baseX, baseZ)
	stepWaves(focus, baseX, baseZ, now, intensity)

	local camera = Workspace.CurrentCamera
	if underwaterEffect and camera then
		local position = camera.CFrame.Position
		local waterY = WaveMath.getHeight(position.X, position.Z, now, intensity)
		underwater = not hidden and position.Y < waterY - UNDERWATER_MARGIN and position.Y > DRY_BELOW
		underwaterEffect.Enabled = underwater
	end
end

-- Kamera sedang di bawah permukaan ombak.
function OceanRenderer.isUnderwater(): boolean
	return underwater
end

local function applyNearTransparency()
	local transparency = if hidden then 1 else nearTransparency or surfaceTransparency
	if behindGlass then
		transparency = math.max(transparency, OceanConfig.BehindGlassTransparency)
	end
	for _, tile in waveTiles do
		tile.Mesh.Transparency = transparency
	end
end

-- Kejernihan ubin ombak di sekitar pemain saja; ubin jauh tetap solid supaya tidak merusak urutan gambar kabut.
function OceanRenderer.setNearTransparency(transparency: number)
	nearTransparency = transparency -- dipakai juga bila lautnya baru selesai dibangun nanti
	applyNearTransparency()
end

-- true = kamera di ruang kering di bawah garis air (palka kapal): ombak sekitar tidak digambar & tanpa tint bawah air.
function OceanRenderer.setHidden(value: boolean)
	if hidden ~= value then
		hidden = value
		applyNearTransparency()
	end
end

-- true = ada Part Glass (mulut tangga dek bawah) di pandangan. Kaca hanya menghapus benda tembus pandang di belakangnya, jadi
-- ombak sekitar dibuat tembus pandang sedikit sekali; tanpa ini laut lepas (solid) tetap terlihat di lubang tangga.
function OceanRenderer.setBehindGlass(value: boolean)
	if behindGlass ~= value then
		behindGlass = value
		applyNearTransparency()
	end
end

-- Panggil sekali dari controller klien tiap place. Mengembalikan false bila template tidak ada.
function OceanRenderer.start(transparency: number?, color: Color3?): boolean
	if started then
		return true
	end
	surfaceTransparency = transparency or OceanConfig.SurfaceTransparency
	surfaceColor = color or OceanConfig.SurfaceColor
	if not build() then
		return false
	end
	started = true
	applyNearTransparency()
	RunService.RenderStepped:Connect(step)
	return true
end

return OceanRenderer
