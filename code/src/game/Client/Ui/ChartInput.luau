--!strict
-- Gerakan jari, mouse, keyboard, dan gamepad untuk Sea Chart. Hanya menerjemahkan input; artinya diputuskan MapController.
-- `offset` = piksel dari tengah area. Selama aktif, roda mouse, klik, stick kiri, dan panah tidak sampai ke kamera / tool.
--   Zoom(factor, offset) · Pan(pixels) · Tap(offset) · Close() · Sail()

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FullMapConfig = require(ReplicatedStorage.Shared.Config).GameHud.FullMap

local PRIORITY = 3000 -- di atas kemudi kapal (2000)

export type Callbacks = {
	Zoom: (factor: number, offset: Vector2) -> (),
	Pan: (pixels: Vector2) -> (),
	Tap: (offset: Vector2) -> (),
	Close: () -> (),
	Sail: () -> (),
}
export type ChartInput = { setEnabled: (on: boolean) -> (), step: (dt: number) -> () }

local ChartInput = {}

local function newAction(
	context: InputContext,
	name: string,
	kind: Enum.InputActionType,
	bindings: { { [string]: any } }
): InputAction
	local action = Instance.new("InputAction")
	action.Name = name
	action.Type = kind
	for index, properties in bindings do
		local binding = Instance.new("InputBinding")
		binding.Name = `Key{index}`
		for property, value in properties do
			(binding :: any)[property] = value
		end
		binding.Parent = action
	end
	action.Parent = context
	return action
end

local function flat(position: Vector3): Vector2
	return Vector2.new(position.X, position.Y)
end

function ChartInput.new(area: GuiButton, callbacks: Callbacks): ChartInput
	local context = Instance.new("InputContext")
	context.Name = "ChartControls"
	context.Priority = PRIORITY
	context.Sink = true
	context.Enabled = false
	local zoom = newAction(context, "ChartZoom", Enum.InputActionType.Direction1D, {
		{ Up = Enum.KeyCode.ButtonR2, Down = Enum.KeyCode.ButtonL2 },
		{ Up = Enum.KeyCode.Equals, Down = Enum.KeyCode.Minus },
	})
	local pan = newAction(context, "ChartPan", Enum.InputActionType.Direction2D, {
		{ KeyCode = Enum.KeyCode.Thumbstick1 },
		{
			Up = Enum.KeyCode.Up,
			Down = Enum.KeyCode.Down,
			Left = Enum.KeyCode.Left,
			Right = Enum.KeyCode.Right,
		},
	})
	-- Hanya menahan supaya tool tidak terpakai: klik & seretnya dibaca dari `area`.
	newAction(context, "ChartClick", Enum.InputActionType.Bool, { { KeyCode = Enum.KeyCode.MouseLeftButton } })
	local bool = Enum.InputActionType.Bool
	newAction(context, "ChartMark", bool, { { KeyCode = Enum.KeyCode.ButtonA } }).Pressed:Connect(function()
		callbacks.Tap(Vector2.zero)
	end)
	newAction(context, "ChartClose", bool, { { KeyCode = Enum.KeyCode.ButtonB } }).Pressed:Connect(callbacks.Close)
	newAction(context, "ChartSail", bool, { { KeyCode = Enum.KeyCode.ButtonX } }).Pressed:Connect(callbacks.Sail)
	context.Parent = ReplicatedStorage:FindFirstChild("Inputs") or ReplicatedStorage

	local held: { [InputObject]: Vector2 } = {}
	local count = 0
	local travelled = 0 -- piksel sejak jari / tombol pertama turun
	local pinched = false

	local function offsetOf(position: Vector2): Vector2
		return position - (area.AbsolutePosition + area.AbsoluteSize / 2)
	end

	local function clear()
		table.clear(held)
		count = 0
	end

	-- Titik tengah semua jari dan jarak rata-ratanya: geser & cubit dihitung bersamaan.
	local function spread(): (Vector2, number)
		local middle = Vector2.zero
		for _, point in held do
			middle += point / count
		end
		local reach = 0
		for _, point in held do
			reach += (point - middle).Magnitude / count
		end
		return middle, reach
	end

	local function move(key: InputObject, position: Vector2)
		local middle, reach = spread()
		travelled += (position - held[key]).Magnitude
		held[key] = position
		if count == 1 and not pinched and travelled < FullMapConfig.DragThreshold then
			return
		end
		local newMiddle, newReach = spread()
		callbacks.Pan(newMiddle - middle)
		if count > 1 and reach > 1 and newReach > 1 then
			callbacks.Zoom(newReach / reach, offsetOf(newMiddle))
		end
	end

	area.InputBegan:Connect(function(input)
		local isTouch = input.UserInputType == Enum.UserInputType.Touch
		if not isTouch and input.UserInputType ~= Enum.UserInputType.MouseButton1 then
			return
		end
		if held[input] then
			return
		end
		if count == 0 then
			travelled, pinched = 0, false
		end
		held[input] = flat(input.Position)
		count += 1
		pinched = pinched or count > 1
	end)
	area.InputChanged:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.MouseWheel then
			local notches = math.clamp(input.Position.Z, -FullMapConfig.WheelMax, FullMapConfig.WheelMax)
			callbacks.Zoom(FullMapConfig.WheelStep ^ notches, offsetOf(flat(input.Position)))
		elseif held[input] then
			move(input, flat(input.Position))
		elseif input.UserInputType == Enum.UserInputType.MouseMovement then
			-- Gerak mouse datang sebagai InputObject lain daripada tombolnya.
			for key in held do
				if key.UserInputType == Enum.UserInputType.MouseButton1 then
					move(key, flat(input.Position))
				end
			end
		end
	end)
	area.InputEnded:Connect(function(input)
		if held[input] then
			held[input] = nil
			count -= 1
			if count == 0 and not pinched and travelled < FullMapConfig.DragThreshold then
				callbacks.Tap(offsetOf(flat(input.Position)))
			end
		end
	end)

	return {
		setEnabled = function(on: boolean)
			context.Enabled = on
			clear()
		end,
		step = function(dt: number)
			local push = zoom:GetState()
			if type(push) == "number" and push ~= 0 then
				callbacks.Zoom(FullMapConfig.HoldRate ^ (push * dt), Vector2.zero)
			end
			local stick = pan:GetState()
			if typeof(stick) == "Vector2" and stick.Magnitude > 0.15 then
				local speed = math.min(area.AbsoluteSize.X, area.AbsoluteSize.Y) * FullMapConfig.PanSpeed * dt
				callbacks.Pan(Vector2.new(-stick.X, stick.Y) * speed)
			end
		end,
	}
end

return ChartInput
