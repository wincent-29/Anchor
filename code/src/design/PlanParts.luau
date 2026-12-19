--!strict
-- Mengubah data Plan menjadi Part yang bisa digeser di place "design", dan membacanya kembali menjadi data.
-- Attribute Part: Index (nomor di Plan), Tone, Label. Posisi data = tengah ALAS relatif `top`.

local ServerStorage = game:GetService("ServerStorage")

local WorldLabel = require(ServerStorage.DesignWorld.WorldLabel)

export type Record = { [string]: any }

local CLASSES = { Block = "Part", Ramp = "WedgePart", Corner = "CornerWedgePart" }
local SHAPES = { WedgePart = "Ramp", CornerWedgePart = "Corner" }
local DEFAULT_TONE = "Wall"
local LABEL = { Height = 6.5, MaxDistance = 600 }
local MARKER_LABEL = { Height = 3, MaxDistance = 260, OnTop = true }
local MARKER_SIZE = Vector3.new(3, 2, 5) -- penanda berarah: ujung rendah = depan
local DOT_SIZE = Vector3.one * 2.5
local TILT_LIMIT = 0.5 -- derajat

local PlanParts = {}

function PlanParts.place(top: CFrame, entry: Record, height: number): CFrame
	return top
		* CFrame.new(entry.Position + Vector3.new(0, height / 2, 0))
		* CFrame.Angles(0, math.rad(entry.Yaw or 0), 0)
end

local function prepare(part: BasePart)
	part.Anchored = true
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.Material = Enum.Material.SmoothPlastic
end

function PlanParts.block(top: CFrame, entry: Record, index: number, tones: { [string]: Color3 }): BasePart
	local part = Instance.new(CLASSES[entry.Shape or "Block"]) :: BasePart
	prepare(part)
	part.Name = entry.Name
	part.Size = entry.Size
	part.Color = tones[entry.Tone or DEFAULT_TONE]
	part.CFrame = PlanParts.place(top, entry, entry.Size.Y)
	part:SetAttribute("Index", index)
	part:SetAttribute("Tone", entry.Tone or DEFAULT_TONE)
	if entry.Label then
		part:SetAttribute("Label", entry.Label)
		WorldLabel.create(part, entry.Label, {
			Height = entry.Size.Y / 2 + LABEL.Height,
			MaxDistance = LABEL.MaxDistance,
		})
	end
	return part
end

-- Penanda titik. Baji = punya arah (ujung rendah menghadap ke depan), bola = hanya letak, kotak = punya ukuran.
function PlanParts.marker(top: CFrame, group: string, id: string, entry: Record, color: Color3): BasePart
	local part: BasePart
	if entry.Size then
		part = Instance.new("Part")
		part.Size = entry.Size
	elseif entry.Yaw then
		part = Instance.new("WedgePart")
		part.Size = MARKER_SIZE
	else
		local ball = Instance.new("Part")
		ball.Shape = Enum.PartType.Ball
		part = ball
		part.Size = DOT_SIZE
	end
	prepare(part)
	part.Name = id
	part.Material = Enum.Material.Neon
	part.Transparency = 0.35
	part.Color = color
	part.CanCollide = false
	part.CastShadow = false
	part.CFrame = PlanParts.place(top, entry, part.Size.Y)
	WorldLabel.create(part, `{group}: {id}`, {
		Height = part.Size.Y / 2 + MARKER_LABEL.Height,
		MaxDistance = MARKER_LABEL.MaxDistance,
		OnTop = MARKER_LABEL.OnTop,
	})
	return part
end

local function round(value: number): number
	local result = math.round(value * 1000) / 1000
	return if result == 0 then 0 else result -- buang -0
end

-- Letak & arah sebuah CFrame. `tilt` true bila miring (data hanya mengenal putaran mendatar).
function PlanParts.readPose(top: CFrame, cframe: CFrame, height: number): (Vector3, number, boolean)
	local pose = top:ToObjectSpace(cframe)
	local look = pose.LookVector
	local yaw = math.deg(math.atan2(-look.X, -look.Z))
	local tilt = math.deg(math.acos(math.clamp(pose.UpVector.Y, -1, 1))) > TILT_LIMIT
	local base = pose.Position - Vector3.new(0, height / 2, 0)
	return Vector3.new(round(base.X), round(base.Y), round(base.Z)), round(yaw), tilt
end

function PlanParts.readBlock(top: CFrame, part: BasePart): (Record, boolean)
	local position, yaw, tilt = PlanParts.readPose(top, part.CFrame, part.Size.Y)
	local tone = part:GetAttribute("Tone")
	return {
		Name = part.Name,
		Shape = SHAPES[part.ClassName],
		Size = Vector3.new(round(part.Size.X), round(part.Size.Y), round(part.Size.Z)),
		Position = position,
		Yaw = if yaw ~= 0 then yaw else nil,
		Tone = if tone ~= DEFAULT_TONE then tone else nil,
		Label = part:GetAttribute("Label"),
	},
		tilt
end

return PlanParts
