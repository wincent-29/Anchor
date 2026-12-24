--!strict
-- Api abadi di pulau (mis. Fire Shrine di Lighthouse Point) selalu sewarna api Beacon: satu sumber, BeaconConfig.Color.
-- Kontrak model (generators/Island.luau): mesh "<Bagian>_Ember" = bagian yang menyala; Part "Fire<n>" berisi ParticleEmitter
-- "Flame" & PointLight.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local BeaconConfig = require(ReplicatedStorage.Shared.Config.BeaconConfig)

local WHITE = Color3.new(1, 1, 1)

local BeaconTint = {}

function BeaconTint.apply(model: Instance)
	local color = BeaconConfig.Color
	for _, item in model:GetDescendants() do
		local isEmber = item:IsA("MeshPart") and item.Name:match("_Ember$")
		local isGlow = item:IsA("PointLight") and item.Parent and item.Parent.Name:match("^Fire%d")
		if isEmber or isGlow then
			(item :: any).Color = color
		elseif item:IsA("ParticleEmitter") and item.Name == "Flame" then
			item.Color = ColorSequence.new({
				ColorSequenceKeypoint.new(0, color:Lerp(WHITE, 0.75)),
				ColorSequenceKeypoint.new(0.35, color),
				ColorSequenceKeypoint.new(1, color:Lerp(Color3.new(0, 0, 0.4), 0.5)),
			})
		end
	end
end

return BeaconTint
