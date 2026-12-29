--!strict
-- GoldService: Gold tiap pemain selama sesi ini (tidak disimpan ke profil; hilang saat sesi berakhir).
-- Saldo disimpan per UserId, jadi pemain yang terputus lalu masuk lagi tidak kehilangan Gold.
-- Kontrak: Attribute Player "Gold" = salinan saldo untuk tampilan klien.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local FreeResources = require(ReplicatedStorage.GameShared.FreeResources)
local Guard = require(ReplicatedStorage.Shared.Utils.Guard)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local GameSessionService = require(script.Parent.GameSessionService)

local GoldService = {}

local balances: { [number]: number } = {}

local function onMember(player: Player)
	balances[player.UserId] = balances[player.UserId] or Config.Gold.StartingAmount
	player:SetAttribute("Gold", balances[player.UserId])
end

local function balanceOf(player: Player): number
	return balances[player.UserId] or 0
end

local function change(player: Player, delta: number)
	balances[player.UserId] = balanceOf(player) + delta
	player:SetAttribute("Gold", balances[player.UserId])
end

-- ===== API Publik (server) =====

-- Gold yang bisa dibelanjakan (tanpa batas saat alat uji Full Resource menyala).
function GoldService:Get(player: Player): number
	return FreeResources.gold(player, balanceOf(player))
end

function GoldService:Add(player: Player, amount: number)
	change(player, math.max(amount, 0))
end

-- true bila saldo cukup dan sudah dikurangi.
function GoldService:Spend(player: Player, amount: number): boolean
	if amount < 0 or GoldService:Get(player) < amount then
		return false
	end
	if not FreeResources.isOn(player) then
		change(player, -amount)
	end
	return true
end

-- Permintaan klien: { Target: Player, Amount: number }.
function GoldService:Give(player: Player, request: any): (boolean, string?)
	local target, amount = request.Target, request.Amount
	if
		target == player
		or not GameSessionService:IsMember(target)
		or not Guard.isOneOf(amount, Config.Gold.GiveAmounts)
	then
		return false, "Invalid"
	end
	local root = CharacterCheck.aliveRoot(target)
	if not root or not CharacterCheck.isNear(player, root.Position, Config.Resources.Bag.GiveDistance) then
		return false, "TooFar"
	end
	if not GoldService:Spend(player, amount) then
		return false, "NotEnoughGold"
	end
	GoldService:Add(target, amount)
	Net.event("GameNotify"):FireClient(target, { Type = "GoldReceived", From = player.DisplayName, Amount = amount })
	return true, nil
end

-- ===== Siklus hidup =====

function GoldService:Init()
	GameSessionService:OnMember(onMember)
end

return GoldService
