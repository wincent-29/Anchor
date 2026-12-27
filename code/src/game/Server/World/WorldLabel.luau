--!strict
-- Tulisan melayang greybox di atas benda dunia. Mengembalikan TextLabel supaya teksnya bisa diganti.

local WorldLabel = {}

local WIDTH = 11 -- stud

export type Options = { Height: number, MaxDistance: number, Lines: number?, OnTop: boolean?, Width: number? }

function WorldLabel.create(adornee: BasePart, text: string, options: Options): TextLabel
	local gui = Instance.new("BillboardGui")
	gui.Name = "Label"
	gui.Size = UDim2.fromScale(options.Width or WIDTH, 1.5 * (options.Lines or 1))
	gui.StudsOffsetWorldSpace = Vector3.new(0, options.Height, 0)
	gui.MaxDistance = options.MaxDistance
	gui.LightInfluence = 0
	gui.AlwaysOnTop = options.OnTop == true
	local label = Instance.new("TextLabel")
	label.Name = "Text"
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.GothamBold
	label.TextScaled = true
	label.TextColor3 = Color3.new(1, 1, 1)
	label.TextStrokeTransparency = 0.2
	label.Text = text
	label.Parent = gui
	gui.Parent = adornee
	return label
end

return WorldLabel
