--!strict
-- CarryService: benda yang diangkat dengan dua tangan, dibawa, lalu diletakkan (Treasure, Beacon Gem, lentera).
-- Selama membawa: jalan melambat dan tidak bisa menyerang, sprint, atau skill (semuanya membaca Attribute pemain "Carrying").
-- Jatuh saat tumbang, duduk, mati, atau keluar game.
--   local item = CarryService:Add({ Model, Prompt, Key, Speed, HoldOffset, Distance, ... })
--     Model lewat PropFactory.makeCarriable, PrimaryPart = titik alasnya; Prompt = tombol mengangkat milik pemanggil
--   CarryService:PickUp(player, item)  ;  :Place(player) (tombol Place)  ;  :Drop(player) (paksa)
--   CarryService:MoveTo(item, cframe) : lepaskan dari pembawanya & letakkan di darat  ;  :Remove(item) : hapus modelnya
-- Kontrak: Player Attribute "Carrying" (Key benda, atau nil).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Interaction = require(script.Parent.Parent.Interaction)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local Placement = require(script.Parent.Parent.World.Placement)
local WalkSpeed = require(script.Parent.Parent.World.WalkSpeed)
local ContainerService = require(script.Parent.ContainerService)
local HotbarService = require(script.Parent.HotbarService)
local ShipService = require(script.Parent.ShipService)

local CarryConfig = Config.Treasure.Carry
local ATTRIBUTE = "Carrying"

export type Options = {
	Model: Model,
	Prompt: ProximityPrompt,
	Key: string,
	Speed: number, -- pengali kecepatan jalan
	HoldOffset: CFrame, -- relatif badan pemain
	Distance: number, -- MaxActivationDistance prompt-nya
	-- Tempat yang boleh dipakai meletakkan. Kosong = di mana saja, termasuk dek kapal.
	CanRest: ((hit: RaycastResult) -> boolean)?,
	-- Letak bila dijatuhkan paksa di tempat yang tidak boleh (mis. laut). Kosong = letak aman terakhir.
	Home: CFrame?,
	Taken: ((player: Player) -> ())?,
	-- `hull` = lambung kapal tempatnya dilas; `returned` = kembali ke Home / letak aman terakhir.
	Rested: ((hull: BasePart?, returned: boolean) -> ())?,
}
export type Item = {
	Options: Options,
	Model: Model,
	Weld: Weld?,
	Holder: Player?,
	OnShip: boolean,
	SafeCFrame: CFrame, -- letak terakhir yang aman; relatif Hull bila OnShip
}
type Carry = { Item: Item, Humanoid: Humanoid, Connections: { RBXScriptConnection } }

local CarryService = {}

local carries: { [Player]: Carry } = {}

local function hullOf(ship: Model?): BasePart?
	return if ship then ship.PrimaryPart else nil
end

local function detach(item: Item)
	if item.Weld then
		item.Weld:Destroy()
		item.Weld = nil
	end
end

-- Letakkan benda. `hull` = dilas ke kapal; nil = di-anchor di darat.
local function settle(item: Item, cframe: CFrame, hull: BasePart?, returned: boolean)
	detach(item)
	local root = item.Model.PrimaryPart :: BasePart
	root.Anchored = true
	item.Model:PivotTo(cframe)
	item.OnShip = hull ~= nil
	item.SafeCFrame = if hull then hull.CFrame:ToObjectSpace(cframe) else cframe
	if hull then
		item.Weld = Placement.weld(item.Model, hull, item.SafeCFrame)
	end
	item.Options.Prompt.Enabled = true
	local rested = item.Options.Rested
	if rested then
		rested(hull, returned)
	end
end

local function settleSafe(item: Item)
	local home = item.Options.Home
	if home then
		settle(item, home, nil, true)
		return
	end
	local hull = if item.OnShip then hullOf(ShipService:GetSessionShip()) else nil
	settle(item, if hull then hull.CFrame * item.SafeCFrame else item.SafeCFrame, hull, true)
end

-- Permukaan tempat meletakkan benda: di depan pemain, atau tepat di bawahnya bila depan kosong (tepi dek).
local function findSurface(item: Item, root: BasePart): RaycastResult?
	local canRest = item.Options.CanRest
	local ignore: { Instance } = { ContainerService:GetPropsFolder(), item.Model }
	for _, point in { root.Position + root.CFrame.LookVector * CarryConfig.PlaceForward, root.Position } do
		local hit = Placement.below(point, CarryConfig.PlaceDrop, ignore)
		if hit and (not canRest or canRest(hit)) then
			return hit
		end
	end
	return nil
end

local function stopCarry(player: Player): Item?
	local carry = carries[player]
	if not carry then
		return nil
	end
	carries[player] = nil
	for _, connection in carry.Connections do
		connection:Disconnect()
	end
	WalkSpeed.setFactor(carry.Humanoid, "Carry", nil)
	player:SetAttribute(ATTRIBUTE, nil)
	carry.Item.Holder = nil
	return carry.Item
end

-- `force` = pembawa tumbang / keluar: bila tidak ada pijakan (mis. di laut) benda kembali ke letak amannya.
local function release(player: Player, force: boolean): boolean
	local carry = carries[player]
	if not carry then
		return false
	end
	local item = carry.Item
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local body = if root and root:IsA("BasePart") then root else nil
	local hit = if body then findSurface(item, body) else nil
	if not hit and not force then
		return false
	end
	stopCarry(player)
	if hit and body then
		local ship = ShipService:GetSessionShip()
		local hull = if ship and hit.Instance:IsDescendantOf(ship) then hullOf(ship) else nil
		local up = if hull then hull.CFrame.UpVector else Vector3.yAxis
		-- Bagian depan benda menghadap pemain.
		settle(item, Placement.upright(hit.Position, -body.CFrame.LookVector, up), hull, false)
	else
		settleSafe(item)
	end
	return true
end

-- ===== API Publik (server) =====

function CarryService:Add(options: Options): Item
	local item: Item = {
		Options = options,
		Model = options.Model,
		Weld = nil,
		Holder = nil,
		OnShip = false,
		SafeCFrame = options.Model:GetPivot(),
	}
	options.Prompt.Triggered:Connect(function(player)
		CarryService:PickUp(player, item)
	end)
	return item
end

function CarryService:IsCarrying(player: Player): boolean
	return carries[player] ~= nil
end

function CarryService:PickUp(player: Player, item: Item): boolean
	local options = item.Options
	local root, humanoid = CharacterCheck.aliveRoot(player)
	if not root or not humanoid or carries[player] or item.Holder or not options.Prompt.Enabled then
		return false
	end
	if not Interaction.canUse(player, item.Model:GetPivot().Position, options.Distance) then
		return false
	end

	HotbarService:Unequip(player)
	options.Prompt.Enabled = false
	detach(item)
	item.Model:PivotTo(root.CFrame * options.HoldOffset)
	item.Weld = Placement.weld(item.Model, root, options.HoldOffset)
	item.Holder = player

	WalkSpeed.setFactor(humanoid, "Carry", options.Speed)
	player:SetAttribute(ATTRIBUTE, options.Key)
	carries[player] = {
		Item = item,
		Humanoid = humanoid,
		Connections = {
			humanoid.Died:Connect(function()
				release(player, true)
			end),
			-- Duduk di kemudi butuh dua tangan.
			humanoid.Seated:Connect(function(active)
				if active then
					release(player, true)
				end
			end),
		},
	}
	if options.Taken then
		options.Taken(player)
	end
	return true
end

function CarryService:Place(player: Player): (boolean, string?)
	if not carries[player] then
		return false, "Invalid"
	end
	if not release(player, false) then
		return false, "NoGround"
	end
	return true, nil
end

-- Jatuhkan yang dibawa (pemain tumbang). Di laut benda kembali ke letak amannya.
function CarryService:Drop(player: Player)
	release(player, true)
end

-- Pindahkan benda ke `cframe` di darat, juga saat sedang dibawa.
function CarryService:MoveTo(item: Item, cframe: CFrame)
	if item.Holder then
		stopCarry(item.Holder)
	end
	settle(item, cframe, nil, true)
end

function CarryService:Remove(item: Item)
	if item.Holder then
		stopCarry(item.Holder)
	end
	detach(item)
	item.Model:Destroy()
end

-- ===== Siklus hidup =====

function CarryService:Init()
	local function watch(player: Player)
		-- Karakter dihapus tanpa mati (respawn paksa): bendanya jangan ikut terhapus.
		player.CharacterRemoving:Connect(function()
			release(player, true)
		end)
	end
	Players.PlayerAdded:Connect(watch)
	for _, player in Players:GetPlayers() do
		watch(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		release(player, true)
	end)
end

return CarryService
