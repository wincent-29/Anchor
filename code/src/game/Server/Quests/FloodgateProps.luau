--!strict
-- Benda greybox & cahaya quest Floodgate Valley (dipakai FloodgateValley & FloodgateSideQuests). Semuanya di ctx:Folder().
--   FloodgateProps.glow(part, look) -> ParticleEmitter   (look = { Color, Range, Brightness, SparkleRate })
--   FloodgateProps.block(ctx, name, cframe, size, color) -> Part tanpa kolisi
--   FloodgateProps.pickup(ctx, name, spot, size, color, label, action, onTaken) : bentuk dasar + tulisan + tombol, sekali ambil

local QuestContext = require(script.Parent.QuestContext)
local WorldLabel = require(script.Parent.Parent.World.WorldLabel)

local SPARKLE = "rbxasset://textures/particles/sparkles_main.dds"
local PROMPT_HEIGHT = 2 -- studs di atas lantai

export type Look = { Color: Color3, Range: number, Brightness: number, SparkleRate: number }

local FloodgateProps = {}

function FloodgateProps.block(
	ctx: QuestContext.Context,
	name: string,
	cframe: CFrame,
	size: Vector3,
	color: Color3
): Part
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

function FloodgateProps.glow(part: BasePart, look: Look): ParticleEmitter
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

function FloodgateProps.pickup(
	ctx: QuestContext.Context,
	name: string,
	spot: Vector3, -- titik di lantai
	size: Vector3,
	color: Color3,
	label: string,
	action: string,
	onTaken: (player: Player) -> ()
)
	local look = ctx.Config.Pickup
	local part = FloodgateProps.block(ctx, name, ctx:At(spot + Vector3.yAxis * size.Y / 2), size, color)
	FloodgateProps.glow(part, look)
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
end

return FloodgateProps
