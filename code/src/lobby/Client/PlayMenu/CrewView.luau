--!strict
-- "Current Crew": slot pemain, AI Berths, dan tombol Host / Board Ship / Leave.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Types = require(ReplicatedStorage.Shared.Types)
local Kit = require(script.Parent.Kit)
local State = require(script.Parent.State)
local Text = require(script.Parent.Text)
local VoyageView = require(script.Parent.VoyageView)

local CrewConfig = Config.Crew
local Motion = Config.Ui.Motion
local SELECT_POP = Config.Ui.PlayMenu.SelectPop
local localPlayer = Players.LocalPlayer

type Slot = {
	Button: any,
	Kind: "Filled" | "Ai" | "Empty" | "Locked",
	Key: string, -- isi slot; berubah = denyut
	Member: Types.CrewMemberInfo?,
	Ai: State.AiInfo?,
}

local CrewView = {}

local page: any
local actions: any
local slots: { Slot } = {}
local bonusSlots: { Slot } = {}

local function slotButtons(container: Instance): { GuiButton }
	local buttons = {}
	for _, child in container:GetChildren() do
		if child:IsA("GuiButton") then
			table.insert(buttons, child)
		end
	end
	table.sort(buttons, function(a, b)
		return a.LayoutOrder < b.LayoutOrder
	end)
	return buttons
end

-- Tooltip pemain (dipakai juga bar Staging).
function CrewView.memberTip(member: Types.CrewMemberInfo, hint: string?): string
	local mine = State.mine()
	local rank = if not mine then Text.You elseif mine.HostUserId == member.UserId then Text.Captain else Text.CrewMate
	local lines = { member.Name, `{rank}, {Kit.className(member.Class)}` }
	if member.Stats then
		table.insert(lines, string.format(Text.WonTip, member.Stats.Won, member.Stats.EnemiesKilled))
	end
	if hint then
		table.insert(lines, hint)
	end
	return Kit.tip(lines)
end

local function slotTip(slot: Slot, bonus: boolean): string
	if slot.Member then
		return CrewView.memberTip(slot.Member, Text.MemberTipHint)
	elseif slot.Ai then
		return Kit.tip({ slot.Ai.Name, slot.Ai.Role, slot.Ai.RoleText, Text.AiTipStays })
	elseif slot.Kind == "Locked" then
		return Kit.tip(if bonus then Text.AiLockedTip else Text.LockedTip)
	elseif bonus then
		return Kit.tip(Text.AiEmptyTip)
	end
	return Kit.tip(if State.mine() then Text.EmptyTip else Text.EmptyTipNoCrew)
end

local function onSlot(ctx: Kit.Context, slot: Slot, bonus: boolean)
	if slot.Member then
		ctx.OpenSide({ Page = "Stats", UserId = slot.Member.UserId })
	elseif slot.Ai then
		ctx.OpenSide({ Page = "Stats", AiId = slot.Ai.Id })
	elseif slot.Kind == "Locked" then
		HudMotion.pop(slot.Button.LockIcon)
		if not bonus then
			VoyageView.hintSize()
		end
	elseif not State.mine() and not bonus then
		ctx.Toast(Text.HostFirst)
		HudMotion.pop(actions.HostButton, SELECT_POP)
	else
		ctx.OpenSide({ Page = "Fill", Tab = if bonus then "Ai" else "Invite" })
	end
end

function CrewView.bind(board: Instance, ctx: Kit.Context)
	page = Kit.find(board, "CrewPage")
	actions = Kit.find(board, "ActionBar")
	for container, list in { CrewSlots = slots, BonusAiSlots = bonusSlots } :: { [string]: { Slot } } do
		local bonus = list == bonusSlots
		for _, button in slotButtons(Kit.find(page, container)) do
			local slot: Slot = { Button = button, Kind = "Empty", Key = "" }
			table.insert(list, slot)
			Kit.onClick(button, function()
				return slotTip(slot, bonus)
			end, function()
				onSlot(ctx, slot, bonus)
			end)
		end
	end

	Kit.onClick(Kit.find(actions, "HostButton"), Kit.tip(Text.HostTip), function()
		ctx.Send("Host", table.clone(State.Draft) :: any)
	end)
	Kit.onClick(Kit.find(actions, "StartButton"), Kit.tip(Text.StartTip), function()
		ctx.Send("Start")
	end)
	Kit.onClick(Kit.find(actions, "LeaveButton"), Kit.tip(Text.LeaveTip), function()
		ctx.Send("Leave")
	end)
end

function CrewView.playIntro()
	HudMotion.staggerIn(page.CrewSlots, Motion.ContentDelay)
	HudMotion.staggerIn(page.BonusAiSlots, Motion.ContentDelay + #slots * Motion.StaggerDelay)
end

local function renderSlot(slot: Slot, bonus: boolean, captain: boolean)
	local button = slot.Button
	local kind = slot.Kind
	for _, name in { "Filled", "Ai", "Empty", "Locked" } do
		button[`Art{name}`].Visible = name == kind
	end
	local member, ai = slot.Member, slot.Ai
	Kit.setPortrait(button.Portrait, if member then member.UserId else nil)
	button.RoleIcon.Visible = ai ~= nil
	button.LockIcon.Visible = kind == "Locked"
	button.Plus.Visible = kind == "Empty"
	button.CaptainStar.Visible = captain
	if member then
		button.MemberName.Text = if member.UserId == localPlayer.UserId then Text.You else member.Name
		button.MemberClass.Text = Kit.className(member.Class)
	elseif ai then
		button.MemberName.Text = ai.Name
		button.MemberClass.Text = ai.Role
	elseif kind == "Locked" then
		button.MemberName.Text = if bonus then Text.AiLockedName else Text.LockedName
		button.MemberClass.Text = if bonus then Text.AiLockedClass else Text.LockedClass
	else
		button.MemberName.Text = if bonus then Text.AiEmptyName else Text.EmptyName
		button.MemberClass.Text = if bonus then Text.AiEmptyClass else Text.EmptyClass
	end

	local side = State.Side
	button.SelectedGlow.Visible = side.Page == "Stats"
		and ((member ~= nil and side.UserId == member.UserId) or (ai ~= nil and side.AiId == ai.Id))

	local key = `{kind}:{if member then member.UserId elseif ai then ai.Id else ""}`
	if slot.Key ~= "" and slot.Key ~= key then
		HudMotion.pop(button, SELECT_POP)
	end
	slot.Key = key
end

function CrewView.render()
	local mine = State.mine()
	local members = State.members()
	local maxPlayers = State.settings().MaxPlayers
	for index, slot in slots do
		local member = members[index]
		slot.Member = member
		slot.Kind = if member then "Filled" elseif index <= maxPlayers then "Empty" else "Locked"
		renderSlot(slot, false, mine ~= nil and member ~= nil and member.UserId == mine.HostUserId)
	end
	for index, slot in bonusSlots do
		local open = index <= CrewConfig.BonusAiSlots
		slot.Ai = if open then State.AiCrew[index] else nil
		slot.Kind = if slot.Ai then "Ai" elseif open then "Empty" else "Locked"
		renderSlot(slot, true, false)
	end

	local count = `{#members} / {maxPlayers}`
	if page.CrewCount.Text ~= count then
		page.CrewCount.Text = count
		HudMotion.pop(page.CrewCount)
	end
	page.AiCount.Text = `{math.min(#State.AiCrew, CrewConfig.BonusAiSlots)} / {CrewConfig.BonusAiSlots}`

	local isHost = State.isHost()
	local leave, hint = actions.LeaveButton, actions.HintLabel
	actions.HostButton.Visible = mine == nil
	actions.StartButton.Visible = isHost
	leave.Visible = mine ~= nil
	hint.Visible = not isHost
	hint.Text = if mine then Text.HintMember else Text.HintNoCrew
	-- Anggota: tombol Leave ada di kiri, jadi petunjuk bergeser ke kanannya.
	local left = if mine then leave.Size.X.Offset + Config.Ui.PlayMenu.HintGap else 0
	hint.Position = UDim2.new(0, left + hint.Size.X.Offset / 2, 0.5, 0)
end

return CrewView
