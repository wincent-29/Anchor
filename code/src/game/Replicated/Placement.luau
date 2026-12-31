--!strict
-- Meletakkan benda ringan (peti Treasure, tool yang jatuh) di pijakan: di darat di-anchor, di dek kapal dilas ke Hull.

local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")

local PROBE_HEIGHT = 3 -- awal raycast di atas titik acuan (studs)

local Placement = {}

-- Pijakan di bawah `position`, sejauh `drop` studs. Karakter pemain dan isi `ignore` ditembus.
function Placement.below(position: Vector3, drop: number, ignore: { Instance }): RaycastResult?
	local params = RaycastParams.new()
	params.IgnoreWater = true
	params.RespectCanCollide = true
	local excluded = table.clone(ignore)
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(excluded, player.Character)
		end
	end
	params.FilterDescendantsInstances = excluded
	return Workspace:Raycast(
		position + Vector3.new(0, PROBE_HEIGHT, 0),
		Vector3.new(0, -(PROBE_HEIGHT + drop), 0),
		params
	)
end

-- Berdiri tegak di `position` menghadap `facing`, mengikuti kemiringan `up` (dek yang miring).
function Placement.upright(position: Vector3, facing: Vector3, up: Vector3): CFrame
	return CFrame.lookAlong(position, (facing - up * facing:Dot(up)).Unit, up)
end

-- Las `model` ke `part` pada letak `offset` (relatif `part`). Modelnya harus lewat PropFactory.makeCarriable dulu.
-- Sengaja `Weld`, bukan `WeldConstraint`: yang terakhir mengunci letak fisika sebelum PivotTo di frame yang sama,
-- sehingga benda tertinggal di letak lamanya.
function Placement.weld(model: Model, part: BasePart, offset: CFrame): Weld
	local root = model.PrimaryPart :: BasePart
	local weld = Instance.new("Weld")
	weld.Part0 = part
	weld.Part1 = root
	weld.C0 = offset
	weld.C1 = root.CFrame:ToObjectSpace(model:GetPivot())
	weld.Parent = root
	root.Anchored = false
	return weld
end

return Placement
