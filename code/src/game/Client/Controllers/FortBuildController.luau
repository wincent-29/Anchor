--!strict
-- Panel pilihan bangunan untuk Titik Bangun Fortress. Dibuka dari tiang (prompt "SitePrompt" selama titik kosong, atau
-- "ChangePrompt"). Mengganti bangunan yang sudah dibayar perlu ditekan dua kali. GREYBOX (Design Backlog GM-24).
-- Kontrak UI final: ScreenGui "FortBuildPanel" > Frame "Panel" > TextLabel "Title", TextButton "CloseButton",
--   Frame "Options" > Frame "<Build>" (TextLabel "Name", "Summary", "Levels", TextButton "ChooseButton").

local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local ActionClient = require(script.Parent.Parent.ActionClient)
local LocalCharacter = require(script.Parent.Parent.LocalCharacter)
local Text = require(script.Parent.Parent.Text)
local Feed = require(script.Parent.Parent.Ui.Feed)
local Panels = require(script.Parent.Parent.Ui.Panels)

local BuildsConfig = Config.FortBuilds
local PanelConfig = Config.GameHud.FortBuild
local PANEL_NAME = "FortBuild"
local HEADER = 40
local MARGIN = 8

local request = ActionClient.new("FortAction")

local FortBuildController = {}

local panel: Frame
local title: TextLabel
local options: Frame
local post: BasePart? = nil
local connection: RBXScriptConnection? = nil
local armed: string? = nil -- pilihan yang menunggu tekanan kedua

local function close()
	if connection then
		connection:Disconnect()
		connection = nil
	end
	post, armed = nil, nil
	panel.Visible = false
	Panels.closed(PANEL_NAME)
end

local function detailOf(build: any): string
	local lines: { string } = {}
	for index, level in build.Levels do
		local values: { number } = {}
		for _, key in build.DetailKeys do
			table.insert(values, level[key])
		end
		table.insert(lines, Text.Fort.Level:format(index, level.Cost, build.Detail:format(table.unpack(values))))
	end
	return table.concat(lines, "\n")
end

local render: () -> ()

local function choose(target: BasePart, buildId: string)
	local current = target:GetAttribute("Build")
	local invested = ((target:GetAttribute("Level") or 0) :: number) > 0
		or ((target:GetAttribute("Paid") or 0) :: number) > 0
	if current ~= buildId then
		if invested and armed ~= buildId then
			armed = buildId
			render()
			return
		end
		if not request("Choose", { Post = target, Build = buildId }) or post ~= target then
			return
		end
	end
	close()
end

local function card(target: BasePart, buildId: string, index: number, count: number)
	local build = BuildsConfig.Builds[buildId]
	local frame = Greybox.frame(buildId, {
		Position = UDim2.fromScale((index - 1) / count, 0),
		Size = UDim2.new(1 / count, -MARGIN, 1, 0),
		BackgroundColor3 = PanelConfig.CardColor,
	}, options)
	Greybox.label("Name", build.DisplayName, {
		Position = UDim2.fromOffset(MARGIN, 6),
		Size = UDim2.new(1, -2 * MARGIN, 0, 24),
	}, frame)
	local function paragraph(name: string, text: string, y: UDim, height: UDim)
		Greybox.label(name, text, {
			Position = UDim2.new(0, MARGIN, y.Scale, y.Offset),
			Size = UDim2.new(1, -2 * MARGIN, height.Scale, height.Offset),
			TextScaled = false,
			TextSize = PanelConfig.TextSize,
			TextWrapped = true,
			TextYAlignment = Enum.TextYAlignment.Top,
		}, frame)
	end
	paragraph("Summary", build.Summary, UDim.new(0, 34), UDim.new(0, 48))
	paragraph("Levels", detailOf(build), UDim.new(0, 86), UDim.new(1, -86 - 52))
	local chosen = target:GetAttribute("Build") == buildId
	local text = if chosen
		then Text.Fort.Chosen
		elseif armed == buildId then Text.Fort.Confirm:format((target:GetAttribute("Refund") or 0) :: number)
		else Text.Fort.Choose
	Greybox.button("ChooseButton", text, function()
		choose(target, buildId)
	end, {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.new(0, MARGIN, 1, -MARGIN),
		Size = UDim2.new(1, -2 * MARGIN, 0, 44),
		BackgroundColor3 = if chosen
			then Greybox.Colors.Button
			elseif armed == buildId then Greybox.Colors.Danger
			else Greybox.Colors.Primary,
	}, frame)
end

function render()
	local target = post
	if not target then
		return
	end
	local info: any = nil
	for _, site in BuildsConfig.Sites do
		if site.Id == target:GetAttribute("SiteId") then
			info = site
		end
	end
	local choices = BuildsConfig.Categories[info.Category]
	title.Text = info.DisplayName
	options:ClearAllChildren()
	for index, buildId in choices do
		card(target, buildId, index, #choices)
	end
	local camera = Workspace.CurrentCamera
	local view = if camera then camera.ViewportSize else Vector2.new(1280, 720)
	panel.Size = UDim2.fromOffset(
		math.min(#choices * PanelConfig.CardWidth, view.X * PanelConfig.MaxScreen),
		math.min(PanelConfig.Height, view.Y * PanelConfig.MaxScreen)
	)
end

local function open(target: BasePart)
	close()
	Panels.opened(PANEL_NAME, close)
	post = target
	connection = target.AttributeChanged:Connect(render)
	panel.Visible = true
	render()
end

local function onPrompt(prompt: ProximityPrompt)
	local target = prompt.Parent
	if not target or not target:IsA("BasePart") then
		return
	end
	if prompt.Name == "ChangePrompt" or (prompt.Name == "SitePrompt" and not target:GetAttribute("Build")) then
		open(target)
	end
end

local function build()
	local gui = Greybox.screen("FortBuildPanel", { DisplayOrder = 6 })
	panel = Greybox.frame("Panel", {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.46),
		Visible = false,
		Active = true,
	}, gui)
	title = Greybox.label("Title", "", {
		Position = UDim2.fromOffset(MARGIN, 8),
		Size = UDim2.new(1, -60, 0, HEADER - 16),
		TextXAlignment = Enum.TextXAlignment.Left,
	}, panel)
	Greybox.button("CloseButton", "X", close, {
		AnchorPoint = Vector2.new(1, 0),
		Position = UDim2.new(1, 4, 0, -6),
		Size = UDim2.fromOffset(44, 44),
		ZIndex = 5,
	}, panel)
	options = Greybox.frame("Options", {
		BackgroundTransparency = 1,
		Position = UDim2.fromOffset(MARGIN, HEADER),
		Size = UDim2.new(1, -MARGIN, 1, -HEADER - MARGIN),
	}, panel)
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
end

function FortBuildController:Start()
	build()
	ProximityPromptService.PromptTriggered:Connect(onPrompt)
	Net.event("GameNotify").OnClientEvent:Connect(function(data)
		if data.Type == "FortDenied" then
			Feed.push(Text.Errors[data.Error])
		elseif data.Type == "FortBuilt" then
			Feed.push(Text.Fort.Built:format(BuildsConfig.Builds[data.Build].DisplayName, data.Level))
		end
	end)
	RunService.Heartbeat:Connect(function()
		local target = post
		if not target then
			return
		end
		local humanoid = LocalCharacter.humanoid()
		local root = humanoid and humanoid.RootPart
		if
			not root
			or not target:IsDescendantOf(Workspace)
			or (root.Position - target.Position).Magnitude > BuildsConfig.PanelCloseDistance
		then
			close()
		end
	end)
end

return FortBuildController
