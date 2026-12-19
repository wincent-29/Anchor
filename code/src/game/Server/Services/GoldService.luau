--!strict
-- GoldService: Gold tiap pemain selama sesi ini (tidak disimpan ke profil; hilang saat sesi berakhir).
-- Saldo disimpan per UserId, jadi pemain yang terputus lalu masuk lagi tidak kehilangan Gold.
-- Kontrak: Attribute Player "Gold" = salinan saldo untuk tampilan klien.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Guard = require(ReplicatedStorage.Shared.Utils.Guard)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local GameSessionService = require(script.Parent.GameSessionService)

local GoldService = {}

local balances: { [number]: number } = {}

local function onMember(player: Player)
	balances[player.UserId] = balances[player.UserId] or Config.Gold.StartingAmount
	player:SetAttribute("Gold", balances[player.UserId])
end

local function change(player: Player, delta: number)
	balances[player.UserId] = GoldService:Get(player) + delta
	player:SetAttribute("Gold", balances[player.UserId])
end

-- ===== API Publik (server) =====

function GoldService:Get(player: Player): number
	return balances[player.UserId] or 0
end

function GoldService:Add(player: Player, amount: number)
	change(player, math.max(amount, 0))
end

-- Seperti Add, tetapi pemiliknya boleh sedang terputus (saldonya menunggu sampai ia kembali).
function GoldService:AddTo(userId: number, amount: number)
	local player = Players:GetPlayerByUserId(userId)
	if player then
		GoldService:Add(player, amount)
	elseif balances[userId] then
		balances[userId] += math.max(amount, 0)
	end
end

-- true bila saldo cukup dan sudah dikurangi.
function GoldService:Spend(player: Player, amount: number): boolean
	if amount < 0 or GoldService:Get(player) < amount then
		return false
	end
	change(player, -amount)
	return true
end

-- Anggota kru yang sedang ada di server (penerima bagian hasil jual).
function GoldService:GetReceivers(): { Player }
	local receivers: { Player } = {}
	for _, player in Players:GetPlayers() do
		if GameSessionService:IsMember(player) then
			table.insert(receivers, player)
		end
	end
	return receivers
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
	GameSessionService.MemberJoined:Connect(onMember)
end

function GoldService:Start()
	for _, player in GoldService:GetReceivers() do
		onMember(player)
	end
end

return GoldService
