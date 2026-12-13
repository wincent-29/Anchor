--!strict
-- Layout HP untuk PlayMenu. Semua angka letak disimpan sebagai Attribute di Studio, bukan di kode:
--   CompactPosition / CompactSize (UDim2) : letak & ukuran versi HP
--   CompactHidden / CompactOnly (boolean) : hanya tampil di PC / hanya tampil di HP
--   CompactTab (string, boleh "A,B")      : di HP hanya tampil saat tab itu aktif

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local State = require(script.Parent.State)

local UiConfig = Config.Ui

type Entry = { Object: GuiObject, Position: UDim2, Size: UDim2 }

local Layout = {}

local entries: { Entry } = {}
local tabbed: { GuiObject } = {}
local scaled: { GuiObject } = {}

function Layout.refreshTab()
	for _, object in tabbed do
		local visible = true
		if State.Compact then
			local tabs = object:GetAttribute("CompactTab")
			visible = not object:GetAttribute("CompactHidden")
			if type(tabs) == "string" then
				visible = table.find(string.split(tabs, ","), State.Tab) ~= nil
			end
		elseif object:GetAttribute("CompactOnly") then
			visible = false
		end
		object.Visible = visible
	end
end

local function update(gui: ScreenGui)
	local size = gui.AbsoluteSize
	if size.X <= 0 or size.Y <= 0 then
		return
	end
	local compact = math.min(size.X, size.Y) < UiConfig.CompactMaxSide
	local width = if compact then UiConfig.PlayMenu.CompactWidth else UiConfig.ReferenceWidth
	local height = if compact then UiConfig.PlayMenu.CompactHeight else UiConfig.ReferenceHeight
	local fit = math.min(size.X / width, size.Y / height)
	for _, object in scaled do
		HudMotion.setLayoutScale(object, math.clamp(fit, UiConfig.MinHudScale, UiConfig.PlayMenu.MaxScale))
	end
	if compact == State.Compact then
		return
	end
	State.Compact = compact
	for _, entry in entries do
		local position = entry.Object:GetAttribute("CompactPosition")
		local objectSize = entry.Object:GetAttribute("CompactSize")
		if typeof(position) == "UDim2" then
			HudMotion.setHome(entry.Object, if compact then position else entry.Position)
		end
		if typeof(objectSize) == "UDim2" then
			entry.Object.Size = if compact then objectSize else entry.Size
		end
	end
	Layout.refreshTab()
end

-- `onChanged` dipanggil setelah ukuran layar berubah (termasuk beralih PC <-> HP).
function Layout.start(gui: ScreenGui, scaledObjects: { GuiObject }, onChanged: () -> ())
	scaled = scaledObjects
	for _, object in gui:GetDescendants() do
		if object:IsA("GuiObject") then
			if object:GetAttribute("CompactPosition") or object:GetAttribute("CompactSize") then
				table.insert(entries, { Object = object, Position = object.Position, Size = object.Size })
			end
			if
				object:GetAttribute("CompactTab")
				or object:GetAttribute("CompactHidden")
				or object:GetAttribute("CompactOnly")
			then
				table.insert(tabbed, object)
			end
		end
	end
	update(gui)
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		update(gui)
		onChanged()
	end)
end

return Layout
