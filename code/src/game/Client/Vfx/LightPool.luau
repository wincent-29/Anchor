--!strict
-- Kolam lampu efek bersama: setiap efek yang menyala menerangi sekitarnya (vault Combat_Feel_Rules bagian 3).
-- Tingkat L1-L4 & anggarannya di Config.Vfx. Bila penuh, lampu yang tingkatnya terendah lalu terjauh dipakai ulang.
-- Kilat yang berdekatan di saat yang sama digabung (memukul 4 musuh = 1 lampu), supaya terangnya tidak bertumpuk.
-- Lampu yang padam DIBUANG, tidak cukup Enabled = false: Roblox bisa tetap menggambar cahayanya berdetik-detik.
--   LightPool.flash(posisi, tingkat, warna)                 menyala cepat lalu padam melengkung
--   local lamp = LightPool.hold(posisi, tingkat, warna)      menyala terus: lamp.move(p), lamp.level(0..1), lamp.stop()

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local VfxConfig = require(ReplicatedStorage.Shared.Config).Vfx

type Slot = {
	Anchor: BasePart,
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
	for index = #slots, 1, -1 do
		local slot = slots[index]
		local age = now - slot.Born
		local strength = slot.Strength
		if not slot.Held then
			if age >= slot.Life then
				slot.Level = 0
				slot.Anchor:Destroy()
				table.remove(slots, index)
				continue
			end
			local fade = math.clamp((age - VfxConfig.Attack) / math.max(slot.Life - VfxConfig.Attack, 1e-3), 0, 1)
			strength *= math.min(age / VfxConfig.Attack, 1) * (1 - fade) ^ 2
		end
		slot.Light.Brightness = slot.Peak * strength
	end
	if #slots == 0 and running then
		running:Disconnect()
		running = nil
	end
end

local function newSlot(): Slot
	local anchor = Instance.new("Part")
	anchor.Name = "VfxLight"
	anchor.Size = Vector3.one * 0.05
	anchor.Transparency = 1
	anchor.Anchored = true
	anchor.CanCollide, anchor.CanTouch, anchor.CanQuery = false, false, false
	local light = Instance.new("PointLight")
	light.Shadows = false
	light.Brightness = 0
	light.Parent = anchor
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

-- Lampu yang baru menyala (atau sedang ditahan) di dekat titik ini dan sama kuat atau lebih kuat.
local function covered(level: number, position: Vector3): boolean
	local now = os.clock()
	for _, slot in slots do
		local near = (slot.Anchor.Position - position).Magnitude <= VfxConfig.Merge.Distance
		if near and slot.Level >= level and (slot.Held or now - slot.Born <= VfxConfig.Merge.Time) then
			return true
		end
	end
	return false
end

local function claim(level: number, position: Vector3): Slot?
	if #slots < capacity() then
		return newSlot()
	end
	local weakest: Slot? = nil
	for _, slot in slots do
		if
			not weakest
			or slot.Level < weakest.Level
			or (
				slot.Level == weakest.Level
				and cameraDistance(slot.Anchor.Position) > cameraDistance(weakest.Anchor.Position)
			)
		then
			weakest = slot
		end
	end
	if weakest and (weakest.Level < level or cameraDistance(position) < cameraDistance(weakest.Anchor.Position)) then
		return weakest
	end
	return nil
end

local function light(position: Vector3, level: number, color: Color3, life: number?, held: boolean): Slot?
	local info = VfxConfig.Levels[level]
	if not info or cameraDistance(position) > info.MaxDistance or (not held and covered(level, position)) then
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
	slot.Anchor.Position = position
	slot.Light.Range = info.Range
	slot.Light.Color = color:Lerp(Color3.new(1, 1, 1), VfxConfig.Pale)
	slot.Light.Brightness = 0
	slot.Anchor.Parent = Workspace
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
				own.Anchor.Position = to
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
