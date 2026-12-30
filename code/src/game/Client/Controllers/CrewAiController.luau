--!strict
-- Kru AI di klien: kartu kru + menu 4 perintah (kiri layar), tombol All Aboard, prompt perintah di
-- dekat AI, dan penanda status / ucapan di atas kepalanya.
-- Data: ReplicatedStorage.CrewAi > Configuration per AI (kontrak di CrewAiService). Perintah: Remote "CrewAiAction".
-- Kontrak UI: ScreenGui "CrewAiHud" > ImageButton "CardTemplate" ("Icon", "CrewName", "CrewStatus", "ShortStatus",
--   "CrewHealth"); Frame "Crew" > "AllAboard", "List"; Frame "OrderMenu" > "Icon", "Title", "Ability", "Buttons" > "Follow", "Guard", "Loot", "Return", "OpenBag", "Feed".

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local InventoryClient = require(script.Parent.Parent.InventoryClient)
local Text = require(script.Parent.Parent.Text)
local Feed = require(script.Parent.Parent.Ui.Feed)
local Hud = require(script.Parent.Parent.Ui.Hud)
local Icons = require(script.Parent.Parent.Ui.Icons)
local Panels = require(script.Parent.Parent.Ui.Panels)
local InventoryPanelController = require(script.Parent.InventoryPanelController)

local UiConfig = Config.GameHud.CrewAi
local CrewText = Text.CrewAi
local LifeConfig = Config.Life

local TAG = "CrewAi"
local PANEL_NAME = "CrewAiOrders"
local ORDERS = { "Follow", "Guard", "Loot", "Return" }
local DOWNED_TINT = Color3.fromRGB(255, 176, 160)
local LIST_PADDING = 4 -- piksel; ruang untuk bilah gulir
local RAW_ERRORS = { Cooldown = true } -- tidak perlu dijelaskan ke pemain

type Entry = {
	Status: Configuration,
	Card: any,
	Name: string,
	SayUntil: number,
	Health: number, -- yang terakhir ditampilkan
}

local CrewAiController = {}

local folder: Folder
local gui: any
local root: any
local list: any
local menu: any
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
	menu.Title.Text = entry.Name
	menu.Icon.Image = Icons.image(entry.Status:GetAttribute("RoleId") :: string)
	menu.Ability.Text = abilityText(entry.Status)
	local current = entry.Status:GetAttribute("Order")
	for _, order in ORDERS do
		Hud.setSelected(menu.Buttons[order], order == current)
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
		InventoryPanelController:OpenCrewBag(model, entry.Status, CrewText.BagTitle:format(entry.Name))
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
	local card = Hud.clone(gui.CardTemplate, id, list)
	card.LayoutOrder = status:GetAttribute("Index")
	Hud.onTap(card, function()
		openMenu(id)
	end)
	local name = tostring(status:GetAttribute("DisplayName"))
	card.CrewName.Text = name
	card.Icon.Image = Icons.image(status:GetAttribute("RoleId") :: string)
	local entry: Entry = { Status = status, Card = card, Name = name, SayUntil = 0, Health = 0 }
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

-- PC: kartu berbaris ke bawah di bawah tombol All Aboard. HP: lingkaran ke samping, All Aboard di ujungnya.
local function layout()
	local count = 0
	for _ in entries do
		count += 1
	end
	root.Visible = count > 0
	local shown = math.min(count, UiConfig.VisibleCards)
	local compact = Hud.isCompact()
	local length = shown * (if compact then UiConfig.CompactCardStep else UiConfig.CardStep)
	local full = count * (if compact then UiConfig.CompactCardStep else UiConfig.CardStep)
	local cardSize = gui.CardTemplate.Size
	list.Layout.FillDirection = if compact then Enum.FillDirection.Horizontal else Enum.FillDirection.Vertical
	list.ScrollingDirection = if compact then Enum.ScrollingDirection.X else Enum.ScrollingDirection.Y
	list.ScrollBarThickness = if count > shown then LIST_PADDING else 0
	if compact then
		list.Size = UDim2.fromOffset(length, cardSize.Y.Offset + LIST_PADDING)
		list.CanvasSize = UDim2.fromOffset(full, 0)
	else
		list.Size = UDim2.fromOffset(cardSize.X.Offset + LIST_PADDING, length)
		list.CanvasSize = UDim2.fromOffset(0, full)
	end
	root.AllAboard.Position = UDim2.fromOffset(if compact then length + LIST_PADDING else 0, 0)
end

local function renderCards()
	for _, entry in entries do
		local status, card = entry.Status, entry.Card
		local health = (status:GetAttribute("Health") or 0) :: number
		local state = status:GetAttribute("State")
		card.CrewStatus.Text = statusText(status)
		-- Di HP tidak ada tempat untuk status; hanya hitung mundur tumbang yang ditulis.
		card.ShortStatus.Text = if state and Hud.isCompact()
			then CrewText.ShortState:format(secondsLeft(status))
			else ""
		if health < entry.Health then
			HudMotion.pop(card.CrewHealth, Config.HitFeedback.BarPop)
		end
		entry.Health = health
		Hud.setBar(card.CrewHealth, health / (status:GetAttribute("MaxHealth") or 1) :: number)
		local tint = if state then DOWNED_TINT else Color3.new(1, 1, 1)
		card.Art.ImageColor3 = tint
		card.Ring.ImageColor3 = tint
	end
end

-- Menjalankan `action` untuk AI yang menunya terbuka, lalu menutup menunya.
local function withSelected(action: (id: string) -> ())
	local id = selected
	closeMenu()
	if id then
		action(id)
	end
end

local function bindHud()
	gui = Hud.screen("CrewAiHud")
	root = Hud.find(gui, "Crew")
	list = Hud.find(root, "List")
	menu = Hud.find(gui, "OrderMenu")
	Hud.setText(root.AllAboard, CrewText.AllAboard)
	Hud.onClick(root.AllAboard, function()
		send("Return", nil)
	end)
	Hud.onClick(menu.CloseButton, closeMenu)
	local buttons = Hud.find(menu, "Buttons")
	for _, order in ORDERS do
		Hud.setText(buttons[order], CrewText.Orders[order])
		Hud.onClick(buttons[order], function()
			withSelected(function(id)
				send(order, id)
			end)
		end)
	end
	Hud.setText(buttons.OpenBag, CrewText.OpenBag)
	Hud.onClick(buttons.OpenBag, function()
		withSelected(openBag)
	end)
	-- Menu tetap terbuka supaya bisa memberi makan berkali-kali.
	Hud.setText(buttons.Feed, CrewText.Feed)
	Hud.onClick(buttons.Feed, function()
		if selected then
			feed(selected)
		end
	end)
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

	local prompt = Prompts.create(body, {
		Name = "OrderPrompt",
		ActionText = CrewText.Prompt,
		ObjectText = tostring(status:GetAttribute("DisplayName")),
		MaxActivationDistance = UiConfig.PromptDistance,
	})
	prompt.Triggered:Connect(function()
		openMenu(instance.Name)
	end)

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
				else `{entry.Name}\n{statusText(status)}`
			(prompt :: ProximityPrompt).Enabled = state == nil
		end
	end
end

function CrewAiController:Start()
	bindHud()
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
