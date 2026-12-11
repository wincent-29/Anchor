--!strict
-- Sistem animasi HUD & modal (KLIEN SAJA). Mengikuti vault References/Ref_UI_Animation_System:
--   * 4-Way HUD Retraction: container HUD yang didaftarkan keluar ke tepi asalnya saat modal terbuka.
--   * Modal: blur kamera + overlay gelap, bingkai "tilt-settle", sub-panel bertanda Attribute "MotionEdge"
--     meluncur dari tepinya, lalu konten "StaggerList" menyusul. Modal tidak bertumpuk: membuka modal baru
--     saat modal lain terbuka = swap (lama fade, baru turun dari atas).
--   * Popover kecil (tanpa menyingkirkan HUD), hover/press, tooltip (hanya keyboard & mouse).
--   * Utilitas: scrollTo (tab -> section), crossFade, pop & countTo (umpan balik angka),
--     screenTransition (tutup layar -> pindah kamera -> buka).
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
-- Posisi asli (dari Studio) objek yang dianimasikan posisinya; diambil saat pertama kali disentuh.
local homes: { [GuiObject]: UDim2 } = setmetatable({} :: any, { __mode = "k" })
local counters: { [TextLabel]: NumberValue } = setmetatable({} :: any, { __mode = "k" })

local overlayGui: ScreenGui? = nil
local transitionCover: Frame? = nil
local transitionBusy = false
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

local function cancel(object: Instance, slot: string)
	local slots = tweens[object]
	local tween = slots and slots[slot]
	if tween then
		tween:Cancel()
		slots[slot] = nil
	end
end

local function homeOf(object: GuiObject): UDim2
	local home = homes[object]
	if not home then
		home = object.Position
		homes[object] = home
	end
	return home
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

-- Sub-panel bertanda Attribute "MotionEdge" ("Top"/"Left"/"Right"/"Bottom") meluncur masuk dari tepinya
-- sejauh ukurannya sendiri (pola Shop/Classes: tab bar dari atas, preview dari kanan, dst.).
local function slideEdgePanels(modal: GuiObject)
	for _, object in modal:GetDescendants() do
		local edge = object:GetAttribute("MotionEdge")
		if object:IsA("GuiObject") and type(edge) == "string" then
			local home = homeOf(object)
			local size, margin = object.AbsoluteSize, Motion.EdgeMargin
			local offset = if edge == "Left"
				then UDim2.fromOffset(-(size.X + margin), 0)
				elseif edge == "Right" then UDim2.fromOffset(size.X + margin, 0)
				elseif edge == "Top" then UDim2.fromOffset(0, -(size.Y + margin))
				else UDim2.fromOffset(0, size.Y + margin)
			object.Position = home + offset
			play(object, "Edge", Motion.EdgePanel, { Position = home }, Motion.EdgePanelDelay)
		end
	end
end

local function animateIn(modal: GuiObject, swapping: boolean)
	local scale = motionScale(modal, "MotionScale")
	local home = homeOf(modal)
	modal.Visible = true
	if swapping then
		-- Swap: modal baru turun sedikit dari atas tanpa miring.
		cancel(scale, "Scale")
		cancel(modal, "Tilt")
		scale.Scale = 1
		modal.Rotation = 0
		modal.Position = home - UDim2.fromOffset(0, Motion.SwapDrop)
		play(modal, "Move", Motion.SwapIn, { Position = home })
	else
		-- Tilt-settle: skala kecil + miring tipis -> tegak dengan overshoot halus.
		cancel(modal, "Move")
		modal.Position = home
		scale.Scale = Motion.ModalStartScale
		modal.Rotation = Motion.ModalTilt
		play(scale, "Scale", Motion.ModalIn, { Scale = 1 })
		play(modal, "Tilt", Motion.ModalIn, { Rotation = 0 })
	end
	if modal:IsA("CanvasGroup") then
		modal.GroupTransparency = 1
		play(modal, "Fade", Motion.ModalFade, { GroupTransparency = 0 })
	end

	slideEdgePanels(modal)
	local list = modal:FindFirstChild("StaggerList", true)
	if list and list:IsA("GuiObject") then
		HudMotion.staggerIn(list, Motion.ContentDelay)
	end
end

local function animateOut(modal: GuiObject, motion: MotionInfo)
	local token = (closeTokens[modal] or 0) + 1
	closeTokens[modal] = token
	cancel(modal, "Move")
	local tween = play(motionScale(modal, "MotionScale"), "Scale", motion, { Scale = Motion.ModalStartScale })
	if modal:IsA("CanvasGroup") then
		play(modal, "Fade", motion, { GroupTransparency = 1 })
	end
	tween.Completed:Connect(function(state)
		-- Jangan sembunyikan jika modal sudah dibuka lagi selama animasi tutup.
		if state == Enum.PlaybackState.Completed and closeTokens[modal] == token then
			modal.Visible = false
			modal.Rotation = 0
			modal.Position = homeOf(modal)
		end
	end)
end

-- Buka modal: HUD menyingkir + blur/dim, bingkai tilt-settle, sub-panel tepi & StaggerList menyusul.
-- Jika modal lain sedang terbuka, modal itu di-swap keluar (tidak bertumpuk). `stack = true` hanya untuk
-- dialog kecil yang memang harus di atas modal lain (mis. konfirmasi).
function HudMotion.openModal(modal: GuiObject, stack: boolean?)
	if HudMotion.isOpen(modal) then
		return
	end
	local swapping = false
	if not stack and #modalStack > 0 then
		swapping = true
		for index = #modalStack, 1, -1 do
			local other = table.remove(modalStack, index) :: GuiObject
			animateOut(other, Motion.SwapOut)
		end
	end
	table.insert(modalStack, modal)
	closeTokens[modal] = (closeTokens[modal] or 0) + 1
	if #modalStack == 1 and not swapping then
		HudMotion.setHudHidden(true)
		setBackdrop(true)
	end
	animateIn(modal, swapping)
end

function HudMotion.closeModal(modal: GuiObject)
	local index = table.find(modalStack, modal)
	if not index then
		return
	end
	table.remove(modalStack, index)
	animateOut(modal, Motion.ModalOut)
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

-- ===== Navigasi & ganti isi =====

-- Gulir halus ScrollingFrame sampai `target` (anak di dalamnya) berada di awal area tampak.
-- Dipakai tab kategori (pola Shop) dan jalur hadiah horizontal.
function HudMotion.scrollTo(scroller: ScrollingFrame, target: GuiObject)
	local offset = target.AbsolutePosition - scroller.AbsolutePosition
	local maxPosition = scroller.AbsoluteCanvasSize - scroller.AbsoluteWindowSize
	local goal = scroller.CanvasPosition + offset
	goal = Vector2.new(
		math.clamp(goal.X, 0, math.max(maxPosition.X, 0)),
		math.clamp(goal.Y, 0, math.max(maxPosition.Y, 0))
	)
	play(scroller, "Scroll", Motion.ScrollTo, { CanvasPosition = goal })
end

-- Ganti isi panel dengan cross-fade singkat (pudar -> `update()` -> muncul). Tanpa CanvasGroup, isi
-- langsung diganti lalu diberi pop kecil agar perubahan tetap terasa.
function HudMotion.crossFade(panel: GuiObject, update: () -> ())
	if not panel:IsA("CanvasGroup") then
		update()
		HudMotion.pop(panel, 1.04)
		return
	end
	local tween = play(panel, "Cross", Motion.CrossFadeOut, { GroupTransparency = 1 })
	tween.Completed:Connect(function(state)
		if state == Enum.PlaybackState.Completed then
			update()
			play(panel, "Cross", Motion.CrossFadeIn, { GroupTransparency = 0 })
		end
	end)
end

-- ===== Umpan balik angka =====

-- "Pop": skala melonjak lalu kembali (angka hitung mundur, mata uang bertambah, hadiah).
function HudMotion.pop(object: GuiObject, peak: number?)
	local scale = motionScale(object, "PopScale")
	scale.Scale = peak or Motion.PopScale
	play(scale, "Pop", Motion.Pop, { Scale = 1 })
end

-- Hitung naik/turun teks angka dari `from` ke `to`; `format` mengubah angka bulat jadi teks.
function HudMotion.countTo(label: TextLabel, from: number, to: number, format: (number) -> string)
	local value = counters[label]
	if not value then
		local created = Instance.new("NumberValue")
		created.Changed:Connect(function(current)
			label.Text = format(math.round(current))
		end)
		counters[label] = created
		value = created
	end
	local counter = value :: NumberValue
	cancel(counter, "Count")
	counter.Value = from
	label.Text = format(from)
	play(counter, "Count", Motion.CountUp, { Value = to })
end

-- ===== Transisi layar penuh =====

local function ensureTransition(): Frame
	if transitionCover and transitionCover.Parent then
		return transitionCover
	end
	local gui = Instance.new("ScreenGui")
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.Name = "UiTransition"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = UiConfig.Layers.Transition

	local cover = Instance.new("Frame")
	cover.Name = "Cover"
	cover.BackgroundColor3 = Motion.ScreenColor
	cover.BackgroundTransparency = 1
	cover.BorderSizePixel = 0
	cover.Size = UDim2.fromScale(1, 1)
	cover.Visible = false
	cover.Parent = gui

	-- Glow hangat di tengah (seperti cahaya lentera); aktif hanya jika teksturnya sudah ada.
	local glow = Instance.new("ImageLabel")
	glow.Name = "Glow"
	glow.AnchorPoint = Vector2.new(0.5, 0.5)
	glow.Position = UDim2.fromScale(0.5, 0.5)
	glow.Size = UDim2.fromScale(0.8, 0.8)
	glow.SizeConstraint = Enum.SizeConstraint.RelativeYY
	glow.BackgroundTransparency = 1
	glow.Image = Motion.ScreenGlowImage
	glow.ImageColor3 = Motion.ScreenGlowColor
	glow.ImageTransparency = 1
	glow.Visible = Motion.ScreenGlowImage ~= ""
	glow.Parent = cover

	gui.Parent = playerGui()
	transitionCover = cover
	return cover
end

-- Tutup layar -> jalankan `onCovered` (pindah kamera, ganti scene) -> buka lagi. Tidak menahan pemanggil.
-- Mengembalikan false jika transisi lain masih berjalan.
function HudMotion.screenTransition(onCovered: () -> ()): boolean
	if transitionBusy then
		return false
	end
	transitionBusy = true
	local cover = ensureTransition()
	local glow = cover:FindFirstChild("Glow") :: ImageLabel
	task.spawn(function()
		cover.Visible = true
		play(glow, "Fade", Motion.ScreenFadeIn, { ImageTransparency = 0.4 })
		local fadeIn = play(cover, "Fade", Motion.ScreenFadeIn, { BackgroundTransparency = 0 })
		fadeIn.Completed:Wait()
		local ok, err = pcall(onCovered)
		if not ok then
			warn(`[HudMotion] screenTransition: {err}`)
		end
		task.wait(Motion.ScreenHold)
		play(glow, "Fade", Motion.ScreenFadeOut, { ImageTransparency = 1 })
		local fadeOut = play(cover, "Fade", Motion.ScreenFadeOut, { BackgroundTransparency = 1 })
		fadeOut.Completed:Wait()
		cover.Visible = false
		transitionBusy = false
	end)
	return true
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
