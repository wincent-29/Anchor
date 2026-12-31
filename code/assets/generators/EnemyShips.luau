-- Perakit kapal musuh bermodel (Skeleton, Drowned, Pirate d1-d4, satu faksi per jalan): hasil insert_asset (mesh) -> ServerStorage.Assets.EnemyShips.<ShipId>.
-- Jalankan di Studio mode Edit pada Main Game. Baris `local DATA = ...` ditambahkan di depan oleh
-- `python assets/models/source/enemy_ship_luau.py <folder kerja> <Faksi>`; aset tiap tingkat dimasukkan ke Workspace bernama "ShipKit_d1", ...
-- Bukan skrip game.
-- Hasil: Model, PrimaryPart "Hull" (kotak tak terlihat = badan yang kena tembak; pusatnya FLOAT di atas garis air), mesh dilas ke Hull,
-- Attachment "Muzzle" (moncong meriam, +X = kanan), "Crew" (tempat awak berdiri), dan cahaya di "Lantern", "Window", "Core".

local ServerStorage = game:GetService("ServerStorage")

local FLOAT = 1.8
local TURN = CFrame.Angles(0, math.pi, 0) -- mesh hasil impor terputar 180 derajat
-- Awak per faksi: empat anak buah berurutan, lalu kapten.
local CREW = {
	Skeleton = {
		Hands = { "Skeleton", "SkeletonGunner", "ArmoredSkeleton", "ArmoredSkeletonGunner" },
		Captain = "FogCaptain",
	},
	Drowned = {
		Hands = { "Drowned", "DrownedHarpooner", "BarnacledDrowned", "BarnacledHarpooner" },
		Captain = "AbyssalDrowned",
	},
	Pirate = {
		Hands = { "Pirate", "PirateGunner", "Marauder", "MarauderGunner" },
		Captain = "Corsair",
	},
}
-- Tinggi badan & letak pusat HumanoidRootPart: sama dengan EnemiesConfig (Land.Height, LandSpawn.RigRootRatio).
local HEIGHT = {
	Skeleton = 5,
	SkeletonGunner = 5,
	ArmoredSkeleton = 5.5,
	ArmoredSkeletonGunner = 5.5,
	FogCaptain = 6.5,
	Drowned = 5,
	DrownedHarpooner = 5,
	BarnacledDrowned = 5.5,
	BarnacledHarpooner = 5.5,
	AbyssalDrowned = 6.5,
	Pirate = 5,
	PirateGunner = 5,
	Marauder = 5.5,
	MarauderGunner = 5.5,
	Corsair = 6.5,
}
local ROOT_RATIO = 0.58494
local GLOW = {
	Glow = { Material = Enum.Material.Neon, Color = Color3.fromRGB(70, 190, 235) },
	Core = { Material = Enum.Material.Neon, Color = Color3.fromRGB(38, 140, 190) },
	Aura = { Material = Enum.Material.Neon, Color = Color3.fromRGB(18, 62, 84) },
}
local LIGHT_COLOR = Color3.fromRGB(90, 200, 255)
-- Pengganti per faksi: Pirate manusia biasa, lentera & jendelanya api kuning hangat.
local WARM = {
	Pirate = { Glow = Color3.fromRGB(255, 170, 84), Light = Color3.fromRGB(255, 184, 110) },
}
-- Cahaya: jangkauan (studs) & terang per tingkat.
local LIGHTS = {
	Lantern = { d1 = { 12, 1 }, d2 = { 17, 1 }, d3 = { 22, 1 }, d4 = { 27, 1 } },
	Window = { d1 = { 10, 0.8 }, d2 = { 16, 0.8 }, d3 = { 21, 0.8 }, d4 = { 27, 0.8 } },
	Core = { d3 = { 10, 0.6 }, d4 = { 20, 1.6 } },
}
local NO_SHADOW = { Rig_Trim = true, Hull_Trim = true, Cannons_Hull = true }

local assets = ServerStorage.Assets
local folder = assets:FindFirstChild("EnemyShips") or Instance.new("Folder")
folder.Name = "EnemyShips"
folder.Parent = assets

local function find(kit, name)
	for _, item in kit:GetDescendants() do
		if item:IsA("MeshPart") and item.Name == name then
			return item
		end
	end
	error(`mesh {name} tidak ada di {kit.Name}`)
end

local surfaces = {} -- satu set tekstur (tanpa diubah, BUG-012) dipakai bersama semua kapal supaya hemat memori
local report = {}
for _, data in DATA do
	local kit = assert(workspace:FindFirstChild("ShipKit_" .. data.tier), "ShipKit_" .. data.tier .. " belum ada")
	local warm = WARM[data.faction]
	local model = Instance.new("Model")
	model.Name = data.id
	local hull = Instance.new("Part")
	hull.Name = "Hull"
	hull.Size = Vector3.new(table.unpack(data.hull))
	hull.CFrame = CFrame.new(0, FLOAT, 0)
	hull.Transparency = 1
	hull.CastShadow, hull.CanCollide, hull.CanTouch = false, false, false
	hull.Parent = model
	hull.CustomPhysicalProperties = PhysicalProperties.new(0.1, 0.3, 0.5)
	model.PrimaryPart = hull

	-- Bangunan buritan ikut kena tembak.
	local aft = hull:Clone()
	aft.Name = "Aft"
	aft.Size = Vector3.new(table.unpack(data.aft.size))
	aft.CFrame = CFrame.new(table.unpack(data.aft.center))
	aft.Massless = true
	local aftWeld = Instance.new("Weld")
	aftWeld.Part0, aftWeld.Part1 = hull, aft
	aftWeld.C0 = hull.CFrame:ToObjectSpace(aft.CFrame)
	aftWeld.Parent = aft
	aft.Parent = model

	for name, info in data.meshes do
		local source = find(kit, name)
		local part = source:Clone()
		local surface = part:FindFirstChildOfClass("SurfaceAppearance")
		local group = name:match("_(%w+)$")
		if surface and not surfaces[group] then
			surfaces[group] = surface:Clone()
		end
		part:ClearAllChildren()
		part.Size = Vector3.new(table.unpack(info.size))
		part.CFrame = CFrame.new(table.unpack(info.center)) * TURN
		part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery, part.Massless = false, false, false, false, true
		part.TextureID = ""
		part.CastShadow = not NO_SHADOW[name]
		local glow = GLOW[group]
		if glow then
			part.Material, part.Color, part.CastShadow = glow.Material, warm and warm[group] or glow.Color, false
		else
			assert(surfaces[group], `tekstur {group} tidak ada`):Clone().Parent = part
		end
		local weld = Instance.new("Weld")
		weld.Part0, weld.Part1 = hull, part
		weld.C0 = hull.CFrame:ToObjectSpace(part.CFrame)
		weld.Parent = part
		part.Parent = model
	end

	for name, points in data.slots do
		for _, point in points do
			local attachment = Instance.new("Attachment")
			attachment.Name = name
			attachment.CFrame = CFrame.new(point[1], point[2] - FLOAT, point[3])
				* CFrame.Angles(0, math.rad(-(point[4] or 0)), 0)
			attachment.Parent = hull
			local light = LIGHTS[name] and LIGHTS[name][data.tier]
			if light then
				local glow = Instance.new("PointLight")
				glow.Color, glow.Range, glow.Brightness = warm and warm.Light or LIGHT_COLOR, light[1], light[2]
				glow.Parent = attachment
			end
		end
	end

	-- Awak diam (hiasan) dari cetakan musuh darat: tanpa sendi, dilas ke Hull.
	local index = 0
	for _, slot in hull:GetChildren() do
		if slot.Name ~= "Crew" then
			continue
		end
		index += 1
		local captain = index == 1 and data.tier ~= "d1"
		local rig = assets.Enemies:FindFirstChild(
			if captain
				then CREW[data.faction].Captain
				else CREW[data.faction].Hands[(index - 1) % (if data.tier == "d1" or data.tier == "d2"
					then 2
					else 4) + 1]
		)
		if not rig then
			continue
		end
		local crew = rig:Clone()
		crew.Name = "CrewStatue"
		crew:PivotTo(hull.CFrame * slot.CFrame * CFrame.new(0, HEIGHT[rig.Name] * ROOT_RATIO, 0))
		local parts = {}
		for _, item in crew:GetDescendants() do
			if item:IsA("BasePart") then
				table.insert(parts, item)
			end
		end
		for _, item in crew:GetDescendants() do
			if item:IsA("JointInstance") or item:IsA("Light") then
				item:Destroy()
			end
		end
		for _, part in parts do
			if part.Transparency >= 1 then
				part:Destroy()
				continue
			end
			part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery, part.Massless =
				false, false, false, false, true
			part.CastShadow = false
			local weld = Instance.new("Weld")
			weld.Part0, weld.Part1 = hull, part
			weld.C0 = hull.CFrame:ToObjectSpace(part.CFrame)
			weld.Parent = part
		end
		crew.Parent = model
	end

	local previous = folder:FindFirstChild(data.id)
	if previous then
		previous:Destroy()
	end
	model.Parent = folder
	local _, size = model:GetBoundingBox()
	table.insert(report, `{data.id}: {#model:GetDescendants()} objek, kotak {size}`)
	kit:Destroy()
	task.wait()
end
game:GetService("ChangeHistoryService"):SetWaypoint("Enemy ships")
return table.concat(report, "\n")
