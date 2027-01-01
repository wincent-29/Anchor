--!strict
-- Tangga tali kapal yang bisa dinaiki: tidak dipanjat, cukup satu tombol dan pemain langsung berdiri di dek (keputusan
-- user 2026-12-31). Kapal baru cukup punya TrussPart bernama "Ladder" di sisi lambungnya; dipasang ShipService.
-- Tidak dipakai di Lobby: di sana pemain tidak bisa berada di air dan kapal dipagari LobbyBorderService.
-- Jarak & letak: Config.Ships.Boarding.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local Interaction = require(script.Parent.Parent.Interaction)

local ShipsConfig = Config.Ships
local BoardingConfig = ShipsConfig.Boarding

local LADDER_NAME = "Ladder"
local TEXT = { Action = "Climb Aboard", Object = "Rope Ladder" }

local ShipLadders = {}

-- Titik dek di sebelah dalam tangga (dunia); nil bila di sana tidak ada pijakan.
local function deckPoint(model: Model, hull: BasePart, ladder: Vector3): Vector3?
	local side = if ladder.X < 0 then -1 else 1
	local x = side * math.max(math.abs(ladder.X) - BoardingConfig.DeckInset, 0)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { model }
	params.RespectCanCollide = true
	local from = hull.CFrame:PointToWorldSpace(Vector3.new(x, BoardingConfig.ProbeHeight, ladder.Z))
	local hit = Workspace:Raycast(from, Vector3.new(0, -BoardingConfig.ProbeHeight, 0), params)
	return if hit then hit.Position else nil
end

local function board(player: Player, model: Model, hull: BasePart, ladder: Vector3)
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not character or not root or not root:IsA("BasePart") or not humanoid then
		return
	end
	local floor = deckPoint(model, hull, ladder)
	if not floor then
		warn(`[Ship] {model.Name}: tidak ada dek di sebelah dalam tangga tali`)
		return
	end
	local target = floor + Vector3.new(0, humanoid.HipHeight + root.Size.Y / 2 + BoardingConfig.DropHeight, 0)
	local _, yaw = hull.CFrame:ToOrientation()
	character:PivotTo(CFrame.new(target) * CFrame.Angles(0, yaw, 0))
	-- Ikut melaju bersama kapal, bukan membawa kecepatan renang.
	root.AssemblyLinearVelocity = hull:GetVelocityAtPosition(target)
end

function ShipLadders.wire(model: Model)
	local hull = model.PrimaryPart :: BasePart
	local stats = ShipsConfig.Stats[model:GetAttribute("ShipId") :: string]
	local waterline = -(stats and stats.FloatOffset or ShipsConfig.Physics.FloatOffset)
	for _, part in model:GetDescendants() do
		if not part:IsA("TrussPart") or part.Name ~= LADDER_NAME then
			continue
		end
		part.CanCollide = false -- tanpa ini Humanoid tetap memanjatnya sendiri
		local ladder = hull.CFrame:PointToObjectSpace(part.Position)
		-- Setinggi permukaan laut: terjangkau dari air & pantai, di luar jangkauan pemain yang sudah di dek.
		local spot = Instance.new("Attachment")
		spot.Name = "LadderPrompt"
		spot.Position = Vector3.new(ladder.X, waterline, ladder.Z)
		spot.Parent = hull
		Prompts.create(spot, {
			Name = "BoardPrompt",
			ActionText = TEXT.Action,
			ObjectText = TEXT.Object,
			MaxActivationDistance = BoardingConfig.PromptDistance,
		}, function(player)
			if Interaction.canUse(player, spot.WorldPosition, BoardingConfig.PromptDistance) then
				board(player, model, hull, ladder)
			end
		end)
	end
end

return ShipLadders
