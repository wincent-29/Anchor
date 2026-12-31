--!strict
-- ToolPickupService: tool yang tergeletak di pulau (jumlah & letaknya ditentukan IslandContentService, dimunculkan ToolDropService) dan tool yang
-- jatuh dari pemain (terputus, atau dijatuhkan sendiri dari Hotbar).
-- Kontrak: Workspace.World.Props > Model "ToolPickup" (Attribute "ToolId", ProximityPrompt "TakeToolPrompt").

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local Interaction = require(script.Parent.Parent.Interaction)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local Placement = require(ReplicatedStorage.GameShared.Placement)
local PropFactory = require(script.Parent.Parent.World.PropFactory)
local ContainerService = require(script.Parent.ContainerService)
local GameSessionService = require(script.Parent.GameSessionService)
local HotbarService = require(script.Parent.HotbarService)
local InventoryService = require(script.Parent.InventoryService)
local ShipService = require(script.Parent.ShipService)

local ToolsConfig = Config.Tools
local PickupConfig = ToolsConfig.Pickup
local DropConfig = ToolsConfig.Drop

local ToolPickupService = {}

local pickups: { [Model]: boolean } = {}
-- Badan terakhir tiap anggota: saat PlayerRemoving diproses, karakternya bisa sudah dihapus (posisinya tetap terbaca).
local bodies: { [Player]: BasePart } = {}

-- Masukkan tool ke Hotbar. Senjata api baru mendapat amunisi bonus (sebatas ruang Backpack) supaya langsung bisa
-- dipakai. `used` = jatuhan pemain, tanpa bonus (supaya keluar-masuk tidak menggandakan amunisi).
function ToolPickupService:Give(player: Player, toolId: string, used: boolean?): (boolean, string?)
	local ok, err = HotbarService:PickUp(player, toolId)
	local ranged = ToolsConfig.Tools[toolId].Ranged
	if ok and ranged and not used then
		local bag = InventoryService:GetEndpoint(player)
		local amount = math.min(ranged.PickupAmmo, bag.room(ranged.Ammo))
		if amount > 0 then
			bag.change(ranged.Ammo, amount)
		end
	end
	return ok, err
end

function ToolPickupService:Spawn(toolId: string, cframe: CFrame, used: boolean?): Model
	local info = ToolsConfig.Tools[toolId]
	assert(info, `[ToolPickup] Tool tidak dikenal: {toolId}`)
	local model = PropFactory.toolPickup(info.DisplayName, ToolsConfig.TierColors[info.Tier], cframe)
	model:SetAttribute("ToolId", toolId)

	local prompt = Prompts.create(model.PrimaryPart, {
		Name = "TakeToolPrompt",
		ActionText = "Take",
		ObjectText = info.DisplayName,
		HoldDuration = PickupConfig.HoldDuration,
		MaxActivationDistance = PickupConfig.ActivationDistance,
	})
	prompt.Triggered:Connect(function(player)
		-- Letaknya dibaca ulang: tool yang jatuh di dek ikut kapal.
		local position = model:GetPivot().Position
		if not pickups[model] or not Interaction.canUse(player, position, PickupConfig.ActivationDistance) then
			return
		end
		local ok, err = ToolPickupService:Give(player, toolId, used)
		Net.event("GameNotify"):FireClient(player, { Type = "ToolPickup", ToolId = toolId, Error = err })
		if ok then
			pickups[model] = nil
			model:Destroy()
		end
	end)
	pickups[model] = true
	model.Parent = ContainerService:GetPropsFolder()
	return model
end

-- ===== Tool yang jatuh dari pemain =====

-- Letakkan satu tool di pijakan `hit`; di atas kapal dilas supaya ikut berlayar.
local function dropAt(toolId: string, hit: RaycastResult, ship: Model?)
	local hull = if ship and hit.Instance:IsDescendantOf(ship) then ship.PrimaryPart else nil
	local up = if hull then hull.CFrame.UpVector else Vector3.yAxis
	local cframe = Placement.upright(hit.Position, if hull then hull.CFrame.LookVector else -Vector3.zAxis, up)
	local model = ToolPickupService:Spawn(toolId, cframe, true)
	if hull then
		PropFactory.makeCarriable(model)
		Placement.weld(model, hull, hull.CFrame:ToObjectSpace(cframe))
	end
end

-- Titik jatuh di depan pemain; terhalang dinding, tepi, atau beda tinggi = di kakinya sendiri.
local function spotFor(player: Player, root: BasePart): RaycastResult?
	local ignore: { Instance } = { ContainerService:GetPropsFolder() }
	local feet = Placement.below(root.Position, DropConfig.SearchDown, ignore)
	if not feet then
		return nil
	end
	local look = root.CFrame.LookVector * Vector3.new(1, 0, 1)
	local step = if look.Magnitude > 0.01 then look.Unit * DropConfig.Ahead else Vector3.zero
	local params = RaycastParams.new()
	params.RespectCanCollide = true
	params.FilterDescendantsInstances = { player.Character :: Instance, table.unpack(ignore) }
	if Workspace:Raycast(root.Position, step, params) then
		return feet
	end
	local ahead = Placement.below(root.Position + step, DropConfig.SearchDown, ignore)
	return if ahead and math.abs(ahead.Position.Y - feet.Position.Y) <= DropConfig.MaxStep then ahead else feet
end

-- Pemain menjatuhkan tool di `slot` (ditarik keluar dari Hotbar).
function ToolPickupService:Drop(player: Player, slot: number): (boolean, string?)
	local root = CharacterCheck.aliveRoot(player)
	if not root then
		return false, "Unavailable"
	end
	local toolId, err = HotbarService:GetDroppable(player, slot)
	if not toolId then
		return false, err
	end
	local hit = spotFor(player, root)
	if not hit then
		return false, "NoGroundTool" -- di laut atau melayang: tool-nya bisa hilang
	end
	HotbarService:Remove(player, slot)
	dropAt(toolId, hit, ShipService:GetSessionShip())
	return true, nil
end

local function dropAll(player: Player)
	local body = bodies[player]
	bodies[player] = nil
	local toolIds = HotbarService:Release(player)
	if #toolIds == 0 then
		return
	end
	local ship = ShipService:GetSessionShip()
	local ignore: { Instance } = { ContainerService:GetPropsFolder() }
	local function surface(position: Vector3?): RaycastResult?
		return if position then Placement.below(position, DropConfig.SearchDown, ignore) else nil
	end
	local origin = if body then body.Position else nil
	local base = surface(origin)
	if not base then
		origin = ShipService:GetDeckSpot() -- di laut, atau badannya tidak pernah ada
		base = surface(origin)
	end
	if not base or not origin then
		warn(`[ToolPickup] Tidak ada pijakan untuk tool {player.Name}: {table.concat(toolIds, ", ")}`)
		return
	end
	for index, toolId in toolIds do
		-- Berjajar; yang jatuh di luar tepi (dek, dermaga) kembali ke tengah.
		local side = Vector3.xAxis * (index - (#toolIds + 1) / 2) * DropConfig.Spacing
		dropAt(toolId, surface(origin + side) or base, ship)
	end
	Net.event("GameNotify"):FireAllClients({ Type = "ToolsDropped", Name = player.DisplayName, Count = #toolIds })
end

local function onMember(player: Player)
	local function onCharacter(character: Model)
		local root = character:WaitForChild("HumanoidRootPart", 10)
		if root and root:IsA("BasePart") and player.Parent then
			bodies[player] = root
		end
	end
	player.CharacterAdded:Connect(onCharacter)
	if player.Character then
		onCharacter(player.Character)
	end
end

function ToolPickupService:Init()
	GameSessionService:OnMember(onMember)
	Players.PlayerRemoving:Connect(dropAll)
end

-- Hapus semua tool yang belum diambil (sebelum isi pulau dibagi ulang).
-- `inside` = hanya yang posisinya lolos.
function ToolPickupService:Clear(inside: ((Vector3) -> boolean)?)
	for model in table.clone(pickups) do
		if not inside or inside(model:GetPivot().Position) then
			pickups[model] = nil
			model:Destroy()
		end
	end
end

return ToolPickupService
