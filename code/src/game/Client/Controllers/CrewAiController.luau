--!strict
-- Kru AI di klien: kartu kru + menu 4 perintah (kiri layar, di bawah minimap), tombol All Aboard, prompt perintah di
-- dekat AI, dan penanda status / ucapan di atas kepalanya. GREYBOX.
-- Data: ReplicatedStorage.CrewAi > Configuration per AI (kontrak di CrewAiService). Perintah: Remote "CrewAiAction".
-- Kontrak UI final: ScreenGui "CrewAiHud" > Frame "Crew" > "AllAboard", "List" > "<Id>" (Name, Status, Health);
--   Frame "OrderMenu" > "Title", "Ability", "Buttons" > "Follow", "Guard", "Loot", "Return", "OpenBag", "Feed".

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local InventoryClient = require(script.Parent.Parent.InventoryClient)
local Text = require(script.Parent.Parent.Text)
local Feed = require(script.Parent.Parent.Ui.Feed)
local Panels = require(script.Parent.Parent.Ui.Panels)
local InventoryPanelController = require(script.Parent.InventoryPanelController)

local HudConfig = Config.GameHud
local UiConfig = HudConfig.CrewAi
local CrewText = Text.CrewAi
local LifeConfig = Config.Life

local TAG = "CrewAi"
local PANEL_NAME = "CrewAiOrders"
local ORDERS = { "Follow", "Guard", "Loot", "Return" }
local MARGIN = 8
local RAW_ERRORS = { Cooldown = true } -- tidak perlu dijelaskan ke pemain

type Entry = {
	Status: Configuration,
	Card: TextButton,
	Name: TextLabel,
	State: TextLabel,
	Health: Frame,
	SayUntil: number,
}

local CrewAiController = {}

local folder: Folder
local root: Frame
local list: ScrollingFrame
local menu: Frame
local menuTitle: TextLabel
local menuAbility: TextLabel
local menuButtons: { [string]: TextButton } = {}
local selected: string? = nil -- Id AI yang menunya terbuka
local entries: { [string]: Entry } = {}
local elapsed = 0

local function secondsLeft(status: Configuration): number
	local endsAt = status:GetAttribute("StateEndsAt")
	return if type(endsAt) == "number" then math.max(math.ceil(endsAt - Workspace:GetServerTimeNow()), 0) else 0
end

-- ===== Perintah =====

local function closeMenu()
	selected = nil
	menu.Visible = false
	Panels.closed(PANEL_NAME)
end

local function abilityText(status: Configuration): string
	local role = Config.AICrew.Roles[status:GetAttribute("RoleId") :: string]
	local parts: { string } = {}
	for name, value in (if role then role.Ability else {}) :: { [string]: number } do
		local format = CrewText.Abilities[name]
		if format then
			table.insert(parts, format:format(if name:match("Chance$") then math.round(value * 100) else value))
		end
	end
	return table.concat(parts, "\n")
end

local function refreshMenu()
	local entry = if selected then entries[selected] else nil
	if not entry then
		return
	end
	menuTitle.Text = entry.Name.Text
	menuAbility.Text = abilityText(entry.Status)
	local current = entry.Status:GetAttribute("Order")
	for order, button in menuButtons do
		button.BackgroundColor3 = if order == current then Greybox.Colors.Primary else Greybox.Colors.Button
	end
end

local function openMenu(id: string)
	if selected == id then
		closeMenu()
		return
	end
	Panels.opened(PANEL_NAME, closeMenu)
	selected = id
	menu.Visible = true
	refreshMenu()
end

-- `id` nil = semua AI.
local function send(order: string, id: string?)
	local ok, result = pcall(function()
		return Net.func("CrewAiAction"):InvokeServer(order, id)
	end)
	if ok and type(result) == "table" and not result.Ok and not RAW_ERRORS[result.Error] then
		Feed.push(CrewText.Errors[result.Error] or CrewText.Errors.Failed)
	end
end

-- ===== Tas & makanan =====

-- Model AI bila pemain cukup dekat untuk memberi / mengambil; kalau tidak, pesan "terlalu jauh".
local function nearbyModel(id: string): Model?
	local character = Players.LocalPlayer.Character
	for _, model in CollectionService:GetTagged(TAG) do
		if model.Name == id and model:IsA("Model") and character then
			local distance = (model:GetPivot().Position - character:GetPivot().Position).Magnitude
			if distance <= Config.Resources.Bag.GiveDistance then
				return model
			end
		end
	end
	Feed.push(Text.Errors.TooFar)
	return nil
end

local function openBag(id: string)
	local entry = entries[id]
	local model = nearbyModel(id)
	if entry and model then
		InventoryPanelController:OpenCrewBag(model, entry.Status, CrewText.BagTitle:format(entry.Name.Text))
	end
end

local function feed(id: string)
	local model = nearbyModel(id)
	if model then
		InventoryClient.request("FeedCrew", model)
	end
end

-- ===== Kartu =====

local function statusText(status: Configuration): string
	local state = status:GetAttribute("State")
	if state then
		return (CrewText.States[state :: string] or "%d"):format(secondsLeft(status))
	end
	local key = status:GetAttribute("Status")
	return CrewText.Status[key :: string] or ""
end

local function addEntry(status: Configuration)
	local id = status.Name
	local card = Greybox.button(id, "", function()
		openMenu(id)
	end, { LayoutOrder = status:GetAttribute("Index") }, list)
	local name = Greybox.label("CrewName", tostring(status:GetAttribute("DisplayName")), {
		Size = UDim2.fromScale(1, 0.5),
		TextXAlignment = Enum.TextXAlignment.Left,
	}, card)
	local state = Greybox.label("CrewStatus", "", {
		Position = UDim2.fromScale(0, 0.5),
		Size = UDim2.fromScale(1, 0.4),
		TextXAlignment = Enum.TextXAlignment.Left,
	}, card)
	local health = Greybox.frame("CrewHealth", {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, 0, 1, 4),
		Size = UDim2.new(1, 0, 0, 4),
		BackgroundColor3 = Greybox.Colors.Primary,
	}, card)
	local entry: Entry = { Status = status, Card = card, Name = name, State = state, Health = health, SayUntil = 0 }
	entries[id] = entry
	status:GetAttributeChangedSignal("SayCount"):Connect(function()
		entry.SayUntil = os.clock() + UiConfig.SaySeconds
	end)
end

local function removeEntry(id: string)
	local entry = entries[id]
	if entry then
		entry.Card:Destroy()
		entries[id] = nil
	end
	if selected == id then
		closeMenu()
	end
end

local function layout()
	local camera = Workspace.CurrentCamera
	local view = if camera then camera.ViewportSize else Vector2.new(1280, 720)
	local compact = math.min(view.X, view.Y) < HudConfig.CompactShortestSide
	local minimap = if compact then HudConfig.Minimap.CompactSize else HudConfig.Minimap.Size
	local width = if compact then UiConfig.CompactWidth else UiConfig.Width
	local height = if compact then UiConfig.CompactCardHeight else UiConfig.CardHeight
	local top = minimap + MARGIN * 2
	local count = 0
	for _, entry in entries do
		entry.Card.Size = UDim2.new(1, 0, 0, height)
		count += 1
	end
	root.Visible = count > 0
	root.Position = UDim2.fromOffset(MARGIN, top)
	-- Paling rendah sampai tengah layar; separuh bawah milik joystick HP. Sisanya digulir.
	local listHeight = math.min(count * (height + UiConfig.Gap), math.max(view.Y / 2 - top, height + UiConfig.Gap))
	root.Size = UDim2.fromOffset(width, height + UiConfig.Gap + listHeight)
	list.Position = UDim2.fromOffset(0, height + UiConfig.Gap)
	list.Size = UDim2.new(1, 0, 1, -height - UiConfig.Gap);
	(root:FindFirstChild("AllAboard") :: TextButton).Size = UDim2.new(1, 0, 0, height)
	menu.Position = UDim2.fromOffset(MARGIN + width + UiConfig.Gap, top)
end

local function renderCards()
	for _, entry in entries do
		local status = entry.Status
		local ratio = ((status:GetAttribute("Health") or 0) :: number)
			/ (status:GetAttribute("MaxHealth") or 1) :: number
		entry.State.Text = statusText(status)
		entry.Health.Size = UDim2.new(math.clamp(ratio, 0, 1), 0, 0, 4)
		entry.Card.BackgroundColor3 = if status:GetAttribute("State")
			then Greybox.Colors.Danger
			else Greybox.Colors.Panel
	end
end

-- Teks tombol greybox membesar mengikuti tombolnya; dibatasi supaya seukuran teks kartu.
local function limitText(button: TextButton)
	local limit = Instance.new("UITextSizeConstraint")
	limit.MaxTextSize = UiConfig.ButtonTextSize
	limit.Parent = button
end

local function build()
	local gui = Instance.new("ScreenGui")
	gui.Name = "CrewAiHud"
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	root = Greybox.frame("Crew", { BackgroundTransparency = 1, Visible = false }, gui)
	limitText(Greybox.button("AllAboard", CrewText.AllAboard, function()
		send("Return", nil)
	end, { BackgroundColor3 = Greybox.Colors.Primary }, root))
	list = Greybox.list("List", {}, root)
	local gap = list:FindFirstChildOfClass("UIListLayout")
	if gap then
		gap.Padding = UDim.new(0, UiConfig.Gap)
	end

	menu = Greybox.frame("OrderMenu", {
		Size = UDim2.fromOffset(UiConfig.MenuWidth, 0),
		AutomaticSize = Enum.AutomaticSize.Y,
		Visible = false,
	}, gui)
	local stack = Instance.new("UIListLayout")
	stack.Padding = UDim.new(0, UiConfig.Gap)
	stack.SortOrder = Enum.SortOrder.LayoutOrder
	stack.Parent = menu
	menuTitle = Greybox.label("Title", "", { LayoutOrder = 0, Size = UDim2.new(1, 0, 0, 22) }, menu)
	menuAbility = Greybox.label("Ability", "", { LayoutOrder = 1, Size = UDim2.new(1, 0, 0, 30) }, menu)
	local abilityLimit = Instance.new("UITextSizeConstraint")
	abilityLimit.MaxTextSize = UiConfig.AbilityTextSize
	abilityLimit.Parent = menuAbility
	local rows = math.ceil((#ORDERS + 2) / 2)
	local buttons = Greybox.frame("Buttons", {
		LayoutOrder = 2,
		BackgroundTransparency = 1,
		Size = UDim2.new(1, 0, 0, rows * (UiConfig.MenuButtonHeight + UiConfig.Gap)),
	}, menu)
	local grid = Instance.new("UIGridLayout")
	grid.CellSize = UDim2.new(0.5, -UiConfig.Gap / 2, 0, UiConfig.MenuButtonHeight)
	grid.CellPadding = UDim2.fromOffset(UiConfig.Gap, UiConfig.Gap)
	grid.SortOrder = Enum.SortOrder.LayoutOrder
	grid.Parent = buttons
	for index, order in ORDERS do
		menuButtons[order] = Greybox.button(order, CrewText.Orders[order], function()
			local id = selected
			closeMenu()
			if id then
				send(order, id)
			end
		end, { LayoutOrder = index }, buttons)
		limitText(menuButtons[order])
	end
	limitText(Greybox.button("OpenBag", CrewText.OpenBag, function()
		local id = selected
		closeMenu()
		if id then
			openBag(id)
		end
	end, { LayoutOrder = #ORDERS + 1 }, buttons))
	-- Menu tetap terbuka supaya bisa memberi makan berkali-kali.
	limitText(Greybox.button("Feed", CrewText.Feed, function()
		if selected then
			feed(selected)
		end
	end, { LayoutOrder = #ORDERS + 2 }, buttons))
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
end

-- ===== Model di dunia =====

-- Di darat server satu-satunya kebenaran; di dek badannya menyatu dengan kapal, jadi ikut prediksi kapal.
local function updatePrediction(model: Instance, status: Instance)
	pcall(function()
		RunService:SetPredictionMode(
			model,
			if status:GetAttribute("Mode") == "Ship" then Enum.PredictionMode.Automatic else Enum.PredictionMode.Off
		)
	end)
end

local function onModel(instance: Instance)
	local body = instance:WaitForChild("HumanoidRootPart", 10)
	local status = folder:WaitForChild(instance.Name, 10)
	if not body or not body:IsA("BasePart") or not status then
		return
	end
	status:GetAttributeChangedSignal("Mode"):Connect(function()
		updatePrediction(instance, status)
	end)
	updatePrediction(instance, status)

	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "OrderPrompt"
	prompt.ActionText = CrewText.Prompt
	prompt.ObjectText = tostring(status:GetAttribute("DisplayName"))
	prompt.KeyboardKeyCode = UiConfig.PromptKey
	prompt.GamepadKeyCode = UiConfig.PromptGamepadKey
	prompt.MaxActivationDistance = UiConfig.PromptDistance
	prompt.RequiresLineOfSight = false
	prompt.Triggered:Connect(function()
		openMenu(instance.Name)
	end)
	prompt.Parent = body

	local marker = Instance.new("BillboardGui")
	marker.Name = "CrewAiMarker"
	marker.AlwaysOnTop = true
	marker.Size = UDim2.fromOffset(UiConfig.MarkerSize.X, UiConfig.MarkerSize.Y)
	marker.StudsOffsetWorldSpace = Vector3.new(0, UiConfig.MarkerHeight, 0)
	Greybox.label("Label", "", { Size = UDim2.fromScale(1, 1), TextStrokeTransparency = 0.4 }, marker)
	marker.Parent = body
end

local function renderMarkers()
	for _, model in CollectionService:GetTagged(TAG) do
		local entry = entries[model.Name]
		local body = model:FindFirstChild("HumanoidRootPart")
		local marker = body and body:FindFirstChild("CrewAiMarker")
		local label = marker and marker:FindFirstChild("Label")
		local prompt = body and body:FindFirstChild("OrderPrompt")
		if entry and marker and marker:IsA("BillboardGui") and label and label:IsA("TextLabel") and prompt then
			local status = entry.Status
			local state = status:GetAttribute("State")
			local say = status:GetAttribute("Say")
			marker.Enabled = state ~= "Dead"
			marker.MaxDistance = if state == "Downed" then LifeConfig.MarkerDistance else UiConfig.MarkerDistance
			label.TextColor3 = if state then Color3.fromRGB(255, 130, 120) else Greybox.Colors.Text
			label.Text = if not state
					and type(say) == "string"
					and os.clock() < entry.SayUntil
				then CrewText.Say[say] or ""
				else `{entry.Name.Text}\n{statusText(status)}`
			(prompt :: ProximityPrompt).Enabled = state == nil
		end
	end
end

function CrewAiController:Start()
	build()
	folder = ReplicatedStorage:WaitForChild(TAG) :: Folder
	folder.ChildAdded:Connect(function(status)
		addEntry(status :: Configuration)
	end)
	folder.ChildRemoved:Connect(function(status)
		removeEntry(status.Name)
	end)
	for _, status in folder:GetChildren() do
		addEntry(status :: Configuration)
	end
	CollectionService:GetInstanceAddedSignal(TAG):Connect(onModel)
	for _, model in CollectionService:GetTagged(TAG) do
		task.spawn(onModel, model)
	end

	RunService.Heartbeat:Connect(function(dt)
		elapsed += dt
		if elapsed < UiConfig.UpdateInterval then
			return
		end
		elapsed = 0
		layout()
		renderCards()
		renderMarkers()
		refreshMenu()
	end)
end

return CrewAiController
