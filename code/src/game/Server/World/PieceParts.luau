--!strict
-- Potongan model pulau: satu balok Plan = satu potongan mesh yang ikut letak, putaran, dan ukuran baloknya.
-- Sumber: ServerStorage.Assets.Island_<Id>.Pieces.<Piece> (dirakit generators/Island.luau). Attribute "Anchor" = nama balok
-- tempat mesh menempel; PrimaryPart "Block" = balok aslinya, jadi letak mesh di sana = letak relatif terhadap balok.
--   PieceParts.attach(pieces, block, part, parent) : true bila balok itu punya potongan

local PieceParts = {}

function PieceParts.attach(pieces: Instance, block: any, part: BasePart, parent: Instance): boolean
	local piece = block.Piece and pieces:FindFirstChild(block.Piece) :: Model?
	if not piece then
		return false
	end
	if piece:GetAttribute("Anchor") ~= block.Name then
		return true -- ruas pohon: meshnya sudah menempel di balok utamanya
	end
	local base = piece.PrimaryPart :: BasePart
	local ratio = part.Size / base.Size
	for _, mesh in piece:GetChildren() do
		if mesh:IsA("MeshPart") then
			local offset = base.CFrame:ToObjectSpace(mesh.CFrame)
			local copy = mesh:Clone()
			copy.Size = mesh.Size * ratio
			copy.CFrame = part.CFrame * CFrame.new(offset.Position * ratio) * offset.Rotation
			copy.Parent = parent
		end
	end
	return true
end

return PieceParts
