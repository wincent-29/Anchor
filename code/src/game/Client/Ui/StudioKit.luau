--!strict
-- Elemen polos untuk panel alat Studio (DEV): warna, tombol, kotak angka, dan tombol pembuka di tepi kanan layar.
-- Hanya satu panel alat yang terbuka pada satu waktu.

local GameInput = require(script.Parent.Parent.GameInput)
local Cursor = require(script.Parent.Cursor)

export type Limits = { Default: number, Min: number, Max: number }

local OPENER_SIZE = Vector2.new(38, 30)
local OPENER_HEIGHT = 0.42 -- di antara minimap dan tas, juga di HP
local OPENER_GAP = 4

local StudioKit = {}

StudioKit.Colors = {
	Panel = Color3.fromRGB(30, 30, 34),
	Button = Color3.fromRGB(70, 72, 80),
	On = Color3.fromRGB(50, 130, 70),
	Input = Color3.fromRGB(15, 15, 18),
	Text = Color3.new(1, 1, 1),
	Header = Color3.fromRGB(255, 205, 100),
	Error = Color3.fromRGB(255, 120, 110),
}
local Colors = StudioKit.Colors

local panels: { GuiObject } = {}

function StudioKit.style(object: any, text: string, color: Color3)
	object.Text = text
	object.TextColor3 = Colors.Text
	object.BackgroundColor3 = color
	object.BorderSizePixel = 0
	object.Font = Enum.Font.SourceSansSemibold
	object.TextSize = 16
end

function StudioKit.button(text: string, onClick: () -> ()): TextButton
	local object = Instance.new("TextButton")
	StudioKit.style(object, text, Colors.Button)
	object.Name = text
	object.Activated:Connect(onClick)
	return object
end

function StudioKit.setOn(object: TextButton, on: boolean)
	object.BackgroundColor3 = if on then Colors.On else Colors.Button
end

-- Angka tanpa nol di belakang koma, mis. 0.35 atau 12.
function StudioKit.format(value: number, decimals: number): string
	local text = string.format(`%.{decimals}f`, value)
	if string.find(text, ".", 1, true) then
		text = string.gsub(string.gsub(text, "0+$", ""), "%.$", "")
	end
	return if text == "-0" then "0" else text
end

-- Kotak angka; `read()` selalu mengembalikan nilai di dalam batas. Dikosongkan = kembali ke nilai awal.
-- `decimals` = jumlah angka di belakang koma yang diterima (bawaan 0).
function StudioKit.numberBox(
	name: string,
	limits: Limits,
	onChanged: (() -> ())?,
	decimals: number?
): (TextBox, () -> number)
	local box = Instance.new("TextBox")
	local scale = 10 ^ (decimals or 0)
	StudioKit.style(box, StudioKit.format(limits.Default, decimals or 0), Colors.Input)
	box.Name = name
	box.ClearTextOnFocus = false
	local function read(): number
		local typed = string.gsub(box.Text, ",", ".") -- koma desimal juga diterima
		return math.clamp(math.round((tonumber(typed) or limits.Default) * scale) / scale, limits.Min, limits.Max)
	end
	box.Focused:Connect(function()
		-- Pilih semua isi agar angka baru langsung menggantikan yang lama.
		task.defer(function()
			box.CursorPosition = #box.Text + 1
			box.SelectionStart = 1
		end)
	end)
	box.FocusLost:Connect(function()
		box.Text = StudioKit.format(read(), decimals or 0)
		if onChanged then
			onChanged()
		end
	end)
	return box, read
end

-- Tombol pembuka di tepi kanan layar. `row` = urutan ke bawah (0 = tengah layar).
function StudioKit.opener(gui: ScreenGui, panel: GuiObject, text: string, row: number, inputAction: string)
	table.insert(panels, panel)
	local function toggle()
		local show = not panel.Visible
		for _, other in panels do
			other.Visible = false
		end
		panel.Visible = show
		Cursor.hold("StudioKit", show)
	end
	local open = StudioKit.button(text, toggle)
	open.AnchorPoint = Vector2.new(1, 0.5)
	open.Position = UDim2.new(1, -2, OPENER_HEIGHT, row * (OPENER_SIZE.Y + OPENER_GAP))
	open.Size = UDim2.fromOffset(OPENER_SIZE.X, OPENER_SIZE.Y)
	open.Parent = gui
	GameInput.onPressed(inputAction, toggle)
end

return StudioKit
