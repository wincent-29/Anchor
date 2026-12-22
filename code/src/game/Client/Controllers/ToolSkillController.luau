--!strict
-- Klien Active Skill tool: menjalankan simulasi dash pemain lokal, suara & efek semua pemain (Skills/SkillRig), kamera
-- (hanya pemain yang menebas), dan tombol skill. Keadaan skill dibaca dari Attribute HumanoidRootPart.
-- Kontrak UI final: ScreenGui "ToolSkillHud" > TextButton "SkillButton" > Frame "Cooldown" (lebar = sisa cooldown).

local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local Greybox = require(ReplicatedStorage.Shared.Ui.Greybox)
local DashSkillSimulation = require(ReplicatedStorage.GameShared.DashSkillSimulation)
local MoveSimulation = require(ReplicatedStorage.GameShared.MoveSimulation)
local EquippedTool = require(ReplicatedStorage.GameShared.EquippedTool)
local LocalCharacter = require(script.Parent.Parent.LocalCharacter)
local SkillRig = require(script.Parent.Parent.Skills.SkillRig)
local Text = require(script.Parent.Parent.Text)

local ToolSkillsConfig = Config.ToolSkills

local COOLDOWN_BAR_HEIGHT = 6 -- piksel
local KEY_LABELS: { [Enum.PreferredInput]: string } = {
	[Enum.PreferredInput.KeyboardAndMouse] = "R",
	[Enum.PreferredInput.Gamepad] = "L2",
}

local player = Players.LocalPlayer

local ToolSkillController = {}

type Entry = { SkillId: string, Rig: SkillRig.Rig }

local rigs: { [Player]: Entry } = {}
local effects: Folder
local button: TextButton
local cooldown: Frame
local baseFov: number? = nil
local shakeUntil = 0

local function removeRig(owner: Player)
	local entry = rigs[owner]
	if entry then
		entry.Rig.Root:Destroy()
		rigs[owner] = nil
	end
end

-- Rig dibuat saat tool-nya mulai dipegang, jadi suaranya sudah termuat sebelum dipakai.
local function rigOf(owner: Player, skillId: string): SkillRig.Rig
	local entry = rigs[owner]
	if entry and entry.SkillId == skillId then
		return entry.Rig
	end
	removeRig(owner)
	local rig = SkillRig.create(ToolSkillsConfig[skillId], effects)
	rigs[owner] = { SkillId = skillId, Rig = rig }
	return rig
end

local function updateEffects(owner: Player)
	local character = owner.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not character or not root or not root:IsA("BasePart") or not humanoid then
		return
	end
	local running = DashSkillSimulation.isActive(root)
	local skillId = if running then root:GetAttribute("SkillId") :: string else EquippedTool.skill(owner)
	local entry = rigs[owner]
	if not skillId and entry then
		skillId = entry.SkillId -- tool disimpan di tengah jalan: suara & jejaknya tetap harus dihentikan
	end
	if skillId then
		SkillRig.update(rigOf(owner, skillId), character, root, humanoid)
	end
end

-- ===== Kamera =====

local function stepCamera(dt: number)
	local camera = Workspace.CurrentCamera
	local root = LocalCharacter.alive()
	local skill = if root then ToolSkillsConfig[(root:GetAttribute("SkillId") or "") :: string] else nil
	if not camera or not root or not skill then
		return
	end
	local settings = skill.Camera
	local rush = SkillRig.rush(skill, root)
	if rush > 0 and not baseFov then
		baseFov = camera.FieldOfView
	end
	if baseFov then
		local goal = baseFov + settings.FovKick * rush
		camera.FieldOfView += (goal - camera.FieldOfView) * math.min(settings.FovSpeed * dt, 1)
		if rush == 0 and math.abs(camera.FieldOfView - baseFov) < 0.05 then
			camera.FieldOfView = baseFov
			baseFov = nil
		end
	end
	local remaining = shakeUntil - os.clock()
	if remaining > 0 and camera.CameraType == Enum.CameraType.Custom then
		local strength = settings.ShakeStuds * remaining / settings.ShakeTime
		local phase = os.clock() * settings.ShakeFrequency
		camera.CFrame *= CFrame.new(math.sin(phase) * strength, math.cos(phase * 1.3) * strength, 0)
	end
end

local function onSkillHit(data: any)
	local attacker = data.Attacker
	if not attacker or not ToolSkillsConfig[data.SkillId] then
		return
	end
	SkillRig.hit(rigOf(attacker, data.SkillId), data.Order, data.Position)
	if attacker == player then
		shakeUntil = os.clock() + ToolSkillsConfig[data.SkillId].Camera.ShakeTime
	end
end

-- ===== Tombol =====

local function updateButton()
	local root, humanoid = LocalCharacter.alive()
	local _, dash = EquippedTool.skill(player)
	local _, set, tool = MoveSimulation.setOf(player)
	local skill: any = dash or (set and set.Skill)
	button.Visible = root ~= nil
		and humanoid ~= nil
		and humanoid.SeatPart == nil
		and skill ~= nil
		and player:GetAttribute("LifeState") == nil
	if not button.Visible or not root or not skill then
		return
	end
	local remaining, ready = 0, 0
	if set then
		local slot = (player:GetAttribute("EquippedSlot") or 1) :: number
		ready, remaining = MoveSimulation.charge(root, set.Skill, slot, tool.Tier)
	else
		remaining = math.max(((root:GetAttribute("SkillReadyAt") or 0) :: number) - time(), 0)
	end
	cooldown.Size = UDim2.new(math.min(remaining / skill.Cooldown, 1), 0, 0, COOLDOWN_BAR_HEIGHT)
	local key = KEY_LABELS[UserInputService.PreferredInput]
	button.Text = if remaining > 0 and ready == 0
		then Text.Weapon.SkillCooldown:format(remaining)
		elseif key then Text.Weapon.SkillKey:format(skill.DisplayName, key)
		else skill.DisplayName
end

local function buildHud()
	local gui = Greybox.screen("ToolSkillHud")
	-- Di atas tombol serang (WeaponController).
	button = Greybox.button("SkillButton", "", function() end, {
		AnchorPoint = Vector2.new(1, 1),
		Position = UDim2.new(1, -110, 1, -222),
		Size = UDim2.fromOffset(110, 60),
		BackgroundColor3 = Greybox.Colors.Primary,
		Visible = false,
	}, gui)
	cooldown = Greybox.frame("Cooldown", {
		AnchorPoint = Vector2.new(0, 1),
		Position = UDim2.fromScale(0, 1),
		Size = UDim2.fromOffset(0, COOLDOWN_BAR_HEIGHT),
		BackgroundColor3 = Greybox.Colors.Text,
		Active = false,
	}, button)
	gui.Parent = player:WaitForChild("PlayerGui")
end

-- Tahan & lepas tombol layar = tahan & lepas R.
local function bindButton()
	local context = player:WaitForChild(DashSkillSimulation.Name, 30)
	local action = context and context:WaitForChild(DashSkillSimulation.ActionName, 10)
	if action then
		local binding = Instance.new("InputBinding")
		binding.Name = "TouchBinding"
		binding.UIButton = button
		binding.Parent = action
	end
end

function ToolSkillController:Start()
	DashSkillSimulation.initialize()
	effects = Instance.new("Folder")
	effects.Name = "SkillEffects"
	effects.Parent = Workspace

	buildHud()
	task.spawn(bindButton)
	task.spawn(function()
		local clips = {}
		for _, skill in ToolSkillsConfig do
			table.insert(clips, DashSkillSimulation.animationOf(skill))
		end
		ContentProvider:PreloadAsync(clips)
	end)
	Players.PlayerRemoving:Connect(removeRig)
	Net.event("CombatEvent").OnClientEvent:Connect(function(data)
		if data.Type == "SkillHit" then
			onSkillHit(data)
		end
	end)
	RunService.RenderStepped:Connect(function()
		for _, owner in Players:GetPlayers() do
			updateEffects(owner)
		end
		updateButton()
	end)
	RunService:BindToRenderStep("ToolSkillCamera", Enum.RenderPriority.Camera.Value + 2, stepCamera)
end

return ToolSkillController
