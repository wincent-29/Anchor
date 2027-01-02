--!strict
-- Menyeret isi sebuah slot keluar dari areanya (mis. tool dari Hotbar = dijatuhkan). Mouse & sentuhan.
-- Bayangan yang ikut kursor = salinan `Icon` + `Label` milik slot, jadi tampilannya ikut desain di StarterGui.
-- Ketukan biasa tetap lewat `button.Activated`; bungkus dengan DragOut.isDragging supaya seretan tidak dihitung ketukan.
--   DragOut.bind(button, { Areas = { hotbarFrame }, Icon = icon, Label = label, Hint = "Drop", CanDrag = ..., Dropped = ... })

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Config = require(ReplicatedStorage.Shared.Config)

local DragConfig = Config.GameHud.DragOut

export type Options = {
	Areas: { GuiObject }, -- dilepas di luar semua area yang terlihat ini = keluar
	Icon: ImageLabel,
	Label: TextLabel, -- contoh gaya tulisan untuk Hint
	Hint: string,
	CanDrag: () -> any?, -- isi slot sekarang; nil = tidak bisa diseret. Berubah di tengah seretan = batal
	Dropped: () -> (),
	OnDropInside: ((position: Vector3) -> ())?, -- dilepas di dalam area (mis. tukar slot)
}

type Drag = {
	Button: GuiButton,
	Options: Options,
	Input: InputObject,
	Start: Vector3,
	Content: any,
	Ghost: ImageLabel?,
	Hint: TextLabel?,
	IconTransparency: number,
}

local DragOut = {}

local current: Drag? = nil
local suppressed: GuiButton? = nil -- slot yang baru selesai diseret; Activated-nya diabaikan

local function isInside(area: GuiObject, position: Vector3): boolean
	local margin = DragConfig.Margin
	local from = area.AbsolutePosition - Vector2.one * margin
	local to = area.AbsolutePosition + area.AbsoluteSize + Vector2.one * margin
	return position.X >= from.X and position.X <= to.X and position.Y >= from.Y and position.Y <= to.Y
end

local function isOutside(areas: { GuiObject }, position: Vector3): boolean
	for _, area in areas do
		if area.Visible and isInside(area, position) then
			return false
		end
	end
	return true
end

local function lift(drag: Drag)
	local icon = drag.Options.Icon
	local gui = icon:FindFirstAncestorOfClass("ScreenGui") :: ScreenGui
	local size = icon.AbsoluteSize * DragConfig.GhostScale
	local ghost = icon:Clone()
	ghost.Name = "DragGhost"
	ghost:ClearAllChildren()
	ghost.AnchorPoint = Vector2.one / 2
	ghost.Size = UDim2.fromOffset(size.X, size.Y)
	ghost.ZIndex = DragConfig.ZIndex
	ghost.Parent = gui

	local style = drag.Options.Label
	local hint = style:Clone()
	hint.Name = "Hint"
	hint.Text = drag.Options.Hint
	hint.TextColor3 = DragConfig.HintColor
	hint.TextXAlignment = Enum.TextXAlignment.Center
	hint.AnchorPoint = Vector2.new(0.5, 0)
	hint.Position = UDim2.fromScale(0.5, 1)
	hint.Size = UDim2.new(2, 0, 0, style.AbsoluteSize.Y)
	hint.ZIndex = DragConfig.ZIndex
	hint.Visible = false
	hint.Parent = ghost

	drag.Ghost = ghost
	drag.Hint = hint
	drag.IconTransparency = icon.ImageTransparency
	icon.ImageTransparency = DragConfig.SourceTransparency
end

local function finish()
	local drag = current
	current = nil
	if drag and drag.Ghost then
		drag.Ghost:Destroy()
		drag.Options.Icon.ImageTransparency = drag.IconTransparency
		suppressed = drag.Button
		-- Activated menyusul di frame yang sama dengan InputEnded, atau tidak sama sekali.
		task.delay(DragConfig.SuppressTime, function()
			if suppressed == drag.Button then
				suppressed = nil
			end
		end)
	end
end

local function track(drag: Drag, position: Vector3)
	if drag.Options.CanDrag() ~= drag.Content then
		finish()
		return
	end
	if not drag.Ghost then
		if (position - drag.Start).Magnitude < DragConfig.Threshold then
			return
		end
		lift(drag)
	end
	local ghost = drag.Ghost :: ImageLabel
	local origin = (ghost.Parent :: ScreenGui).AbsolutePosition
	ghost.Position = UDim2.fromOffset(position.X - origin.X, position.Y - origin.Y);
	(drag.Hint :: TextLabel).Visible = isOutside(drag.Options.Areas, position)
end

function DragOut.isDragging(button: GuiButton): boolean
	return suppressed == button or (current ~= nil and current.Button == button and current.Ghost ~= nil)
end

function DragOut.bind(button: GuiButton, options: Options)
	button.InputBegan:Connect(function(input)
		local pressed = input.UserInputType == Enum.UserInputType.MouseButton1
			or (input.UserInputType == Enum.UserInputType.Touch and input.UserInputState == Enum.UserInputState.Begin)
		local content = if pressed and not current then options.CanDrag() else nil
		if content == nil then
			return
		end
		current = {
			Button = button,
			Options = options,
			Input = input,
			Start = input.Position,
			Content = content,
			Ghost = nil,
			Hint = nil,
			IconTransparency = 0,
		}
	end)
	button.Destroying:Once(function()
		if current and current.Button == button then
			finish()
		end
	end)
end

UserInputService.InputChanged:Connect(function(input)
	local drag = current
	if not drag then
		return
	end
	local isMouse = drag.Input.UserInputType == Enum.UserInputType.MouseButton1
	if input == drag.Input or (isMouse and input.UserInputType == Enum.UserInputType.MouseMovement) then
		track(drag, input.Position)
	end
end)

UserInputService.InputEnded:Connect(function(input)
	local drag = current
	if not drag or input ~= drag.Input then
		return
	end
	local valid = drag.Ghost ~= nil
		and input.UserInputState ~= Enum.UserInputState.Cancel
		and drag.Options.CanDrag() == drag.Content
	local out = valid and isOutside(drag.Options.Areas, input.Position)
	local onDropInside = drag.Options.OnDropInside
	local pos = input.Position
	finish()
	if out then
		drag.Options.Dropped()
	elseif valid and onDropInside then
		onDropInside(pos)
	end
end)

return DragOut
