--!strict
-- Gelombang cahaya yang melebar dari kaki Beacon dan mendorong gumpalan kabut di tepinya. Sekali jalan, lalu dihapus.
-- Mesh cincin: ReplicatedStorage.Assets.BeaconRing (perakit: assets/generators/Monolith.luau).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local FogPart = require(script.Parent.Parent.Fog.FogPart)

local WaveConfig = Config.Beacon.Wave

local BeaconWave = {}

-- Cepat di awal, melambat di tepi.
local function radiusAt(fraction: number, reach: number): number
	return WaveConfig.StartRadius + (reach - WaveConfig.StartRadius) * (1 - (1 - fraction) ^ 2)
end

local function rimPuffs(part: BasePart, speed: number): ParticleEmitter
	local puffs = FogPart.addPuffs(part, WaveConfig.PuffRate)
	puffs.Shape = Enum.ParticleEmitterShape.Cylinder
	puffs.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	puffs.ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward
	puffs.SpreadAngle = Vector2.new(10, 10)
	puffs.Speed = NumberRange.new(speed * 0.7, speed)
	puffs.Drag = 0.6
	puffs.Lifetime = NumberRange.new(1.2, 1.9)
	puffs.Size = NumberSequence.new(WaveConfig.PuffSize * 0.6, WaveConfig.PuffSize)
	puffs.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.2, WaveConfig.PuffTransparency),
		NumberSequenceKeypoint.new(1, 1),
	})
	puffs.Enabled = true
	return puffs
end

-- `foggy` = ada kabut pulau yang didorong.
function BeaconWave.play(foot: Vector3, reach: number, seconds: number, color: Color3, foggy: boolean, parent: Instance)
	local folder = Instance.new("Folder")
	folder.Name = "BeaconWave"

	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local template = assets and assets:FindFirstChild("BeaconRing")
	local rings: { { Part: BasePart, Delay: number, Height: number, Transparency: number } } = {}
	if template and template:IsA("BasePart") then
		for _, ring in WaveConfig.Rings do
			local part = template:Clone()
			part.Color = color
			part.Transparency = 1
			part.Parent = folder
			table.insert(
				rings,
				{ Part = part, Delay = ring.Delay, Height = ring.Height, Transparency = ring.Transparency }
			)
		end
	end

	local rim: Part? = nil
	local puffs: ParticleEmitter? = nil
	if foggy then
		local source = FogPart.create("Rim", Vector3.one, folder)
		rim = source
		puffs = rimPuffs(source, reach / seconds)
	end
	folder.Parent = parent

	local elapsed = 0
	local connection: RBXScriptConnection
	connection = RunService.RenderStepped:Connect(function(dt)
		elapsed += dt
		for _, ring in rings do
			local fraction = math.clamp((elapsed - ring.Delay) / seconds, 0, 1)
			local radius = radiusAt(fraction, reach)
			ring.Part.Size = Vector3.new(radius * 2, ring.Height, radius * 2)
			ring.Part.Position = foot + Vector3.new(0, ring.Height / 2 + 0.1, 0)
			ring.Part.Transparency = if elapsed < ring.Delay
				then 1
				else ring.Transparency + (1 - ring.Transparency) * fraction ^ 2
		end
		if rim then
			local radius = radiusAt(math.min(elapsed / seconds, 1), reach)
			rim.Size = Vector3.new(radius * 2, WaveConfig.PuffHeight, radius * 2)
			rim.Position = foot + Vector3.new(0, WaveConfig.PuffHeight / 2, 0)
		end
		if puffs and elapsed > seconds then
			puffs.Enabled = false
		end
		if elapsed > seconds + 2.5 then -- gumpalan terakhir sudah habis
			connection:Disconnect()
			folder:Destroy()
		end
	end)
end

return BeaconWave
