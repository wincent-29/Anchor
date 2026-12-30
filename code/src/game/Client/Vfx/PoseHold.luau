--!strict
-- Jeda kena (hitstop) badan pemain sendiri: posenya ditahan sesaat lalu membaur kembali. Murni gambar di layar pemain ini;
-- klip, gerak, dan damage di simulasi berjalan terus.
--   PoseHold.play(0.05)

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local HitFeedback = require(ReplicatedStorage.Shared.Config).HitFeedback

local STEP_PRIORITY = 2540 -- setelah GripSimulation, jadi pose tangan & kaki sudah final

local PoseHold = {}

local wanted = 0
local from, untilTime = 0, 0
local held: { [AnimationConstraint]: CFrame } = {}

local function capture()
	table.clear(held)
	local character = Players.LocalPlayer.Character
	for _, descendant in if character then character:GetDescendants() else {} do
		if descendant:IsA("AnimationConstraint") then
			held[descendant] = descendant.Transform
		end
	end
end

local function step()
	local now = os.clock()
	if wanted > 0 then
		capture()
		from, untilTime = now, now + wanted
		wanted = 0
	end
	if from == 0 then
		return
	end
	local release = math.clamp((now - untilTime) / HitFeedback.HoldRelease, 0, 1)
	if release >= 1 then
		from = 0
		table.clear(held)
		return
	end
	for joint, pose in held do
		if joint.Parent then
			joint.Transform = pose:Lerp(joint.Transform, release)
		end
	end
end

function PoseHold.play(seconds: number)
	wanted = seconds
end

function PoseHold.start()
	RunService:BindToSimulation(step, Enum.StepFrequency.Hz60, STEP_PRIORITY)
end

return PoseHold
