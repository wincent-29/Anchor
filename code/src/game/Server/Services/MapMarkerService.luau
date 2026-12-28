--!strict
-- MapMarkerService: data penanda untuk map & minimap klien. Dipisah dari dunia karena StreamingEnabled membuat
-- pulau jauh tidak ada di klien. Hanya berisi hal yang BOLEH diketahui pemain:
--   pulau di layer terbuka, Final Island setelah terbuka, dan tanda X yang petanya sudah ditemukan.
-- Kontrak: ReplicatedStorage > Folder "MapMarkers" > Configuration "<Kind>_<nama>" dengan Attribute:
--   Kind ("Fortress" | "Island" | "Treasure" | "Mark"), Position (Vector3). Mark = tanda kru (ShipOrderService).
--   Fortress/Island: PrefabId ("Fortress" = Fort), Size (Vector3), Yaw (radian), Lit, Rebuilt (pulau dua wujud). Treasure: Dug.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local WorldProgress = require(ReplicatedStorage.GameShared.WorldProgress)
local IslandDress = require(script.Parent.Parent.World.IslandDress)
local WorldService = require(script.Parent.WorldService)

local MapMarkerService = {}

local folder: Folder
local published: { [Model]: Configuration } = {}
local crewMark: Configuration? = nil

local function publishLand(land: Model, kind: string)
	if published[land] then
		return
	end
	local ground = land.PrimaryPart :: BasePart
	local _, yaw = ground.CFrame:ToOrientation()
	local marker = Instance.new("Configuration")
	marker.Name = `{kind}_{land.Name}`
	marker:SetAttribute("Kind", kind)
	marker:SetAttribute("Position", ground.Position)
	marker:SetAttribute("Size", ground.Size)
	marker:SetAttribute("Yaw", yaw)
	marker:SetAttribute("PrefabId", land:GetAttribute("PrefabId") or kind)
	local beacon = land:FindFirstChild("Beacon")
	if beacon then
		marker:SetAttribute("Lit", beacon:GetAttribute("Lit") == true)
		local connection = beacon:GetAttributeChangedSignal("Lit"):Connect(function()
			marker:SetAttribute("Lit", beacon:GetAttribute("Lit") == true)
		end)
		marker.Destroying:Once(function()
			connection:Disconnect()
		end)
	end
	if kind == "Island" then
		local function updateForm()
			marker:SetAttribute("Rebuilt", IslandDress.isRebuilt(land))
		end
		for _, attribute in { "Restored", "Lit" } do
			local connection = land:GetAttributeChangedSignal(attribute):Connect(updateForm)
			marker.Destroying:Once(function()
				connection:Disconnect()
			end)
		end
		updateForm()
	end
	marker.Parent = folder
	published[land] = marker
end

local function refresh()
	local unlocked = WorldProgress.unlockedLayer()
	local finalUnlocked = Workspace:GetAttribute("FinalUnlocked") == true
	for land, marker in published do
		if not land.Parent then -- pulaunya diganti (WorldService:SwapIsland)
			marker:Destroy()
			published[land] = nil
		end
	end
	publishLand(WorldService:GetFortress(), "Fortress")
	for _, island in WorldService:GetIslands() do
		local isFinal = island:GetAttribute("IslandType") == "Final"
		if (island:GetAttribute("Layer") :: number) <= unlocked and (not isFinal or finalUnlocked) then
			publishLand(island, "Island")
		elseif published[island] then
			-- Progres dimundurkan lewat panel developer.
			published[island]:Destroy()
			published[island] = nil
		end
	end
end

function MapMarkerService:Init()
	folder = Instance.new("Folder")
	folder.Name = "MapMarkers"
	folder.Parent = ReplicatedStorage
	WorldService.MapReady:Connect(refresh)
	WorldService.IslandsChanged:Connect(refresh)
end

function MapMarkerService:Start()
	Workspace:GetAttributeChangedSignal("UnlockedLayer"):Connect(refresh)
	Workspace:GetAttributeChangedSignal("FinalUnlocked"):Connect(refresh)
	refresh()
end

-- Tanda X untuk seluruh kru. Ubah Attribute "Dug" pada hasilnya setelah selesai digali.
function MapMarkerService:AddTreasure(islandName: string, position: Vector3): Configuration
	local marker = Instance.new("Configuration")
	marker.Name = `Treasure_{islandName}`
	marker:SetAttribute("Kind", "Treasure")
	marker:SetAttribute("Position", position)
	marker:SetAttribute("Dug", false)
	marker.Parent = folder
	return marker
end

-- Tanda tujuan bersama satu kru; nil = hapus.
function MapMarkerService:SetCrewMark(position: Vector3?)
	if crewMark then
		crewMark:Destroy()
		crewMark = nil
	end
	if position then
		local marker = Instance.new("Configuration")
		marker.Name = "Mark"
		marker:SetAttribute("Kind", "Mark")
		marker:SetAttribute("Position", position)
		marker.Parent = folder
		crewMark = marker
	end
end

return MapMarkerService
