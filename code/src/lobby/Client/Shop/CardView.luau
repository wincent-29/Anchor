--!strict
-- Kartu item Shop: model asli di ViewportFrame dengan sudut tetap (ringan untuk HP: tidak berputar).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local CardConfig = Config.Shop.Card

local CardView = {}

function CardView.fill(viewport: ViewportFrame, model: Model?)
	viewport:ClearAllChildren()
	if not model then
		return
	end
	viewport.Ambient = CardConfig.Ambient
	viewport.LightColor = CardConfig.LightColor
	viewport.LightDirection = CardConfig.LightDirection

	model:PivotTo(model:GetPivot() - model:GetBoundingBox().Position)
	model.Parent = viewport

	local _, size = model:GetBoundingBox()
	local radius = size.Magnitude / 2
	local distance = radius / math.sin(math.rad(CardConfig.FieldOfView / 2)) * CardConfig.FitPadding
	local yaw, pitch = math.rad(CardConfig.Yaw), math.rad(CardConfig.Pitch)
	local direction = Vector3.new(math.sin(yaw) * math.cos(pitch), math.sin(pitch), math.cos(yaw) * math.cos(pitch))

	local camera = Instance.new("Camera")
	camera.FieldOfView = CardConfig.FieldOfView
	camera.CFrame = CFrame.lookAt(direction * distance, Vector3.zero)
	camera.Parent = viewport
	viewport.CurrentCamera = camera
end

return CardView
