--!strict
-- Tampilan gerbang Fortress: daun berayun mengikuti Attribute "Open", dan diganti sisa daun saat "Broken".
-- Hanya tampilan; yang menahan badan & peluru tetap Part "Door" dari server. Kontrak: Server/World/GateLeaves.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Config = require(ReplicatedStorage.Shared.Config)

local TAG = "FortGate"
local Swing = Config.FortGates.Swing
local OPEN = TweenInfo.new(Swing.OpenTime, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local CLOSE = TweenInfo.new(Swing.CloseTime, Enum.EasingStyle.Quad, Enum.EasingDirection.In)

local FortGateController = {}

local tracked: { [Instance]: { RBXScriptConnection } } = {}

local function setVisible(leaf: Instance, visible: boolean)
	for _, part in leaf:GetChildren() do
		if part:IsA("BasePart") and part.Name ~= "Hinge" then
			part.Transparency = if visible then 0 else 1
		end
	end
end

local function swing(hinge: BasePart, open: boolean, instant: boolean)
	local closed, side = hinge:GetAttribute("Closed"), hinge:GetAttribute("Swing")
	if typeof(closed) ~= "CFrame" or type(side) ~= "number" then
		return
	end
	local goal = if open then closed * CFrame.Angles(0, math.rad(Swing.OpenAngle) * side, 0) else closed
	if instant then
		hinge.CFrame = goal
	else
		TweenService:Create(hinge, if open then OPEN else CLOSE, { CFrame = goal }):Play()
	end
end

local function render(gate: Instance, instant: boolean)
	local broken = gate:GetAttribute("Broken") == true
	for _, leaf in gate:GetChildren() do
		if leaf.Name == "Leaf" then
			setVisible(leaf, not broken)
			local hinge = leaf:FindFirstChild("Hinge")
			if hinge and hinge:IsA("BasePart") then
				swing(hinge, gate:GetAttribute("Open") == true, instant or broken)
			end
		elseif leaf.Name == "Broken" then
			setVisible(leaf, broken)
		end
	end
end

local function untrack(gate: Instance)
	for _, connection in tracked[gate] or {} do
		connection:Disconnect()
	end
	tracked[gate] = nil
end

local function track(gate: Instance)
	untrack(gate)
	local function update()
		render(gate, false)
	end
	tracked[gate] = {
		gate:GetAttributeChangedSignal("Open"):Connect(update),
		gate:GetAttributeChangedSignal("Broken"):Connect(update),
		-- Bagian yang baru masuk lewat streaming langsung disamakan.
		gate.DescendantAdded:Connect(function()
			task.defer(render, gate, true)
		end),
	}
	render(gate, true)
end

function FortGateController:Start()
	CollectionService:GetInstanceAddedSignal(TAG):Connect(track)
	CollectionService:GetInstanceRemovedSignal(TAG):Connect(untrack)
	for _, gate in CollectionService:GetTagged(TAG) do
		track(gate)
	end
end

return FortGateController
