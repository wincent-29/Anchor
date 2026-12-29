--!strict
-- Ucapan taktik NPC (balon pendek di atas kepala) dan, untuk pengujian, state + skor otaknya.
-- Data: Attribute Model bertag "Enemy" / "FortGuard" "SquadSay" & "SquadSayCount"; "SquadState" & "SquadScores" selama
--   Attribute Workspace "DevSquadStates" = true (juga Tag "CrewAi"). Ucapan Crew AI: CrewAiController.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local Text = require(script.Parent.Parent.Text)

local UiConfig = Config.GameHud.Squad
local SAY_TAGS = { "Enemy", "FortGuard" }
local STATE_TAGS = { "Enemy", "FortGuard", "CrewAi" }
local DEBUG_NAME = "SquadDebug"
local STATE_COLORS: { [string]: Color3 } = {
	Attack = Color3.fromRGB(255, 110, 90),
	Shoot = Color3.fromRGB(255, 160, 70),
	Circle = Color3.fromRGB(255, 226, 120),
	Recover = Color3.fromRGB(130, 200, 255),
	Cover = Color3.fromRGB(150, 240, 150),
}

local SquadController = {}

local function billboard(name: string, model: Instance, size: any, height: number): BillboardGui?
	local root = model:FindFirstChild("HumanoidRootPart")
	if not root or not root:IsA("BasePart") then
		return nil
	end
	local gui = Instance.new("BillboardGui")
	gui.Name = name
	gui.Size = UDim2.fromOffset(size.X, size.Y)
	gui.StudsOffsetWorldSpace = Vector3.new(0, root.Size.Y / 2 + height, 0)
	gui.MaxDistance = UiConfig.MaxDistance
	gui.LightInfluence = 0
	gui.Parent = root
	return gui
end

local function say(model: Instance)
	local key = model:GetAttribute("SquadSay") :: string
	local species = Config.Enemies.Land[model:GetAttribute("EnemyId") :: string]
	-- Skeleton & Drowned tidak bicara: hanya tanda.
	local wordless = species ~= nil and UiConfig.Wordless[species.Species] == true
	local text = (if wordless then Text.Squad.Signs else Text.Squad.Say)[key]
	local gui = if text then billboard("SquadSay", model, UiConfig.BubbleSize, UiConfig.BubbleHeight) else nil
	if not gui then
		return
	end
	local bubble = Greybox.label("Bubble", text, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromScale(0, 1),
		AutomaticSize = Enum.AutomaticSize.X,
		TextScaled = false,
		TextSize = UiConfig.BubbleTextSize,
		BackgroundColor3 = Color3.fromRGB(232, 226, 210),
		BackgroundTransparency = 0.25,
		TextColor3 = Color3.fromRGB(52, 40, 32),
	}, gui)
	local padding = Instance.new("UIPadding")
	padding.PaddingLeft = UDim.new(0, 8)
	padding.PaddingRight = UDim.new(0, 8)
	padding.Parent = bubble
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 6)
	corner.Parent = bubble
	task.delay(UiConfig.SaySeconds, function()
		gui:Destroy()
	end)
end

local function track(tag: string, handler: (model: Instance) -> ())
	CollectionService:GetInstanceAddedSignal(tag):Connect(handler)
	for _, model in CollectionService:GetTagged(tag) do
		task.spawn(handler, model)
	end
end

local function renderState(model: Instance)
	local root = model:FindFirstChild("HumanoidRootPart")
	local old = root and root:FindFirstChild(DEBUG_NAME)
	local state = model:GetAttribute("SquadState")
	if Workspace:GetAttribute("DevSquadStates") ~= true or type(state) ~= "string" then
		if old then
			old:Destroy()
		end
		return
	end
	local gui = old or billboard(DEBUG_NAME, model, UiConfig.DebugSize, UiConfig.DebugHeight)
	if not gui then
		return
	end
	local label = gui:FindFirstChild("Label")
		or Greybox.label("Label", "", {
			Size = UDim2.fromScale(1, 1),
			TextStrokeTransparency = 0.3,
		}, gui);
	(label :: TextLabel).Text = `{state}\n{model:GetAttribute("SquadScores")}`
	(label :: TextLabel).TextColor3 = STATE_COLORS[state] or Color3.new(1, 1, 1)
end

function SquadController:Start()
	for _, tag in SAY_TAGS do
		track(tag, function(model)
			model:GetAttributeChangedSignal("SquadSayCount"):Connect(function()
				say(model)
			end)
		end)
	end
	for _, tag in STATE_TAGS do
		track(tag, function(model)
			model:GetAttributeChangedSignal("SquadScores"):Connect(function()
				renderState(model)
			end)
		end)
	end
	Workspace:GetAttributeChangedSignal("DevSquadStates"):Connect(function()
		for _, tag in STATE_TAGS do
			for _, model in CollectionService:GetTagged(tag) do
				renderState(model)
			end
		end
	end)
end

return SquadController
