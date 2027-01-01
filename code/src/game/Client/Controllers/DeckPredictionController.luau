--!strict
-- Kapal yang dipijak pemain lokal selalu diprediksi klien, sama seperti karakternya.
-- Mode Automatic kadang membiarkan kapal tertunda ±0,1 dtk di belakang server: karakter yang sudah diprediksi lalu berpijak
-- di dek yang "salah tempat", dikoreksi server tiap beberapa bingkai, dan bergetar saat melompat di kapal yang melaju.
-- Kapal terakhir tetap diprediksi sesudah ditinggalkan (melompat, mengemudi), sampai pemain naik kapal lain.

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local DECK_ATTRIBUTE = "DeckShip" -- nama kapal yang dipijak, diisi ShipSimulation
local HULL_TIMEOUT = 10 -- dtk menunggu lambung kapal yang baru dibuat

local DeckPredictionController = {}

local predicted: BasePart? = nil

local function predict(shipName: string)
	local folder = Workspace:FindFirstChild("Ships")
	local model = folder and folder:FindFirstChild(shipName)
	local hull = model and model:WaitForChild("Hull", HULL_TIMEOUT)
	if not hull or not hull:IsA("BasePart") or hull == predicted then
		return
	end
	if predicted and predicted.Parent then
		RunService:SetPredictionMode(predicted, Enum.PredictionMode.Automatic)
	end
	predicted = hull
	RunService:SetPredictionMode(hull, Enum.PredictionMode.On)
end

local function onCharacter(character: Model)
	local root = character:WaitForChild("HumanoidRootPart", HULL_TIMEOUT)
	if not root then
		return
	end
	local function update()
		local shipName = root:GetAttribute(DECK_ATTRIBUTE)
		if type(shipName) == "string" and shipName ~= "" then
			predict(shipName)
		end
	end
	root:GetAttributeChangedSignal(DECK_ATTRIBUTE):Connect(update)
	update()
end

function DeckPredictionController:Start()
	local player = Players.LocalPlayer
	player.CharacterAdded:Connect(onCharacter)
	if player.Character then
		task.spawn(onCharacter, player.Character)
	end
end

return DeckPredictionController
