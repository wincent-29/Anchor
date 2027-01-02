--!strict
-- EnemyController: tampilan musuh di klien.
--  * Matikan prediksi fisika untuk model bertag "Enemy" / "EnemyShip" / "AllyShip" / "FortGuard" (server satu-satunya kebenaran; tanpa getar).
--  * Selama Attribute "Attacking" = true (ancang-ancang pukulan) atau "Gun" = "Aim" (membidik) Part "Body" greybox menguning; musuh bermodel
--    memakai garis tepi (Highlight) sampai animasinya ada (Config.EnemyAnimations). Gerak & kematian: Enemies/EnemyAnimator.
--  * Pesan GameNotify { Type = "EnemyDefeated", Name, Gold } lewat Ui/Feed.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Text = require(script.Parent.Parent.Text)
local EnemyAnimator = require(script.Parent.Parent.Enemies.EnemyAnimator)
local EnemyShots = require(script.Parent.Parent.Enemies.EnemyShots)
local Feed = require(script.Parent.Parent.Ui.Feed)

local LAND_TAG = "Enemy"
local SHIP_TAG = "EnemyShip"
local ALLY_TAG = "AllyShip"
local GUARD_TAG = "FortGuard"
local WARN_COLOR = Color3.fromRGB(255, 196, 40) -- kuning: harus beda dari warna semua jenis musuh (Pirate merah)
local WARN_FILL = 0.65 -- tembus pandang isi Highlight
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

local function watchRig(model: Instance)
	local mark: Highlight? = nil
	local function update()
		if mark then
			mark:Destroy()
			mark = nil
		end
		if model:GetAttribute("Attacking") == true or model:GetAttribute("Gun") == "Aim" then
			local highlight = Instance.new("Highlight")
			highlight.DepthMode = Enum.HighlightDepthMode.Occluded
			highlight.FillColor = WARN_COLOR
			highlight.FillTransparency = WARN_FILL
			highlight.OutlineColor = WARN_COLOR
			highlight.Parent = model
			mark = highlight
		end
	end
	model:GetAttributeChangedSignal("Attacking"):Connect(update)
	model:GetAttributeChangedSignal("Gun"):Connect(update)
end

-- Warna asli Body disimpan agar bisa dipulihkan.
local function watchAttack(model: Instance)
	if not model:WaitForChild("HumanoidRootPart", 10) then
		return
	end
	local body = model:FindFirstChild("Body")
	if not body or not body:IsA("BasePart") then
		if not Config.EnemyAnimations.Sets[model:GetAttribute("EnemyId") :: string] then
			watchRig(model)
		end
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
	task.spawn(EnemyAnimator.track, model)
	EnemyShots.track(model)
end

local function track(tag: string, handler: (Instance) -> ())
	CollectionService:GetInstanceAddedSignal(tag):Connect(handler)
	for _, model in CollectionService:GetTagged(tag) do
		task.spawn(handler, model)
	end
end

function EnemyController:Start()
	EnemyAnimator.start()
	EnemyShots.start()
	track(LAND_TAG, onLand)
	track(SHIP_TAG, disablePrediction)
	track(ALLY_TAG, disablePrediction)
	track(GUARD_TAG, disablePrediction)
	Net.event("GameNotify").OnClientEvent:Connect(function(data)
		if type(data) ~= "table" then
			return
		end
		if data.Type == "EnemyDefeated" then
			Feed.push(Text.Enemy.Gold:format(data.Name, data.Gold), GAIN_COLOR)
		elseif data.Type == "WreckageSalvaged" and type(data.Items) == "table" then
			local parts = {}
			for _, resource in Config.Resources.Order do
				local amount = data.Items[resource]
				if type(amount) == "number" and amount > 0 then
					local item = (Config.Resources.Items :: any)[resource]
					local label = if item then item.DisplayName else resource
					table.insert(parts, `+{amount} {label}`)
				end
			end
			if #parts > 0 then
				Feed.push(Text.Enemy.WreckageSalvaged:format(table.concat(parts, ", ")), GAIN_COLOR)
			end
		end
	end)
end

return EnemyController
