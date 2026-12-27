--!strict
-- Captain's Wheel: tahan (ikon, C, atau R3), geser ke kiri / kanan, lepas. Kiri = Sail to Mark, kanan = Combat; sisi yang
-- sedang berjalan berubah menjadi Take Over. Lepas di tengah = batal. Hanya terlihat di atas kapal.
-- Data & perintah: ShipOrderService. Gambar: Ui/WheelDial. Angka: GameHudConfig.ShipWheel.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local UiSound = require(ReplicatedStorage.Shared.Ui.UiSound)
local ActionClient = require(script.Parent.Parent.ActionClient)
local Activity = require(script.Parent.Parent.Activity)
local GameInput = require(script.Parent.Parent.GameInput)
local ShipAboard = require(script.Parent.Parent.ShipAboard)
local Text = require(script.Parent.Parent.Text)
local Feed = require(script.Parent.Parent.Ui.Feed)
local WheelDial = require(script.Parent.Parent.Ui.WheelDial)

local HudConfig = Config.GameHud
local WheelConfig = HudConfig.ShipWheel
local OrderText = Text.ShipOrders

type Hold = {
	Pointer: InputObject?, -- mouse / sentuhan yang menekan ikon; nil = tombol keyboard / gamepad
	Start: Vector2,
	Offset: number, -- geseran mendatar sejauh ini (piksel)
}

local ShipWheelController = {}

local request = ActionClient.new("ShipOrder")
local dial: WheelDial.WheelDial
local state: Configuration
local hold: Hold? = nil
local picked: WheelDial.Side? = nil
local stickX = 0
local elapsed = 0

local function compact(): boolean
	local camera = Workspace.CurrentCamera
	local view = if camera then camera.ViewportSize else Vector2.new(1280, 720)
	return math.min(view.X, view.Y) < HudConfig.CompactShortestSide
end

local function sizes(): (number, number)
	if compact() then
		return WheelConfig.CompactIdleSize, WheelConfig.CompactOpenSize
	end
	return WheelConfig.IdleSize, WheelConfig.OpenSize
end

local function layout()
	local slot = if compact() then HudConfig.Hotbar.CompactSlotSize else HudConfig.Hotbar.SlotSize
	dial.Root.Position = UDim2.new(0.5, 0, 1, -(HudConfig.Hotbar.BottomMargin + slot + WheelConfig.Gap))
	if not hold then
		local idle = sizes()
		dial.Root.Size = UDim2.fromOffset(idle, idle / 2)
	end
end

-- ===== Isi pilihan =====

local function order(): string
	return (state:GetAttribute("Order") or "None") :: string
end

local function takeOver(): WheelDial.Option
	return { Title = OrderText.TakeOver, Detail = OrderText.Details.TakeOver, Enabled = true, Active = true }
end

local function sailOption(): WheelDial.Option
	if order() == "Sail" then
		return takeOver()
	end
	local name = state:GetAttribute("MarkName")
	local detail = if type(name) ~= "string"
		then OrderText.Details.NoMark
		elseif name == "" then OrderText.Details.SeaMark
		else name
	return { Title = OrderText.Sail, Detail = detail, Enabled = type(name) == "string", Active = false }
end

local function combatOption(): WheelDial.Option
	if order() == "Combat" then
		return takeOver()
	end
	local ready = state:GetAttribute("CanFight") == true
	local threats = (state:GetAttribute("Threats") or 0) :: number
	local detail = if not ready
		then OrderText.Details.NeedsCrew
		elseif threats > 0 then OrderText.Details.Threats:format(threats)
		else OrderText.Details.NoThreats
	return { Title = OrderText.Combat, Detail = detail, Enabled = ready, Active = false }
end

local function statusText(): string
	local text = OrderText.Status[(state:GetAttribute("Status") or "") :: string]
	if text then
		return if text:find("%%d") then text:format((state:GetAttribute("Distance") or 0) :: number) else text
	end
	return if UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse then OrderText.Key else ""
end

local function refresh()
	dial:setOption("Left", sailOption())
	dial:setOption("Right", combatOption())
	dial:setStatus(statusText())
end

-- ===== Menahan & memilih =====

local function choose(side: WheelDial.Side?)
	if side ~= picked then
		picked = side
		dial:pick(side)
		if side then
			UiSound.play("Hover")
		end
	end
end

local function beginHold(pointer: InputObject?)
	if hold or not dial.Root.Visible then
		return
	end
	local start = if pointer
		then Vector2.new(pointer.Position.X, pointer.Position.Y)
		else UserInputService:GetMouseLocation()
	hold = { Pointer = pointer, Start = start, Offset = 0 }
	picked = nil
	refresh()
	local idle, open = sizes()
	dial:setOpen(true, idle, open)
	UiSound.play("Open")
end

local function endHold(cancel: boolean)
	if not hold then
		return
	end
	hold = nil
	local side = picked
	picked = nil
	local idle, open = sizes()
	dial:setOpen(false, idle, open)
	if cancel or not side then
		return
	end
	local running = order()
	local action = if side == "Left" then "Sail" else "Combat"
	UiSound.play("Click")
	task.spawn(request, if running == action then "TakeOver" else action)
end

local function trackHold(current: Hold)
	local pointer = current.Pointer
	if pointer then
		local position = if pointer.UserInputType == Enum.UserInputType.Touch
			then pointer.Position.X
			else UserInputService:GetMouseLocation().X
		current.Offset = position - current.Start.X
	elseif UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
		current.Offset = if math.abs(stickX) >= WheelConfig.StickDeadZone
			then math.sign(stickX) * WheelConfig.DeadZone * 2
			else 0
	elseif UserInputService.MouseBehavior ~= Enum.MouseBehavior.Default then
		-- Kursor terkunci (shiftlock / kemudi): jumlahkan gerakannya. Dibatasi supaya mudah kembali ke tengah.
		local limit = WheelConfig.DeadZone * 2
		current.Offset = math.clamp(current.Offset + UserInputService:GetMouseDelta().X, -limit, limit)
	else
		current.Offset = UserInputService:GetMouseLocation().X - current.Start.X
	end
	choose(
		if current.Offset <= -WheelConfig.DeadZone
			then "Left"
			elseif current.Offset >= WheelConfig.DeadZone then "Right"
			else nil
	)
end

local function bindInput()
	GameInput.onPressed("ShipWheel", function()
		beginHold(nil)
	end)
	GameInput.onReleased("ShipWheel", function()
		if hold and not hold.Pointer then
			endHold(false)
		end
	end)
	dial.Grip.InputBegan:Connect(function(input)
		if
			input.UserInputType == Enum.UserInputType.MouseButton1
			or (input.UserInputType == Enum.UserInputType.Touch and input.UserInputState == Enum.UserInputState.Begin)
		then
			beginHold(input)
			-- Posisi awal mouse disamakan dengan GetMouseLocation (InputObject tidak menghitung topbar).
			if hold and input.UserInputType == Enum.UserInputType.MouseButton1 then
				hold.Start = UserInputService:GetMouseLocation()
			end
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if hold and hold.Pointer == input then
			endHold(input.UserInputState == Enum.UserInputState.Cancel)
		end
	end)
	UserInputService.InputChanged:Connect(function(input)
		if input.KeyCode == Enum.KeyCode.Thumbstick2 then
			stickX = input.Position.X
		end
	end)
end

local function onNotify(data: any)
	if type(data) == "table" and data.Type == "FleetRepair" then
		Feed.push(if data.Event == "Done" then OrderText.FleetRepaired else Text.Errors.NotEnoughGold)
		return
	elseif type(data) ~= "table" or data.Type ~= "ShipOrder" then
		return
	end
	local name = data.Name
	local text = if data.Event == "Arrived"
			and name
			and name ~= ""
		then OrderText.Events.ArrivedAt:format(name)
		else (OrderText.Events[data.Event] or ""):gsub("%%s", name or "")
	if text ~= "" then
		Feed.push(text)
	end
end

function ShipWheelController:Start()
	state = ReplicatedStorage:WaitForChild("ShipOrders") :: Configuration
	local gui = Greybox.screen("ShipWheelHud", { DisplayOrder = 3 })
	dial = WheelDial.new(gui)
	layout()
	refresh()
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	gui.Enabled = Activity.showsHud(gui.Name)

	bindInput()
	Net.event("GameNotify").OnClientEvent:Connect(onNotify)
	Activity.Changed:Connect(function()
		if not Activity.allowsInput("ShipWheel") then
			endHold(true)
		end
	end)
	RunService.RenderStepped:Connect(function(dt)
		if hold then
			trackHold(hold)
		end
		elapsed += dt
		if elapsed < WheelConfig.UpdateInterval then
			return
		end
		elapsed = 0
		dial.Root.Visible = ShipAboard.find() ~= nil
		if not dial.Root.Visible then
			endHold(true)
			return
		end
		layout()
		refresh()
	end)
end

return ShipWheelController
