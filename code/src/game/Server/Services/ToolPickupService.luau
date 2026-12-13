--!strict
-- ToolPickupService: tool yang tergeletak di pulau. Jumlah & letaknya ditentukan IslandContentService.
-- Kontrak: Workspace.World.Props > Model "ToolPickup" (Attribute "ToolId", ProximityPrompt "TakeToolPrompt").

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local PropFactory = require(script.Parent.Parent.World.PropFactory)
local ContainerService = require(script.Parent.ContainerService)
local GameSessionService = require(script.Parent.GameSessionService)
local HotbarService = require(script.Parent.HotbarService)
local InventoryService = require(script.Parent.InventoryService)

local ToolsConfig = Config.Tools
local PickupConfig = ToolsConfig.Pickup

local DISTANCE_TOLERANCE = 6 -- toleransi latensi di atas jarak prompt (studs)

local ToolPickupService = {}

local pickups: { [Model]: boolean } = {}

-- Masukkan tool ke Hotbar. Senjata api mendapat amunisi bonus (sebatas ruang Backpack) supaya langsung bisa dipakai.
function ToolPickupService:Give(player: Player, toolId: string): (boolean, string?)
	local ok, err = HotbarService:PickUp(player, toolId)
	local ranged = ToolsConfig.Tools[toolId].Ranged
	if ok and ranged then
		local bag = InventoryService:GetEndpoint(player)
		local amount = math.min(ranged.PickupAmmo, bag.room(ranged.Ammo))
		if amount > 0 then
			bag.change(ranged.Ammo, amount)
		end
	end
	return ok, err
end

function ToolPickupService:Spawn(toolId: string, cframe: CFrame)
	local info = ToolsConfig.Tools[toolId]
	assert(info, `[ToolPickup] Tool tidak dikenal: {toolId}`)
	local model = PropFactory.toolPickup(info.DisplayName, cframe)
	model:SetAttribute("ToolId", toolId)

	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "TakeToolPrompt"
	prompt.ActionText = "Take"
	prompt.ObjectText = info.DisplayName
	prompt.HoldDuration = PickupConfig.HoldDuration
	prompt.MaxActivationDistance = PickupConfig.ActivationDistance
	prompt.RequiresLineOfSight = false
	prompt.Parent = model.PrimaryPart
	prompt.Triggered:Connect(function(player)
		local reach = PickupConfig.ActivationDistance + DISTANCE_TOLERANCE
		if
			not pickups[model]
			or not GameSessionService:IsMember(player)
			or CharacterCheck.isSeated(player)
			or not CharacterCheck.isNear(player, cframe.Position, reach)
		then
			return
		end
		local ok, err = ToolPickupService:Give(player, toolId)
		Net.event("GameNotify"):FireClient(player, { Type = "ToolPickup", ToolId = toolId, Error = err })
		if ok then
			pickups[model] = nil
			model:Destroy()
		end
	end)
	pickups[model] = true
	model.Parent = ContainerService:GetPropsFolder()
end

-- Hapus semua tool yang belum diambil (sebelum isi pulau dibagi ulang).
function ToolPickupService:Clear()
	for model in pickups do
		model:Destroy()
	end
	table.clear(pickups)
end

return ToolPickupService
