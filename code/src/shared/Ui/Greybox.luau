--!strict
-- Pembuat elemen UI GREYBOX (polos, abu-abu) untuk Lobby & Game. Visual final dari Figma akan
-- menggantikan elemen ini dengan NAMA yang sama, jadi kode logika tidak perlu berubah.

local Greybox = {}

Greybox.Colors = {
	Panel = Color3.fromRGB(45, 45, 45),
	Button = Color3.fromRGB(90, 90, 90),
	Primary = Color3.fromRGB(70, 120, 70),
	Danger = Color3.fromRGB(130, 60, 60),
	Text = Color3.new(1, 1, 1),
}

local function corner(parent: Instance)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, 6)
	c.Parent = parent
end

-- ScreenGui kosong. Pasang ke PlayerGui setelah isinya lengkap.
function Greybox.screen(name: string, props: { [string]: any }?): ScreenGui
	local gui = Instance.new("ScreenGui")
	gui.Name = name
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	for key, value in props or {} do
		(gui :: any)[key] = value
	end
	return gui
end

function Greybox.frame(name: string, props: { [string]: any }?, parent: Instance?): Frame
	local frame = Instance.new("Frame")
	frame.Name = name
	frame.BackgroundColor3 = Greybox.Colors.Panel
	frame.BorderSizePixel = 0
	for key, value in props or {} do
		(frame :: any)[key] = value
	end
	corner(frame)
	frame.Parent = parent
	return frame
end

function Greybox.label(name: string, text: string, props: { [string]: any }?, parent: Instance?): TextLabel
	local label = Instance.new("TextLabel")
	label.Name = name
	label.Text = text
	label.BackgroundTransparency = 1
	label.TextColor3 = Greybox.Colors.Text
	label.Font = Enum.Font.GothamMedium
	label.TextScaled = true
	label.Size = UDim2.new(1, 0, 0, 28)
	for key, value in props or {} do
		(label :: any)[key] = value
	end
	label.Parent = parent
	return label
end

-- Tombol minimal 44px tinggi agar nyaman disentuh di mobile.
function Greybox.button(
	name: string,
	text: string,
	onClick: () -> (),
	props: { [string]: any }?,
	parent: Instance?
): TextButton
	local button = Instance.new("TextButton")
	button.Name = name
	button.Text = text
	button.AutoButtonColor = true
	button.BackgroundColor3 = Greybox.Colors.Button
	button.TextColor3 = Greybox.Colors.Text
	button.Font = Enum.Font.GothamBold
	button.TextScaled = true
	button.Size = UDim2.new(1, 0, 0, 44)
	for key, value in props or {} do
		(button :: any)[key] = value
	end
	corner(button)
	local padding = Instance.new("UIPadding")
	padding.PaddingTop = UDim.new(0, 6)
	padding.PaddingBottom = UDim.new(0, 6)
	padding.PaddingLeft = UDim.new(0, 8)
	padding.PaddingRight = UDim.new(0, 8)
	padding.Parent = button
	button.Activated:Connect(onClick)
	button.Parent = parent
	return button
end

-- ScrollingFrame dengan UIListLayout vertikal dan ukuran kanvas otomatis.
function Greybox.list(name: string, props: { [string]: any }?, parent: Instance?): ScrollingFrame
	local scroll = Instance.new("ScrollingFrame")
	scroll.Name = name
	scroll.BackgroundTransparency = 1
	scroll.BorderSizePixel = 0
	scroll.ScrollBarThickness = 6
	scroll.AutomaticCanvasSize = Enum.AutomaticSize.Y
	scroll.CanvasSize = UDim2.new()
	for key, value in props or {} do
		(scroll :: any)[key] = value
	end
	local layout = Instance.new("UIListLayout")
	layout.Padding = UDim.new(0, 6)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = scroll
	scroll.Parent = parent
	return scroll
end

-- Baris horizontal (misal: label + tombol) di dalam list.
function Greybox.row(name: string, height: number, parent: Instance?): Frame
	local row = Greybox.frame(name, {
		Size = UDim2.new(1, -8, 0, height),
		BackgroundColor3 = Color3.fromRGB(60, 60, 60),
	}, parent)
	local layout = Instance.new("UIListLayout")
	layout.FillDirection = Enum.FillDirection.Horizontal
	layout.Padding = UDim.new(0, 6)
	layout.VerticalAlignment = Enum.VerticalAlignment.Center
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = row
	return row
end

function Greybox.clear(container: Instance)
	for _, child in container:GetChildren() do
		if not child:IsA("UIListLayout") then
			child:Destroy()
		end
	end
end

return Greybox
