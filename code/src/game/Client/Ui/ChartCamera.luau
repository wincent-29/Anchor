--!strict
-- Kamera 2D Sea Chart: titik dunia di tengah layar + skala (piksel per stud), dengan zoom halus ke arah kursor / jari.
-- Tidak menyentuh UI. Titik dunia = Vector2 (X, Z); `offset` = piksel dari tengah layar.
--   setBounds(view, extent)      : ukuran layar & jarak tepi peta dari pusat (stud)
--   zoom(factor, offset, limit)  : `limit` = skala terbesar di titik itu; memperkecil dibatasi seluruh peta
--   pan(pixels) · glideTo(point) · reset() · step(dt) · toWorld(offset)

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FullMapConfig = require(ReplicatedStorage.Shared.Config).GameHud.FullMap

export type ChartCamera = {
	Center: Vector2,
	Scale: number,
	setBounds: (self: ChartCamera, view: Vector2, extent: number) -> (),
	zoom: (self: ChartCamera, factor: number, offset: Vector2, limit: number) -> (),
	pan: (self: ChartCamera, pixels: Vector2) -> (),
	glideTo: (self: ChartCamera, point: Vector2, scale: number) -> (),
	reset: (self: ChartCamera) -> (),
	step: (self: ChartCamera, dt: number) -> (),
	toWorld: (self: ChartCamera, offset: Vector2) -> Vector2,
	_goal: number,
	_fit: number,
	_view: Vector2,
	_extent: number,
	_anchor: { Point: Vector2, Offset: Vector2 }?,
	_glide: Vector2?,
}

local ChartCamera = {}
ChartCamera.__index = ChartCamera

function ChartCamera.new(): ChartCamera
	return setmetatable({
		Center = Vector2.zero,
		Scale = 1,
		_goal = 1,
		_fit = 1,
		_view = Vector2.one,
		_extent = 1,
		_anchor = nil,
		_glide = nil,
	}, ChartCamera) :: any
end

function ChartCamera.toWorld(self: ChartCamera, offset: Vector2): Vector2
	return self.Center + offset / self.Scale
end

-- Seluruh peta terlihat = peta diam di tengah; makin dekat makin bebas digeser. Batas ini persis cukup supaya titik mana pun
-- di peta tetap diam di bawah kursor selama zoom.
local function clampCenter(self: ChartCamera)
	local limit = self._extent * math.max(0, 1 - self._fit / self.Scale)
	self.Center = Vector2.new(math.clamp(self.Center.X, -limit, limit), math.clamp(self.Center.Y, -limit, limit))
end

function ChartCamera.setBounds(self: ChartCamera, view: Vector2, extent: number)
	if view == self._view and extent == self._extent then
		return
	end
	local whole = self._goal <= self._fit * 1.001
	self._view, self._extent = view, extent
	self._fit = math.min(view.X, view.Y) * FullMapConfig.FitMargin / (extent * 2)
	if whole or self._goal < self._fit then
		self:reset()
	end
	clampCenter(self)
end

function ChartCamera.reset(self: ChartCamera)
	self.Center, self.Scale, self._goal = Vector2.zero, self._fit, self._fit
	self._anchor, self._glide = nil, nil
end

function ChartCamera.zoom(self: ChartCamera, factor: number, offset: Vector2, limit: number)
	local wanted = self._goal * factor
	if factor > 1 then
		-- Batas lebih dekat di atas pulau; berpindah ke laut tidak memaksa peta mengecil sendiri.
		wanted = math.max(self._goal, math.min(wanted, limit))
	end
	self._goal = math.max(wanted, self._fit)
	self._anchor = { Point = self:toWorld(offset), Offset = offset }
	self._glide = nil
end

function ChartCamera.pan(self: ChartCamera, pixels: Vector2)
	self.Center -= pixels / self.Scale
	self._anchor, self._glide = nil, nil
	clampCenter(self)
end

function ChartCamera.glideTo(self: ChartCamera, point: Vector2, scale: number)
	self._glide, self._anchor = point, nil
	self._goal = math.max(self._goal, scale, self._fit)
end

function ChartCamera.step(self: ChartCamera, dt: number)
	local alpha = 1 - math.exp(-FullMapConfig.Smoothing * dt)
	self.Scale *= (self._goal / self.Scale) ^ alpha
	local anchor, glide = self._anchor, self._glide
	if anchor then
		self.Center = anchor.Point - anchor.Offset / self.Scale
	elseif glide then
		self.Center = self.Center:Lerp(glide, alpha)
	end
	clampCenter(self)
end

return ChartCamera
