--!strict
-- Sisi kanan panel: Active Crews (+ Join Requests), Quick Stats pemain / AI crew, dan pemilih isi berth.

local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Types = require(ReplicatedStorage.Shared.Types)
local Kit = require(script.Parent.Kit)
local State = require(script.Parent.State)
local Text = require(script.Parent.Text)

local localPlayer = Players.LocalPlayer

local SideView = {}

local panel: any
local crewList: ScrollingFrame
local stats: any
local fill: any
local fillList: ScrollingFrame
local context: Kit.Context
local inviting = false -- undangan sedang dikirim; klik ganda diabaikan agar tidak membuat kru dua kali
local shownKey = "" -- isi yang sedang tampil; sama = tidak dibangun ulang (hover tidak terputus)

local function addText(template: string, parent: Instance, text: string, order: number)
	Kit.clone(context.Gui, template, parent, order).Text = text
end

-- ===== Active Crews =====

local function crewTip(crew: Types.CrewInfo, hostName: string): string
	local names = {}
	for _, member in crew.Members do
		table.insert(names, member.Name)
	end
	return Kit.tip({
		`{crew.Mode}, {Text.VisibilityName[crew.Visibility]}`,
		string.format(Text.CrewTipCaptain, hostName),
		string.format(Text.CrewTipMembers, table.concat(names, ", ")),
	})
end

local function enterCrew(crew: Types.CrewInfo)
	if crew.Visibility == "Public" then
		context.Send("Join", { CrewId = crew.Id })
		return
	end
	-- Kru Friends: server memeriksa pertemanan; kalau ditolak, kirim permintaan ke kapten.
	if crew.Visibility == "Friends" and context.Send("Join", { CrewId = crew.Id }, true) then
		return
	end
	if context.Send("AskToJoin", { CrewId = crew.Id }) then
		context.Toast(Text.AskSent)
	end
end

local function crewRow(crew: Types.CrewInfo, mine: Types.CrewInfo?, order: number)
	local row = Kit.clone(context.Gui, "CrewRow", crewList, order)
	local hostName = "?"
	for _, member in crew.Members do
		if member.UserId == crew.HostUserId then
			hostName = member.Name
		end
	end
	row.Title.Text = hostName
	row.Info.Text = string.format(Text.CrewInfo, crew.Mode, #crew.Members, crew.MaxPlayers)
	Kit.setPortrait(row.Portrait, crew.HostUserId)
	HudMotion.bindHover(row, crewTip(crew, hostName), 1)

	local full = #crew.Members >= crew.MaxPlayers
	local open = not mine and not full and crew.Status == "Open"
	local isPublic = crew.Visibility == "Public"
	row.JoinButton.Visible = open and isPublic
	row.AskButton.Visible = open and not isPublic
	row.StatusLabel.Visible = not open
	row.StatusLabel.Text = if mine and mine.Id == crew.Id
		then Text.Yours
		elseif crew.Status ~= "Open" then Text.Aboard
		elseif full then Text.Full
		else Text.VisibilityName[crew.Visibility]
	local askTip = if crew.Visibility == "Friends" then Text.JoinFriendsTip else Text.AskTip
	Kit.onClick(row.JoinButton, Kit.tip(Text.JoinTip), function()
		enterCrew(crew)
	end)
	Kit.onClick(row.AskButton, Kit.tip(askTip), function()
		enterCrew(crew)
	end)
end

local function requestRow(requester: Types.CrewMemberInfo, order: number)
	local row = Kit.clone(context.Gui, "RequestRow", crewList, order)
	row.Title.Text = requester.Name
	row.Info.Text = Text.WantsToJoin
	Kit.setPortrait(row.Portrait, requester.UserId)
	local lines = { requester.Name, Text.WantsToJoin }
	if requester.Stats then
		table.insert(lines, string.format(Text.WonTip, requester.Stats.Won, requester.Stats.EnemiesKilled))
	end
	HudMotion.bindHover(row, Kit.tip(lines), 1)
	for name, accept in { AcceptButton = true, DeclineButton = false } :: { [string]: boolean } do
		Kit.onClick(row[name], nil, function()
			context.Send("RespondJoinRequest", { UserId = requester.UserId, Accept = accept })
		end)
	end
end

local function renderCrews()
	local mine = State.mine()
	Kit.clearRows(crewList)
	local order = 0
	local function nextOrder(): number
		order += 1
		return order
	end
	if mine and State.isHost() and #mine.PendingRequests > 0 then
		addText("SectionTitle", crewList, Text.JoinRequests, nextOrder())
		for _, requester in mine.PendingRequests do
			requestRow(requester, nextOrder())
		end
	end
	addText("SectionTitle", crewList, Text.ActiveCrews, nextOrder())
	if #State.Crews == 0 then
		addText("EmptyLabel", crewList, Text.NoCrews, nextOrder())
	end
	for _, crew in State.Crews do
		crewRow(crew, mine, nextOrder())
	end
end

-- ===== Quick Stats =====

local function setTile(index: number, label: string, value: number, format: (number) -> string)
	local tile = stats[`Stat{index}`]
	tile.Visible = true
	tile.StatLabel.Text = label
	HudMotion.countTo(tile.Value, 0, value, format)
end

local function renderPlayerStats(member: Types.CrewMemberInfo)
	local mine = State.mine()
	local identity = stats.Identity
	Kit.setPortrait(identity.Portrait, member.UserId)
	identity.RoleIcon.Visible = false
	identity.DisplayName.Text = member.Name
	identity.Tag.Text = if not mine
		then Text.You
		elseif mine.HostUserId == member.UserId then Text.Captain
		else Text.CrewMate
	identity.Sub.Text = if mine then string.format(Text.SailingMode, mine.Mode) else Text.Lobby

	local class = (Config.Classes.Classes :: any)[member.Class or Config.Classes.DefaultClass]
	stats.InfoRow.ClassIcon.Visible = true
	stats.InfoRow.RoleIcon.Visible = false
	stats.InfoRow.InfoTitle.Text = if class then class.DisplayName else ""
	stats.InfoRow.InfoText.Text = if class then class.Description else ""

	local data = member.Stats or { Played = 0, Won = 0, BestWinStreak = 0, EnemiesKilled = 0, Repairs = 0 }
	setTile(1, Text.VoyagesWon, data.Won, function(value)
		return string.format(Text.WonOf, value, data.Played)
	end)
	setTile(2, Text.BestStreak, data.BestWinStreak, tostring)
	setTile(3, Text.Enemies, data.EnemiesKilled, tostring)
	setTile(4, Text.Repairs, data.Repairs, tostring)
	stats.RuleText.Visible = false
	stats.KickButton.Visible = State.isHost() and member.UserId ~= localPlayer.UserId
end

local function renderAiStats(ai: State.AiInfo)
	local identity = stats.Identity
	Kit.setPortrait(identity.Portrait, nil)
	identity.RoleIcon.Visible = true
	identity.DisplayName.Text = ai.Name
	identity.Tag.Text = Text.AiTag
	identity.Sub.Text = ai.Role
	stats.InfoRow.ClassIcon.Visible = false
	stats.InfoRow.RoleIcon.Visible = true
	stats.InfoRow.InfoTitle.Text = ai.Role
	stats.InfoRow.InfoText.Text = ai.RoleText
	for index, entry in { { Text.AiBaseStat, ai.BaseStat }, { Text.AiPlaced, ai.Placement } } do
		setTile(index, entry[1], 0, function()
			return entry[2]
		end)
	end
	stats.Stat3.Visible = false
	stats.Stat4.Visible = false
	stats.RuleText.Visible = true
	stats.RuleText.Text = Text.AiRule
	stats.KickButton.Visible = false
end

-- ===== Fill This Berth =====

-- Belum punya kru: buat dulu dengan pengaturan yang sedang dipilih, lalu kirim undangannya.
local function sendInvite(player: Player)
	if inviting then
		return
	end
	inviting = true
	local hosted = State.mine() ~= nil or context.Send("Host", table.clone(State.Draft) :: any)
	if hosted and context.Send("Invite", { UserId = player.UserId }) then
		context.Toast(string.format(Text.InviteSent, player.DisplayName))
	end
	inviting = false
end

local function renderInvites()
	local players = State.invitable()
	for order, player in players do
		local row = Kit.clone(context.Gui, "InviteRow", fillList, order)
		row.Title.Text = player.DisplayName
		row.Info.Text = Text.InLobby
		Kit.setPortrait(row.Portrait, player.UserId)
		Kit.onClick(row.InviteButton, nil, function()
			sendInvite(player)
		end)
	end
	if #players == 0 then
		addText("EmptyLabel", fillList, Text.FillInviteEmpty, 1)
	end
end

local function renderAiChoices()
	for order, ai in State.AiCrew do
		local row = Kit.clone(context.Gui, "AiRow", fillList, order)
		row.Title.Text = ai.Name
		row.Info.Text = ai.Role
		row.Portrait.Visible = false
		HudMotion.bindHover(row, Kit.tip({ ai.Name, ai.RoleText, ai.BaseStat }), 1)
		Kit.onClick(row.ViewButton, nil, function()
			context.OpenSide({ Page = "Stats", AiId = ai.Id })
		end)
	end
	if #State.AiCrew == 0 then
		addText("EmptyLabel", fillList, Text.FillAiEmpty, 1)
	end
end

local function renderFill()
	local isInvite = State.Side.Tab ~= "Ai"
	for name, active in { InviteTab = isInvite, AiTab = not isInvite } :: { [string]: boolean } do
		local tab = fill.SourceTabs[name]
		Kit.setSegment(tab, active)
		if active then
			HudMotion.slideTo(fill.SourceTabs.Selected, tab.Position)
		end
	end
	fill.FillHint.Text = if isInvite then Text.FillInvite else Text.FillAi
	Kit.clearRows(fillList)
	if isInvite then
		renderInvites()
	else
		renderAiChoices()
	end
end

-- ===== Siklus =====

function SideView.bind(board: Instance, ctx: Kit.Context)
	context = ctx
	panel = Kit.find(board, "SidePanel")
	crewList = Kit.find(Kit.find(panel, "CrewsPage"), "CrewList")
	stats = Kit.find(panel, "StatsPage")
	fill = Kit.find(panel, "FillPage")
	fillList = Kit.find(Kit.find(fill, "FillHolder"), "FillList")

	local function back()
		ctx.OpenSide({ Page = "Crews" })
	end
	Kit.onClick(Kit.find(stats, "BackButton"), Text.BackTip, back)
	Kit.onClick(Kit.find(fill, "BackButton"), Text.BackTip, back)
	Kit.onClick(Kit.find(stats, "KickButton"), Kit.tip(Text.KickTip), function()
		local userId = State.Side.UserId
		if userId then
			ctx.Send("Kick", { UserId = userId })
		end
	end)
	for index, tip in Text.StatTips do
		HudMotion.bindHover(Kit.find(stats, `Stat{index}`), function()
			return if State.Side.UserId then tip else nil
		end)
	end

	local tabs = Kit.find(fill, "SourceTabs")
	local function bindTab(name: string, tab: "Invite" | "Ai", tip: string)
		Kit.onClick(Kit.find(tabs, name), tip, function()
			if State.Side.Tab ~= tab then
				State.Side = { Page = "Fill", Tab = tab }
				SideView.render()
				HudMotion.staggerIn(fillList, 0)
			end
		end)
	end
	bindTab("InviteTab", "Invite", Text.InviteTabTip)
	bindTab("AiTab", "Ai", Text.AiTabTip)
end

function SideView.playIntro()
	if State.Side.Page == "Crews" then
		HudMotion.staggerIn(crewList, Config.Ui.Motion.ContentDelay)
	end
end

-- Data yang memengaruhi halaman aktif, dijadikan satu kunci.
local function contentKey(): string
	local side = State.Side
	if side.Page == "Stats" then
		local mine = State.mine()
		return HttpService:JSONEncode({
			Side = side,
			Subject = (State.findMember(side.UserId) or State.findAi(side.AiId)) :: any,
			Host = if mine then mine.HostUserId else 0,
			Mode = if mine then mine.Mode else "",
		})
	elseif side.Page == "Fill" then
		local ids = {}
		for _, player in State.invitable() do
			table.insert(ids, player.UserId)
		end
		return HttpService:JSONEncode({ Side = side, Players = ids, Ai = State.AiCrew, InCrew = State.mine() ~= nil })
	end
	return HttpService:JSONEncode({ Side = side, Crews = State.Crews })
end

-- Subjek halaman hilang (keluar kru, kru bubar, kru penuh): kembali ke daftar.
local function dropStalePage()
	local side = State.Side
	local stale = false
	if side.Page == "Stats" then
		stale = not State.findMember(side.UserId) and not State.findAi(side.AiId)
	elseif side.Page == "Fill" and side.Tab ~= "Ai" then
		stale = #State.members() >= State.settings().MaxPlayers
	end
	if stale then
		State.Side = { Page = "Crews" }
	end
end

function SideView.render()
	dropStalePage()
	local side = State.Side
	local key = contentKey()
	if key == shownKey then
		return
	end
	shownKey = key
	panel.CrewsPage.Visible = side.Page == "Crews"
	panel.StatsPage.Visible = side.Page == "Stats"
	panel.FillPage.Visible = side.Page == "Fill"
	if side.Page == "Crews" then
		renderCrews()
	elseif side.Page == "Fill" then
		renderFill()
	else
		local member = State.findMember(side.UserId)
		local ai = State.findAi(side.AiId)
		if member then
			renderPlayerStats(member)
		elseif ai then
			renderAiStats(ai)
		end
	end
end

-- Pindah halaman dengan cross-fade; `onSwap` merender ulang semua tampilan saat panel sedang pudar.
function SideView.open(onSwap: () -> ())
	HudMotion.crossFade(panel, function()
		onSwap()
		local page = State.Side.Page
		if page == "Crews" then
			HudMotion.staggerIn(crewList, 0)
		elseif page == "Fill" then
			HudMotion.staggerIn(fillList, 0)
		end
	end)
end

return SideView
