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
local UiSound = require(script.Parent.UiSound)

local UiConfig = Config.Ui
local Motion = UiConfig.Motion

export type Edge = "Left" | "Right" | "Top" | "Bottom"
-- Isi tooltip: teks tetap, atau fungsi yang dibaca saat kursor masuk (nil = tanpa tooltip).
-- Mendukung RichText & beberapa baris; sisi tampil bisa dipaksa lewat Attribute "TooltipSide" pada objek.
export type Tooltip = string | () -> string?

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
local counterFormats: { [TextLabel]: (number) -> string } = setmetatable({} :: any, { __mode = "k" })
-- Alasan HUD ditahan tersembunyi selain modal (mis. bar Staging di atas kapal).
local hudHolds: { [string]: boolean } = {}

local overlayGui: ScreenGui? = nil
local transitionCover: Frame? = nil
local transitionBusy = false
local dimButton: TextButton? = nil
local tooltipLabel: TextLabel? = nil
local tooltipOwner: GuiObject? = nil
local tooltipOwnerGone: RBXScriptConnection? = nil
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

-- Roblox hanya memakai SATU UIScale per objek. Karena itu semua skala (AutoScale, Motion, Stagger, Hover, Pop)
-- adalah faktor terpisah (NumberValue) di bawah satu UIScale, dan hasilnya dikalikan. UIScale bawaan Studio
-- (mis. "AutoScale" di LobbyHud) dipakai ulang; nilainya diambil alih oleh kode.
local function motionScale(object: GuiObject, name: string): NumberValue
	local scale = object:FindFirstChildWhichIsA("UIScale")
	if not scale then
		local created = Instance.new("UIScale")
		created.Name = "MotionScale"
		created.Parent = object
		scale = created
	end
	local target = scale :: UIScale
	local existing = target:FindFirstChild(name)
	if existing then
		return existing :: NumberValue
	end
	local factor = Instance.new("NumberValue")
	factor.Name = name
	factor.Value = 1
	factor.Parent = target
	factor.Changed:Connect(function()
		local product = 1
		for _, child in target:GetChildren() do
			if child:IsA("NumberValue") then
				product *= child.Value
			end
		end
		target.Scale = product
	end)
	return factor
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
	tip.AutomaticSize = Enum.AutomaticSize.XY
	tip.Size = UDim2.new()
	tip.RichText = true
	tip.LineHeight = Motion.TooltipLineHeight
	tip.TextWrapped = true
	tip.TextXAlignment = Enum.TextXAlignment.Left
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
	padding.PaddingTop = UDim.new(0, Motion.TooltipPaddingY)
	padding.PaddingBottom = UDim.new(0, Motion.TooltipPaddingY)
	padding.Parent = tip
	local limit = Instance.new("UISizeConstraint")
	limit.MaxSize = Vector2.new(Motion.TooltipMaxWidth, math.huge)
	limit.Parent = tip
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
	-- Dihitung dari posisi rumah, bukan posisi saat ini (container bisa sedang di luar layar / di tengah tween).
	local moved = object.Position - container.Home
	local position = object.AbsolutePosition - Vector2.new(moved.X.Offset, moved.Y.Offset)
	local size = object.AbsoluteSize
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
	homes[object] = home
	for _, container in containers do
		if container.Object == object then
			container.Home = home
			if not hudHidden then
				object.Position = home
			end
			return
		end
	end
	object.Position = home
end

-- Skala layout (bukan animasi) yang dihitung pemanggil sendiri; digabung dengan skala animasi.
function HudMotion.setLayoutScale(object: GuiObject, value: number)
	motionScale(object, "AutoScale").Value = value
end

function HudMotion.setHudHidden(hidden: boolean)
	hidden = hidden or next(hudHolds) ~= nil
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

-- Tahan HUD tetap tersembunyi tanpa modal (mis. selama Staging); dilepas dengan held = false.
function HudMotion.holdHud(reason: string, held: boolean)
	hudHolds[reason] = if held then true else nil
	HudMotion.setHudHidden(#modalStack > 0)
end

function HudMotion.isHudHidden(): boolean
	return hudHidden
end

-- Skala otomatis container HUD mengikuti ukuran layar (acuan 1280x720). Di HP, container yang punya
-- Attribute "CompactPosition" (UDim2) dan/atau "CompactAnchorPoint" (Vector2) pindah ke posisi ringkas itu
-- agar tidak menabrak joystick; nilainya diatur langsung di Studio.
function HudMotion.autoScale(object: GuiObject)
	local scale = motionScale(object, "AutoScale")
	local normalPosition, normalAnchor = object.Position, object.AnchorPoint
	local compactPosition = object:GetAttribute("CompactPosition")
	local compactAnchor = object:GetAttribute("CompactAnchorPoint")
	local wasCompact = false

	local function update()
		local camera = Workspace.CurrentCamera
		if not camera then
			return
		end
		local viewport = camera.ViewportSize
		local fit = math.min(viewport.X / UiConfig.ReferenceWidth, viewport.Y / UiConfig.ReferenceHeight)
		scale.Value = math.clamp(fit, UiConfig.MinHudScale, 1)

		local compact = math.min(viewport.X, viewport.Y) < UiConfig.CompactMaxSide
		if compact == wasCompact then
			return
		end
		wasCompact = compact
		if typeof(compactAnchor) == "Vector2" then
			object.AnchorPoint = if compact then compactAnchor else normalAnchor
		end
		if typeof(compactPosition) == "UDim2" then
			local position = if compact then compactPosition else normalPosition
			homes[object] = position
			if not hudHidden then
				object.Position = position
			end
			HudMotion.setHome(object, position)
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

local function edgeOffset(object: GuiObject, edge: Edge): UDim2
	local size, margin = object.AbsoluteSize, Motion.EdgeMargin
	if edge == "Left" then
		return UDim2.fromOffset(-(size.X + margin), 0)
	elseif edge == "Right" then
		return UDim2.fromOffset(size.X + margin, 0)
	elseif edge == "Top" then
		return UDim2.fromOffset(0, -(size.Y + margin))
	end
	return UDim2.fromOffset(0, size.Y + margin)
end

-- Sub-panel bertanda Attribute "MotionEdge" ("Top"/"Left"/"Right"/"Bottom") meluncur masuk dari tepinya
-- sejauh ukurannya sendiri (pola Shop/Classes: tab bar dari atas, preview dari kanan, dst.).
local function slideEdgePanels(modal: GuiObject)
	for _, object in modal:GetDescendants() do
		local edge = object:GetAttribute("MotionEdge")
		if object:IsA("GuiObject") and type(edge) == "string" then
			local home = homeOf(object)
			object.Position = home + edgeOffset(object, edge :: Edge)
			play(object, "Edge", Motion.EdgePanel, { Position = home }, Motion.EdgePanelDelay)
		end
	end
end

-- Layar penuh yang memperlihatkan dunia 3D (Attribute "KeepWorldVisible", mis. Shop dengan panggung 3D):
-- tanpa blur/dim dan tanpa tilt; hanya sub-panel tepi yang meluncur. Dibuka di balik screenTransition.
local function keepsWorld(modal: GuiObject): boolean
	return modal:GetAttribute("KeepWorldVisible") == true
end

local function animateIn(modal: GuiObject, swapping: boolean)
	local scale = motionScale(modal, "ModalScale")
	local home = homeOf(modal)
	modal.Visible = true
	if keepsWorld(modal) then
		cancel(scale, "Scale")
		cancel(modal, "Tilt")
		cancel(modal, "Move")
		scale.Value = 1
		modal.Rotation = 0
		modal.Position = home
	elseif swapping then
		-- Swap: modal baru turun sedikit dari atas tanpa miring.
		cancel(scale, "Scale")
		cancel(modal, "Tilt")
		scale.Value = 1
		modal.Rotation = 0
		modal.Position = home - UDim2.fromOffset(0, Motion.SwapDrop)
		play(modal, "Move", Motion.SwapIn, { Position = home })
	else
		-- Tilt-settle: skala kecil + miring tipis -> tegak dengan overshoot halus.
		cancel(modal, "Move")
		modal.Position = home
		scale.Value = Motion.ModalStartScale
		modal.Rotation = Motion.ModalTilt
		play(scale, "Scale", Motion.ModalIn, { Value = 1 })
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
	HudMotion.hideTooltip()
	local token = (closeTokens[modal] or 0) + 1
	closeTokens[modal] = token
	if keepsWorld(modal) then
		modal.Visible = false
		return
	end
	cancel(modal, "Move")
	local tween = play(motionScale(modal, "ModalScale"), "Scale", motion, { Value = Motion.ModalStartScale })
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
	UiSound.play("Open")
	table.insert(modalStack, modal)
	closeTokens[modal] = (closeTokens[modal] or 0) + 1
	if #modalStack == 1 and not swapping then
		HudMotion.setHudHidden(true)
		if not keepsWorld(modal) then
			setBackdrop(true)
		end
	end
	animateIn(modal, swapping)
end

function HudMotion.closeModal(modal: GuiObject)
	local index = table.find(modalStack, modal)
	if not index then
		return
	end
	UiSound.play("Close")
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
	UiSound.play("Open")
	openPopovers[popover] = true
	closeTokens[popover] = (closeTokens[popover] or 0) + 1
	local scale = motionScale(popover, "ModalScale")
	scale.Value = Motion.PopoverStartScale
	popover.Visible = true
	play(scale, "Scale", Motion.PopoverIn, { Value = 1 })
	local list = popover:FindFirstChild("StaggerList", true)
	if list and list:IsA("GuiObject") then
		HudMotion.staggerIn(list, 0)
	end
end

function HudMotion.hidePopover(popover: GuiObject)
	if not openPopovers[popover] then
		return
	end
	UiSound.play("Close")
	openPopovers[popover] = nil
	local token = (closeTokens[popover] or 0) + 1
	closeTokens[popover] = token
	local tween = play(motionScale(popover, "ModalScale"), "Scale", Motion.PopoverOut, {
		Value = Motion.PopoverStartScale,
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
		scale.Value = 0.85
		play(scale, "Stagger", Motion.Stagger, { Value = 1 }, delay)
		local content = item:FindFirstChild("Content")
		if content and content:IsA("GuiObject") then
			local home = homeOf(content)
			content.Position = home - UDim2.fromOffset(Motion.StaggerOffset, 0)
			play(content, "Stagger", Motion.Stagger, { Position = home }, delay)
		end
	end
end

-- ===== Panel tepi tanpa modal =====

-- Panel meluncur masuk/keluar dari tepinya tanpa blur/dim (bar Staging, toast).
function HudMotion.slideIn(object: GuiObject, edge: Edge)
	closeTokens[object] = (closeTokens[object] or 0) + 1
	local home = homeOf(object)
	if not object.Visible then
		object.Position = home + edgeOffset(object, edge)
		object.Visible = true
	end
	play(object, "Edge", Motion.EdgePanel, { Position = home })
end

function HudMotion.slideOut(object: GuiObject, edge: Edge)
	if not object.Visible then
		return
	end
	local token = (closeTokens[object] or 0) + 1
	closeTokens[object] = token
	HudMotion.hideTooltip()
	local tween = play(object, "Edge", Motion.EdgePanelOut, { Position = homeOf(object) + edgeOffset(object, edge) })
	tween.Completed:Connect(function(state)
		if state == Enum.PlaybackState.Completed and closeTokens[object] == token then
			object.Visible = false
			object.Position = homeOf(object)
		end
	end)
end

-- Geser penanda pilihan (segmen/tab) ke posisi baru.
function HudMotion.slideTo(object: GuiObject, position: UDim2)
	play(object, "Segment", Motion.Segment, { Position = position })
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
	HudMotion.hideTooltip()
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
	scale.Value = peak or Motion.PopScale
	play(scale, "Pop", Motion.Pop, { Value = 1 })
end

-- Hitung naik/turun teks angka dari `from` ke `to`; `format` mengubah angka bulat jadi teks.
function HudMotion.countTo(label: TextLabel, from: number, to: number, format: (number) -> string)
	counterFormats[label] = format
	local value = counters[label]
	if not value then
		local created = Instance.new("NumberValue")
		created.Changed:Connect(function(current)
			label.Text = counterFormats[label](math.round(current))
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

local function showTooltip(owner: GuiObject, content: Tooltip)
	local text = if type(content) == "function" then content() else content
	if not text or text == "" then
		return
	end
	ensureOverlay()
	local tip = tooltipLabel :: TextLabel
	tip.Text = text
	tooltipOwner = owner
	if tooltipOwnerGone then
		tooltipOwnerGone:Disconnect()
	end
	-- Baris daftar bisa dihancurkan saat data berubah; tooltip tidak boleh tertinggal.
	tooltipOwnerGone = owner.Destroying:Connect(function()
		HudMotion.hideTooltip(owner)
	end)

	local camera = Workspace.CurrentCamera
	local viewport = if camera
		then camera.ViewportSize
		else Vector2.new(UiConfig.ReferenceWidth, UiConfig.ReferenceHeight)
	local position = owner.AbsolutePosition + Vector2.new(0, GuiService:GetGuiInset().Y)
	local size = owner.AbsoluteSize
	local center = position + size * 0.5
	local offset = Motion.TooltipOffset

	local side = owner:GetAttribute("TooltipSide")
	if type(side) ~= "string" then
		side = if owner.AbsolutePosition.Y < Motion.TooltipTopMaxY
			then "Bottom"
			elseif center.X > viewport.X * 0.5 then "Left"
			else "Right"
	end

	local goal, slide
	if side == "Top" or side == "Bottom" then
		-- Anchor mengikuti letak di layar supaya tooltip tidak keluar dari tepi kiri/kanan.
		local ratio = math.clamp(center.X / math.max(viewport.X, 1), 0, 1)
		local down = side == "Bottom"
		tip.AnchorPoint = Vector2.new(ratio, if down then 0 else 1)
		goal =
			Vector2.new(position.X + size.X * ratio, if down then position.Y + size.Y + offset else position.Y - offset)
		slide = Vector2.new(0, if down then -offset else offset)
	else
		local toLeft = side == "Left"
		tip.AnchorPoint = Vector2.new(if toLeft then 1 else 0, 0.5)
		goal = Vector2.new(if toLeft then position.X - offset else position.X + size.X + offset, center.Y)
		slide = Vector2.new(if toLeft then offset else -offset, 0)
	end

	tip.Position = UDim2.fromOffset(goal.X + slide.X, goal.Y + slide.Y)
	tip.Visible = true
	play(tip, "Tip", Motion.Tooltip, {
		Position = UDim2.fromOffset(goal.X, goal.Y),
		BackgroundTransparency = Motion.TooltipTransparency,
		TextTransparency = 0,
	})
end

-- Sembunyikan tooltip; bila `owner` diisi, hanya jika tooltip itu miliknya.
function HudMotion.hideTooltip(owner: GuiObject?)
	if not tooltipOwner or (owner and owner ~= tooltipOwner) then
		return
	end
	tooltipOwner = nil
	if tooltipOwnerGone then
		tooltipOwnerGone:Disconnect()
		tooltipOwnerGone = nil
	end
	play(tooltipLabel :: TextLabel, "Tip", Motion.Tooltip, { BackgroundTransparency = 1, TextTransparency = 1 })
end

-- Teks aman untuk RichText (nama pemain boleh mengandung "<" atau "&").
function HudMotion.escape(text: string): string
	return (text:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"))
end

-- Tooltip bertajuk: judul tebal + baris penjelasan di bawahnya.
function HudMotion.tip(title: string, ...: string): string
	local lines = { `<font color="{Motion.TooltipTitleColor}"><b>{HudMotion.escape(title)}</b></font>` }
	for _, line in { ... } do
		table.insert(lines, HudMotion.escape(line))
	end
	return table.concat(lines, "\n")
end

-- Hover halus + tooltip opsional untuk panel/kartu non-tombol (keyboard & mouse saja).
function HudMotion.bindHover(object: GuiObject, tooltip: Tooltip?, hoverScale: number?)
	local scale = motionScale(object, "HoverScale")
	local targetScale = hoverScale or Motion.CardHoverScale

	object.MouseEnter:Connect(function()
		if not usesPointer() then
			return
		end
		play(scale, "Hover", Motion.Hover, { Value = targetScale })
		if tooltip then
			showTooltip(object, tooltip)
		end
	end)
	object.MouseLeave:Connect(function()
		play(scale, "Hover", Motion.Hover, { Value = 1 })
		HudMotion.hideTooltip(object)
	end)
end

-- Hover (keyboard & mouse saja) + umpan balik tekan + suara + tooltip opsional.
function HudMotion.bindButton(button: GuiButton, tooltip: Tooltip?)
	local scale = motionScale(button, "HoverScale")
	local hovering = false
	UiSound.prepare()

	button.MouseEnter:Connect(function()
		if not usesPointer() then
			return
		end
		hovering = true
		UiSound.play("Hover")
		play(scale, "Hover", Motion.Hover, { Value = Motion.HoverScale })
		if tooltip then
			showTooltip(button, tooltip)
		end
	end)
	button.MouseLeave:Connect(function()
		hovering = false
		play(scale, "Hover", Motion.Hover, { Value = 1 })
		HudMotion.hideTooltip(button)
	end)
	button.MouseButton1Down:Connect(function()
		play(scale, "Hover", Motion.Press, { Value = Motion.PressScale })
	end)
	button.Activated:Connect(function()
		UiSound.play("Click")
		HudMotion.hideTooltip(button)
		play(scale, "Hover", Motion.Hover, { Value = if hovering then Motion.HoverScale else 1 })
	end)
end

return HudMotion
