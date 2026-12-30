--!strict
-- Seluruh badan menyala sesaat (musuh kena, atau pihak kita terluka). Warna & lamanya: Config.HitFeedback.Flash.
--   BodyFlash.play(model, look)     look = Flash.Enemy / Flash.Ally / Flash.Self
-- Satu Highlight per badan; kena lagi selagi menyala = mulai dari awal. Dibuang setelah padam, karena jumlahnya dibatasi Roblox.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Workspace = game:GetService("Workspace")

local Flash = require(ReplicatedStorage.Shared.Config).HitFeedback.Flash

export type Look = { From: Color3, To: Color3, Fill: number, Seconds: number }

local BodyFlash = {}

local active: { [Model]: { Highlight: Highlight, Tween: Tween } } = {}
local count = 0

local function drop(model: Model)
	local entry = active[model]
	if entry then
		active[model] = nil
		count -= 1
		entry.Tween:Cancel()
		entry.Highlight:Destroy()
	end
end

function BodyFlash.play(model: Model, look: Look)
	local camera = Workspace.CurrentCamera
	if not camera or (camera.CFrame.Position - model:GetPivot().Position).Magnitude > Flash.MaxDistance then
		return
	end
	drop(model)
	if count >= Flash.Max then
		return
	end
	local highlight = Instance.new("Highlight")
	highlight.Name = "HitFlash"
	highlight.DepthMode = Enum.HighlightDepthMode.Occluded
	highlight.OutlineTransparency = 1
	highlight.FillColor = look.From
	highlight.FillTransparency = look.Fill
	highlight.Parent = model
	local tween = TweenService:Create(
		highlight,
		TweenInfo.new(look.Seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
		{ FillTransparency = 1, FillColor = look.To }
	)
	active[model] = { Highlight = highlight, Tween = tween }
	count += 1
	tween:Play()
	task.delay(look.Seconds, function()
		if active[model] and active[model].Tween == tween then
			drop(model)
		end
	end)
end

return BodyFlash
