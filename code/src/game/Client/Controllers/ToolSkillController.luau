--!strict
-- Klien Active Skill tool: menjalankan simulasi dash pemain lokal, suara & efek semua pemain (Skills/SkillRig), kamera
-- (hanya pemain yang menebas), dan tombol skill. Keadaan skill dibaca dari Attribute HumanoidRootPart.
-- Kontrak UI: ScreenGui "ToolSkillHud" > ImageButton "SkillButton" > Frame "Cooldown" (UIGradient "Sweep" = sisa cooldown),
-- TextLabel "Time".

local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local DashSkillSimulation = require(ReplicatedStorage.GameShared.DashSkillSimulation)
local MoveSimulation = require(ReplicatedStorage.GameShared.MoveSimulation)
local EquippedTool = require(ReplicatedStorage.GameShared.EquippedTool)
local LocalCharacter = require(script.Parent.Parent.LocalCharacter)
local SkillRig = require(script.Parent.Parent.Skills.SkillRig)
local Text = require(script.Parent.Parent.Text)
local Hud = require(script.Parent.Parent.Ui.Hud)
local Fov = require(script.Parent.Parent.Vfx.Fov)

local ToolSkillsConfig = Config.ToolSkills

local FOV_RETURN_SPEED = 10
local LAST_SECONDS = 1 -- di bawah ini sisa cooldown ditulis dengan desimal

local player = Players.LocalPlayer

local ToolSkillController = {}

type Entry = { SkillId: string, Rig: SkillRig.Rig }

local rigs: { [Player]: Entry } = {}
local effects: Folder
local button: any
local shakeUntil = 0

local function removeRig(owner: Player)
	local entry = rigs[owner]
	if entry then
		SkillRig.destroy(entry.Rig)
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
	local rig = SkillRig.create(ToolSkillsConfig[skillId], effects, owner ~= player)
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

local function stepCamera()
	local camera = Workspace.CurrentCamera
	local root = LocalCharacter.alive()
	local skill = if root then ToolSkillsConfig[(root:GetAttribute("SkillId") or "") :: string] else nil
	if not camera or not root or not skill then
		Fov.set("Skill", 0, FOV_RETURN_SPEED)
		return
	end
	local settings = skill.Camera
	Fov.set("Skill", settings.FovKick * SkillRig.rush(skill, root), settings.FovSpeed)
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
	if not dash and set and set.Skill then
		ready, remaining = MoveSimulation.charge(root, set.Skill, EquippedTool.cooldownSlot(player), tool.Tier)
	else
		remaining = math.max(((root:GetAttribute("SkillReadyAt") or 0) :: number) - time(), 0)
	end
	local waiting = remaining > 0 and ready == 0
	button.Cooldown.Visible = waiting
	button.Time.Text = if not waiting
		then ""
		elseif remaining < LAST_SECONDS then Text.Weapon.SkillCooldownShort:format(remaining)
		else Text.Weapon.SkillCooldown:format(math.ceil(remaining))
	-- Bagian gelap menyusut ke atas: gradasinya terpotong di tengah, jadi digeser sejauh sisa cooldown - setengah.
	button.Cooldown.Sweep.Offset = Vector2.new(0, math.clamp(remaining / skill.Cooldown, 0, 1) - 0.5)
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

	button = Hud.find(Hud.screen("ToolSkillHud"), "SkillButton")
	Hud.bindPress(button)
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
	RunService:BindToRenderStep("ToolSkillCamera", Enum.RenderPriority.Camera.Value + 3, stepCamera)
end

return ToolSkillController
