--!strict
-- Bar "ALL ABOARD" saat kru di kapal host: pilih Class, Mode, kapal, lalu Set Sail. Tanpa blur agar kapal terlihat.

local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local CrewView = require(script.Parent.CrewView)
local Kit = require(script.Parent.Kit)
local State = require(script.Parent.State)
local Text = require(script.Parent.Text)
local VoyageView = require(script.Parent.VoyageView)

local MenuConfig = Config.Ui.PlayMenu

type Choice = { Label: string, Tip: string, Current: boolean, Locked: boolean?, Pick: () -> () }

local StagingView = {}

local bar: any
local menu: any
local menuOwner: GuiButton? = nil
local context: Kit.Context
local shown = false
local memberKey = ""

local function closeMenu()
	menuOwner = nil
	HudMotion.hidePopover(menu)
end

-- Menu pilihan kecil di atas tombolnya; ketuk tombol yang sama untuk menutup.
local function toggleMenu(owner: GuiButton, choices: { Choice })
	if menuOwner == owner then
		closeMenu()
		return
	end
	menuOwner = owner
	local list = menu.StaggerList
	Kit.clearRows(list)
	for order, choice in choices do
		local row = Kit.clone(context.Gui, "ChoiceRow", list, order)
		row.Content.Text = if choice.Current then `{choice.Label}  ✓` else choice.Label
		Kit.setDimmed(row, choice.Locked == true)
		Kit.onClick(row, choice.Tip, function()
			closeMenu()
			if not choice.Current then
				choice.Pick()
			end
		end)
	end
	local count = #choices
	menu.Size = UDim2.fromOffset(
		menu.Size.X.Offset,
		count * MenuConfig.ChoiceRowHeight + (count - 1) * MenuConfig.ChoiceGap + MenuConfig.ChoiceMargin
	)
	menu.Position = owner.Position - UDim2.fromOffset(0, owner.Size.Y.Offset / 2 + MenuConfig.ChoiceGap)
	HudMotion.showPopover(menu)
end

local function equippedClass(): string
	local profile = State.Profile
	return if profile then profile.Classes.Equipped else Config.Classes.DefaultClass
end

local function classChoices(): { Choice }
	local choices: { Choice } = {}
	for _, classId in State.ownedClasses() do
		local class = (Config.Classes.Classes :: any)[classId]
		table.insert(choices, {
			Label = class.DisplayName,
			Tip = Kit.tip({ class.DisplayName, class.Description }),
			Current = classId == equippedClass(),
			Pick = function()
				context.Send("SetClass", { Class = classId })
			end,
		})
	end
	return choices
end

-- Host mengganti mode langsung; anggota mengirim permintaan ke host (server memvalidasi keduanya).
local function modeChoices(): { Choice }
	local choices: { Choice } = {}
	local current = State.settings().Mode
	for _, mode in Config.Modes.Order do
		table.insert(choices, {
			Label = mode,
			Tip = VoyageView.modeTip(mode),
			Current = mode == current,
			Locked = State.isModeLocked(mode),
			Pick = function()
				if State.isModeLocked(mode) then
					context.Toast(Text.ModeLocked)
				elseif State.isHost() then
					context.Send("UpdateSettings", { Mode = mode })
				else
					context.Send("RequestChange", { Kind = "Mode", Mode = mode })
				end
			end,
		})
	end
	return choices
end

-- Tooltip yang berbeda untuk host dan anggota.
local function roleTip(host: { string }, member: { string }): () -> string
	return function()
		return Kit.tip(if State.isHost() then host else member)
	end
end

function StagingView.bind(gui: ScreenGui, ctx: Kit.Context)
	context = ctx
	bar = Kit.find(gui, "CrewBar")
	menu = Kit.find(bar, "ChoiceMenu")
	Kit.onClick(bar.ClassButton, Kit.tip(Text.ClassTip), function()
		toggleMenu(bar.ClassButton, classChoices())
	end)
	Kit.onClick(bar.ModeButton, roleTip(Text.ModeTip, Text.ModeAskTip), function()
		toggleMenu(bar.ModeButton, modeChoices())
	end)
	Kit.onClick(bar.CustomizeShipButton, roleTip(Text.ShipTip, Text.ShipAskTip), function()
		if State.isHost() then
			ctx.Toast(Text.ShipSoon)
		else
			ctx.Send("RequestChange", { Kind = "ShipCustomization" })
		end
	end)
	Kit.onClick(bar.OfferComponentsButton, Kit.tip(Text.OfferTip), function()
		ctx.Send("RequestChange", { Kind = "Component" })
	end)
	for name, entry in
		{
			LeaveButton = { Text.LeaveTip, "Leave" },
			CancelStagingButton = { Text.CancelTip, "CancelStaging" },
			SetSailButton = { Text.SetSailTip, "SetSail" },
		} :: { [string]: { any } }
	do
		Kit.onClick(bar[name], Kit.tip(entry[1]), function()
			ctx.Send(entry[2])
		end)
	end
end

local function renderMembers()
	local mine = State.mine()
	local key = HttpService:JSONEncode({ Members = State.members(), Host = if mine then mine.HostUserId else 0 })
	if key == memberKey then
		return
	end
	memberKey = key
	Kit.clearRows(bar.MemberList)
	for order, member in State.members() do
		local item = Kit.clone(context.Gui, "BarMember", bar.MemberList, order)
		Kit.setPortrait(item.Portrait, member.UserId)
		item.MemberName.Text = member.Name
		item.Plus.Visible = false
		item.CaptainStar.Visible = mine ~= nil and mine.HostUserId == member.UserId
		HudMotion.bindHover(item, CrewView.memberTip(member))
	end
end

function StagingView.render()
	local mine = State.mine()
	local active = mine ~= nil and mine.Status ~= "Open"
	if mine and active then
		local isHost = State.isHost()
		local departing = mine.Status == "Departing"
		renderMembers()
		bar.ClassValue.Text = Kit.className(equippedClass())
		if bar.ModeValue.Text ~= mine.Mode then
			bar.ModeValue.Text = mine.Mode
			HudMotion.pop(bar.ModeValue)
		end
		bar.ShipValue.Text = Text.ShipValue
		bar.SetSailButton.Visible = isHost
		bar.CancelStagingButton.Visible = isHost
		bar.OfferComponentsButton.Visible = not isHost
		bar.LeaveButton.Visible = not isHost
		bar.SetSailButton.Label.Text = if departing then Text.Departing else Text.SetSail
		for _, child in bar:GetChildren() do
			if child:IsA("GuiButton") then
				Kit.setEnabled(child, not departing)
			end
		end
	end
	if active == shown then
		return
	end
	shown = active
	HudMotion.holdHud("Staging", active)
	if active then
		HudMotion.slideIn(bar, "Bottom")
		HudMotion.staggerIn(bar.MemberList, Config.Ui.Motion.ContentDelay)
	else
		closeMenu()
		HudMotion.slideOut(bar, "Bottom")
	end
end

return StagingView
