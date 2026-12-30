--!strict
-- Hit feedback: apa yang terlihat & terdengar saat pukulan masuk, dan saat pihak kita terluka. Murni gambar & suara.
--   "MoveHit" / "SkillHit" { Attacker, Target, Position, Killed }  musuh kena: kilat badan, serpihan bahannya, jeda, getar
--   "Hurt" { Root, From, Share }                                   pemain, kru AI, atau guard terluka
-- Kekuatan per gerak: Effects.Feel tool-nya (tanpa itu tidak ada apa-apa di sini). Angka: Config.HitFeedback.

local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Net = require(ReplicatedStorage.Shared.Net)
local EnemyAnimator = require(script.Parent.Parent.Enemies.EnemyAnimator)
local HurtEdge = require(script.Parent.Parent.Ui.HurtEdge)
local BodyFlash = require(script.Parent.Parent.Vfx.BodyFlash)
local CameraKick = require(script.Parent.Parent.Vfx.CameraKick)
local Fx = require(script.Parent.Parent.Vfx.Fx)
local HitDebris = require(script.Parent.Parent.Vfx.HitDebris)
local PoseHold = require(script.Parent.Parent.Vfx.PoseHold)

local HitFeedback = Config.HitFeedback
local Kill = HitFeedback.Kill

local player = Players.LocalPlayer

local HitFeedbackController = {}

local function feelOf(data: any): any
	if data.Type == "SkillHit" then
		local skill = Config.ToolSkills[data.SkillId]
		return skill and HitFeedback.Feels[skill.Feel or ""]
	end
	local set = (Config.Moves :: any)[data.Set]
	local feels = set and set.Effects and set.Effects.Feel
	return feels and HitFeedback.Feels[feels[data.MoveId] or ""]
end

local function directionOf(attacker: Player, position: Vector3): Vector3
	local character = attacker.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		local offset = (position - root.Position) * Vector3.new(1, 0, 1)
		return if offset.Magnitude > 0.1 then offset.Unit else root.CFrame.LookVector
	end
	return Vector3.zAxis
end

local function onEnemyHit(data: any)
	local feel = feelOf(data)
	if not feel then
		return
	end
	local mine = data.Attacker == player
	local killed = data.Killed == true
	local direction = directionOf(data.Attacker, data.Position)
	local target: Model? = data.Target -- kosong bila modelnya belum ter-stream
	local enemyId = if target then target:GetAttribute("EnemyId") else nil
	local definition = if type(enemyId) == "string" then Config.Enemies.Land[enemyId] else nil
	if target and definition then
		BodyFlash.play(target, HitFeedback.Flash.Enemy)
		EnemyAnimator.react(target, direction, feel.Rattle, if killed then 0 else feel.Pause)
	end
	HitDebris.play(if definition then enemyId :: string else "", data.Position, direction, {
		Star = if killed then math.max(feel.Star, Kill.Star) else feel.Star,
		Debris = if killed then math.max(feel.Debris, Kill.Debris) else feel.Debris,
		Puff = feel.Puff or killed,
		Killed = killed,
		Heavy = definition ~= nil and definition.Level >= HitFeedback.HeavyLevel,
	}, not mine)
	if not mine then
		return
	end
	-- Slash Dash menembus beberapa musuh sambil melesat: badannya tidak pernah ditahan.
	local holds = data.Type ~= "SkillHit"
	local hold = if killed and holds then math.max(feel.Hold, Kill.Hold) else feel.Hold
	if hold > 0 then
		PoseHold.play(hold)
	end
	local shake = feel.Shake or (if killed and holds then Kill.Shake else nil)
	if shake then
		CameraKick.shake(shake.Studs, shake.Seconds)
	end
end

local function play(cues: { any }, position: Vector3)
	Fx.sound(position, cues[math.random(#cues)], HitFeedback.Range, HitFeedback.Pitch)
end

local function onHurt(data: any)
	local root: BasePart? = data.Root
	local model = root and root.Parent
	if not root or not model or not model:IsA("Model") then
		return
	end
	if model ~= player.Character then
		BodyFlash.play(model, HitFeedback.Flash.Ally)
		play(HitFeedback.AllySounds, root.Position)
		return
	end
	local Hurt = HitFeedback.Hurt
	local weight = math.clamp(data.Share / Hurt.FullDamage, 0, 1)
	HurtEdge.show(data.From, Hurt.Strength.Min + (Hurt.Strength.Max - Hurt.Strength.Min) * weight)
	BodyFlash.play(model, HitFeedback.Flash.Self)
	CameraKick.shake(Hurt.Shake.Studs, Hurt.Shake.Seconds)
	play(Hurt.Sounds, root.Position)
end

local function preloadSounds()
	local lists = { HitFeedback.KillSound, HitFeedback.Armor.Sounds, HitFeedback.Hurt.Sounds, HitFeedback.AllySounds }
	for _, material in HitFeedback.Materials do
		table.insert(lists, material.Sounds)
	end
	local sounds = {}
	for _, list in lists do
		for _, cue in list do
			local sound = Instance.new("Sound")
			sound.SoundId = cue.Asset
			table.insert(sounds, sound)
		end
	end
	ContentProvider:PreloadAsync(sounds)
end

function HitFeedbackController:Start()
	PoseHold.start()
	HitDebris.preload()
	task.spawn(preloadSounds)
	Net.event("CombatEvent").OnClientEvent:Connect(function(data)
		if data.Type == "MoveHit" or data.Type == "SkillHit" then
			onEnemyHit(data)
		elseif data.Type == "Hurt" then
			onHurt(data)
		end
	end)
end

return HitFeedbackController
