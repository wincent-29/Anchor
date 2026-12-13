--!strict
-- Pengecekan karakter di server untuk aksi pemain (hidup & cukup dekat). Posisi diambil dari server.

local CharacterCheck = {}

-- Tumbang atau mati (Attribute dari LifeService): semua aksi ditolak.
function CharacterCheck.isDown(player: Player): boolean
	return player:GetAttribute("LifeState") ~= nil
end

function CharacterCheck.aliveRoot(player: Player): (BasePart?, Humanoid?)
	if CharacterCheck.isDown(player) then
		return nil, nil
	end
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if root and root:IsA("BasePart") and humanoid and humanoid.Health > 0 then
		return root, humanoid
	end
	return nil, nil
end

function CharacterCheck.isNear(player: Player, position: Vector3, distance: number): boolean
	local root = CharacterCheck.aliveRoot(player)
	return root ~= nil and (root.Position - position).Magnitude <= distance
end

-- Duduk di kemudi / meriam: kedua tangan terpakai, aksi lain ditolak.
function CharacterCheck.isSeated(player: Player): boolean
	local _, humanoid = CharacterCheck.aliveRoot(player)
	return humanoid ~= nil and humanoid.SeatPart ~= nil
end

return CharacterCheck
