--!strict
-- EnemyController: tampilan musuh di klien.
--  * Matikan prediksi fisika untuk model bertag "Enemy" / "EnemyShip" (server satu-satunya kebenaran; tanpa getar).
--  * Part "Body" musuh darat memerah selama Attribute "Attacking" = true (ancang-ancang pukulan).
--  * Pesan GameNotify { Type = "EnemyDefeated", Name, Gold } lewat Ui/Feed.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Net = require(ReplicatedStorage.Shared.Net)
local Text = require(script.Parent.Parent.Text)
local Feed = require(script.Parent.Parent.Ui.Feed)

local LAND_TAG = "Enemy"
local SHIP_TAG = "EnemyShip"
local WARN_COLOR = Color3.fromRGB(255, 196, 40) -- kuning: harus beda dari warna semua jenis musuh (Pirate merah)
local GAIN_COLOR = Color3.fromRGB(255, 214, 110)

local EnemyController = {}

local function disablePrediction(model: Instance)
	local ok = pcall(function()
		RunService:SetPredictionMode(model, Enum.PredictionMode.Off)
	end)
	if ok then
		return
	end
	-- Cadangan: matikan di tiap part bila Model sendiri tidak diterima.
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("BasePart") then
			pcall(function()
				RunService:SetPredictionMode(descendant, Enum.PredictionMode.Off)
			end)
		end
	end
end

-- Warna asli Body disimpan agar bisa dipulihkan.
local function watchAttack(model: Instance)
	local body = model:WaitForChild("Body", 10)
	if not body or not body:IsA("BasePart") then
		return
	end
	local original = body.Color
	local function update()
		body.Color = if model:GetAttribute("Attacking") == true then WARN_COLOR else original
	end
	model:GetAttributeChangedSignal("Attacking"):Connect(update)
	update()
end

local function onLand(model: Instance)
	disablePrediction(model)
	task.spawn(watchAttack, model)
end

local function track(tag: string, handler: (Instance) -> ())
	CollectionService:GetInstanceAddedSignal(tag):Connect(handler)
	for _, model in CollectionService:GetTagged(tag) do
		task.spawn(handler, model)
	end
end

function EnemyController:Start()
	track(LAND_TAG, onLand)
	track(SHIP_TAG, disablePrediction)
	Net.event("GameNotify").OnClientEvent:Connect(function(data)
		if type(data) == "table" and data.Type == "EnemyDefeated" then
			Feed.push(Text.Enemy.Gold:format(data.Name, data.Gold), GAIN_COLOR)
		end
	end)
end

return EnemyController
