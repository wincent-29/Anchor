--!strict
-- Gambar Captain's Wheel: setengah kemudi dengan dua sisi pilihan (kiri & kanan). Hanya tampilan; masukan & perintahnya di
-- ShipWheelController. GREYBOX.
-- Kontrak UI final: ScreenGui "ShipWheelHud" > Frame "Wheel" > CanvasGroup "Half" > Frame "Dial" (kemudi, berputar) &
--   "LeftSide", "RightSide"; Frame "LeftOption", "RightOption" > TextLabel "Title", "Detail"; TextButton "Grip" (area
--   tahan); TextLabel "Status".

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)

local WheelConfig = Config.GameHud.ShipWheel

local WOOD = Color3.fromRGB(134, 92, 54)
local DARK_WOOD = Color3.fromRGB(84, 56, 34)
local BRASS = Color3.fromRGB(214, 168, 84)
local FACE = Color3.fromRGB(38, 34, 32)
local PICKED = Color3.fromRGB(196, 138, 58)
local ACTIVE = Color3.fromRGB(70, 120, 70)
local MUTED = Color3.fromRGB(150, 146, 140)
local SPOKES = 4
local RIM = 0.72 -- diameter lingkar kayu dibanding kemudi
local HUB = 0.2

export type Side = "Left" | "Right"
export type Option = { Title: string, Detail: string, Enabled: boolean, Active: boolean }
export type WheelDial = {
	Root: Frame,
	Grip: TextButton,
	setOpen: (self: WheelDial, open: boolean, idleSize: number, openSize: number) -> (),
	setOption: (self: WheelDial, side: Side, option: Option) -> (),
	pick: (self: WheelDial, side: Side?) -> (),
	setStatus: (self: WheelDial, text: string) -> (),
	_dial: Frame,
	_status: TextLabel,
	_sides: { [Side]: Frame },
	_options: { [Side]: Frame },
	_data: { [Side]: Option },
	_picked: Side?,
	_open: boolean,
}

local WheelDial = {}
WheelDial.__index = WheelDial

local function round(object: GuiObject)
	local corner = object:FindFirstChildOfClass("UICorner") or Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.5, 0)
	corner.Parent = object
end

local function centered(name: string, size: UDim2, color: Color3, zIndex: number, parent: Instance): Frame
	return Greybox.frame(name, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = size,
		BackgroundColor3 = color,
		ZIndex = zIndex,
	}, parent)
end

local function buildDial(parent: Instance): Frame
	-- Lingkaran penuh; kotak induknya (CanvasGroup) hanya memperlihatkan setengah atasnya.
	local dial = Greybox.frame("Dial", {
		Size = UDim2.fromScale(1, 2),
		BackgroundTransparency = 1,
		ZIndex = 4,
	}, parent)
	for index = 0, SPOKES - 1 do
		local spoke = centered("Spoke", UDim2.fromScale(1, 0.045), WOOD, 4, dial)
		spoke.Rotation = index * 180 / SPOKES
	end
	local rim = centered("Rim", UDim2.fromScale(RIM, RIM), FACE, 5, dial)
	rim.BackgroundTransparency = 1
	round(rim)
	local stroke = Instance.new("UIStroke")
	stroke.Color = DARK_WOOD
	stroke.Thickness = 7
	stroke.Parent = rim
	round(centered("Hub", UDim2.fromScale(HUB, HUB), BRASS, 6, dial))
	return dial
end

-- Seperempat lingkaran di satu sisi.
local function buildSide(side: Side, parent: Instance): Frame
	local quarter = Instance.new("CanvasGroup")
	quarter.Name = `{side}Side`
	quarter.BackgroundTransparency = 1
	quarter.Size = UDim2.fromScale(0.5, 1)
	quarter.Position = UDim2.fromScale(if side == "Left" then 0 else 0.5, 0)
	quarter.ZIndex = 2
	quarter.Parent = parent
	local face = Greybox.frame("Face", {
		Size = UDim2.fromScale(2, 2),
		Position = UDim2.fromScale(if side == "Left" then 0 else -1, 0),
		BackgroundColor3 = FACE,
		BackgroundTransparency = 0.15,
	}, quarter)
	round(face)
	return face
end

local function buildOption(side: Side, parent: Instance): Frame
	local left = side == "Left"
	local option = Greybox.frame(`{side}Option`, {
		AnchorPoint = Vector2.new(if left then 1 else 0, 1),
		Position = UDim2.new(0.5, if left then -8 else 8, 1, -10),
		Size = UDim2.fromScale(0.36, 0.4),
		BackgroundColor3 = FACE,
		BackgroundTransparency = 0.1,
		ZIndex = 8,
		Visible = false,
	}, parent)
	Greybox.label("Title", "", {
		Position = UDim2.fromScale(0.06, 0.08),
		Size = UDim2.fromScale(0.88, 0.46),
		Font = Enum.Font.GothamBold,
		ZIndex = 9,
	}, option)
	Greybox.label("Detail", "", {
		Position = UDim2.fromScale(0.06, 0.56),
		Size = UDim2.fromScale(0.88, 0.34),
		ZIndex = 9,
	}, option)
	for _, name in { "Title", "Detail" } do
		local limit = Instance.new("UITextSizeConstraint")
		limit.MaxTextSize = if name == "Title" then 20 else 14
		limit.Parent = option:FindFirstChild(name)
	end
	return option
end

function WheelDial.new(gui: ScreenGui): WheelDial
	local root = Greybox.frame("Wheel", {
		AnchorPoint = Vector2.new(0.5, 1),
		BackgroundTransparency = 1,
		Visible = false,
	}, gui)
	local half = Instance.new("CanvasGroup")
	half.Name = "Half"
	half.BackgroundTransparency = 1
	half.Size = UDim2.fromScale(1, 1)
	half.Parent = root
	local sides: { [Side]: Frame } = { Left = buildSide("Left", half), Right = buildSide("Right", half) }
	local dial = buildDial(half)
	local options: { [Side]: Frame } = { Left = buildOption("Left", root), Right = buildOption("Right", root) }
	local status = Greybox.label("Status", "", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 1, 2),
		Size = UDim2.fromOffset(WheelConfig.StatusWidth, WheelConfig.StatusHeight),
		TextStrokeTransparency = 0.4,
		ZIndex = 9,
	}, root)
	local limit = Instance.new("UITextSizeConstraint")
	limit.MaxTextSize = 16
	limit.Parent = status

	local grip = Instance.new("TextButton")
	grip.Name = "Grip"
	grip.Text = ""
	grip.BackgroundTransparency = 1
	grip.Size = UDim2.fromScale(1, 1)
	grip.ZIndex = 20
	grip.Parent = root

	return setmetatable({
		Root = root,
		Grip = grip,
		_dial = dial,
		_status = status,
		_sides = sides,
		_options = options,
		_data = {},
		_picked = nil,
		_open = false,
	}, WheelDial) :: any
end

local function refresh(self: WheelDial)
	for side, face in self._sides do
		local data = self._data[side]
		local picked = self._open and self._picked == side and data ~= nil and data.Enabled
		face.BackgroundColor3 = if picked then PICKED elseif data and data.Active then ACTIVE else FACE
		local option = self._options[side]
		option.Visible = self._open
		option.BackgroundColor3 = if picked then PICKED elseif data and data.Active then ACTIVE else FACE
		if data then
			local color = if data.Enabled then Greybox.Colors.Text else MUTED
			for name, text in { Title = data.Title, Detail = data.Detail } do
				local label = option:FindFirstChild(name) :: TextLabel
				label.Text = text
				label.TextColor3 = color
			end
		end
	end
end

function WheelDial.setOpen(self: WheelDial, open: boolean, idleSize: number, openSize: number)
	local size = if open then openSize else idleSize
	self._open = open
	if not open then
		self:pick(nil)
	end
	refresh(self)
	TweenService:Create(
		self.Root,
		TweenInfo.new(WheelConfig.OpenSeconds, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
		{ Size = UDim2.fromOffset(size, size / 2) }
	):Play()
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
	TweenService:Create(self._dial, TweenInfo.new(WheelConfig.OpenSeconds), { Rotation = degrees }):Play()
end

function WheelDial.setStatus(self: WheelDial, text: string)
	self._status.Text = text
end

return WheelDial
