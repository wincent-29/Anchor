--!strict
-- Gambar Captain's Wheel: ikon kemudi kecil, dan lingkaran penuh dengan dua sisi pilihan saat ditahan. Hanya tampilan;
-- masukan & perintahnya di ShipWheelController.
-- Kontrak UI: ScreenGui "ShipWheelHud" > ImageButton "Idle" (TextLabel "Status"); Frame "Wheel" > Frame "LeftSide" &
--   "RightSide", ImageLabel "Rim" (berputar), Frame "LeftOption" & "RightOption" (ImageLabel "Icon", TextLabel "Title",
--   "Detail"), TextLabel "Hint".

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Hud = require(script.Parent.Hud)

local WheelConfig = Config.GameHud.ShipWheel

local FACE = Color3.fromHex("f0dcb0")
local PICKED = Color3.fromHex("8c1d17")
local ACTIVE = Color3.fromHex("d9b978")
local INK = Color3.fromHex("5a3a1a")
local CREAM = Color3.fromHex("fff3d6")
local DISABLED_TRANSPARENCY = 0.5

export type Side = "Left" | "Right"
export type Option = { Title: string, Detail: string, Enabled: boolean, Active: boolean }
export type WheelDial = {
	Grip: ImageButton, -- area tahan (ikon kecil)
	setVisible: (self: WheelDial, visible: boolean) -> (),
	isVisible: (self: WheelDial) -> boolean,
	setOpen: (self: WheelDial, open: boolean) -> (),
	setOption: (self: WheelDial, side: Side, option: Option) -> (),
	pick: (self: WheelDial, side: Side?) -> (),
	setStatus: (self: WheelDial, text: string) -> (),
	_wheel: any,
	_data: { [Side]: Option },
	_picked: Side?,
	_open: boolean,
}

local WheelDial = {}
WheelDial.__index = WheelDial

function WheelDial.new(gui: ScreenGui, hint: string): WheelDial
	local wheel = Hud.find(gui, "Wheel")
	wheel.Hint.Text = hint
	return setmetatable({
		Grip = Hud.find(gui, "Idle"),
		_wheel = wheel,
		_data = {},
		_picked = nil,
		_open = false,
	}, WheelDial) :: any
end

local function refresh(self: WheelDial)
	for side, data in self._data do
		local picked = self._open and self._picked == side and data.Enabled
		self._wheel[`{side}Side`].BackgroundColor3 = if picked then PICKED elseif data.Active then ACTIVE else FACE
		local option = self._wheel[`{side}Option`]
		local fade = if data.Enabled then 0 else DISABLED_TRANSPARENCY
		option.Icon.ImageTransparency = fade
		for name, text in { Title = data.Title, Detail = data.Detail } do
			local label = option[name] :: TextLabel
			label.Text = text
			label.TextColor3 = if picked then CREAM else INK
			label.TextTransparency = fade
		end
	end
end

function WheelDial.setVisible(self: WheelDial, visible: boolean)
	self.Grip.Visible = visible
end

function WheelDial.isVisible(self: WheelDial): boolean
	return self.Grip.Visible
end

-- Ikon kecil tetap ada selama terbuka (hanya tak terlihat), supaya sentuhan yang menahannya tidak terputus.
function WheelDial.setOpen(self: WheelDial, open: boolean)
	self._open = open
	self:pick(nil)
	self.Grip.ImageTransparency = if open then 1 else 0
	(self.Grip :: any).Status.Visible = not open
	self._wheel.Visible = open
	Hud.setFocus(open)
	if open then
		HudMotion.pop(self._wheel, WheelConfig.OpenPop)
	end
end

function WheelDial.setOption(self: WheelDial, side: Side, option: Option)
	self._data[side] = option
	refresh(self)
end

function WheelDial.pick(self: WheelDial, side: Side?)
	self._picked = side
	refresh(self)
	local degrees = if side == "Left"
		then -WheelConfig.TurnDegrees
		elseif side == "Right" then WheelConfig.TurnDegrees
		else 0
	TweenService:Create(self._wheel.Rim, TweenInfo.new(WheelConfig.TurnSeconds), { Rotation = degrees }):Play()
end

function WheelDial.setStatus(self: WheelDial, text: string)
	(self.Grip :: any).Status.Text = text
end

return WheelDial
