--!strict
-- Sistem animasi HUD & modal (KLIEN SAJA). Mengikuti vault References/Ref_UI_Animation_System:
--   * 4-Way HUD Retraction: container HUD yang didaftarkan keluar ke tepi asalnya saat modal terbuka.
--   * Modal: blur kamera + overlay gelap, bingkai scale-in, konten menyusul (stagger).
--   * Popover kecil (tanpa menyingkirkan HUD), hover/press, tooltip (hanya keyboard & mouse).
-- Semua tween per objek disimpan per "slot" dan dibatalkan saat tween baru di slot yang sama dimulai,
-- sehingga klik/hover cepat tidak membuat UI macet di posisi tanggung.

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(script.Parent.Parent.Config)

local UiConfig = Config.Ui
local Motion = UiConfig.Motion

export type Edge = "Left" | "Right" | "Top" | "Bottom"

type MotionInfo = { Time: number, Style: Enum.EasingStyle, Direction: Enum.EasingDirection }

type Container = {
	Object: GuiObject,
	Edge: Edge,
	Home: UDim2,
}

local HudMotion = {}

local containers: { Container } = {}
local hudHidden = false
local modalStack: { GuiObject } = {}
local tweens: { [Instance]: { [string]: Tween } } = setmetatable({} :: any, { __mode = "k" })
local closeTokens: { [GuiObject]: number } = setmetatable({} :: any, { __mode = "k" })

local overlayGui: ScreenGui? = nil
local dimButton: TextButton? = nil
local tooltipLabel: TextLabel? = nil
local blur: BlurEffect? = nil

-- ===== Helper =====

local function tweenInfo(motion: MotionInfo, delay: number?): TweenInfo
	return TweenInfo.new(motion.Time, motion.Style, motion.Direction, 0, false, delay or 0)
end

-- Jalankan tween di slot tertentu; tween lama di slot yang sama dibatalkan dulu.
local function play(object: Instance, slot: string, motion: MotionInfo, goals: { [string]: any }, delay: number?): Tween
	local slots = tweens[object]
	if not slots then
		slots = {}
		tweens[object] = slots
	end
	local previous = slots[slot]
	if previous then
		previous:Cancel()
	end
	local tween = TweenService:Create(object, tweenInfo(motion, delay), goals)
	slots[slot] = tween
	tween:Play()
	return tween
end

-- UIScale khusus animasi (terpisah dari UIScale lain milik layout).
local function motionScale(object: GuiObject, name: string): UIScale
	local existing = object:FindFirstChild(name)
	if existing and existing:IsA("UIScale") then
		return existing
	end
	local scale = Instance.new("UIScale")
	scale.Name = name
	scale.Parent = object
	return scale
end

local function playerGui(): PlayerGui
	return Players.LocalPlayer:WaitForChild("PlayerGui") :: PlayerGui
end

local function usesPointer(): boolean
	return UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
end

local function ensureOverlay()
	if overlayGui then
		return
	end
	local gui = Instance.new("ScreenGui")
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.Name = "UiOverlay"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = UiConfig.Layers.Overlay

	-- Overlay gelap sekaligus area tap untuk menutup modal teratas (nyaman di HP).
	local dim = Instance.new("TextButton")
	dim.Name = "Dim"
	dim.Text = ""
	dim.AutoButtonColor = false
	dim.BackgroundColor3 = Color3.new(0, 0, 0)
	dim.BackgroundTransparency = 1
	dim.BorderSizePixel = 0
	dim.Size = UDim2.fromScale(1, 1)
	dim.Visible = false
	dim.Parent = gui
	dim.Activated:Connect(function()
		local top = modalStack[#modalStack]
		if top then
			HudMotion.closeModal(top)
		end
	end)

	local tipGui = Instance.new("ScreenGui")

	tipGui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	tipGui.Name = "UiTooltip"
	tipGui.ResetOnSpawn = false
	tipGui.IgnoreGuiInset = true
	tipGui.DisplayOrder = UiConfig.Layers.Tooltip

	local tip = Instance.new("TextLabel")
	tip.Name = "Tooltip"
	tip.AutomaticSize = Enum.AutomaticSize.X
	tip.Size = UDim2.fromOffset(0, 28)
	tip.BackgroundColor3 = Color3.fromRGB(58, 36, 16)
	tip.BackgroundTransparency = 1
	tip.TextTransparency = 1
	tip.TextColor3 = Color3.fromRGB(255, 243, 214)
	tip.Font = Enum.Font.Merriweather
	tip.TextSize = 15
	tip.Visible = false
	local padding = Instance.new("UIPadding")
	padding.PaddingLeft = UDim.new(0, 10)
	padding.PaddingRight = UDim.new(0, 10)
	padding.Parent = tip
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0, 6)
	corner.Parent = tip
	tip.Parent = tipGui

	local root = playerGui()
	gui.Parent = root
	tipGui.Parent = root
	overlayGui = gui
	dimButton = dim
	tooltipLabel = tip
end

local function ensureBlur(): BlurEffect
	local camera = Workspace.CurrentCamera
	if blur and blur.Parent == camera then
		return blur
	end
	local effect = Instance.new("BlurEffect")
	effect.Name = "UiBlur"
	effect.Size = 0
	effect.Parent = camera
	blur = effect
	return effect
end

-- Selisih posisi agar container benar-benar di luar layar pada tepi asalnya.
local function offscreenDelta(container: Container): UDim2
	local object = container.Object
	local viewport = (Workspace.CurrentCamera :: Camera).ViewportSize
	local position, size = object.AbsolutePosition, object.AbsoluteSize
	local margin = Motion.HudMargin
	if container.Edge == "Left" then
		return UDim2.fromOffset(-(position.X + size.X + margin), 0)
	elseif container.Edge == "Right" then
		return UDim2.fromOffset(viewport.X - position.X + margin, 0)
	elseif container.Edge == "Top" then
		-- AbsolutePosition tidak termasuk inset top bar Roblox, jadi tambahkan inset-nya.
		return UDim2.fromOffset(0, -(position.Y + size.Y + margin + GuiService:GetGuiInset().Y))
	end
	return UDim2.fromOffset(0, viewport.Y - position.Y + margin)
end

local function setBackdrop(active: boolean)
	ensureOverlay()
	local dim = dimButton :: TextButton
	if active then
		dim.Visible = true
		play(dim, "Dim", Motion.Backdrop, { BackgroundTransparency = Motion.DimTransparency })
		play(ensureBlur(), "Blur", Motion.Backdrop, { Size = Motion.BlurSize })
	else
		local tween = play(dim, "Dim", Motion.Backdrop, { BackgroundTransparency = 1 })
		tween.Completed:Connect(function(state)
			if state == Enum.PlaybackState.Completed and #modalStack == 0 then
				dim.Visible = false
			end
		end)
		play(ensureBlur(), "Blur", Motion.Backdrop, { Size = 0 })
	end
end

-- ===== HUD container =====

-- Daftarkan container HUD beserta tepi asalnya. Posisi saat ini dianggap posisi "rumah".
function HudMotion.register(object: GuiObject, edge: Edge)
	for _, container in containers do
		if container.Object == object then
			container.Edge = edge
			container.Home = object.Position
			return
		end
	end
	table.insert(containers, { Object = object, Edge = edge, Home = object.Position })
	if hudHidden then
		object.Position = object.Position + offscreenDelta(containers[#containers])
	end
end

-- Ubah posisi rumah container (misal saat layout berubah) tanpa merusak animasi.
function HudMotion.setHome(object: GuiObject, home: UDim2)
	for _, container in containers do
		if container.Object == object then
			container.Home = home
			if not hudHidden then
				object.Position = home
			end
		end
	end
end

function HudMotion.setHudHidden(hidden: boolean)
	if hidden == hudHidden then
		return
	end
	hudHidden = hidden
	for _, container in containers do
		local object = container.Object
		if object.Parent then
			local goal = if hidden then container.Home + offscreenDelta(container) else container.Home
			play(object, "Hud", Motion.HudSlide, { Position = goal })
		end
	end
end

function HudMotion.isHudHidden(): boolean
	return hudHidden
end

-- Skala otomatis container HUD mengikuti tinggi layar (acuan 1280x720).
function HudMotion.autoScale(object: GuiObject)
	local scale = motionScale(object, "AutoScale")
	local function update()
		local camera = Workspace.CurrentCamera
		if camera then
			scale.Scale = math.clamp(camera.ViewportSize.Y / UiConfig.ReferenceHeight, UiConfig.MinHudScale, 1)
		end
	end
	update()
	local camera = Workspace.CurrentCamera
	if camera then
		camera:GetPropertyChangedSignal("ViewportSize"):Connect(update)
	end
end

-- ===== Modal =====

function HudMotion.isOpen(modal: GuiObject): boolean
	return table.find(modalStack, modal) ~= nil
end

-- Buka modal: HUD menyingkir + blur/dim, bingkai scale-in, konten bertanda "StaggerList" menyusul.
function HudMotion.openModal(modal: GuiObject)
	if HudMotion.isOpen(modal) then
		return
	end
	table.insert(modalStack, modal)
	closeTokens[modal] = (closeTokens[modal] or 0) + 1
	if #modalStack == 1 then
		HudMotion.setHudHidden(true)
		setBackdrop(true)
	end

	local scale = motionScale(modal, "MotionScale")
	scale.Scale = Motion.ModalStartScale
	modal.Visible = true
	play(scale, "Scale", Motion.ModalIn, { Scale = 1 }, Motion.ModalDelay)
	if modal:IsA("CanvasGroup") then
		modal.GroupTransparency = 1
		play(modal, "Fade", Motion.ModalIn, { GroupTransparency = 0 }, Motion.ModalDelay)
	end

	local list = modal:FindFirstChild("StaggerList", true)
	if list and list:IsA("GuiObject") then
		HudMotion.staggerIn(list, Motion.ContentDelay)
	end
end

function HudMotion.closeModal(modal: GuiObject)
	local index = table.find(modalStack, modal)
	if not index then
		return
	end
	table.remove(modalStack, index)
	local token = (closeTokens[modal] or 0) + 1
	closeTokens[modal] = token

	local scale = motionScale(modal, "MotionScale")
	local tween = play(scale, "Scale", Motion.ModalOut, { Scale = Motion.ModalStartScale })
	if modal:IsA("CanvasGroup") then
		play(modal, "Fade", Motion.ModalOut, { GroupTransparency = 1 })
	end
	tween.Completed:Connect(function(state)
		-- Jangan sembunyikan jika modal sudah dibuka lagi selama animasi tutup.
		if state == Enum.PlaybackState.Completed and closeTokens[modal] == token then
			modal.Visible = false
		end
	end)

	if #modalStack == 0 then
		setBackdrop(false)
		HudMotion.setHudHidden(false)
	end
end

function HudMotion.toggleModal(modal: GuiObject)
	if HudMotion.isOpen(modal) then
		HudMotion.closeModal(modal)
	else
		HudMotion.openModal(modal)
	end
end

-- ===== Popover (menu kecil, HUD tetap di tempat) =====

local openPopovers: { [GuiObject]: boolean } = setmetatable({} :: any, { __mode = "k" })

function HudMotion.isPopoverOpen(popover: GuiObject): boolean
	return openPopovers[popover] == true
end

function HudMotion.showPopover(popover: GuiObject)
	openPopovers[popover] = true
	closeTokens[popover] = (closeTokens[popover] or 0) + 1
	local scale = motionScale(popover, "MotionScale")
	scale.Scale = Motion.PopoverStartScale
	popover.Visible = true
	play(scale, "Scale", Motion.PopoverIn, { Scale = 1 })
	local list = popover:FindFirstChild("StaggerList", true)
	if list and list:IsA("GuiObject") then
		HudMotion.staggerIn(list, 0)
	end
end

function HudMotion.hidePopover(popover: GuiObject)
	if not openPopovers[popover] then
		return
	end
	openPopovers[popover] = nil
	local token = (closeTokens[popover] or 0) + 1
	closeTokens[popover] = token
	local tween = play(motionScale(popover, "MotionScale"), "Scale", Motion.PopoverOut, {
		Scale = Motion.PopoverStartScale,
	})
	tween.Completed:Connect(function(state)
		if state == Enum.PlaybackState.Completed and closeTokens[popover] == token then
			popover.Visible = false
		end
	end)
end

function HudMotion.togglePopover(popover: GuiObject)
	if openPopovers[popover] then
		HudMotion.hidePopover(popover)
	else
		HudMotion.showPopover(popover)
	end
end

-- ===== Staggered list =====

-- Anak GuiObject di dalam `list` muncul berurutan (maks StaggerMaxItems): UIScale membesar dan
-- anak bernama "Content" (bila ada) meluncur dari kiri. Posisi item sendiri tidak disentuh, jadi
-- aman dipakai di dalam UIListLayout.
function HudMotion.staggerIn(list: GuiObject, startDelay: number)
	local items = {}
	for _, child in list:GetChildren() do
		if child:IsA("GuiObject") and child.Visible then
			table.insert(items, child)
		end
	end
	table.sort(items, function(a, b)
		return a.LayoutOrder < b.LayoutOrder
	end)
	for index, item in items do
		if index > Motion.StaggerMaxItems then
			break
		end
		local delay = startDelay + (index - 1) * Motion.StaggerDelay
		local scale = motionScale(item, "StaggerScale")
		scale.Scale = 0.85
		play(scale, "Stagger", Motion.Stagger, { Scale = 1 }, delay)
		local content = item:FindFirstChild("Content")
		if content and content:IsA("GuiObject") then
			local home = content.Position
			content.Position = home - UDim2.fromOffset(Motion.StaggerOffset, 0)
			play(content, "Stagger", Motion.Stagger, { Position = home }, delay)
		end
	end
end

-- ===== Micro-interactions =====

-- Hover (keyboard & mouse saja) + umpan balik tekan + tooltip opsional.
function HudMotion.bindButton(button: GuiButton, tooltip: string?)
	local scale = motionScale(button, "HoverScale")
	local hovering = false

	local function hideTip()
		local tip = tooltipLabel
		if tip and tip:GetAttribute("Owner") == button:GetFullName() then
			play(tip, "Tip", Motion.Tooltip, { BackgroundTransparency = 1, TextTransparency = 1 })
		end
	end

	button.MouseEnter:Connect(function()
		if not usesPointer() then
			return
		end
		hovering = true
		play(scale, "Hover", Motion.Hover, { Scale = Motion.HoverScale })
		if tooltip then
			ensureOverlay()
			local tip = tooltipLabel :: TextLabel
			tip.Text = tooltip
			tip:SetAttribute("Owner", button:GetFullName())
			local position = button.AbsolutePosition
			local size = button.AbsoluteSize
			local inset = GuiService:GetGuiInset()
			local x = position.X + size.X + Motion.TooltipOffset
			local y = position.Y + inset.Y + size.Y / 2 - 14
			tip.Position = UDim2.fromOffset(x - Motion.TooltipOffset, y)
			tip.Visible = true
			play(tip, "Tip", Motion.Tooltip, {
				Position = UDim2.fromOffset(x, y),
				BackgroundTransparency = 0.1,
				TextTransparency = 0,
			})
		end
	end)
	button.MouseLeave:Connect(function()
		hovering = false
		play(scale, "Hover", Motion.Hover, { Scale = 1 })
		hideTip()
	end)
	button.MouseButton1Down:Connect(function()
		play(scale, "Hover", Motion.Press, { Scale = Motion.PressScale })
	end)
	button.Activated:Connect(function()
		hideTip()
		play(scale, "Hover", Motion.Hover, { Scale = if hovering then Motion.HoverScale else 1 })
	end)
end

return HudMotion
