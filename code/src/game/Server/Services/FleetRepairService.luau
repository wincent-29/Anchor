--!strict
-- Perbaikan kapal sekutu dengan Gold, hanya di dermaga Fortress sendiri (keputusan user 2026-12-28).
-- Tahan E di tiang: Gold mengalir & HP sekutu yang paling rusak naik dulu. Sekutu harus ikut merapat dan tidak sedang
-- bertarung. Angka: ShipOrdersConfig.FleetRepair.
-- Kontrak: Workspace.World > Part "FleetRepairPost" (Tag "FleetRepair") > ProximityPrompt "RepairPrompt". Tiang hanya ada
--   selama kru punya kapal sekutu.
-- Pesan: GameNotify { Type = "FleetRepair", Event = "Done" | "NotEnoughGold" }.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local GoldPour = require(script.Parent.Parent.GoldPour)
local Interaction = require(script.Parent.Parent.Interaction)
local WorldLabel = require(script.Parent.Parent.World.WorldLabel)
local FleetService = require(script.Parent.FleetService)
local GoldService = require(script.Parent.GoldService)
local WorldService = require(script.Parent.WorldService)

local RepairConfig = Config.ShipOrders.FleetRepair
local PostConfig = RepairConfig.Post

local TEXT = {
	Title = "Fleet Repair",
	Action = "Hold: Repair",
	Damaged = "%s  %d / %d",
	Away = "%s  (bring it to the Fort)",
	Busy = "%s  (in battle)",
	Healthy = "%s  Ready",
	Cost = "%d Gold to repair",
}

local FleetRepairService = {}

local post: Part
local label: TextLabel
local prompt: ProximityPrompt
local dock: Vector3

local function costOf(damage: number): number
	return math.ceil(damage * RepairConfig.GoldPerHealth)
end

-- Kapal paling rusak yang bisa diperbaiki sekarang, dan jumlah HP semua yang bisa.
local function repairable(): (FleetService.Status?, number)
	local worst: FleetService.Status? = nil
	local damage = 0
	for _, status in FleetService:GetStatus(dock, RepairConfig.Radius) do
		local missing = status.MaxHealth - status.Health
		if missing > 0 and status.Near and not status.Busy then
			damage += missing
			if not worst or status.Health / status.MaxHealth < worst.Health / worst.MaxHealth then
				worst = status
			end
		end
	end
	return worst, damage
end

local function refresh()
	local lines = { TEXT.Title }
	local fleet = FleetService:GetStatus(dock, RepairConfig.Radius)
	for _, status in fleet do
		local name = status.DisplayName
		if status.Health >= status.MaxHealth then
			table.insert(lines, TEXT.Healthy:format(name))
		elseif not status.Near then
			table.insert(lines, TEXT.Away:format(name))
		elseif status.Busy then
			table.insert(lines, TEXT.Busy:format(name))
		else
			table.insert(lines, TEXT.Damaged:format(name, math.ceil(status.Health), status.MaxHealth))
		end
	end
	local _, damage = repairable()
	if damage > 0 then
		table.insert(lines, TEXT.Cost:format(costOf(damage)))
	end
	label.Text = table.concat(lines, "\n")
	prompt.Enabled = damage > 0
	post.Parent = if #fleet > 0 then (WorldService:GetFortress().Parent :: Instance).Parent else nil
end

-- Satu tuangan (GoldPour).
local function pour(player: Player): boolean
	if not Interaction.canUse(player, post.Position, PostConfig.ActivationDistance) then
		return false
	end
	local target = repairable()
	if not target then
		return false
	end
	local missing = target.MaxHealth - target.Health
	local gold = math.min(RepairConfig.GoldPerPour, costOf(missing), math.floor(GoldService:Get(player)))
	if gold <= 0 or not GoldService:Spend(player, gold) then
		Net.event("GameNotify"):FireClient(player, { Type = "FleetRepair", Event = "NotEnoughGold" })
		return false
	end
	FleetService:Repair(target.CaptainId, gold / RepairConfig.GoldPerHealth)
	refresh()
	if repairable() then
		return true
	end
	Net.event("GameNotify"):FireAllClients({ Type = "FleetRepair", Event = "Done" })
	return false
end

function FleetRepairService:Start()
	dock = WorldService:GetDockCFrame().Position
	post = Instance.new("Part")
	post.Name = "FleetRepairPost"
	post.Anchored = true
	post.Size = PostConfig.Size
	post.Color = PostConfig.Color
	post.Material = Enum.Material.SmoothPlastic
	post.CFrame = CFrame.new(PostConfig.Position)
	label = WorldLabel.create(post, TEXT.Title, {
		Height = PostConfig.Size.Y / 2 + 3,
		MaxDistance = PostConfig.LabelDistance,
		Lines = 4,
		Width = PostConfig.LabelWidth,
	})
	prompt = Prompts.create(post, {
		Name = "RepairPrompt",
		ActionText = TEXT.Action,
		ObjectText = TEXT.Title,
		MaxActivationDistance = PostConfig.ActivationDistance,
	})
	GoldPour.bind(prompt, RepairConfig.PourInterval, pour)
	CollectionService:AddTag(post, "FleetRepair")
	while true do
		refresh()
		task.wait(RepairConfig.RefreshInterval)
	end
end

return FleetRepairService
