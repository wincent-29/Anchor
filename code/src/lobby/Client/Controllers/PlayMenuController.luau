--!strict
-- GREYBOX Play Menu (Design Backlog LB-04). Hanya tampilan + kirim aksi; semua aturan ada di CrewService (server).
-- Kontrak untuk UI final (Figma):
--   ScreenGui "PlayMenu"
--     TextButton "PlayButton"
--     Frame "PlayPanel" > Frame "LeftColumn" (HostSection / CrewSection) & Frame "RightColumn" > ScrollingFrame "CrewList"
--     Frame "Toast" (notifikasi; undangan & permintaan join punya tombol Accept/Decline)

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local Net = require(ReplicatedStorage.Shared.Net)
local Types = require(ReplicatedStorage.Shared.Types)

local CrewConfig = Config.Crew
local localPlayer = Players.LocalPlayer

local PlayMenuController = {}

local crewAction: RemoteFunction
local gui: ScreenGui
local panel: Frame
local leftColumn: Frame
local crewListFrame: ScrollingFrame
local toast: Frame

local latestList: { Types.CrewInfo } = {}
-- Pilihan host sebelum membuat kru (saat sudah di kru, nilai diambil dari kru).
local draft = {
	Mode = CrewConfig.DefaultMode :: string,
	Visibility = CrewConfig.DefaultVisibility :: string,
	MaxPlayers = CrewConfig.DefaultMaxPlayers,
}

local render: () -> ()

-- ===== Helper =====

local function cycle(options: { any }, current: any): any
	local index = table.find(options, current) or 0
	return options[index % #options + 1]
end

local function myCrew(): Types.CrewInfo?
	for _, crew in latestList do
		for _, member in crew.Members do
			if member.UserId == localPlayer.UserId then
				return crew
			end
		end
	end
	return nil
end

local toastToken = 0
local function showToast(message: string, buttons: { { Text: string, OnClick: () -> () } }?)
	toastToken += 1
	local token = toastToken
	Greybox.clear(toast)
	Greybox.label("Message", message, { Size = UDim2.new(1, 0, 0, 32), LayoutOrder = 1 }, toast)
	if buttons then
		local row = Greybox.row("Buttons", 48, toast)
		row.LayoutOrder = 2
		row.BackgroundTransparency = 1
		for i, info in buttons do
			Greybox.button(`Button{i}`, info.Text, function()
				toast.Visible = false
				info.OnClick()
			end, { Size = UDim2.new(0.5, -6, 1, -4), LayoutOrder = i }, row)
		end
	end
	toast.Visible = true
	task.delay(if buttons then CrewConfig.InviteExpiry else 4, function()
		if toastToken == token then
			toast.Visible = false
		end
	end)
end

local function send(action: string, payload: { [string]: any }?)
	local success, result = pcall(crewAction.InvokeServer, crewAction, action, payload)
	if not success then
		showToast("Connection problem. Please try again.")
	elseif type(result) == "table" and not result.Ok then
		showToast(result.Error or "Failed.")
	end
end

-- ===== Render =====

local function renderHostSection()
	Greybox.label("Title", "Create Crew", { LayoutOrder = 1 }, leftColumn)
	Greybox.button("ModeButton", `Mode: {draft.Mode}`, function()
		draft.Mode = cycle(Config.Modes.Order, draft.Mode)
		render()
	end, { LayoutOrder = 2 }, leftColumn)
	Greybox.button("VisibilityButton", `Visibility: {draft.Visibility}`, function()
		draft.Visibility = cycle(CrewConfig.Visibilities, draft.Visibility)
		render()
	end, { LayoutOrder = 3 }, leftColumn)
	Greybox.button("MaxPlayersButton", `Players: {draft.MaxPlayers}`, function()
		draft.MaxPlayers = draft.MaxPlayers % CrewConfig.DefaultMaxPlayers + 1
		render()
	end, { LayoutOrder = 4 }, leftColumn)
	Greybox.button("HostButton", "Host", function()
		send("Host", { Mode = draft.Mode, Visibility = draft.Visibility, MaxPlayers = draft.MaxPlayers })
	end, { LayoutOrder = 5, BackgroundColor3 = Greybox.Colors.Primary }, leftColumn)
end

local function renderCrewSection(crew: Types.CrewInfo)
	local isHost = crew.HostUserId == localPlayer.UserId
	local order = 0
	local function nextOrder(): number
		order += 1
		return order
	end

	Greybox.label(
		"Title",
		`Your Crew ({#crew.Members}/{crew.MaxPlayers}){if crew.Status == "Departing" then " - Departing..." else ""}`,
		{ LayoutOrder = nextOrder() },
		leftColumn
	)

	if isHost then
		Greybox.button("ModeButton", `Mode: {crew.Mode}`, function()
			send("UpdateSettings", { Mode = cycle(Config.Modes.Order, crew.Mode) })
		end, { LayoutOrder = nextOrder() }, leftColumn)
		Greybox.button("VisibilityButton", `Visibility: {crew.Visibility}`, function()
			send("UpdateSettings", { Visibility = cycle(CrewConfig.Visibilities, crew.Visibility) })
		end, { LayoutOrder = nextOrder() }, leftColumn)
	else
		Greybox.label("Settings", `Mode: {crew.Mode} | {crew.Visibility}`, { LayoutOrder = nextOrder() }, leftColumn)
	end

	local members = Greybox.list("Members", { Size = UDim2.new(1, 0, 0, 120), LayoutOrder = nextOrder() }, leftColumn)
	for _, member in crew.Members do
		local row = Greybox.row(`Member_{member.UserId}`, 40, members)
		local tag = if member.UserId == crew.HostUserId then " (Host)" else ""
		Greybox.label("Name", member.Name .. tag, { Size = UDim2.new(0.65, 0, 1, -8) }, row)
		if isHost and member.UserId ~= localPlayer.UserId then
			Greybox.button("KickButton", "Kick", function()
				send("Kick", { UserId = member.UserId })
			end, { Size = UDim2.new(0.3, 0, 1, -4), BackgroundColor3 = Greybox.Colors.Danger }, row)
		end
	end

	if isHost and #crew.PendingRequests > 0 then
		Greybox.label("RequestsTitle", "Join Requests", { LayoutOrder = nextOrder() }, leftColumn)
		for _, requester in crew.PendingRequests do
			local row = Greybox.row(`Request_{requester.UserId}`, 44, leftColumn)
			row.LayoutOrder = nextOrder()
			Greybox.label("Name", requester.Name, { Size = UDim2.new(0.4, 0, 1, -8) }, row)
			Greybox.button("AcceptButton", "Accept", function()
				send("RespondJoinRequest", { UserId = requester.UserId, Accept = true })
			end, { Size = UDim2.new(0.28, 0, 1, -4), BackgroundColor3 = Greybox.Colors.Primary }, row)
			Greybox.button("DeclineButton", "Decline", function()
				send("RespondJoinRequest", { UserId = requester.UserId, Accept = false })
			end, { Size = UDim2.new(0.28, 0, 1, -4), BackgroundColor3 = Greybox.Colors.Danger }, row)
		end
	end

	-- Undang pemain Lobby yang belum berada di kru mana pun.
	local inCrew: { [number]: boolean } = {}
	for _, other in latestList do
		for _, member in other.Members do
			inCrew[member.UserId] = true
		end
	end
	local invitable = {}
	for _, player in Players:GetPlayers() do
		if not inCrew[player.UserId] then
			table.insert(invitable, player)
		end
	end
	if #invitable > 0 and #crew.Members < crew.MaxPlayers then
		Greybox.label("InviteTitle", "Invite Players", { LayoutOrder = nextOrder() }, leftColumn)
		local inviteList =
			Greybox.list("InviteList", { Size = UDim2.new(1, 0, 0, 100), LayoutOrder = nextOrder() }, leftColumn)
		for _, player in invitable do
			local row = Greybox.row(`Invite_{player.UserId}`, 40, inviteList)
			Greybox.label("Name", player.DisplayName, { Size = UDim2.new(0.6, 0, 1, -8) }, row)
			Greybox.button("InviteButton", "Invite", function()
				send("Invite", { UserId = player.UserId })
			end, { Size = UDim2.new(0.35, 0, 1, -4) }, row)
		end
	end

	Greybox.button("LeaveButton", "Leave Crew", function()
		send("Leave")
	end, { LayoutOrder = nextOrder(), BackgroundColor3 = Greybox.Colors.Danger }, leftColumn)
	if isHost then
		Greybox.button("StartButton", "Set Sail!", function()
			send("Start")
		end, { LayoutOrder = nextOrder(), BackgroundColor3 = Greybox.Colors.Primary }, leftColumn)
	end
end

local function renderCrewList(mine: Types.CrewInfo?)
	Greybox.clear(crewListFrame)
	if #latestList == 0 then
		Greybox.label("Empty", "No crews yet. Be the host!", {}, crewListFrame)
		return
	end
	for _, crew in latestList do
		local hostName = "?"
		for _, member in crew.Members do
			if member.UserId == crew.HostUserId then
				hostName = member.Name
			end
		end
		local row = Greybox.row(`Crew_{crew.Id}`, 48, crewListFrame)
		Greybox.label(
			"Info",
			`{hostName} | {crew.Mode} | {#crew.Members}/{crew.MaxPlayers} | {crew.Visibility}`,
			{ Size = UDim2.new(0.62, 0, 1, -8), TextXAlignment = Enum.TextXAlignment.Left },
			row
		)
		local full = #crew.Members >= crew.MaxPlayers
		if not mine and not full and crew.Status == "Open" then
			local isPublic = crew.Visibility == "Public"
			Greybox.button(
				if isPublic then "JoinButton" else "AskButton",
				if isPublic then "Join" else "Ask",
				function()
					-- Kru Friends: coba Join langsung (server cek pertemanan); kalau ditolak, kirim Ask.
					if crew.Visibility == "Friends" then
						local success, result = pcall(crewAction.InvokeServer, crewAction, "Join", { CrewId = crew.Id })
						if success and type(result) == "table" and result.Ok then
							return
						end
					end
					send(if isPublic then "Join" else "AskToJoin", { CrewId = crew.Id })
				end,
				{ Size = UDim2.new(0.33, 0, 1, -4), BackgroundColor3 = Greybox.Colors.Primary },
				row
			)
		end
	end
end

function render()
	local mine = myCrew()
	Greybox.clear(leftColumn)
	if mine then
		renderCrewSection(mine)
	else
		renderHostSection()
	end
	renderCrewList(mine)
end

-- ===== Build =====

local function buildGui()
	gui = Instance.new("ScreenGui")
	gui.Name = "PlayMenu"
	gui.ResetOnSpawn = false

	Greybox.button("PlayButton", "Play", function()
		panel.Visible = not panel.Visible
	end, {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -16),
		Size = UDim2.fromOffset(180, 56),
		BackgroundColor3 = Greybox.Colors.Primary,
	}, gui)

	panel = Greybox.frame("PlayPanel", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.47),
		Size = UDim2.fromScale(0.8, 0.72),
		Visible = false,
	}, gui)
	local constraint = Instance.new("UISizeConstraint")
	constraint.MaxSize = Vector2.new(820, 520)
	constraint.Parent = panel

	Greybox.button("CloseButton", "X", function()
		panel.Visible = false
	end, {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, -6, 0, 6),
		Size = UDim2.fromOffset(44, 44),
		BackgroundColor3 = Greybox.Colors.Danger,
		ZIndex = 2,
	}, panel)

	leftColumn = Greybox.list("LeftColumn", {
		Position = UDim2.fromOffset(12, 12),
		Size = UDim2.new(0.45, -18, 1, -24),
	}) :: any
	leftColumn.Parent = panel

	local rightColumn = Greybox.frame("RightColumn", {
		Position = UDim2.new(0.45, 6, 0, 56),
		Size = UDim2.new(0.55, -18, 1, -68),
		BackgroundTransparency = 1,
	}, panel)
	Greybox.label("Title", "Active Crews", { Position = UDim2.fromOffset(0, -40) }, rightColumn)
	crewListFrame = Greybox.list("CrewList", { Size = UDim2.fromScale(1, 1) }, rightColumn)

	toast = Greybox.frame("Toast", {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, 16),
		Size = UDim2.fromOffset(360, 96),
		Visible = false,
	}, gui)
	local toastLayout = Instance.new("UIListLayout")
	toastLayout.Padding = UDim.new(0, 6)
	toastLayout.SortOrder = Enum.SortOrder.LayoutOrder
	toastLayout.Parent = toast
	local toastPadding = Instance.new("UIPadding")
	toastPadding.PaddingTop = UDim.new(0, 8)
	toastPadding.PaddingLeft = UDim.new(0, 8)
	toastPadding.PaddingRight = UDim.new(0, 8)
	toastPadding.Parent = toast

	gui.Parent = localPlayer:WaitForChild("PlayerGui")
end

local function onNotify(notification: Types.CrewNotification)
	if notification.Type == "Invite" then
		local crewId = notification.CrewId
		showToast(`{notification.FromName} invited you to their crew.`, {
			{
				Text = "Accept",
				OnClick = function()
					send("RespondInvite", { CrewId = crewId, Accept = true })
				end,
			},
			{
				Text = "Decline",
				OnClick = function()
					send("RespondInvite", { CrewId = crewId, Accept = false })
				end,
			},
		})
	elseif notification.Type == "JoinRequest" then
		local fromUserId = notification.FromUserId
		showToast(`{notification.FromName} wants to join.`, {
			{
				Text = "Accept",
				OnClick = function()
					send("RespondJoinRequest", { UserId = fromUserId, Accept = true })
				end,
			},
			{
				Text = "Decline",
				OnClick = function()
					send("RespondJoinRequest", { UserId = fromUserId, Accept = false })
				end,
			},
		})
	else
		showToast(notification.Message or notification.Type)
	end
end

function PlayMenuController:Start()
	crewAction = Net.func("CrewAction")
	buildGui()
	render()

	Net.event("CrewListChanged").OnClientEvent:Connect(function(list: { Types.CrewInfo })
		latestList = list
		render()
	end)
	Net.event("CrewNotify").OnClientEvent:Connect(onNotify)
	Players.PlayerAdded:Connect(render)
	Players.PlayerRemoving:Connect(function()
		task.defer(render)
	end)
end

return PlayMenuController
