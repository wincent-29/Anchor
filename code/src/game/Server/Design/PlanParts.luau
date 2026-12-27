--!strict
-- Mengubah data Plan menjadi Part yang bisa digeser di Workspace.Design. Pembacanya: Shared/Design/PlanRead.
-- Attribute Part: Index (nomor di Plan), Tone, Label. Posisi data = tengah ALAS relatif `top`.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local PlanRead = require(ReplicatedStorage.Shared.Design.PlanRead)
local WorldLabel = require(ServerScriptService.GameServer.World.WorldLabel)

export type Record = { [string]: any }

local CLASSES = { Block = "Part", Ramp = "WedgePart", Corner = "CornerWedgePart" }
local LABEL = { Height = 6.5, MaxDistance = 600 }
local MARKER_LABEL = { Height = 3, MaxDistance = 260, OnTop = true }
local MARKER_SIZE = Vector3.new(3, 2, 5) -- penanda berarah: ujung rendah = depan
local DOT_SIZE = Vector3.one * 2.5

local PlanParts = {}

function PlanParts.place(top: CFrame, entry: Record, height: number): CFrame
	return top
		* CFrame.new(entry.Position + Vector3.new(0, height / 2, 0))
		* CFrame.Angles(0, math.rad(entry.Yaw or 0), 0)
		* CFrame.Angles(math.rad(entry.Pitch or 0), 0, 0)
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
	part.Color = tones[entry.Tone or PlanRead.DefaultTone]
	part.CFrame = PlanParts.place(top, entry, entry.Size.Y)
	part:SetAttribute("Index", index)
	part:SetAttribute("Tone", entry.Tone or PlanRead.DefaultTone)
	part:SetAttribute("Pitch", entry.Pitch)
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

return PlanParts
