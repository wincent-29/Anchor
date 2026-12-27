--!strict
-- Mode aktivitas: saat pemain memegang kemudi, meriam, atau menahan tombol tambal / dorong kapal, semua panel, HUD
-- sekunder, dan prompt lain dimatikan supaya tidak ada aksi yang terpicu tanpa sengaja.
-- Aktivitas dikenali dari nama Seat yang diduduki atau nama ProximityPrompt yang sedang ditahan,
-- atau dari Attribute Player "LifeState" (tumbang / mati).
-- Aktivitas baru = 1 entri di Config.GameHud.Activity.List. Server ikut menolak aksi lain selama pemain duduk
-- (CharacterCheck.isSeated).

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)
local Activity = require(script.Parent.Parent.Activity)
local Panels = require(script.Parent.Parent.Ui.Panels)
local LocalCharacter = require(script.Parent.Parent.LocalCharacter)

local ActivityConfig = Config.GameHud.Activity

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")

local ActivityController = {}

local bySeat: { [string]: string } = {}
local byPrompt: { [string]: string } = {}
local lifeActivity: string? = nil
local heldPrompt: ProximityPrompt? = nil

local function applyGui(gui: Instance)
	if gui:IsA("ScreenGui") and table.find(ActivityConfig.SecondaryHud, gui.Name) then
		gui.Enabled = Activity.showsHud(gui.Name)
	end
end

local function apply()
	local active = Activity.current() ~= nil
	if active then
		Panels.closeCurrent()
	end
	for _, gui in playerGui:GetChildren() do
		applyGui(gui)
	end
	-- Prompt yang sedang ditahan harus tetap hidup (yang lain dibisukan PromptFocusController), jadi layanannya hanya
	-- dimatikan untuk aktivitas duduk.
	ProximityPromptService.Enabled = not active or heldPrompt ~= nil
	-- Joystick & tombol lompat Roblox tidak dipakai saat duduk, dan menutupi tombol kemudi. Saat tumbang tetap ada
	-- karena pemain masih bisa merangkak.
	local current = Activity.current()
	GuiService.TouchControlsEnabled = not (current and ActivityConfig.List[current].Seat)
end

local function seatActivity(): string?
	local humanoid = LocalCharacter.humanoid()
	local seat = humanoid and humanoid.Health > 0 and humanoid.SeatPart
	return if seat then bySeat[seat.Name] else nil
end

local function refresh()
	-- Prompt bisa hilang saat ditahan (lubang keburu ditambal teman).
	if heldPrompt and not (heldPrompt:IsDescendantOf(game) and heldPrompt.Enabled) then
		heldPrompt = nil
	end
	if lifeActivity and player:GetAttribute("LifeState") ~= nil then
		heldPrompt = nil
		Activity.set(lifeActivity)
		return
	end
	Activity.set(seatActivity() or (if heldPrompt then byPrompt[heldPrompt.Name] else nil))
end

local function release(prompt: ProximityPrompt)
	if prompt == heldPrompt then
		heldPrompt = nil
		refresh()
	end
end

function ActivityController:Start()
	for name, info in ActivityConfig.List do
		if info.Seat then
			bySeat[info.Seat] = name
		end
		if info.Prompt then
			byPrompt[info.Prompt] = name
		end
		if info.Life then
			lifeActivity = name
		end
	end

	Activity.Changed:Connect(apply)
	playerGui.ChildAdded:Connect(applyGui)
	ProximityPromptService.PromptHidden:Connect(release)
	ProximityPromptService.PromptButtonHoldBegan:Connect(function(prompt)
		if byPrompt[prompt.Name] then
			heldPrompt = prompt
			refresh()
		end
	end)
	ProximityPromptService.PromptButtonHoldEnded:Connect(release)
	ProximityPromptService.PromptTriggered:Connect(release)
	RunService.Heartbeat:Connect(refresh)
end

return ActivityController
