--!strict
-- Pesan singkat di atas layar. Undangan & permintaan (pertanyaan) punya tombol Accept/Decline, bertahan lebih
-- lama, dan muncul lagi bila sempat tertutup pesan biasa sebelum dijawab.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Kit = require(script.Parent.Kit)

local MenuConfig = Config.Ui.PlayMenu

type Question = { Message: string, Answer: (boolean) -> (), StillValid: () -> boolean, Expiry: number }

local ToastView = {}

local toast: any
local token = 0
local question: Question? = nil

local function display(message: string, isQuestion: boolean, duration: number)
	token += 1
	local current = token
	toast.Message.Text = message
	toast.AcceptButton.Visible = isQuestion
	toast.DeclineButton.Visible = isQuestion
	toast.Size = UDim2.fromOffset(
		MenuConfig.ToastSize.X,
		if isQuestion then MenuConfig.ToastButtonsHeight else MenuConfig.ToastSize.Y
	)
	HudMotion.slideIn(toast, "Top")
	task.delay(duration, function()
		if token ~= current then
			return
		end
		local pending = question
		local remaining = if pending then pending.Expiry - os.clock() else 0
		if pending and not isQuestion and remaining > 0 then
			display(pending.Message, true, remaining)
		else
			question = nil
			HudMotion.slideOut(toast, "Top")
		end
	end)
end

function ToastView.bind(gui: ScreenGui)
	toast = Kit.find(gui, "Toast")
	for name, accept in { AcceptButton = true, DeclineButton = false } :: { [string]: boolean } do
		Kit.onClick(Kit.find(toast, name), nil, function()
			local answered = question
			question = nil
			token += 1
			HudMotion.slideOut(toast, "Top")
			if answered then
				answered.Answer(accept)
			end
		end)
	end
end

function ToastView.show(message: string)
	display(message, false, MenuConfig.ToastTime)
end

-- `stillValid` dicek tiap data kru berubah; pertanyaan yang sudah basi (dijawab di tempat lain) ditutup.
function ToastView.ask(message: string, stillValid: () -> boolean, onAnswer: (boolean) -> ())
	local duration = Config.Crew.InviteExpiry
	question = { Message = message, Answer = onAnswer, StillValid = stillValid, Expiry = os.clock() + duration }
	display(message, true, duration)
end

function ToastView.refresh()
	if not question or question.StillValid() then
		return
	end
	question = nil
	-- Bila yang tampil pesan biasa, biarkan selesai sendiri.
	if toast.AcceptButton.Visible then
		token += 1
		HudMotion.slideOut(toast, "Top")
	end
end

return ToastView
