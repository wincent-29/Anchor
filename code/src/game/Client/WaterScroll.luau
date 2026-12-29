--!strict
-- Menggeser tekstur air buatan (Texture ber-Tag "WaterScroll") searah arusnya, dibuat World/WaterFlow di server.
-- Kontrak: Attribute "Scroll" (Vector2, studs per detik ke arah U & V). Hanya tampilan.

local CollectionService = game:GetService("CollectionService")

local TAG = "WaterScroll"

local WaterScroll = {}

local textures: { [Texture]: Vector2 } = {}

local function add(instance: Instance)
	local scroll = instance:GetAttribute("Scroll")
	if instance:IsA("Texture") and typeof(scroll) == "Vector2" then
		textures[instance] = scroll
	end
end

local function step()
	local now = time()
	for texture, scroll in textures do
		if texture.Transparency < 1 then
			texture.OffsetStudsU = (scroll.X * now) % texture.StudsPerTileU
			texture.OffsetStudsV = (scroll.Y * now) % texture.StudsPerTileV
		end
	end
end

function WaterScroll.start(signal: RBXScriptSignal)
	for _, instance in CollectionService:GetTagged(TAG) do
		add(instance)
	end
	CollectionService:GetInstanceAddedSignal(TAG):Connect(add)
	CollectionService:GetInstanceRemovedSignal(TAG):Connect(function(instance)
		textures[instance :: Texture] = nil
	end)
	signal:Connect(step)
end

return WaterScroll
