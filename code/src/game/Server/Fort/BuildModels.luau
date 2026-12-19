--!strict
-- Bentuk greybox bangunan Titik Bangun. Model final: ServerStorage.Assets.Fort.<Build><Level> (PrimaryPart = alas).
-- Kontrak isi: Attachment "Muzzle<n>" = asal tembakan penjaga, Model "Cannon" (CannonFactory) untuk meriam,
--   Part "FortBarrel" = tempat membuka Storehouse.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local CannonFactory = require(script.Parent.Parent.World.CannonFactory)
local PropFactory = require(script.Parent.Parent.World.PropFactory)
local SiteTypes = require(script.Parent.SiteTypes)

local BuildsConfig = Config.FortBuilds
local WOOD = Color3.fromRGB(134, 94, 58)
local STONE = Color3.fromRGB(130, 130, 135)
local IRON = Color3.fromRGB(70, 72, 78)
local BUOY = Color3.fromRGB(200, 70, 50)
local SKIN = Color3.fromRGB(230, 190, 150)
local BUOY_COUNT = 10
local BROKEN_DARKEN = 0.65
local BROKEN_TRANSPARENCY = 0.45

type Site = SiteTypes.Site
type Add = (name: string, size: Vector3, offset: CFrame, color: Color3) -> Part
type Shape = (add: Add, level: number, stats: { [string]: number }, site: Site, model: Model) -> ()

local BuildModels = {}

local function guards(add: Add, count: number, row: CFrame, spacing: number)
	for index = 1, count do
		local spot = row * CFrame.new((index - (count + 1) / 2) * spacing, 0, 0)
		local body = add("Guard", Vector3.new(2, 4, 1), spot * CFrame.new(0, 2, 0), BuildsConfig.GuardColor)
		local head = add("GuardHead", Vector3.one * 1.2, spot * CFrame.new(0, 4.6, 0), SKIN)
		body.CanCollide = false
		head.CanCollide = false
		local muzzle = Instance.new("Attachment")
		muzzle.Name = `Muzzle{index}`
		muzzle.Position = Vector3.new(0, BuildsConfig.GuardEyeHeight - 2, -1)
		muzzle.Parent = body
	end
end

local SHAPES: { [string]: Shape } = {
	Cannon = function(add, level, _, site, model)
		add("Platform", Vector3.new(9, level, 9), CFrame.new(0, level / 2, 0), WOOD)
		local cannon = CannonFactory.build(Config.Ships.Stats[Config.Ships.DefaultShipId].CannonId)
		cannon.Name = "Cannon"
		cannon:ScaleTo(1.2 + 0.2 * level)
		for _, part in cannon:GetDescendants() do
			if part:IsA("BasePart") then
				part.Anchored = true
			end
		end
		cannon:PivotTo(site.Base * CFrame.new(0, level, 0))
		cannon.Parent = model
	end,
	ShooterPost = function(add, level, stats)
		add("Platform", Vector3.new(10, 1 + level, 6), CFrame.new(0, (1 + level) / 2, 0), WOOD)
		guards(add, stats.Guards, CFrame.new(0, 1 + level, 0), 3)
	end,
	ChainNet = function(add, level, stats, site, model)
		add("Winch", Vector3.new(5, 4 + level, 5), CFrame.new(0, (4 + level) / 2, 0), IRON)
		-- Pelampung menandai jangkauan jaring di laut.
		local center = site.Base.Position
		local outward = math.atan2(center.Z, center.X)
		for index = 1, BUOY_COUNT do
			local angle = outward + math.rad(-80 + 160 * (index - 1) / (BUOY_COUNT - 1))
			local buoy = Instance.new("Part")
			buoy.Name = "Buoy"
			buoy.Shape = Enum.PartType.Ball
			buoy.Anchored = true
			buoy.CanCollide = false
			buoy.CanQuery = false
			buoy.Size = Vector3.one * 5
			buoy.Color = BUOY
			buoy.Position = Vector3.new(
				center.X + math.cos(angle) * stats.Range,
				Config.World.SeaLevel + 1,
				center.Z + math.sin(angle) * stats.Range
			)
			buoy.Parent = model
		end
	end,
	Storehouse = function(add, level, _, site, model)
		add("House", Vector3.new(14, 6 + 2 * level, 10), CFrame.new(0, 3 + level, 3), WOOD)
		local barrel = PropFactory.shipBarrel()
		barrel.Name = "FortBarrel"
		barrel.Anchored = true
		barrel.CFrame = site.Base * CFrame.new(0, barrel.Size.X / 2, -6) * barrel.CFrame.Rotation
		barrel.Parent = model
	end,
	Barracks = function(add, level, stats)
		add("House", Vector3.new(14, 6 + 2 * level, 10), CFrame.new(0, 3 + level, 3), STONE)
		guards(add, stats.Guards, CFrame.new(0, 0, -6), 3.5)
	end,
	Workshop = function(add, level)
		add("House", Vector3.new(12, 6 + 2 * level, 8), CFrame.new(0, 3 + level, 4), IRON)
		add("Bench", Vector3.new(8, 3, 3), CFrame.new(0, 1.5, -5), WOOD)
	end,
	ThickWall = function(add, level)
		for _, side in { -1, 1 } do
			local height = 12 + 2 * level
			add("Plate", Vector3.new(26, height, 1 + level * 0.7), CFrame.new(side * 22, height / 2, 0), STONE)
		end
	end,
	SpikeGate = function(add, level)
		for _, side in { -1, 1 } do
			for index = 1, 2 + level do
				local spot = CFrame.new(side * (9 + index * 3), 2.5, -1) * CFrame.Angles(math.rad(-35), 0, 0)
				local spike = add("Spike", Vector3.new(1, 6, 1), spot, WOOD)
				spike.CanCollide = false
			end
		end
	end,
}

local function final(build: string, level: number): Model?
	local assets = ServerStorage:FindFirstChild("Assets")
	local folder = assets and assets:FindFirstChild("Fort")
	local template = folder and folder:FindFirstChild(`{build}{level}`)
	return if template and template:IsA("Model") then template:Clone() else nil
end

function BuildModels.create(site: Site, build: string, level: number, stats: { [string]: number }): Model
	local made = final(build, level)
	if made then
		made.Name = site.Info.Id
		made:PivotTo(site.Base)
		return made
	end
	local model = Instance.new("Model")
	model.Name = site.Info.Id
	SHAPES[build](function(name, size, offset, color)
		local part = Instance.new("Part")
		part.Name = name
		part.Anchored = true
		part.Size = size
		part.CFrame = site.Base * offset
		part.Color = color
		part.Material = Enum.Material.SmoothPlastic
		part.TopSurface = Enum.SurfaceType.Smooth
		part.BottomSurface = Enum.SurfaceType.Smooth
		part.Parent = model
		return part
	end, level, stats, site, model)
	return model
end

-- Bangunan rusak: gelap & setengah tembus pandang, tetap di tempatnya.
function BuildModels.setBroken(model: Model, broken: boolean)
	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") then
			local color = (part:GetAttribute("IntactColor") or part.Color) :: Color3
			local transparency = (part:GetAttribute("IntactTransparency") or part.Transparency) :: number
			part:SetAttribute("IntactColor", color)
			part:SetAttribute("IntactTransparency", transparency)
			part.Color = if broken then color:Lerp(Color3.new(), BROKEN_DARKEN) else color
			part.Transparency = if broken then math.max(transparency, BROKEN_TRANSPARENCY) else transparency
		end
	end
end

return BuildModels
