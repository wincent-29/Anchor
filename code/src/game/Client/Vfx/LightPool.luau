--!strict
-- Kolam lampu efek bersama: setiap efek yang menyala menerangi sekitarnya (vault Combat_Feel_Rules bagian 3).
-- Tingkat L1-L4 & anggarannya di Config.Vfx. Bila penuh, lampu yang tingkatnya terendah lalu terjauh dipakai ulang.
--   LightPool.flash(posisi, tingkat, warna)                 menyala cepat lalu padam melengkung
--   local lamp = LightPool.hold(posisi, tingkat, warna)      menyala terus: lamp.move(p), lamp.level(0..1), lamp.stop()

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local VfxConfig = require(ReplicatedStorage.Shared.Config).Vfx

type Slot = {
	Anchor: Attachment,
	Light: PointLight,
	Level: number,
	Peak: number,
	Born: number,
	Life: number,
	Strength: number,
	Held: boolean,
	Token: number,
}
export type Lamp = { move: (position: Vector3) -> (), level: (strength: number) -> (), stop: () -> () }

local LightPool = {}

local slots: { Slot } = {}
-- Koneksi biasa, bukan BindToRenderStep: melepas & memasang nama yang sama berulang kali membuat lampu macet menyala.
local running: RBXScriptConnection? = nil

local function capacity(): number
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	return if touch then VfxConfig.MaxLights.Touch else VfxConfig.MaxLights.Desktop
end

local function isDay(): boolean
	local clock = Lighting.ClockTime
	return clock >= VfxConfig.Day.From and clock <= VfxConfig.Day.To
end

local function cameraDistance(position: Vector3): number
	local camera = Workspace.CurrentCamera
	return if camera then (camera.CFrame.Position - position).Magnitude else 0
end

local function step()
	local now = os.clock()
	local lit = false
	for _, slot in slots do
		if slot.Level == 0 then
			continue
		end
		local age = now - slot.Born
		local strength = slot.Strength
		if not slot.Held then
			if age >= slot.Life then
				slot.Level = 0
				slot.Light.Enabled = false
				continue
			end
			local fade = math.clamp((age - VfxConfig.Attack) / math.max(slot.Life - VfxConfig.Attack, 1e-3), 0, 1)
			strength *= math.min(age / VfxConfig.Attack, 1) * (1 - fade) ^ 2
		end
		slot.Light.Brightness = slot.Peak * strength
		lit = true
	end
	if not lit and running then
		running:Disconnect()
		running = nil
	end
end

local function newSlot(): Slot
	local anchor = Instance.new("Attachment")
	anchor.Name = "VfxLight"
	local light = Instance.new("PointLight")
	light.Shadows = false
	light.Enabled = false
	light.Parent = anchor
	anchor.Parent = Workspace.Terrain
	local slot: Slot = {
		Anchor = anchor,
		Light = light,
		Level = 0,
		Peak = 0,
		Born = 0,
		Life = 0,
		Strength = 1,
		Held = false,
		Token = 0,
	}
	table.insert(slots, slot)
	return slot
end

local function claim(level: number, position: Vector3): Slot?
	local active = 0
	local free: Slot? = nil
	local weakest: Slot? = nil
	for _, slot in slots do
		if slot.Level == 0 then
			free = free or slot
			continue
		end
		active += 1
		if
			not weakest
			or slot.Level < weakest.Level
			or (
				slot.Level == weakest.Level
				and cameraDistance(slot.Anchor.WorldPosition) > cameraDistance(weakest.Anchor.WorldPosition)
			)
		then
			weakest = slot
		end
	end
	if active < capacity() then
		return free or newSlot()
	end
	if
		weakest and (weakest.Level < level or cameraDistance(position) < cameraDistance(weakest.Anchor.WorldPosition))
	then
		return weakest
	end
	return nil
end

local function light(position: Vector3, level: number, color: Color3, life: number?, held: boolean): Slot?
	local info = VfxConfig.Levels[level]
	if not info or cameraDistance(position) > info.MaxDistance then
		return nil
	end
	local slot = claim(level, position)
	if not slot then
		return nil
	end
	slot.Token += 1
	slot.Level, slot.Held, slot.Strength = level, held, 1
	slot.Born, slot.Life = os.clock(), life or info.Life
	slot.Peak = info.Brightness * (if isDay() then VfxConfig.DayBrightness else 1)
	slot.Anchor.WorldPosition = position
	slot.Light.Range = info.Range
	slot.Light.Color = color:Lerp(Color3.new(1, 1, 1), VfxConfig.Pale)
	slot.Light.Brightness = 0
	slot.Light.Enabled = true
	if not running then
		running = RunService.RenderStepped:Connect(step)
	end
	return slot
end

function LightPool.flash(position: Vector3, level: number, color: Color3, life: number?)
	light(position, level, color, life, false)
end

-- Wajib diakhiri stop(); padamnya tetap halus.
function LightPool.hold(position: Vector3, level: number, color: Color3): Lamp
	local slot = light(position, level, color, nil, true)
	local token = if slot then slot.Token else 0
	local function mine(): Slot?
		return if slot and slot.Token == token and slot.Level ~= 0 then slot else nil
	end
	return {
		move = function(to)
			local own = mine()
			if own then
				own.Anchor.WorldPosition = to
			end
		end,
		level = function(strength)
			local own = mine()
			if own then
				own.Strength = strength
			end
		end,
		stop = function()
			local own = mine()
			if own then
				own.Held = false
				own.Born = os.clock() - VfxConfig.Attack
			end
		end,
	}
end

return LightPool
