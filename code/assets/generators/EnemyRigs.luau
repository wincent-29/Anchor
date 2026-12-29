-- Perakit musuh bermodel (Skeleton, Drowned, Pirate) d1-d4: hasil insert_asset (mesh) + data rig -> ServerStorage.Assets.Enemies.<EnemyId>.
-- Jalankan di Studio mode Edit pada Main Game. Baris `local DATA = ...` ditambahkan di depan oleh
-- `python assets/models/source/enemy_luau.py Skeleton|Drowned|Pirate d1 [d2 ...]`; aset tiap tingkat dimasukkan ke Workspace dengan nama
-- "Kit_d1", "Kit_d2", ... Bukan skrip game.
-- Hasil: badan R15 (nama bagian & sendi standar) ber-Motor6D + Model "Weapon" (PrimaryPart "Handle" = genggaman kanan).
-- Mesh "Wpn_<Senjata>_Off" = senjata kedua: ikut tangan kiri lewat "OffHandle".
-- Pose memegang senjata disimpan di Motor6D.C0; letak netralnya di Attribute "Rest" (dipakai lagi saat animasi dibuat).

local ServerStorage = game:GetService("ServerStorage")

-- ColorMap: atlas yang diunggah terpisah setelah glb; nil = pakai milik kit pertama (normal & roughness selalu dari kit).
-- Lights: mesh menyala yang menerangi sekitarnya = jangkauan (studs) & terang.
local STYLES = {
	Skeleton = {
		ColorMap = "rbxassetid://120434242548829", -- atlas rev 1 teruji (pakai N/R/M milik Kit_d2)
		Glow = Color3.fromRGB(45, 165, 255),
		Lights = {
			d3 = { LowerTorso_Glow = { 9, 0.6 } },
			d4 = { UpperTorso_Glow = { 10, 0.35 }, Wpn_GlowingClaymore_Glow = { 11, 0.55 } },
		},
	},
	Drowned = {
		ColorMap = nil, -- pakai SurfaceAppearance asli .glb tanpa mutasi (hindari TexturePack baking error)
		Glow = Color3.fromRGB(70, 205, 210),
		Lights = {
			d3 = { Head_Glow = { 10, 0.5 } },
			d4 = { UpperTorso_Glow = { 14, 0.7 }, Wpn_SawfishGreatsword_Glow = { 9, 0.4 } },
		},
	},
	Pirate = {
		ColorMap = nil, -- pakai SurfaceAppearance asli .glb tanpa mutasi (hindari TexturePack baking error)
		Glow = Color3.fromRGB(255, 150, 60),
		Lights = { d4 = { Wpn_BroadsideLance_Glow = { 8, 0.5 } } },
	},
}
local STYLE = STYLES[SPECIES]
local NO_SHADOW = { Hand = true, Foot = true }

local assets = ServerStorage.Assets
local folder = assets:FindFirstChild("Enemies") or Instance.new("Folder")
folder.Name = "Enemies"
folder.Parent = assets

local function ghost(name, size, cframe)
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.CFrame = cframe
	part.Transparency = 1
	part.CanCollide, part.CanTouch, part.CastShadow = false, false, false
	return part
end

local function weld(a, b)
	local joint = Instance.new("Weld")
	joint.Part0, joint.Part1 = a, b
	joint.C0 = a.CFrame:ToObjectSpace(b.CFrame)
	joint.Parent = b
end

local function find(kit, name)
	for _, item in kit:GetDescendants() do
		if item:IsA("MeshPart") and item.Name == name then
			return item
		end
	end
	return nil
end

local function mesh(kit, data, tier, name, origin, surface)
	local source = assert(find(kit, name), `mesh {name} tidak ada di {kit.Name}`)
	local info = data.meshes[name]
	local part = source:Clone()
	part:ClearAllChildren()
	part.Size = info.size
	part.CFrame = origin * CFrame.new(info.center) -- model diekspor terputar 180 derajat, jadi orientasinya nol
	part.Anchored, part.CanCollide, part.CanTouch, part.Massless = false, false, false, true
	part.TextureID = ""
	if name:match("_Glow$") then
		part.Material = Enum.Material.Neon
		part.Color = STYLE.Glow
		part.CastShadow = false
		local light = STYLE.Lights[tier] and STYLE.Lights[tier][name]
		if light then
			local point = Instance.new("PointLight")
			point.Color, point.Range, point.Brightness = STYLE.Glow, light[1], light[2]
			point.Parent = part
		end
	else
		surface:Clone().Parent = part
		part.CastShadow = not NO_SHADOW[name:match("%u%l+$") or ""]
	end
	return part
end

local ORDER = { "LowerTorso", "UpperTorso", "Head" }
for _, side in { "Left", "Right" } do
	for _, name in { "UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot" } do
		table.insert(ORDER, side .. name)
	end
end

local shared -- satu set tekstur untuk semua tingkat: milik kit pertama di DATA
local report = {}
for _, data in DATA do
	local tier = data.tier
	local kit = assert(workspace:FindFirstChild("Kit_" .. tier), "Kit_" .. tier .. " belum ada di Workspace")
	shared = shared or assert(kit:FindFirstChildWhichIsA("SurfaceAppearance", true)):Clone()
	if STYLE.ColorMap then
		shared.ColorMap = STYLE.ColorMap
	end

	for enemyId, weaponName in data.enemies do
		local weapon = data.weapons[weaponName]
		local model = Instance.new("Model")
		model.Name = enemyId
		local root = ghost("HumanoidRootPart", Vector3.new(2, 2, 1) * data.k, CFrame.new(data.root))
		root.Parent = model
		model.PrimaryPart = root
		local parts, world, extras = { HumanoidRootPart = root }, { HumanoidRootPart = root.CFrame }, {}
		for _, name in ORDER do
			local part = mesh(kit, data, tier, name, CFrame.identity, shared)
			part.Parent = model
			parts[name] = part
			if data.meshes[name .. "_Glow"] then
				local glow = mesh(kit, data, tier, name .. "_Glow", CFrame.identity, shared)
				weld(part, glow)
				glow.Parent = model
				table.insert(extras, { part, glow, glow:FindFirstChildOfClass("Weld").C0 })
			end
		end

		local grip = CFrame.new(data.grip)
		local held = Instance.new("Model")
		held.Name = "Weapon"
		held:SetAttribute("Weapon", weaponName)
		held:SetAttribute("OffHand", weapon.off) -- letak tangan kiri di sepanjang senjata (studs ke ujung)
		local handle = ghost("Handle", Vector3.one * 0.3, grip)
		weld(parts.RightHand, handle)
		handle.Parent = held
		held.PrimaryPart = handle
		table.insert(extras, { parts.RightHand, handle, handle.Weld.C0 })
		for _, suffix in { "", "_Glow", "_Bolt", "_Bolt_Glow" } do -- "_Bolt" = anak panah, disembunyikan sesudah menembak
			local name = "Wpn_" .. weaponName .. suffix
			if data.meshes[name] then
				local part = mesh(kit, data, tier, name, grip, shared)
				weld(handle, part)
				part.Parent = held
				table.insert(extras, { handle, part, part.Weld.C0 })
			end
		end
		local second = "Wpn_" .. weaponName .. "_Off"
		if data.meshes[second] then
			local leftGrip = CFrame.new(-data.grip.X, data.grip.Y, data.grip.Z)
			local offHandle = ghost("OffHandle", Vector3.one * 0.3, leftGrip)
			weld(parts.LeftHand, offHandle)
			offHandle.Parent = held
			table.insert(extras, { parts.LeftHand, offHandle, offHandle.Weld.C0 })
			local part = mesh(kit, data, tier, second, leftGrip, shared)
			weld(offHandle, part)
			part.Parent = held
			table.insert(extras, { offHandle, part, part.Weld.C0 })
		end
		held.Parent = model

		-- Sendi: dihitung dari letak diam, lalu badan digerakkan ke pose memegang senjata.
		local rest = {}
		for name, part in parts do
			rest[name] = part.CFrame
		end
		for _, name in ORDER do
			local joint = data.joints[name]
			local at = CFrame.new(joint[3])
			local motor = Instance.new("Motor6D")
			motor.Name = joint[1]
			motor.Part0, motor.Part1 = parts[joint[2]], parts[name]
			local c0 = rest[joint[2]]:ToObjectSpace(at)
			motor.C0 = c0 * weapon.pose[joint[1]]
			motor.C1 = rest[name]:ToObjectSpace(at)
			motor:SetAttribute("Rest", c0)
			motor.Parent = parts[name]
			world[name] = world[joint[2]] * motor.C0 * motor.C1:Inverse()
		end
		for name, part in parts do
			part.CFrame = world[name]
		end
		for _, extra in extras do
			extra[2].CFrame = extra[1].CFrame * extra[3]
		end

		local previous = folder:FindFirstChild(enemyId)
		if previous then
			previous:Destroy()
		end
		model.Parent = folder
		table.insert(report, `{enemyId}: {#model:GetDescendants()} objek`)
	end
	kit:Destroy()
end
game:GetService("ChangeHistoryService"):SetWaypoint(SPECIES .. " enemies")
return table.concat(report, "\n")
