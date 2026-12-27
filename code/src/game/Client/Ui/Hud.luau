--!strict
-- Penyambung HUD final: mengambil ScreenGui dari StarterGui (dirakit assets/ui/builders/GameHud.luau) dan mengatur tata
-- letaknya untuk PC atau HP. Controller hanya mencari objek lewat nama kontrak, tidak membuat bentuk sendiri.
-- Attribute yang dibaca (diisi di Studio): JumpSide ("Left" / "Above" tombol lompat), Fit, BaseScale, CompactScale, KeyCap, ImageSelected, dan
--   "<Compact><Varian><Properti>" untuk Position, Anchor, Size, CellSize, TextSize, Visible. Varian: lihat Hud.variant.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local UiSound = require(ReplicatedStorage.Shared.Ui.UiSound)

local HudConfig = Config.GameHud
local LayoutConfig = HudConfig.Layout

local WAIT_SECONDS = 30
-- Nama di Attribute -> properti objek.
local PROPERTIES = {
	Position = "Position",
	Anchor = "AnchorPoint",
	Size = "Size",
	CellSize = "CellSize",
	TextSize = "TextSize",
	Visible = "Visible",
}
local NAMES = { "CellSize", "TextSize", "Position", "Anchor", "Size", "Visible" } -- akhiran terpanjang lebih dulu

type Entry = { Base: { [string]: any }, Variant: string }

local Hud = {}

local changed = Instance.new("BindableEvent")
Hud.Changed = changed.Event -- layar berubah ukuran atau berpindah PC <-> HP

local screens: { [string]: ScreenGui } = {}
local entries: { [Instance]: Entry } = {}
local compact = false
local scale = 1
local largeTouch = false
local focused = false

-- ===== Tata letak =====

local function refreshScale()
	local camera = Workspace.CurrentCamera
	local view = if camera then camera.ViewportSize else LayoutConfig.Reference
	-- Layar sentuh besar (tablet) memakai susunan HP juga: jarinya sama, dan joystick ada di kiri bawah.
	compact = math.min(view.X, view.Y) < HudConfig.CompactShortestSide
		or UserInputService.PreferredInput == Enum.PreferredInput.Touch
	largeTouch = math.min(view.X, view.Y) > LayoutConfig.LargeJumpSide
	local reference = if compact then LayoutConfig.CompactReference else LayoutConfig.Reference
	local fit = math.min(view.X / reference.X, view.Y / reference.Y)
	scale =
		math.clamp(fit, LayoutConfig.MinScale, if compact then LayoutConfig.CompactMaxScale else LayoutConfig.MaxScale)
end

local function lookup(object: Instance, entry: Entry, name: string): any
	local value: any = nil
	if compact then
		value = object:GetAttribute(`Compact{entry.Variant}{name}`)
		if value == nil then
			value = object:GetAttribute(`Compact{name}`)
		end
	elseif entry.Variant ~= "" then
		value = object:GetAttribute(`{entry.Variant}{name}`)
	end
	return if value == nil then entry.Base[name] else value
end

local function apply(object: Instance, entry: Entry)
	local fit = object:GetAttribute("Fit") == true
	for name in entry.Base do
		local value = lookup(object, entry, name)
		if name == "Position" and fit then
			-- Tombol Roblox (menu, lompat) tidak ikut mengecil, jadi jarak dari tepi di HP juga tidak boleh mengecil.
			local spacing = if compact then math.max(scale, 1) else scale
			value = UDim2.new(value.X.Scale, value.X.Offset * spacing, value.Y.Scale, value.Y.Offset * spacing)
			local shift = LayoutConfig.TabletJumpShift[object:GetAttribute("JumpSide")]
			if compact and largeTouch and shift then
				value += shift
			end
		end
		(object :: any)[PROPERTIES[name]] = value
	end
	if fit then
		local own = object:GetAttribute(if compact then "CompactScale" else "BaseScale")
		HudMotion.setLayoutScale(object :: GuiObject, scale * (if type(own) == "number" then own else 1))
	end
	if object:GetAttribute("KeyCap") == true then
		(object :: GuiObject).Visible = UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
	end
end

-- Nilai asli disimpan sebagai Attribute juga, jadi salinan template tetap tahu nilai PC-nya walau disalin saat mode HP.
local function register(object: Instance)
	if entries[object] then
		return
	end
	local base: { [string]: any } = {}
	local attributes = object:GetAttributes()
	for key in attributes do
		if key:sub(1, 4) ~= "Base" then
			for _, name in NAMES do
				if key:sub(-#name) == name then
					base[name] = (object :: any)[PROPERTIES[name]]
					break
				end
			end
		end
	end
	if attributes.Fit then
		base.Position = (object :: any).Position
	end
	if next(base) == nil and not attributes.Fit and not attributes.KeyCap then
		return
	end
	for name, value in base do
		local saved = attributes[`Base{name}`]
		if saved == nil then
			object:SetAttribute(`Base{name}`, value)
		else
			base[name] = saved
		end
	end
	local entry = { Base = base, Variant = "" }
	entries[object] = entry
	object.Destroying:Once(function()
		entries[object] = nil
	end)
	apply(object, entry)
end

local function registerTree(object: Instance)
	register(object)
	for _, child in object:GetDescendants() do
		register(child)
	end
end

local function refreshAll()
	refreshScale()
	for object, entry in entries do
		apply(object, entry)
	end
	changed:Fire()
end

-- ===== API =====

-- ScreenGui HUD di PlayerGui. Menunggu sampai tersalin dari StarterGui.
function Hud.screen(name: string): ScreenGui
	local known = screens[name]
	if known then
		return known
	end
	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
	local gui = playerGui:WaitForChild(name, WAIT_SECONDS)
	assert(
		gui and gui:IsA("ScreenGui"),
		`[Hud] ScreenGui "{name}" tidak ada di StarterGui; jalankan builders/GameHud.luau`
	)
	if not screens[name] then
		screens[name] = gui
		registerTree(gui)
	end
	return gui
end

-- Hud.find(gui, "Panel.Source.Slots")
function Hud.find(parent: Instance, path: string): any
	local object = parent
	for _, name in path:split(".") do
		local child = object:WaitForChild(name, WAIT_SECONDS)
		assert(child, `[Hud] "{path}" tidak ada di {parent:GetFullName()}`)
		object = child
	end
	return object
end

-- Salinan template (Visible) dengan aturan PC / HP yang sama.
function Hud.clone(template: Instance, name: string, parent: Instance): any
	local copy = template:Clone()
	copy.Name = name;
	(copy :: any).Visible = true
	registerTree(copy)
	copy.Parent = parent
	return copy
end

-- Susunan lain untuk objek yang sama, mis. "Single" (panel tanpa sumber). nil = susunan biasa.
function Hud.variant(object: Instance, name: string?)
	local entry = entries[object]
	local wanted = name or ""
	if entry and entry.Variant ~= wanted then
		entry.Variant = wanted
		apply(object, entry)
	end
end

function Hud.isCompact(): boolean
	return compact
end

-- Menu besar di tengah (Captain's Wheel) sedang terbuka. Di HP, elemen yang tertutup menu itu ikut disembunyikan.
function Hud.setFocus(on: boolean)
	focused = on
	changed:Fire()
end

function Hud.isCrowded(): boolean
	return compact and focused
end

function Hud.usesTouch(): boolean
	return UserInputService.PreferredInput == Enum.PreferredInput.Touch
end

-- Tombol menu: hover, tekan, dan bunyi klik.
function Hud.onClick(button: GuiButton, callback: () -> ())
	HudMotion.bindButton(button)
	button.Activated:Connect(callback)
end

-- Kartu / slot di dalam daftar: tidak membesar saat disentuh kursor, supaya tetangganya tidak ikut bergeser.
function Hud.onTap(button: GuiButton, callback: () -> ())
	button.Activated:Connect(function()
		UiSound.play("Click")
		callback()
	end)
end

-- Tombol aksi (serang, tembak, kemudi): hanya denyut kecil, tanpa bunyi menu.
function Hud.bindPress(button: GuiButton)
	button.MouseButton1Down:Connect(function()
		HudMotion.pop(button, LayoutConfig.PressPop)
	end)
end

function Hud.setText(button: Instance, text: string)
	(button:FindFirstChild("Label") :: TextLabel).Text = text
end

function Hud.setSelected(button: ImageButton, selected: boolean)
	local idle = button:GetAttribute("ImageIdle")
	if idle == nil then
		idle = button.Image
		button:SetAttribute("ImageIdle", idle)
	end
	button.Image = (if selected then button:GetAttribute("ImageSelected") else idle) :: string
end

function Hud.setEnabled(button: ImageButton, enabled: boolean)
	button.ImageColor3 = if enabled then Color3.new(1, 1, 1) else LayoutConfig.DisabledTint
	button.ImageTransparency = if enabled then 0 else LayoutConfig.DisabledTransparency
	local label = button:FindFirstChild("Label")
	if label and label:IsA("TextLabel") then
		label.TextTransparency = if enabled then 0 else LayoutConfig.DisabledTransparency
	end
end

-- Isi bar (Frame "Fill" di dalamnya), 0..1.
function Hud.setBar(bar: Instance, ratio: number)
	(bar:FindFirstChild("Fill") :: Frame).Size = UDim2.fromScale(math.clamp(ratio, 0, 1), 1)
end

refreshScale()
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(refreshAll)
local camera = Workspace.CurrentCamera
if camera then
	camera:GetPropertyChangedSignal("ViewportSize"):Connect(refreshAll)
end

return Hud
