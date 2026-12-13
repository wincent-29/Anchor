--!strict
-- Play Menu (Design Backlog LB-04): hanya tampilan + kirim aksi; semua aturan ada di CrewService (server).
-- TAMPILAN TIDAK DIBANGUN DI SINI: StarterGui.PlayMenu dirakit di Studio, disambung berdasarkan NAMA oleh
-- modul di folder PlayMenu/ (State = data, Layout = letak HP, *View = tiap bagian, Text = semua teks).
-- Kontrak nama utama:
--   PlayPanel > Board > VoyagePage (ModeList > "<Mode>Card", VisibilityPicker, CrewSizePicker),
--     CrewPage (CrewSlots, BonusAiSlots), ActionBar (HostButton, StartButton, LeaveButton, HintLabel),
--     SidePanel (CrewsPage, StatsPage, FillPage), SideTabs (HP), CloseButton
--   CrewBar (Staging), Toast, Templates (baris daftar yang diklon)
-- Membuka menu juga bisa lewat ProximityPrompt di meja peta (Part bertag "HostMapTable").

local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Net = require(ReplicatedStorage.Shared.Net)
local Types = require(ReplicatedStorage.Shared.Types)

local Modules = script.Parent.Parent.PlayMenu
local CrewView = require(Modules.CrewView)
local Kit = require(Modules.Kit)
local Layout = require(Modules.Layout)
local SideView = require(Modules.SideView)
local StagingView = require(Modules.StagingView)
local State = require(Modules.State)
local Text = require(Modules.Text)
local ToastView = require(Modules.ToastView)
local VoyageView = require(Modules.VoyageView)

local MAP_TABLE_TAG = "HostMapTable"

local PlayMenuController = {}

local crewAction: RemoteFunction
local panel: GuiObject
local sideTabs: Instance
local ready = false

local function send(action: string, payload: { [string]: any }?, quiet: boolean?): boolean
	local success, result = pcall(crewAction.InvokeServer, crewAction, action, payload)
	if success and type(result) == "table" and result.Ok then
		return true
	end
	if not quiet then
		local message = if success and type(result) == "table" then result.Error else nil
		ToastView.show(message or (if success then Text.Failed else Text.ConnectionProblem))
	end
	return false
end

local function renderTabs()
	-- Quick Stats & Fill dibuka dari slot kru, jadi tab Crew yang tetap menyala.
	local active = if State.Tab == "Crews" and State.Side.Page ~= "Crews" then "Crew" else State.Tab
	for _, button in sideTabs:GetChildren() do
		if button:IsA("GuiButton") then
			local selected = button:GetAttribute("Tab") == active
			Kit.find(button, "ArtSelected").Visible = selected
			Kit.find(button, "Art").Visible = not selected
		end
	end
end

local function render()
	if not ready then
		return
	end
	local mine = State.mine()
	if mine and mine.Status ~= "Open" then
		HudMotion.closeModal(panel)
	end
	VoyageView.render()
	CrewView.render()
	SideView.render()
	StagingView.render()
	Layout.refreshTab()
	renderTabs()
end

local function setTab(tab: string)
	State.Tab = tab
	State.Side = { Page = "Crews" }
	render()
	if tab == "Voyage" then
		VoyageView.playIntro()
	elseif tab == "Crew" then
		CrewView.playIntro()
	else
		SideView.playIntro()
	end
end

local function openSide(side: State.Side)
	if State.Compact then
		-- HP: sisi kanan adalah halaman sendiri; Back mengembalikan ke halaman Crew.
		if side.Page == "Crews" then
			setTab("Crew")
			return
		end
		State.Tab = "Crews"
	end
	State.Side = side
	SideView.open(render)
end

local function openPanel()
	local mine = State.mine()
	if HudMotion.isOpen(panel) or (mine and mine.Status ~= "Open") then
		return
	end
	State.Side = { Page = "Crews" }
	State.Tab = "Voyage"
	render()
	HudMotion.openModal(panel)
	VoyageView.playIntro()
	CrewView.playIntro()
	SideView.playIntro()
end

local function onNotify(notification: Types.CrewNotification)
	local from = notification.FromName or "?"
	if notification.Type == "Invite" then
		ToastView.ask(string.format(Text.Invited, from), function()
			return State.mine() == nil
		end, function(accept)
			send("RespondInvite", { CrewId = notification.CrewId, Accept = accept })
		end)
	elseif notification.Type == "StagingRequest" then
		local what = if notification.RequestKind == "Mode"
			then string.format(Text.AskMode, notification.Mode or "?")
			elseif notification.RequestKind == "Component" then Text.AskComponent
			else Text.AskShip
		ToastView.ask(string.format(Text.Asks, from, what), function()
			local mine = State.mine()
			return mine ~= nil and mine.Status == "Staging"
		end, function(accept)
			send("RespondStagingRequest", { UserId = notification.FromUserId, Accept = accept })
		end)
	elseif notification.Type == "JoinRequest" then
		ToastView.ask(string.format(Text.AsksToJoin, from), function()
			return State.hasRequest(notification.FromUserId)
		end, function(accept)
			send("RespondJoinRequest", { UserId = notification.FromUserId, Accept = accept })
		end)
	else
		ToastView.show(notification.Message or notification.Type)
	end
end

-- Meja peta di Lobby: cara "manual" membuka menu hosting (tombol Play = jalan pintas instan).
local function attachMapTablePrompt(part: Instance)
	if not part:IsA("BasePart") then
		return
	end
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "HostPrompt"
	prompt.ActionText = Text.PromptAction
	prompt.ObjectText = Text.PromptObject
	prompt.MaxActivationDistance = Config.Ui.PlayMenu.MapTableDistance
	prompt.RequiresLineOfSight = false
	-- Pemicu dunia 3D memakai animasi yang sama persis dengan tombol HUD (World-to-UI).
	prompt.Triggered:Connect(openPanel)
	prompt.Parent = part
end

-- PLAY (bawah tengah) milik LobbyHud; di sini hanya buka/tutup panel + ikut 4-Way HUD Retraction.
local function wirePlayButton(playerGui: Instance)
	local bottomBar = Kit.find(Kit.find(playerGui, "LobbyHud"), "BottomBar")
	local playButton = Kit.find(bottomBar, "PlayButton")
	playButton.Activated:Connect(openPanel)
	HudMotion.bindButton(playButton)
	HudMotion.autoScale(bottomBar)
	HudMotion.register(bottomBar, "Bottom")
end

local function wireMenu(playerGui: Instance)
	local gui = Kit.find(playerGui, "PlayMenu") :: ScreenGui
	panel = Kit.find(gui, "PlayPanel")
	local board = Kit.find(panel, "Board")
	sideTabs = Kit.find(board, "SideTabs")
	local context: Kit.Context = {
		Gui = gui,
		Send = send,
		Toast = ToastView.show,
		Render = render,
		OpenSide = openSide,
	}
	ToastView.bind(gui)
	VoyageView.bind(board, context)
	CrewView.bind(board, context)
	SideView.bind(board, context)
	StagingView.bind(gui, context)
	Kit.onClick(Kit.find(board, "CloseButton"), nil, function()
		HudMotion.closeModal(panel)
	end)
	for _, button in sideTabs:GetChildren() do
		if button:IsA("GuiButton") then
			Kit.onClick(button, nil, function()
				setTab(button:GetAttribute("Tab") :: string)
			end)
		end
	end
	Layout.start(gui, { board, Kit.find(gui, "CrewBar"), Kit.find(gui, "Toast") }, render)
	ready = true
	render()
end

function PlayMenuController:Start()
	crewAction = Net.func("CrewAction")
	-- Sambung event dulu agar data yang datang sebelum GUI siap tidak hilang.
	Net.event("CrewListChanged").OnClientEvent:Connect(function(list: { Types.CrewInfo })
		State.Crews = list
		render()
		ToastView.refresh()
	end)
	Net.event("ProfileChanged").OnClientEvent:Connect(function(profile: Types.PlayerProfile)
		State.Profile = profile
		render()
	end)

	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
	wireMenu(playerGui)
	task.spawn(wirePlayButton, playerGui)
	Net.event("CrewNotify").OnClientEvent:Connect(onNotify)

	CollectionService:GetInstanceAddedSignal(MAP_TABLE_TAG):Connect(attachMapTablePrompt)
	for _, part in CollectionService:GetTagged(MAP_TABLE_TAG) do
		attachMapTablePrompt(part)
	end
	Players.PlayerAdded:Connect(render)
	Players.PlayerRemoving:Connect(function()
		task.defer(render)
	end)
end

return PlayMenuController
