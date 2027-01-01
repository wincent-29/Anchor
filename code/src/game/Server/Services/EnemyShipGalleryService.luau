--!strict
-- Galeri khusus kapal musuh + 2 plot perbandingan untuk panel DEV (F2 -> ENEMY SHIPS -> Enemy Ship Gallery).
-- Semua kapal musuh (EnemiesConfig.Ships) berjajar per faksi (Pirate, Skeleton, Drowned; d1 -> d4) di belakang
-- area perbandingan. Di depan panggung pandang ada 2 plot (Slot 1 & Slot 2) yang bisa diisi kapal musuh mana pun
-- atau kapal pemain (ShipsConfig.Stats) dengan kustomisasi bebas: Cannon, Livery, Sail, Helm, Figurehead.
-- Dibuat saat pertama kali dibuka, jadi server biasa tidak pernah memuatnya. Angka: EnemiesConfig.ShipGallery.
-- Kontrak: Workspace.World.EnemyShipGallery (Attribute Kind = "Showcase", Layer 1, PrimaryPart "Ground",
--   CompareSlots > Configuration "Slot1" / "Slot2" ber-Attribute Kind, ShipId, Cannon, Livery, Sail, Helm, Figurehead, Version).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage.Shared.Config)
local ShipPartsTypes = require(ReplicatedStorage.Shared.Config.ShipPartsConfig)
local AssetStore = require(ReplicatedStorage.Shared.Utils.AssetStore)
local EnemyFactory = require(script.Parent.Parent.Enemies.EnemyFactory)
local CannonFactory = require(script.Parent.Parent.World.CannonFactory)
local ShipParts = require(script.Parent.Parent.World.ShipParts)

local Gallery = Config.Enemies.ShipGallery
local EnemyShips = Config.Enemies.Ships
local PlayerShips = Config.Ships.Stats
local ShipPartsConfig = Config.ShipParts

export type SlotState = {
	Kind: string, -- "Enemy" | "Player"
	ShipId: string,
	Parts: ShipPartsTypes.Parts?,
}

local EnemyShipGalleryService = {}

local rootModel: Model? = nil
local compareFolder: Folder? = nil
local slotModels: { [number]: Model? } = { [1] = nil, [2] = nil }
local slotPlates: { [number]: Part? } = { [1] = nil, [2] = nil }
local slotConfigs: { [number]: Configuration? } = { [1] = nil, [2] = nil }
local slotStates: { [number]: SlotState } = {}
local syncVersion = 0

-- Kumpulan ID part yang sah per kategori (untuk validasi input klien).
local validParts: { [string]: { [string]: boolean } } = {
	Sail = {},
	Cannon = {},
	Helm = {},
	Figurehead = {},
	Livery = {},
}
for _, set in ShipPartsConfig.Sets do
	for slotName, partId in set.Parts :: { [string]: string? } do
		if partId and validParts[slotName] then
			validParts[slotName][partId] = true
		end
	end
end

local function block(name: string, size: Vector3, position: Vector3, color: Color3, parent: Instance): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Anchored = true
	part.Size = size
	part.Position = position
	part.Color = color
	part.Material = Enum.Material.SmoothPlastic
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.Parent = parent
	return part
end

local function addSign(
	name: string,
	size: Vector3,
	position: Vector3,
	color: Color3,
	text: string,
	parent: Instance
): Part
	local sign = block(name, size, position, color, parent)
	sign.CanCollide = false
	local gui = Instance.new("SurfaceGui")
	gui.Name = "NamePlate"
	gui.Face = Enum.NormalId.Back -- sisi +Z menghadap panggung pandang
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = Gallery.LabelPixels
	gui.LightInfluence = 0
	gui.MaxDistance = Gallery.LabelDistance

	local label = Instance.new("TextLabel")
	label.Name = "Text"
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.GothamBold
	label.TextScaled = true
	label.TextWrapped = true
	label.TextColor3 = Color3.new(1, 1, 1)
	label.Text = text
	label.Parent = gui
	gui.Parent = sign
	return sign
end

local function freezeShip(model: Model)
	for _, descendant in model:GetDescendants() do
		if descendant:IsA("BasePart") then
			descendant.Anchored = true
		elseif descendant:IsA("Seat") then
			descendant.Disabled = true
		elseif descendant:IsA("ProximityPrompt") or descendant:IsA("Constraint") or descendant:IsA("BodyMover") then
			descendant:Destroy()
		end
	end
end

local function waterLevel(): number
	local model = rootModel :: Model
	local ground = model.PrimaryPart :: BasePart
	return ground.Position.Y + ground.Size.Y / 2 + Gallery.WaterHeight
end

local function hullY(): number
	return waterLevel() + Config.Ships.Physics.FloatOffset
end

-- Lebar & panjang lambung di bidang XZ untuk menentukan jarak antar kapal agar tidak bertabrakan.
local function footprintXZ(model: Model): (number, number)
	local hull = model.PrimaryPart
	if hull then
		local size = hull.Size
		return size.X, size.Z
	end
	local bounds = model:GetExtentsSize()
	return bounds.X, bounds.Z
end

local function buildEnemyShipModel(shipId: string, cframe: CFrame): Model?
	local definition = EnemyShips[shipId]
	if not definition then
		return nil
	end
	local model = EnemyFactory.ship(shipId, definition, cframe, definition.Health, 1)
	model:RemoveTag(EnemyFactory.ShipTag)
	freezeShip(model)
	return model
end

local function mountStaticCannons(ship: Model, shipId: string, cannonOverride: string?)
	local stats = PlayerShips[shipId]
	local hull = ship.PrimaryPart
	if not stats or not hull then
		return
	end
	local cannonId = cannonOverride or stats.CannonId
	for index, relative in stats.Cannons do
		local cannon = CannonFactory.build(cannonId)
		cannon.Name = `PreviewCannon_{index}`
		local pivot = cannon:GetPivot()
		for _, item in cannon:GetDescendants() do
			if item:IsA("BasePart") then
				item.Anchored = true
				item.CanTouch = false
				item.CFrame = hull.CFrame * relative * pivot:ToObjectSpace(item.CFrame)
			end
		end
		cannon.Parent = ship
	end
end

local function buildPlayerShipModel(shipId: string, parts: ShipPartsTypes.Parts?, cframe: CFrame): Model?
	local template = AssetStore.find("Ships", shipId)
	if not template then
		return nil
	end
	local model = template:Clone()
	model.Name = shipId
	model:RemoveTag("Ship")
	model:PivotTo(cframe)
	local resolved: ShipPartsTypes.Parts = parts or {}
	ShipParts.dress(model, shipId, resolved)
	mountStaticCannons(model, shipId, resolved.Cannon)
	freezeShip(model)
	return model
end

local function displayNameOf(state: SlotState): string
	if state.Kind == "Player" then
		return state.ShipId
	end
	local info = EnemyShips[state.ShipId]
	if not info then
		return state.ShipId
	end
	local prefix = if info.Level then `d{info.Level} ` else ""
	return prefix .. info.DisplayName
end

local function formatSlotSign(slotIndex: number, state: SlotState): string
	local title = `SLOT {slotIndex}: {displayNameOf(state)}`
	if state.Kind ~= "Player" then
		return title
	end
	local parts = state.Parts
	if not parts then
		return `{title}\n(Default Parts)`
	end
	local tags: { string } = {}
	for _, key in { "Cannon", "Livery", "Sail", "Helm", "Figurehead" } do
		local value = (parts :: any)[key]
		if value then
			table.insert(tags, `{key}: {value}`)
		end
	end
	if #tags == 0 then
		return `{title}\n(Default Parts)`
	end
	return `{title}\n{table.concat(tags, " | ")}`
end

local PART_KEYS = { "Cannon", "Livery", "Sail", "Helm", "Figurehead" }

local function syncAttributes()
	syncVersion += 1
	for index = 1, 2 do
		local cfg = slotConfigs[index]
		local state = slotStates[index]
		if cfg and state then
			cfg:SetAttribute("Kind", state.Kind)
			cfg:SetAttribute("ShipId", state.ShipId)
			local parts = if state.Kind == "Player" and state.Parts then state.Parts else nil
			for _, key in PART_KEYS do
				cfg:SetAttribute(key, if parts then ((parts :: any)[key] or "") else "")
			end
			cfg:SetAttribute("Version", syncVersion)
		end
	end
end

local function rebuildComparePlots()
	local model = rootModel
	local folder = compareFolder
	if not model or not folder then
		return
	end
	local ground = model.PrimaryPart :: BasePart
	local y = hullY()
	local waterY = waterLevel()
	local facing = CFrame.Angles(0, math.pi, 0) -- haluan menghadap +Z (panggung pandang)
	local centerZ = ground.Position.Z + Gallery.CompareZ

	-- Bersihkan model & papan slot lama.
	for index = 1, 2 do
		if slotModels[index] then
			(slotModels[index] :: Model):Destroy()
			slotModels[index] = nil
		end
		if slotPlates[index] then
			(slotPlates[index] :: Part):Destroy()
			slotPlates[index] = nil
		end
	end

	-- Bangun dulu di pusat sementara untuk membaca ukuran lambung tiap slot.
	local built: { [number]: Model? } = {}
	local widths: { [number]: number } = { [1] = 20, [2] = 20 }
	local lengths: { [number]: number } = { [1] = 30, [2] = 30 }
	for index = 1, 2 do
		local state = slotStates[index]
		if state then
			local tempCFrame = CFrame.new(ground.Position.X, y, centerZ) * facing
			local ship = if state.Kind == "Player"
				then buildPlayerShipModel(state.ShipId, state.Parts, tempCFrame)
				else buildEnemyShipModel(state.ShipId, tempCFrame)
			if ship then
				ship.Name = `CompareSlot{index}_{state.ShipId}`
				built[index] = ship
				local w, l = footprintXZ(ship)
				widths[index] = w
				lengths[index] = l
			end
		end
	end

	-- Tempatkan Slot 1 di kiri (-X) dan Slot 2 di kanan (+X) dengan jarak bersih tetap (CompareGap).
	local halfGap = Gallery.CompareGap / 2
	local positionsX = {
		[1] = ground.Position.X - (widths[1] / 2 + halfGap),
		[2] = ground.Position.X + (widths[2] / 2 + halfGap),
	}
	for index = 1, 2 do
		local ship = built[index]
		local state = slotStates[index]
		local x = positionsX[index]
		if ship then
			local stats = state and state.Kind == "Player" and Config.Ships.Stats[state.ShipId]
			local height = if stats and stats.FloatOffset then waterY + stats.FloatOffset else y
			ship:PivotTo(CFrame.new(x, height, centerZ) * facing)
			ship.Parent = folder
			slotModels[index] = ship
		end
		if state then
			local signZ = centerZ + lengths[index] / 2 + Gallery.LabelOffsetZ
			local signPos = Vector3.new(x, waterY + Gallery.ComparePlateSize.Y / 2 + 1, signZ)
			slotPlates[index] = addSign(
				`ComparePlate{index}`,
				Gallery.ComparePlateSize,
				signPos,
				Gallery.ComparePlateColor,
				formatSlotSign(index, state),
				folder
			)
		end
	end
	syncAttributes()
end

-- Pengelompokan kapal musuh per faksi: Pirate (termasuk RaiderSloop), Skeleton, Drowned.
local function factionOf(shipId: string): string
	if string.sub(shipId, 1, 8) == "Skeleton" then
		return "Skeleton"
	elseif string.sub(shipId, 1, 7) == "Drowned" then
		return "Drowned"
	end
	return "Pirate"
end

local function groupedEnemyShips(): { { string } }
	local buckets: { [string]: { string } } = { Pirate = {}, Skeleton = {}, Drowned = {} }
	for shipId in EnemyShips do
		table.insert(buckets[factionOf(shipId)], shipId)
	end
	for _, list in buckets do
		table.sort(list, function(a, b)
			local first, second = EnemyShips[a].Level or 1.5, EnemyShips[b].Level or 1.5
			if first ~= second then
				return first < second
			end
			return a < b
		end)
	end
	return { buckets.Pirate, buckets.Skeleton, buckets.Drowned }
end

-- Boneka pembanding setinggi pemain di atas panggung pandang.
local function playerDummy(point: Vector3, parent: Instance)
	local model = Instance.new("Model")
	model.Name = "PlayerScale"
	local color = Config.Enemies.Gallery.PlayerColor
	local function add(size: Vector3, offset: Vector3)
		block("Block", size, point + offset, color, model).CanCollide = false
	end
	for _, side in { -1, 1 } do
		add(Vector3.new(0.95, 2.2, 0.95), Vector3.new(0.5 * side, 1.1, 0))
		add(Vector3.new(0.95, 2.1, 0.95), Vector3.new(1.5 * side, 3.25, 0))
	end
	add(Vector3.new(1.95, 2.1, 1), Vector3.new(0, 3.25, 0))
	add(Vector3.new(1.16, 1.16, 1.16), Vector3.new(0, 4.88, 0))
	model.Parent = parent
end

local function buildGalleryRows(model: Model, ground: BasePart)
	local folder = Instance.new("Folder")
	folder.Name = "GalleryShips"
	folder.Parent = model

	local y = hullY()
	local waterY = waterLevel()
	local facing = CFrame.Angles(0, math.pi, 0)

	for rowIndex, shipIds in groupedEnemyShips() do
		local rowZ = ground.Position.Z + Gallery.GalleryStartZ - (rowIndex - 1) * Gallery.RowGap
		local builtRow: { { Id: string, Ship: Model, Width: number, Length: number } } = {}
		local totalWidth = 0
		for _, shipId in shipIds do
			local ship = buildEnemyShipModel(shipId, CFrame.new(ground.Position.X, y, rowZ) * facing)
			if ship then
				local w, l = footprintXZ(ship)
				table.insert(builtRow, { Id = shipId, Ship = ship, Width = w, Length = l })
				totalWidth += w
			end
		end
		if #builtRow > 1 then
			totalWidth += (#builtRow - 1) * Gallery.ColumnGap
		end
		local cursorX = ground.Position.X - totalWidth / 2
		for _, entry in builtRow do
			local x = cursorX + entry.Width / 2
			cursorX += entry.Width + Gallery.ColumnGap
			entry.Ship:PivotTo(CFrame.new(x, y, rowZ) * facing)
			entry.Ship.Parent = folder

			local info = EnemyShips[entry.Id]
			local prefix = if info.Level then `d{info.Level} ` else ""
			local signZ = rowZ + entry.Length / 2 + Gallery.LabelOffsetZ
			local signPos = Vector3.new(x, waterY + Gallery.LabelSize.Y / 2 + 1, signZ)
			addSign(
				`Sign_{entry.Id}`,
				Gallery.LabelSize,
				signPos,
				Gallery.LabelColor,
				prefix .. info.DisplayName,
				folder
			)
		end
	end
end

local function initDefaults()
	for index = 1, 2 do
		local default = Gallery.DefaultSlots[index]
		if default then
			slotStates[index] = {
				Kind = default.Kind,
				ShipId = default.ShipId,
				Parts = if default.Kind == "Player" then {} else nil,
			}
		end
	end
end

local function build(): Model
	local model = Instance.new("Model")
	model.Name = "EnemyShipGallery"
	model:SetAttribute("Kind", "Showcase")
	model:SetAttribute("Layer", 1)

	local ground = block("Ground", Gallery.GroundSize, Gallery.Origin, Gallery.GroundColor, model)
	model.PrimaryPart = ground
	rootModel = model

	local waterY = waterLevel()
	local water = block(
		"WaterPlane",
		Vector3.new(Gallery.GroundSize.X, 0.4, Gallery.GroundSize.Z),
		Vector3.new(ground.Position.X, waterY, ground.Position.Z),
		Gallery.WaterColor,
		model
	)
	water.Transparency = Gallery.WaterTransparency
	water.CanCollide = false
	water.CanQuery = false

	-- Panggung pandang tepat di depan 2 plot perbandingan, sedikit di atas garis air.
	local deckPos =
		Vector3.new(ground.Position.X, waterY + Gallery.DeckSize.Y / 2 + 1.5, ground.Position.Z + Gallery.DeckZ)
	local deck = block("ViewingDeck", Gallery.DeckSize, deckPos, Gallery.DeckColor, model)
	playerDummy(Vector3.new(ground.Position.X, deck.Position.Y + deck.Size.Y / 2, deck.Position.Z - 6), model)

	local compare = Instance.new("Folder")
	compare.Name = "CompareSlots"
	compare.Parent = model
	compareFolder = compare

	for index = 1, 2 do
		local cfg = Instance.new("Configuration")
		cfg.Name = `Slot{index}`
		cfg.Parent = compare
		slotConfigs[index] = cfg
	end

	initDefaults()
	buildGalleryRows(model, ground)
	rebuildComparePlots()

	model.Parent = Workspace:WaitForChild("World")
	return model
end

local function ensureBuilt(): Model
	return rootModel or build()
end

-- Titik datang di atas panggung pandang menghadap 2 plot perbandingan.
function EnemyShipGalleryService:Open(): Vector3
	local model = ensureBuilt()
	local deck = model:FindFirstChild("ViewingDeck") :: BasePart
	return deck.Position + Vector3.new(0, deck.Size.Y / 2, 4)
end

-- Validasi & sanitasi tabel Parts untuk kapal pemain.
local function sanitizeParts(raw: any): (boolean, ShipPartsTypes.Parts?)
	if raw == nil then
		return true, {}
	end
	if type(raw) ~= "table" then
		return false, nil
	end
	local clean: ShipPartsTypes.Parts = {}
	for slotName, allowed in validParts do
		local value = raw[slotName]
		if value ~= nil then
			if type(value) ~= "string" then
				return false, nil
			end
			if value ~= "" then
				if not allowed[value] then
					return false, nil
				end
				(clean :: any)[slotName] = value
			end
		end
	end
	return true, clean
end

-- Mengatur isi Slot 1 atau Slot 2:
--   { Slot = 1 | 2, Kind = "Enemy" | "Player", ShipId = string, Parts = Parts?, SetId = string?, PartSlot = string?, PartId = string? }
function EnemyShipGalleryService:SetCompareSlot(request: any): (boolean, string?)
	if type(request) ~= "table" then
		return false, "Invalid"
	end
	local slot = request.Slot
	if slot ~= 1 and slot ~= 2 then
		return false, "Invalid"
	end
	ensureBuilt()

	local current = slotStates[slot]

	-- Mode 1: ganti seluruh kapal di slot.
	if request.ShipId ~= nil then
		local kind = request.Kind
		local shipId = request.ShipId
		if type(shipId) ~= "string" then
			return false, "Invalid"
		end
		if kind == "Enemy" then
			if not EnemyShips[shipId] then
				return false, "Invalid"
			end
			slotStates[slot] = { Kind = "Enemy", ShipId = shipId }
		elseif kind == "Player" then
			if not PlayerShips[shipId] then
				return false, "Invalid"
			end
			local ok, parts = sanitizeParts(request.Parts)
			if not ok then
				return false, "Invalid"
			end
			-- Jika sebelumnya juga kapal pemain dan Parts tidak dikirim, pertahankan kustomisasi sebelumnya.
			local kept: ShipPartsTypes.Parts = if request.Parts ~= nil
				then parts :: ShipPartsTypes.Parts
				elseif current and current.Kind == "Player" and current.Parts then table.clone(current.Parts)
				else {}
			slotStates[slot] = { Kind = "Player", ShipId = shipId, Parts = kept }
		else
			return false, "Invalid"
		end
		rebuildComparePlots()
		return true, nil
	end

	-- Mode 2: terapkan preset satu set komponen penuh (hanya jika slot = kapal pemain).
	if request.SetId ~= nil then
		if not current or current.Kind ~= "Player" then
			return false, "NotPlayerShip"
		end
		local set = type(request.SetId) == "string" and ShipPartsConfig.Sets[request.SetId]
		if not set then
			return false, "Invalid"
		end
		current.Parts = table.clone(set.Parts)
		rebuildComparePlots()
		return true, nil
	end

	-- Mode 3: ubah satu komponen (Cannon / Livery / Sail / Helm / Figurehead) di kapal pemain.
	if request.PartSlot ~= nil then
		if not current or current.Kind ~= "Player" then
			return false, "NotPlayerShip"
		end
		local partSlot = request.PartSlot
		local allowed = type(partSlot) == "string" and validParts[partSlot]
		if not allowed then
			return false, "Invalid"
		end
		local partId = request.PartId
		if partId ~= nil and partId ~= "" then
			if type(partId) ~= "string" or not allowed[partId] then
				return false, "Invalid"
			end
		end
		local parts = current.Parts or {}
		(parts :: any)[partSlot] = if partId == "" then nil else partId
		current.Parts = parts
		rebuildComparePlots()
		return true, nil
	end

	return false, "Invalid"
end

function EnemyShipGalleryService:SwapCompareSlots(): (boolean, string?)
	ensureBuilt()
	slotStates[1], slotStates[2] = slotStates[2], slotStates[1]
	rebuildComparePlots()
	return true, nil
end

return EnemyShipGalleryService
