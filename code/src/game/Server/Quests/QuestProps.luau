--!strict
-- Benda greybox & cahaya untuk quest pulau mana pun. Semuanya di ctx:Folder().
--   QuestProps.glow(part, look) -> ParticleEmitter   (look = { Color, Range, Brightness, SparkleRate })
--   QuestProps.block(ctx, name, cframe, size, color) -> Part tanpa kolisi
--   QuestProps.beaconSpot(ctx) -> CFrame tombol monolith (pakai Distance = Config.Beacon.ActivationDistance)
--   QuestProps.swing(ctx, blockName, meshPrefix, near, door) : pintu berputar di engselnya lalu tidak berkolisi
--   QuestProps.pickup(ctx, name, spot, size, color, label, action, onTaken) -> ProximityPrompt :
--     bentuk dasar + tulisan + tombol, sekali ambil

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local QuestContext = require(script.Parent.QuestContext)
local Monolith = require(script.Parent.Parent.World.Monolith)
local WorldLabel = require(script.Parent.Parent.World.WorldLabel)

local SPARKLE = "rbxasset://textures/particles/sparkles_main.dds"
local PROMPT_HEIGHT = 2 -- studs di atas lantai

export type Look = { Color: Color3, Range: number, Brightness: number, SparkleRate: number }

local QuestProps = {}

function QuestProps.block(ctx: QuestContext.Context, name: string, cframe: CFrame, size: Vector3, color: Color3): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.CanCollide, part.CanQuery, part.CanTouch = false, false, false
	part.Material = Enum.Material.SmoothPlastic
	part.Color = color
	part.Size = size
	part.CFrame = cframe
	part.Parent = ctx:Folder()
	return part
end

function QuestProps.glow(part: BasePart, look: Look): ParticleEmitter
	local light = Instance.new("PointLight")
	light.Color = look.Color
	light.Range = look.Range
	light.Brightness = look.Brightness
	light.Parent = part
	local sparkle = Instance.new("ParticleEmitter")
	sparkle.Name = "Sparkle"
	sparkle.Texture = SPARKLE
	sparkle.Color = ColorSequence.new(look.Color)
	sparkle.LightEmission = 0.6
	sparkle.Size = NumberSequence.new(0.5, 0)
	sparkle.Transparency = NumberSequence.new(0.2, 1)
	sparkle.Speed = NumberRange.new(1, 2.5)
	sparkle.SpreadAngle = Vector2.new(60, 60)
	sparkle.Lifetime = NumberRange.new(0.8, 1.5)
	sparkle.Rate = look.SparkleRate
	sparkle.Parent = part
	return sparkle
end

function QuestProps.beaconSpot(ctx: QuestContext.Context): CFrame
	return (ctx.Beacon:FindFirstChild(Monolith.PromptSpot) :: Attachment).WorldCFrame
end

-- `near` = titik di dekat balok pintunya (relatif permukaan tanah). door = { Degrees, Seconds }; engselnya di ujung sumbu Z.
function QuestProps.swing(
	ctx: QuestContext.Context,
	blockName: string,
	meshPrefix: string,
	near: Vector3,
	door: { Degrees: number, Seconds: number }
)
	local block = ctx:BlockNear(blockName, near)
	if not block then
		return
	end
	local hinge = block.CFrame * CFrame.new(0, 0, block.Size.Z / 2)
	local opened = hinge * CFrame.Angles(0, math.rad(door.Degrees), 0)
	local parts = ctx:Meshes(meshPrefix)
	table.insert(parts, block)
	local info = TweenInfo.new(door.Seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	for _, part in parts do
		ctx:Tween(part, info, { CFrame = opened * hinge:ToObjectSpace(part.CFrame) })
	end
	block.CanCollide = false
end

function QuestProps.pickup(
	ctx: QuestContext.Context,
	name: string,
	spot: Vector3, -- titik di lantai
	size: Vector3,
	color: Color3,
	label: string,
	action: string,
	onTaken: (player: Player) -> ()
): ProximityPrompt
	local look = Config.IslandQuests.Shared.Pickup
	local part = QuestProps.block(ctx, name, ctx:At(spot + Vector3.yAxis * size.Y / 2), size, color)
	QuestProps.glow(part, look)
	WorldLabel.create(part, label, { Height = look.LabelHeight, MaxDistance = look.LabelDistance })
	local prompt: ProximityPrompt
	prompt = ctx:Prompt(
		ctx:At(spot + Vector3.yAxis * PROMPT_HEIGHT),
		{ Action = action, Object = label },
		function(player)
			prompt.Enabled = false
			part:Destroy()
			onTaken(player)
		end
	)
	return prompt
end

return QuestProps
