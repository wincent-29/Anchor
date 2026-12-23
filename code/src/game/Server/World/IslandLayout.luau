--!strict
-- Layout polos sebuah pulau dari Config/Plans (daftarnya: IslandPlansConfig). Pulau tanpa Plan tetap balok polos.
-- Bila model final ada (ServerStorage.Assets["Island_<Id>"], dirakit generators/Island.luau), balok jadi kolisi tak terlihat.
-- Hasilnya Folder "Layout" di Model pulau: dibaca World/Surface (pijakan) dan membuat musuh memakai jalur Enemies/Route.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local AssetStore = require(ReplicatedStorage.Shared.Utils.AssetStore)
local PieceParts = require(script.Parent.PieceParts)
local PlanBlocks = require(script.Parent.PlanBlocks)
local PlanCore = require(script.Parent.PlanCore)

local PlansConfig = Config.IslandPlans

local IslandLayout = {}

local function placeOf(prefabId: string, name: string): Vector3?
	local plan = PlansConfig.Plans[prefabId]
	local place = plan and plan.Places[name]
	return if place then place.Position else nil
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
local function addCap(part: BasePart, parent: Instance)
	local cap = PlansConfig.Cap
	local grass = part:Clone()
	grass:ClearAllChildren()
	grass.Name = "Cap"
	grass.Size = Vector3.new(part.Size.X + cap.Overhang * 2, cap.Thickness, part.Size.Z + cap.Overhang * 2)
	grass.CFrame = part.CFrame * CFrame.new(0, (part.Size.Y - cap.Thickness) / 2, 0)
	grass.Parent = parent
	part.CFrame *= CFrame.new(0, -cap.Thickness / 2, 0)
	part.Size -= Vector3.new(0, cap.Thickness, 0)
	part.Color = PlansConfig.Tones.Rock
end

-- Letak Beacon relatif pusat permukaan tanah; nil bila pulau ini belum punya Plan.
function IslandLayout.beaconOffset(prefabId: string): Vector3?
	return placeOf(prefabId, "Beacon")
end

-- Tempat datang dari panel DEV (hanya alat uji; kapal pemain boleh bersandar di mana saja).
function IslandLayout.arrivalOffset(prefabId: string): Vector3?
	return placeOf(prefabId, "Arrival")
end

local function addPlants(plan: any, top: CFrame, parent: Instance)
	local nature = AssetStore.find("Fortress") -- cetakan tanaman bersama
	local templates = nature and nature:FindFirstChild("Decor")
	if templates then
		PlanCore.decorate(plan.Decor, templates, top, parent)
	end
end

local function addModel(model: Model, plan: any, top: CFrame, skins: Instance, island: Model)
	local clone = model:Clone()
	clone.Name = "Model"
	local pieces = clone:FindFirstChild("Pieces")
	if pieces then
		pieces:Destroy()
	end
	clone:PivotTo(top)
	skins.Parent = clone
	addPlants(plan, top, clone)
	clone.Parent = island
end

-- Menutup puncak batu tinggi: cara naik apa pun (barrel, lompat jauh, dash, kepala musuh) tidak memberi tempat aman.
-- Tidak terkena raycast, jadi peluru dan kamera tetap lewat.
local function addBarrier(part: BasePart, block: any, parent: Instance)
	local noStand = PlansConfig.NoStand
	local rise = math.min(block.Size.Y, block.Position.Y + block.Size.Y)
	if not noStand.Names[block.Name] or rise < noStand.MinHeight then
		return
	end
	local barrier = Instance.new("Part")
	barrier.Name = "Barrier"
	barrier.Anchored = true
	barrier.Transparency = 1
	barrier.CastShadow = false
	barrier.CanQuery = false
	barrier.CanTouch = false
	barrier.Size = Vector3.new(part.Size.X, noStand.Height, part.Size.Z)
	barrier.CFrame = part.CFrame * CFrame.new(0, (part.Size.Y + noStand.Height) / 2, 0)
	barrier.Parent = parent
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
	ground.Color = PlansConfig.Tones.Rock
	ground.Material = Enum.Material.SmoothPlastic
	local model = AssetStore.find(`Island_{prefabId}`)
	local pieces = model and model:FindFirstChild("Pieces")
	if plan.Edited and not pieces then
		model = nil -- model menyatu tidak bisa mengikuti balok yang digeser user: tampilkan layout polosnya
	end
	local skins = Instance.new("Folder")
	skins.Name = "Skins"
	local cores = Instance.new("Folder")
	cores.Name = "Core"
	if model then
		PlanCore.addCore(ground, false, PlansConfig.Core, cores)
	end
	for _, block in plan.Blocks do
		local part = PlanBlocks.create(block, top, PlansConfig.Tones, named ~= true)
		if PlansConfig.NoCollide[block.Name] then
			part.CanCollide = false
		end
		if model then
			local covered = not pieces or PieceParts.attach(pieces, block, part, skins)
			if PlansConfig.Core.Hidden[block.Name] then
				PlanCore.hide(part)
			elseif covered then -- balok baru tanpa potongan tetap tampil polos
				PlanCore.addCore(part, block.Shape == "Ramp", PlansConfig.Core, cores)
			end
		elseif block.Tone == "Grass" and block.Size.Y > PlansConfig.Cap.MinHeight then
			addCap(part, folder)
		end
		addBarrier(part, block, folder)
		part.Parent = folder
	end
	folder.Parent = island
	if model then
		cores.Parent = island
		addModel(model, plan, top, skins, island)
	else
		local plants = Instance.new("Folder")
		plants.Name = "Plants"
		addPlants(plan, top, plants)
		plants.Parent = island
	end
end

return IslandLayout
