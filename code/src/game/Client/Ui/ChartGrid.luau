--!strict
-- Sel hex Sea Chart: laut terbuka & laut yang belum dipetakan (kabut). Semua sel anak satu Frame berskala, jadi zoom dan
-- geser hanya mengubah Frame itu.
--   grid:draw(layerCount, hexRadius, unlockedLayer)  : susun ulang (hanya saat datanya berubah)
--   grid:place(center, scale)                        : ikuti kamera peta

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local HexGrid = require(ReplicatedStorage.GameShared.HexGrid)
local Icons = require(script.Parent.Icons)

export type ChartGrid = {
	draw: (self: ChartGrid, layerCount: number, hexRadius: number, unlockedLayer: number) -> (),
	place: (self: ChartGrid, center: Vector2, scale: number) -> (),
	_holder: Frame,
	_width: number,
}

local ChartGrid = {}
ChartGrid.__index = ChartGrid

function ChartGrid.new(canvas: GuiObject): ChartGrid
	local holder = Instance.new("Frame")
	holder.Name = "Grid"
	holder.AnchorPoint = Vector2.new(0.5, 0.5)
	holder.BackgroundTransparency = 1
	holder.ZIndex = 1
	holder.Parent = canvas
	return setmetatable({ _holder = holder, _width = 1 }, ChartGrid) :: any
end

function ChartGrid.draw(self: ChartGrid, layerCount: number, hexRadius: number, unlockedLayer: number)
	self._holder:ClearAllChildren()
	self._width = HexGrid.mapExtent(layerCount, hexRadius) * 2
	local size = UDim2.fromScale(HexGrid.innerRadius(hexRadius) * 2 / self._width, hexRadius * 2 / self._width)
	for ring = 0, layerCount - 1 do
		for _, cell in HexGrid.ring(ring) do
			local world = HexGrid.toWorld(cell.Q, cell.R, hexRadius)
			local image = Instance.new("ImageLabel")
			image.Name = "Cell"
			image.AnchorPoint = Vector2.new(0.5, 0.5)
			image.Position = UDim2.fromScale(0.5 + world.X / self._width, 0.5 + world.Z / self._width)
			image.Size = size
			image.BackgroundTransparency = 1
			image.Image = Icons.image(if ring + 1 > unlockedLayer then "ChartFog" else "ChartSea")
			image.Parent = self._holder
		end
	end
end

function ChartGrid.place(self: ChartGrid, center: Vector2, scale: number)
	self._holder.Position = UDim2.new(0.5, -center.X * scale, 0.5, -center.Y * scale)
	self._holder.Size = UDim2.fromOffset(self._width * scale, self._width * scale)
end

return ChartGrid
