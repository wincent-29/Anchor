--!strict
-- FoodService: makan Food dari Bag untuk memulihkan HP, atau memberikannya ke kru AI. Regenerasi HP bawaan Roblox dimatikan (Config) agar
-- Food punya fungsi.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local NoCooldown = require(ReplicatedStorage.GameShared.NoCooldown)
local CharacterCheck = require(script.Parent.Parent.World.CharacterCheck)
local CrewAiService = require(script.Parent.CrewAiService)
local InventoryService = require(script.Parent.InventoryService)

local FoodConfig = Config.Resources.Food

local FoodService = {}

local lastEat: { [Player]: number } = {}

local function onCharacter(character: Model)
	if FoodConfig.NaturalRegen then
		return
	end
	-- Skrip regenerasi bawaan bernama "Health" di dalam karakter.
	local regen = character:WaitForChild("Health", 10)
	if regen and regen:IsA("LuaSourceContainer") then
		regen:Destroy()
	end
end

local function onPlayer(player: Player)
	player.CharacterAdded:Connect(onCharacter)
	if player.Character then
		task.spawn(onCharacter, player.Character)
	end
end

function FoodService:Start()
	Players.PlayerAdded:Connect(onPlayer)
	Players.PlayerRemoving:Connect(function(player)
		lastEat[player] = nil
	end)
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
end

function FoodService:Eat(player: Player): (boolean, string?)
	local _, humanoid = CharacterCheck.aliveRoot(player)
	if not humanoid then
		return false, "Unavailable"
	end
	local now = os.clock()
	if now - (lastEat[player] or 0) < NoCooldown.seconds(player, FoodConfig.Cooldown) then
		return false, "Cooldown"
	end
	if humanoid.Health >= humanoid.MaxHealth then
		return false, "FullHealth"
	end
	if not InventoryService:Remove(player, "Food", 1) then
		return false, "NoFood"
	end
	lastEat[player] = now
	humanoid.Health = math.min(humanoid.Health + FoodConfig.HealAmount, humanoid.MaxHealth)
	return true, nil
end

-- Beri makan kru AI di dekat pemain dengan Food dari Bag-nya.
function FoodService:FeedCrew(player: Player, model: Model): (boolean, string?)
	if not CharacterCheck.aliveRoot(player) then
		return false, "Unavailable"
	end
	if not CharacterCheck.isNear(player, model:GetPivot().Position, Config.Resources.Bag.GiveDistance) then
		return false, "TooFar"
	end
	local now = os.clock()
	if now - (lastEat[player] or 0) < NoCooldown.seconds(player, FoodConfig.Cooldown) then
		return false, "Cooldown"
	end
	if InventoryService:GetSpendable(player, "Food") < 1 then
		return false, "NoFood"
	end
	local ok, problem = CrewAiService:Feed(model, FoodConfig.HealAmount)
	if ok then
		lastEat[player] = now
		InventoryService:Remove(player, "Food", 1)
	end
	return ok, problem
end

return FoodService
