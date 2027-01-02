--!strict
-- Layout polos sebuah pulau dari Config/Plans (daftarnya: IslandPlansConfig). Pulau tanpa Plan tetap balok polos.
-- Bila model final ada (ServerStorage.Assets["Island_<Id>"], dirakit generators/Island.luau), balok jadi kolisi tak terlihat.
-- Hasilnya Folder "Layout" di Model pulau: dibaca World/Surface (pijakan) dan membuat musuh memakai jalur Enemies/Route.

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local AssetStore = require(ReplicatedStorage.Shared.Utils.AssetStore)
local BeaconTint = require(script.Parent.BeaconTint)
local IslandDress = require(script.Parent.IslandDress)
local PlanBlocks = require(script.Parent.PlanBlocks)
local PlanCore = require(script.Parent.PlanCore)

local PlansConfig = Config.IslandPlans

local IslandLayout = {}

local function placeOf(prefabId: string, name: string): Vector3?
	local plan = PlansConfig.Plans[prefabId]
	local place = plan and plan.Places[name]
	return if place then place.Position else nil
end

-- Pulau berlubang: Ground hanya acuan letak & ukuran (dibaca banyak sistem), tidak padat dan tidak terlihat.
local function hollowOut(ground: BasePart)
	ground.Transparency = 1
	ground.CastShadow = false
	ground.CanCollide, ground.CanQuery, ground.CanTouch = false, false, false
end

-- Id semua pulau yang sudah punya Plan, urut nama.
function IslandLayout.ids(): { string }
	local ids = {}
	for id in PlansConfig.Plans do
		table.insert(ids, id)
	end
	table.sort(ids)
	return ids
end

-- Balok rumput tebal = batu + pelat rumput yang menjorok, seperti pulau Lobby.
local function addCap(part: BasePart, tones: { [string]: Color3 }, parent: Instance)
	local cap = PlansConfig.Cap
	local grass = part:Clone()
	grass:ClearAllChildren()
	grass.Name = "Cap"
	grass.Size = Vector3.new(part.Size.X + cap.Overhang * 2, cap.Thickness, part.Size.Z + cap.Overhang * 2)
	grass.CFrame = part.CFrame * CFrame.new(0, (part.Size.Y - cap.Thickness) / 2, 0)
	grass.Parent = parent
	part.CFrame *= CFrame.new(0, -cap.Thickness / 2, 0)
	part.Size -= Vector3.new(0, cap.Thickness, 0)
	part.Color = tones.Rock
end

-- Warna pulau ini: temanya sendiri bila ada, selain itu warna bawaan.
function IslandLayout.tones(prefabId: string): { [string]: Color3 }
	return PlansConfig.IslandTones[prefabId] or PlansConfig.Tones
end

-- Letak Beacon relatif pusat permukaan tanah; nil bila pulau ini belum punya Plan.
function IslandLayout.beaconOffset(prefabId: string): Vector3?
	return placeOf(prefabId, "Beacon")
end

-- Tempat datang dari panel DEV (hanya alat uji; kapal pemain boleh bersandar di mana saja).
function IslandLayout.arrivalOffset(prefabId: string): Vector3?
	return placeOf(prefabId, "Arrival")
end

-- Cetakan tanaman: kit tropis bersama (Fortress.Decor) + set khusus tema (ThemePlants, World_Art_Rules 4).
local function addPlants(plan: any, top: CFrame, parent: Instance)
	local holders: { Instance } = {}
	local shared = AssetStore.find("Fortress")
	local decor = shared and shared:FindFirstChild("Decor")
	if decor then
		table.insert(holders, decor)
	end
	local themed = AssetStore.find("ThemePlants")
	if themed then
		table.insert(holders, themed)
	end
	PlanCore.decorate(plan.Decor, holders, top, parent)
end

local function addModel(model: Model, plan: any, top: CFrame, island: Model)
	local clone = model:Clone()
	clone.Name = "Model"
	clone:PivotTo(top)
	BeaconTint.apply(clone)
	addPlants(plan, top, clone)
	clone.Parent = island
end

-- Puncak balok berakhir di dalam tebal lantai atas (jembatan, ambang pintu): lantai itu sendiri sudah menutupnya, dan
-- penghalang di sana akan berdiri di atas lantai dan memutus jalan.
local function underDeck(block: any, blocks: { any }): boolean
	local top = block.Position.Y + block.Size.Y
	for _, other in blocks do
		if other.Name ~= "UpperDeck" or other.Position.Y > top or other.Position.Y + other.Size.Y <= top then
			continue
		end
		local turn = math.rad((block.Yaw or 0) - (other.Yaw or 0))
		local along, across = math.abs(math.cos(turn)) / 2, math.abs(math.sin(turn)) / 2
		local offset = CFrame.Angles(0, math.rad(other.Yaw or 0), 0):Inverse() * (block.Position - other.Position)
		if
			math.abs(offset.X) < other.Size.X / 2 + block.Size.X * along + block.Size.Z * across
			and math.abs(offset.Z) < other.Size.Z / 2 + block.Size.X * across + block.Size.Z * along
		then
			return true
		end
	end
	return false
end

-- Ruang kosong di atas balok sampai lantai di atasnya (atap batu, jembatan): penghalang tidak boleh menembus lantai itu.
local function headroom(block: any, blocks: { any }): number
	local top = block.Position.Y + block.Size.Y
	local reach = math.max(block.Size.X, block.Size.Z) / 2
	local room = math.huge
	for _, other in blocks do
		if other.Position.Y > top then
			local offset = CFrame.Angles(0, math.rad(other.Yaw or 0), 0):Inverse() * (block.Position - other.Position)
			if math.abs(offset.X) < other.Size.X / 2 + reach and math.abs(offset.Z) < other.Size.Z / 2 + reach then
				room = math.min(room, other.Position.Y - top)
			end
		end
	end
	return room
end

-- Tinggi bibir teras tertinggi yang menempel pada balok ini; nil bila tidak ada yang lebih tinggi darinya.
local function ledgeBeside(block: any, blocks: { any }): number?
	local reach = PlansConfig.NoStand.FlushReach
	local place = CFrame.new(block.Position) * CFrame.Angles(0, math.rad(block.Yaw or 0), 0)
	local found: number? = nil
	for _, side in { Vector3.xAxis, -Vector3.xAxis, Vector3.zAxis, -Vector3.zAxis } do
		local point = place * (side * (block.Size / 2 + Vector3.one * reach))
		for _, other in blocks do
			local ledge = other.Position.Y + other.Size.Y
			if other.Name ~= "Terrace" or ledge <= math.max(found or -math.huge, block.Position.Y + block.Size.Y) then
				continue
			end
			local offset = CFrame.Angles(0, math.rad(other.Yaw or 0), 0):Inverse() * (point - other.Position)
			if math.abs(offset.X) <= other.Size.X / 2 and math.abs(offset.Z) <= other.Size.Z / 2 then
				found = ledge
			end
		end
	end
	return found
end

-- Menutup puncak batu tinggi: cara naik apa pun (barrel, lompat jauh, dash, kepala musuh) tidak memberi tempat aman.
-- Tidak terkena raycast, jadi peluru dan kamera tetap lewat.
local function addBarrier(part: BasePart, block: any, prefabId: string, blocks: { any }, parent: Instance)
	local noStand = PlansConfig.NoStand
	local rise = math.min(block.Size.Y, block.Position.Y + block.Size.Y)
	if not noStand.Names[block.Name] or rise < noStand.MinHeight or underDeck(block, blocks) then
		return
	end
	local height = math.min(noStand.Height, headroom(block, blocks))
	local flush = noStand.Flush[prefabId]
	local ledge = if flush and flush[block.Name] then ledgeBeside(block, blocks) else nil
	if ledge then
		height = math.min(height, ledge - (block.Position.Y + block.Size.Y))
	end
	local barrier = Instance.new("Part")
	barrier.Name = "Barrier"
	barrier.Anchored = true
	barrier.Transparency = 1
	barrier.CastShadow = false
	barrier.CanQuery = false
	barrier.CanTouch = false
	barrier.Size = Vector3.new(part.Size.X, height, part.Size.Z)
	barrier.CFrame = part.CFrame * CFrame.new(0, (part.Size.Y + height) / 2, 0)
	barrier.Parent = parent
end

-- Balok yang mesh-nya kulit tebing utuh (source/cliff_kit.py), bukan dinding berlapis.
local function isCliff(block: any, prefabId: string): boolean
	local from = PlansConfig.CliffFrom[prefabId]
	return from ~= nil
		and (block.Name == "Terrace" or block.Name == "Overhead")
		and block.Position.Y + block.Size.Y >= from - 0.1
end

-- Tonjolan batu mesh yang melewati baloknya. Tidak terkena raycast, jadi bukan pijakan bagi World/Surface.
local function addBulges(prefabId: string, top: CFrame, parent: Instance)
	for _, bulge in PlansConfig.Bulges[prefabId] or {} do
		local part = Instance.new("Part")
		part.Name = "Bulge"
		part.Anchored = true
		part.CanQuery = false
		part.CanTouch = false
		part.Size = bulge.Size
		part.CFrame = top
			* CFrame.new(bulge.Position + Vector3.new(0, bulge.Size.Y / 2, 0))
			* CFrame.Angles(0, math.rad(bulge.Yaw), 0)
		PlanCore.hide(part)
		part.Parent = parent
	end
end

-- Batang balok yang tajuknya sudah digambar tanaman di Decor: cukup jadi tabrakan. Layout lama yang tajuknya masih balok
-- (TreeLeaves) tetap menampilkan batangnya.
local function trunksDrawn(plan: any): boolean
	for _, block in plan.Blocks do
		if block.Name == "TreeLeaves" then
			return false
		end
	end
	return #plan.Decor > 0
end

local function addLight(lantern: BasePart)
	local settings = PlansConfig.Lantern
	lantern.Material = Enum.Material.Neon
	lantern.CanCollide = false
	lantern.CastShadow = false
	local light = Instance.new("PointLight")
	light.Color = settings.Color
	light.Range = settings.Range
	light.Brightness = settings.Brightness
	light.Parent = lantern
end

-- `named` = tampilkan nama area (hanya showcase; di permainan namanya tidak terlihat).
function IslandLayout.build(island: Model, prefabId: string, named: boolean?)
	local plan = PlansConfig.Plans[prefabId]
	if not plan then
		return
	end
	local ground = island.PrimaryPart :: BasePart
	local top = ground.CFrame * CFrame.new(0, ground.Size.Y / 2, 0)
	local folder = Instance.new("Folder")
	folder.Name = "Layout"
	folder:SetAttribute("SightHeight", PlansConfig.SightHeight[prefabId])
	local tones = IslandLayout.tones(prefabId)
	ground.Color = tones.Sand
	ground.Material = Enum.Material.SmoothPlastic
	local hollow = PlansConfig.Hollow[prefabId] == true
	if hollow then
		hollowOut(ground)
	end
	-- Balok digeser user sejak modelnya dibuat: tampilkan layout polosnya (Shared/Design/LivePlans).
	local model = if plan.Edited then nil else AssetStore.find(`Island_{prefabId}`)
	local hideTrunks = not model and trunksDrawn(plan)
	local cores = Instance.new("Folder")
	cores.Name = "Core"
	if model and not hollow then
		PlanCore.addCore(ground, false, PlansConfig.Core, cores)
	end
	for _, block in plan.Blocks do
		local part = PlanBlocks.create(block, top, tones, named ~= true)
		if PlansConfig.NoCollide[block.Name] then
			part.CanCollide = false
		end
		if model then
			if PlansConfig.Core.Hidden[block.Name] then
				PlanCore.hide(part)
				if PlansConfig.CameraWalls[block.Name] and part.CanCollide then
					CollectionService:AddTag(part, "CameraWall")
				end
			else
				local cliff = if isCliff(block, prefabId) then PlansConfig.Core.Cliff else nil
				PlanCore.addCore(part, block.Shape == "Ramp", PlansConfig.Core, cores, cliff)
			end
		elseif block.Name == "Lantern" then
			addLight(part)
		elseif hideTrunks and block.Name == "TreeTrunk" then
			PlanCore.hide(part)
		elseif block.Tone == "Grass" and block.Size.Y > PlansConfig.Cap.MinHeight then
			addCap(part, tones, folder)
		end
		addBarrier(part, block, prefabId, plan.Blocks, folder)
		part.Parent = folder
	end
	if model then
		addBulges(prefabId, top, folder)
	end
	folder.Parent = island
	if model then
		cores.Parent = island
		addModel(model, plan, top, island)
	else
		local plants = Instance.new("Folder")
		plants.Name = "Plants"
		addPlants(plan, top, plants)
		plants.Parent = island
	end
	IslandDress.install(island, prefabId, top, tones)
end

return IslandLayout
