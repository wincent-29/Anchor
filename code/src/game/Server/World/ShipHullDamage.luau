--!strict
-- Lubang visual pada lambung kapal AI (sekutu & musuh) menggunakan Compartments + DamageMark.
-- Murni visual sesuai area yang terkena tabrakan/tembakan (tanpa bocor DOT & tanpa prompt tambal E).
-- Saat kapal sekutu diperbaiki pakai Gold di dermaga Fort, panggil syncHealth() agar lubang mengecil/hilang.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local Compartments = require(script.Parent.Compartments)
local DamageMark = require(script.Parent.DamageMark)

local HullConfig = Config.Hull
local Visual = HullConfig.Visual
local AiVisual = HullConfig.AiVisual

type Section = { Center: Vector3, Offset: CFrame }
type Fields = {
	_model: Model,
	_hull: BasePart,
	_maxHealth: number,
	_scale: number,
	_sections: { Section },
	_parts: Compartments.Compartments,
	_marks: { [number]: BasePart },
}

local ShipHullDamage = {}
ShipHullDamage.__index = ShipHullDamage

export type ShipHullDamage = typeof(setmetatable({} :: Fields, ShipHullDamage))

local function buildSections(model: Model, hull: BasePart): ({ Section }, number)
	local shipId = model:GetAttribute("ShipId")
	local stats = if type(shipId) == "string" then Config.Ships.Stats[shipId] else nil
	if stats and #stats.Sections > 0 then
		-- Kapal sekutu yang memakai cetakan kapal kru: pakai letak sisi lambung aslinya agar pas di papan kayu.
		local list: { Section } = {}
		for _, section in stats.Sections do
			local outward = if section.Center.X < 0 then -1 else 1
			local pos = Vector3.new(
				section.Center.X + outward * Visual.Lift,
				section.Center.Y + Visual.SideHeight,
				section.Center.Z
			)
			local offset = CFrame.new(pos) * CFrame.Angles(0, if outward < 0 then math.pi else 0, 0)
			table.insert(list, { Center = pos, Offset = offset })
		end
		return list, Visual.SideScale
	end

	local size = hull.Size
	local halfX = size.X * 0.5
	local zSpan = size.Z * AiVisual.SectionZRatio
	local y = size.Y * AiVisual.SideHeightRatio
	local lift = Visual.Lift
	local rows = {
		{ Z = -zSpan, Width = AiVisual.BowWidthRatio, Yaw = math.rad(AiVisual.BowYawDegrees) },
		{ Z = 0, Width = AiVisual.MidWidthRatio, Yaw = 0 },
		{ Z = zSpan, Width = AiVisual.SternWidthRatio, Yaw = -math.rad(AiVisual.SternYawDegrees) },
	}
	local list: { Section } = {}
	for _, side in { -1, 1 } do
		for _, row in rows do
			local x = side * (halfX * row.Width + lift)
			local center = Vector3.new(x, y, row.Z)
			-- Sumbu +X DamageMark = keluar dari dinding lambung. Kiri (-1) diputar 180 derajat.
			local baseYaw = if side < 0 then math.pi else 0
			local tilt = -side * row.Yaw
			local offset = CFrame.new(center) * CFrame.Angles(0, baseYaw + tilt, 0)
			table.insert(list, { Center = center, Offset = offset })
		end
	end
	local ratio = hull.Size.X / math.max(AiVisual.ScaleWidthRef, 1)
	local scale = math.clamp(AiVisual.ScaleMin * ratio, AiVisual.ScaleMin, AiVisual.ScaleMax)
	return list, scale
end

local function createMark(
	hull: BasePart,
	model: Model,
	index: number,
	section: Section,
	scale: number,
	level: number
): BasePart
	local mark = DamageMark.new("AiHullHole", index * Visual.RollStep)
	local joint = Instance.new("Weld")
	joint.Part0 = hull
	joint.Part1 = mark
	joint.C0 = section.Offset
	joint.Parent = mark
	mark.CFrame = hull.CFrame * section.Offset
	DamageMark.resize(mark, level, scale)

	local splash = Instance.new("ParticleEmitter")
	splash.Name = "Splash"
	splash.EmissionDirection = Enum.NormalId.Right
	splash.Color = ColorSequence.new(Visual.SplashColor)
	splash.Lifetime = NumberRange.new(0.4, 0.75)
	splash.SpreadAngle = Vector2.new(25, 25)
	splash.Acceleration = Vector3.new(0, -28, 0)
	splash.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.35 * scale / AiVisual.ScaleMin),
		NumberSequenceKeypoint.new(1, 0.1),
	})
	splash.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.25),
		NumberSequenceKeypoint.new(1, 1),
	})
	splash.LightEmission = 0.25
	splash.Rate = Visual.SplashRateBase + Visual.SplashRatePerLevel * level * 0.7
	local speed = Visual.SplashSpeedBase + Visual.SplashSpeedPerLevel * level * 0.8
	splash.Speed = NumberRange.new(speed * 0.6, speed)
	splash.Parent = mark

	mark.Parent = model
	return mark
end

local function refreshSection(self: ShipHullDamage, index: number)
	local level = self._parts:level(index)
	local existing = self._marks[index]
	if level <= 0 then
		if existing then
			existing:Destroy()
			self._marks[index] = nil
		end
		return
	end
	if existing and existing.Parent then
		DamageMark.resize(existing, level, self._scale)
		local splash = existing:FindFirstChild("Splash")
		if splash and splash:IsA("ParticleEmitter") then
			splash.Rate = Visual.SplashRateBase + Visual.SplashRatePerLevel * level * 0.7
			local speed = Visual.SplashSpeedBase + Visual.SplashSpeedPerLevel * level * 0.8
			splash.Speed = NumberRange.new(speed * 0.6, speed)
		end
	else
		self._marks[index] = createMark(self._hull, self._model, index, self._sections[index], self._scale, level)
	end
end

function ShipHullDamage.new(model: Model, hull: BasePart, maxHealth: number): ShipHullDamage
	local sections, scale = buildSections(model, hull)
	local centers = table.create(#sections)
	for index, section in sections do
		centers[index] = section.Center
	end
	local sectionHealth = math.max(maxHealth / math.max(#sections, 1), 1)
	local self = setmetatable(
		{
			_model = model,
			_hull = hull,
			_maxHealth = math.max(maxHealth, 1),
			_scale = scale,
			_sections = sections,
			_parts = Compartments.new(centers, sectionHealth, HullConfig.HoleLevels),
			_marks = {},
		} :: Fields,
		ShipHullDamage
	)
	return self
end

-- Tambah kerusakan visual di bagian lambung yang paling dekat dari titik kena `worldPosition`.
function ShipHullDamage.damageAt(self: ShipHullDamage, worldPosition: Vector3, amount: number)
	if amount <= 0 or not self._hull.Parent then
		return
	end
	local localPoint = self._hull.CFrame:PointToObjectSpace(worldPosition)
	self._parts:hit(localPoint, amount)
	for index = 1, #self._sections do
		refreshSection(self, index)
	end
end

-- Samakan tingkat lubang visual dengan HP sekarang saat kapal diperbaiki di dermaga Fort (FleetService:Repair).
function ShipHullDamage.syncHealth(self: ShipHullDamage, health: number)
	local missing = math.clamp(self._maxHealth - health, 0, self._maxHealth)
	if missing <= 1e-3 then
		self:clear()
		return
	end
	local currentMissing = self._parts:maxHealth() - self._parts:health()
	if currentMissing <= missing + 1e-3 then
		return
	end
	-- Kurangi lubang paling parah sedikit demi sedikit sampai total kerusakan tidak melebihi HP yang hilang.
	local targetRatio = missing / math.max(currentMissing, 1)
	for index = 1, #self._sections do
		local level = self._parts:level(index)
		if level > 0 then
			self._parts:setLevel(index, math.floor(level * targetRatio + 0.5))
		end
		refreshSection(self, index)
	end
end

function ShipHullDamage.clear(self: ShipHullDamage)
	self._parts:reset(0)
	for index, mark in self._marks do
		if mark.Parent then
			mark:Destroy()
		end
		self._marks[index] = nil
	end
end

return ShipHullDamage
