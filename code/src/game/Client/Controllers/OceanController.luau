--!strict
-- Renderer lautan semi-stylized di klien (Place 2):
--   * 2x2 ubin Skinned Mesh `ReplicatedStorage.Assets.OceanPatch` (560x560 stud ombak 3D Gerstner)
--     yang ikut menggeser (snap per CellSize) mengikuti pemain/kapal.
--   * 4 bidang horizon datar di sekelilingnya tanpa tumpang tindih (nol Z-fighting) + peredaman tepi halus.
--   * VFX busa haluan & jejak buritan (ParticleEmitter native ringan untuk mobile).
--   * Tint bawah air halus saat kamera menyelam di bawah permukaan ombak.

local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local ShipSimulation = require(ReplicatedStorage.GameShared.ShipSimulation)
local WaveMath = require(ReplicatedStorage.GameShared.WaveMath)

local OceanConfig = Config.Waves.Ocean
local SeaLevel = Config.World.SeaLevel
local localPlayer = Players.LocalPlayer

type BoneEntry = {
	Bone: Bone,
	LocalX: number,
	LocalZ: number,
	HasRotation: boolean,
	InvRot: CFrame,
}

type TileEntry = {
	Mesh: MeshPart,
	OffsetX: number,
	OffsetZ: number,
	Bones: { BoneEntry },
}

type HorizonPart = {
	Part: Part,
	OffsetX: number,
	OffsetZ: number,
}

type WakeEntry = {
	Hull: BasePart,
	BowEmitter: ParticleEmitter,
	SternEmitter: ParticleEmitter,
}

local OceanController = {}

local tiles: { TileEntry } = {}
local horizonParts: { HorizonPart } = {}
local wakes: { [Model]: WakeEntry } = {}
local underwaterEffect: ColorCorrectionEffect? = nil
local lastAnchorX = math.huge
local lastAnchorZ = math.huge

-- ===== Bangun ubin Skinned Mesh & horizon =====

local function isNearIdentity(rot: CFrame): boolean
	local _, _, _, r00, _, _, _, r11, _, _, _, r22 = rot:GetComponents()
	return r00 > 0.999 and r11 > 0.999 and r22 > 0.999
end

local function buildOceanVisuals(): boolean
	local assets = ReplicatedStorage:WaitForChild("Assets", 15)
	local template = assets and assets:WaitForChild("OceanPatch", 15)
	if not template then
		warn("[Ocean] Template ReplicatedStorage.Assets.OceanPatch tidak ditemukan")
		return false
	end
	local templateMesh = template:FindFirstChildWhichIsA("MeshPart", true)
	if not templateMesh then
		warn("[Ocean] MeshPart tidak ditemukan di dalam OceanPatch")
		return false
	end
	local colorMapId = OceanConfig.HorizonTextureId

	local folder = Instance.new("Folder")
	folder.Name = "OceanVisuals"
	folder.Parent = Workspace

	local patchSize = OceanConfig.PatchSize
	local tilesPerSide = OceanConfig.TilesPerSide
	local halfSpan = (tilesPerSide * patchSize) * 0.5

	for iz = 0, tilesPerSide - 1 do
		for ix = 0, tilesPerSide - 1 do
			local clone = template:Clone()
			clone.Name = `OceanTile_{ix}_{iz}`
			local mesh = clone:FindFirstChildWhichIsA("MeshPart", true) :: MeshPart
			mesh.Anchored = true
			mesh.CanCollide = false
			mesh.CanTouch = false
			mesh.CanQuery = false
			mesh.CastShadow = false
			mesh.DoubleSided = true
			mesh.CFrame = CFrame.new(0, SeaLevel, 0)
			clone.Parent = folder

			local bones: { BoneEntry } = {}
			for _, desc in mesh:GetDescendants() do
				if desc:IsA("Bone") then
					local restLocal = mesh.CFrame:PointToObjectSpace(desc.WorldPosition)
					local rot = desc.WorldCFrame.Rotation
					local rotated = not isNearIdentity(rot)
					table.insert(bones, {
						Bone = desc,
						LocalX = restLocal.X,
						LocalZ = restLocal.Z,
						HasRotation = rotated,
						InvRot = if rotated then rot:Inverse() else CFrame.identity,
					})
				end
			end

			table.insert(tiles, {
				Mesh = mesh,
				OffsetX = -halfSpan + (ix + 0.5) * patchSize,
				OffsetZ = -halfSpan + (iz + 0.5) * patchSize,
				Bones = bones,
			})
		end
	end

	-- 4 bidang horizon di luar kotak animasi (Utara, Selatan, Barat, Timur) agar tidak tumpang tindih.
	local outerHalf = OceanConfig.HorizonSize * 0.5
	local stripDepth = math.max(outerHalf - halfSpan, 100)
	local innerWidth = halfSpan * 2
	local fullWidth = outerHalf * 2

	local specs = {
		{
			Name = "HorizonNorth",
			Size = Vector3.new(fullWidth, 0.2, stripDepth),
			OX = 0,
			OZ = -(halfSpan + stripDepth * 0.5),
		},
		{
			Name = "HorizonSouth",
			Size = Vector3.new(fullWidth, 0.2, stripDepth),
			OX = 0,
			OZ = halfSpan + stripDepth * 0.5,
		},
		{
			Name = "HorizonWest",
			Size = Vector3.new(stripDepth, 0.2, innerWidth),
			OX = -(halfSpan + stripDepth * 0.5),
			OZ = 0,
		},
		{
			Name = "HorizonEast",
			Size = Vector3.new(stripDepth, 0.2, innerWidth),
			OX = halfSpan + stripDepth * 0.5,
			OZ = 0,
		},
	}
	for _, spec in specs do
		local part = Instance.new("Part")
		part.Name = spec.Name
		part.Anchored = true
		part.CanCollide = false
		part.CanTouch = false
		part.CanQuery = false
		part.CastShadow = false
		part.Material = Enum.Material.SmoothPlastic
		part.Color = OceanConfig.HorizonColor
		part.Reflectance = 0.04
		part.Size = spec.Size
		part.TopSurface = Enum.SurfaceType.Smooth
		part.BottomSurface = Enum.SurfaceType.Smooth
		if colorMapId ~= "" then
			local tex = Instance.new("Texture")
			tex.Name = "WaterTexture"
			tex.Face = Enum.NormalId.Top
			tex.Texture = colorMapId
			tex.StudsPerTileU = OceanConfig.HorizonTextureTile
			tex.StudsPerTileV = OceanConfig.HorizonTextureTile
			tex.Transparency = OceanConfig.HorizonTextureTransparency
			tex.Parent = part
		end
		part.Parent = folder
		table.insert(horizonParts, { Part = part, OffsetX = spec.OX, OffsetZ = spec.OZ })
	end

	-- Efek tint bawah air (hanya aktif saat kamera di bawah permukaan ombak).
	local cc = Instance.new("ColorCorrectionEffect")
	cc.Name = "UnderwaterCorrection"
	cc.TintColor = OceanConfig.UnderwaterTint
	cc.Contrast = 0.05
	cc.Saturation = -0.05
	cc.Enabled = false
	cc.Parent = Lighting
	underwaterEffect = cc

	return true
end

-- ===== VFX Busa Haluan & Jejak Kapal (native ParticleEmitter ringan) =====

local function createFoamEmitter(parent: Instance, isBow: boolean): ParticleEmitter
	local emitter = Instance.new("ParticleEmitter")
	emitter.Name = if isBow then "BowFoam" else "SternWake"
	emitter.Color = ColorSequence.new(Color3.fromRGB(235, 250, 255))
	emitter.LightEmission = 0.15
	emitter.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.45),
		NumberSequenceKeypoint.new(0.25, 0.2),
		NumberSequenceKeypoint.new(1, 1),
	})
	emitter.Size = if isBow
		then NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.2), NumberSequenceKeypoint.new(1, 4.2) })
		else NumberSequence.new({ NumberSequenceKeypoint.new(0, 2.2), NumberSequenceKeypoint.new(1, 7.0) })
	emitter.Lifetime = if isBow then NumberRange.new(0.5, 0.9) else NumberRange.new(1.0, 1.8)
	emitter.Speed = if isBow then NumberRange.new(4, 9) else NumberRange.new(1, 3)
	emitter.SpreadAngle = if isBow then Vector2.new(65, 35) else Vector2.new(35, 10)
	emitter.EmissionDirection = if isBow then Enum.NormalId.Top else Enum.NormalId.Back
	emitter.Drag = 2.5
	emitter.Rate = 0
	emitter.LockedToPart = false
	emitter.Parent = parent
	return emitter
end

local function attachWake(model: Instance)
	if not model:IsA("Model") or wakes[model] then
		return
	end
	local hull = model.PrimaryPart or model:WaitForChild("Hull", 10)
	if not hull or not hull:IsA("BasePart") then
		return
	end
	local bow = hull:FindFirstChild("BowProbe") or hull:WaitForChild("BowProbe", 5)
	if not bow then
		return
	end
	local stern = Instance.new("Attachment")
	stern.Name = "ClientSternWake"
	stern.Position = Vector3.new(0, -1, hull.Size.Z * 0.48)
	stern.Parent = hull

	wakes[model] = {
		Hull = hull,
		BowEmitter = createFoamEmitter(bow, true),
		SternEmitter = createFoamEmitter(stern, false),
	}
end

local function detachWake(model: Instance)
	local entry = wakes[model :: Model]
	if not entry then
		return
	end
	entry.BowEmitter:Destroy()
	local sternParent = entry.SternEmitter.Parent
	entry.SternEmitter:Destroy()
	if sternParent and sternParent.Name == "ClientSternWake" then
		sternParent:Destroy()
	end
	wakes[model :: Model] = nil
end

-- ===== Loop RenderStepped =====

local function focusPosition(): Vector3
	local character = localPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		return root.Position
	end
	local camera = Workspace.CurrentCamera
	return if camera then camera.CFrame.Position else Vector3.zero
end

local function stepOcean()
	local focus = focusPosition()
	local cell = OceanConfig.CellSize
	local anchorX = math.round(focus.X / cell) * cell
	local anchorZ = math.round(focus.Z / cell) * cell

	if anchorX ~= lastAnchorX or anchorZ ~= lastAnchorZ then
		lastAnchorX = anchorX
		lastAnchorZ = anchorZ
		for _, tile in tiles do
			tile.Mesh.CFrame = CFrame.new(anchorX + tile.OffsetX, SeaLevel, anchorZ + tile.OffsetZ)
		end
		for _, hPart in horizonParts do
			hPart.Part.CFrame = CFrame.new(anchorX + hPart.OffsetX, SeaLevel - 0.1, anchorZ + hPart.OffsetZ)
		end
	end

	local now = time()
	local intensity = WaveMath.getIntensity()
	local halfSpan = (OceanConfig.TilesPerSide * OceanConfig.PatchSize) * 0.5
	local fadeStart = halfSpan * OceanConfig.FadeStartRatio
	local fadeSpan = math.max(halfSpan - fadeStart, 1)

	for _, tile in tiles do
		local tileX = anchorX + tile.OffsetX
		local tileZ = anchorZ + tile.OffsetZ
		local bones = tile.Bones
		for i = 1, #bones do
			local b = bones[i]
			local wx = tileX + b.LocalX
			local wz = tileZ + b.LocalZ
			-- Peredaman tepi berbentuk persegi agar semua vertex perbatasan tepat di Y = SeaLevel (nol celah).
			local edgeDist = math.max(math.abs(wx - anchorX), math.abs(wz - anchorZ))
			local fade = 1
			if edgeDist >= halfSpan then
				fade = 0
			elseif edgeDist > fadeStart then
				local u = (halfSpan - edgeDist) / fadeSpan
				fade = u * u * (3 - 2 * u)
			end
			if fade <= 0 then
				b.Bone.Transform = CFrame.identity
			else
				local dx, dy, dz = WaveMath.getDisplacement(wx, wz, now, intensity)
				dx *= fade
				dy *= fade
				dz *= fade
				if b.HasRotation then
					b.Bone.Transform = CFrame.new(b.InvRot:VectorToWorldSpace(Vector3.new(dx, dy, dz)))
				else
					b.Bone.Transform = CFrame.new(dx, dy, dz)
				end
			end
		end
	end

	-- Perbarui VFX busa haluan/buritan kapal sesuai kecepatan.
	for model, wake in wakes do
		if model.Parent and wake.Hull.Parent then
			local speed = (wake.Hull:GetAttribute("Speed") or 0) :: number
			if speed > 1.5 then
				local ratio = math.clamp(speed / 30, 0, 1)
				wake.BowEmitter.Rate = 6 + ratio * 22
				wake.SternEmitter.Rate = 5 + ratio * 18
			else
				wake.BowEmitter.Rate = 0
				wake.SternEmitter.Rate = 0
			end
		end
	end

	-- Tint bawah air saat kamera di bawah permukaan ombak.
	if underwaterEffect then
		local camera = Workspace.CurrentCamera
		if camera then
			local camPos = camera.CFrame.Position
			local waterY = WaveMath.getHeight(camPos.X, camPos.Z, now, intensity)
			underwaterEffect.Enabled = camPos.Y < waterY - 0.35
		end
	end
end

-- ===== Siklus =====

function OceanController:Init() end

function OceanController:Start()
	task.spawn(function()
		if not buildOceanVisuals() then
			return
		end
		for _, ship in CollectionService:GetTagged(ShipSimulation.Tag) do
			task.spawn(attachWake, ship)
		end
		CollectionService:GetInstanceAddedSignal(ShipSimulation.Tag):Connect(function(ship)
			task.spawn(attachWake, ship)
		end)
		CollectionService:GetInstanceRemovedSignal(ShipSimulation.Tag):Connect(detachWake)

		RunService.RenderStepped:Connect(stepOcean)
	end)
end

return OceanController
