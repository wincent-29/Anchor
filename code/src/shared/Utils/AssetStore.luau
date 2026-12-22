--!strict
-- Server saja. Model final di ServerStorage.Assets (hanya ada di file place). nil = belum dipasang, pemanggil memakai greybox.
-- Contoh: AssetStore.find("Ships", "StarterShip").

local ServerStorage = game:GetService("ServerStorage")

local AssetStore = {}

function AssetStore.find(...: string): Model?
	local current: Instance? = ServerStorage:FindFirstChild("Assets")
	for _, name in { ... } do
		current = current and current:FindFirstChild(name)
	end
	return if current and current:IsA("Model") and current.PrimaryPart then current else nil
end

return AssetStore
