--!strict
-- Karakter pemain lokal. Versi server: World/CharacterCheck.

local Players = game:GetService("Players")

local LocalCharacter = {}

function LocalCharacter.humanoid(): Humanoid?
	local character = Players.LocalPlayer.Character
	return character and character:FindFirstChildOfClass("Humanoid")
end

-- nil, nil bila mati atau karakternya belum ada.
function LocalCharacter.alive(): (BasePart?, Humanoid?)
	local character = Players.LocalPlayer.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = LocalCharacter.humanoid()
	if root and root:IsA("BasePart") and humanoid and humanoid.Health > 0 then
		return root, humanoid
	end
	return nil, nil
end

return LocalCharacter
