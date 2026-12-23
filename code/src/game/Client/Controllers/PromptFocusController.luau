--!strict
-- Semua aksi benda memakai satu tombol (E / ButtonX), jadi hanya SATU prompt yang boleh aktif: yang terdekat dari badan
-- pemain dan terlihat di layar. Tanpa ini Roblox memilih sendiri dan pemain bisa salah aksi.
-- Berlaku otomatis untuk semua prompt dari Utils/Prompts (Tag Prompts.Tag). Prioritas & angka: Config.Interaction.Focus.
-- Prompt lain dibisukan lewat jaraknya, bukan Enabled: Enabled diatur server dan bisa berubah di tengah jalan.

local CollectionService = game:GetService("CollectionService")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local Prompts = require(ReplicatedStorage.Shared.Utils.Prompts)
local LocalCharacter = require(script.Parent.Parent.LocalCharacter)

local FocusConfig = Config.Interaction.Focus

local PromptFocusController = {}

local distances: { [ProximityPrompt]: number } = {} -- prompt -> jarak aslinya
local focused: ProximityPrompt? = nil
local held: ProximityPrompt? = nil -- sedang ditahan: fokus tidak boleh berpindah
local elapsed = 0

local function positionOf(prompt: ProximityPrompt): Vector3?
	local parent = prompt.Parent
	if parent and parent:IsA("Attachment") then
		return parent.WorldPosition
	elseif parent and parent:IsA("PVInstance") then
		return parent:GetPivot().Position
	end
	return nil
end

local function isUsable(prompt: ProximityPrompt): boolean
	return prompt.Enabled and prompt:IsDescendantOf(Workspace)
end

local function choose(): ProximityPrompt?
	if held and isUsable(held) then
		return held
	end
	held = nil
	local root = LocalCharacter.alive()
	local camera = Workspace.CurrentCamera
	if not root or not camera then
		return nil
	end
	local best: ProximityPrompt? = nil
	local bestPriority, bestDistance = -math.huge, math.huge
	for prompt, reach in distances do
		local position = if isUsable(prompt) then positionOf(prompt) else nil
		local distance = if position then (position - root.Position).Magnitude else math.huge
		if not position or distance > reach then
			continue
		end
		local _, onScreen = camera:WorldToViewportPoint(position)
		if not onScreen then
			continue
		end
		-- Yang sedang tampil sedikit diutamakan supaya tidak berkedip di antara dua benda yang sama dekat.
		if prompt == focused then
			distance -= FocusConfig.Stickiness
		end
		local priority = FocusConfig.Priority[prompt.Name] or 0
		if priority > bestPriority or (priority == bestPriority and distance < bestDistance) then
			best, bestPriority, bestDistance = prompt, priority, distance
		end
	end
	return best
end

local function setFocus(prompt: ProximityPrompt?)
	if prompt == focused then
		return
	end
	if focused and distances[focused] then
		focused.MaxActivationDistance = 0
	end
	focused = prompt
	if prompt then
		prompt.MaxActivationDistance = distances[prompt]
	end
end

local function add(instance: Instance)
	if instance:IsA("ProximityPrompt") and not distances[instance] then
		distances[instance] = instance.MaxActivationDistance
		instance.MaxActivationDistance = 0
	end
end

local function remove(instance: Instance)
	local prompt = instance :: ProximityPrompt
	distances[prompt] = nil
	if focused == prompt then
		focused = nil
	end
	if held == prompt then
		held = nil
	end
end

local function hold(prompt: ProximityPrompt)
	if distances[prompt] then
		held = prompt
	end
end

local function release(prompt: ProximityPrompt)
	if held == prompt then
		held = nil
	end
end

function PromptFocusController:Start()
	CollectionService:GetInstanceAddedSignal(Prompts.Tag):Connect(add)
	CollectionService:GetInstanceRemovedSignal(Prompts.Tag):Connect(remove)
	for _, instance in CollectionService:GetTagged(Prompts.Tag) do
		add(instance)
	end
	-- Ditahan sebelum terpicu (mis. menambal) maupun sesudahnya (menuang Gold terus selama tombol ditekan).
	ProximityPromptService.PromptButtonHoldBegan:Connect(hold)
	ProximityPromptService.PromptButtonHoldEnded:Connect(release)
	ProximityPromptService.PromptTriggered:Connect(hold)
	ProximityPromptService.PromptTriggerEnded:Connect(release)
	RunService.Heartbeat:Connect(function(dt)
		elapsed += dt
		if elapsed >= FocusConfig.Interval then
			elapsed = 0
			setFocus(choose())
		end
	end)
end

return PromptFocusController
