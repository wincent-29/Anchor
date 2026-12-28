--!strict
-- Aura tool di Hotbar sesuai tier: pendar di luar slot + pendar mengikuti bentuk tool, berdenyut pelan.
-- Kontrak UI: Frame "Filled" > ImageLabel "Aura", Frame "Glow" > ImageLabel "Shape". Angka: GameHudConfig.TierAura.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config)
local Icons = require(script.Parent.Icons)

local TierAuraConfig = Config.GameHud.TierAura
local TierColors = Config.Tools.TierColors

local shownTier: { [Instance]: number } = setmetatable({}, { __mode = "k" }) :: any

local TierAura = {}

local function glow(image: ImageLabel, look: { Rest: number, Peak: number }, color: Color3)
	image.ImageColor3 = color
	image.ImageTransparency = look.Rest
	local info = TweenInfo.new(
		TierAuraConfig.PulseSeconds / 2,
		Enum.EasingStyle.Sine,
		Enum.EasingDirection.InOut,
		-1, -- terus-menerus
		true
	)
	-- Tween baru pada properti yang sama menggantikan yang lama.
	TweenService:Create(image, info, { ImageTransparency = look.Peak }):Play()
end

-- `dimmed` = tool sedang tidak bisa dipakai (tangan membawa Treasure): aura padam.
function TierAura.show(filled: any, kind: string, tier: number, dimmed: boolean)
	filled.Aura.Visible = not dimmed
	filled.Glow.Visible = not dimmed
	filled.Glow.Shape.Image = Icons.aura(kind)
	if shownTier[filled] == tier then
		return
	end
	shownTier[filled] = tier
	local look = TierAuraConfig.Tiers[tier]
	glow(filled.Aura, look.Slot, TierColors[tier])
	glow(filled.Glow.Shape, look.Shape, TierColors[tier])
end

return TierAura
