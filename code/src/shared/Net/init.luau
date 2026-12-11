--!strict
-- Akses Remote berbasis kontrak di Net/Definitions.
-- Server: panggil Net.initServer(placeName) SEKALI saat bootstrap untuk membuat semua remote.
-- Klien & server: ambil remote lewat Net.event(name) / Net.func(name). Nama yang tidak terdaftar = error.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Definitions = require(script.Definitions)

local FOLDER_NAME = "Remotes"
local CLIENT_WAIT_TIMEOUT = 30

local Net = {}

local function getDefinition(name: string): Definitions.Definition
	local definition = Definitions[name]
	assert(definition, `[Net] Remote "{name}" tidak terdaftar di Net/Definitions`)
	return definition
end

local function getRemote(name: string): Instance
	local folder: Instance?
	if RunService:IsServer() then
		folder = ReplicatedStorage:FindFirstChild(FOLDER_NAME)
		assert(folder, "[Net] Net.initServer() belum dipanggil")
	else
		folder = ReplicatedStorage:WaitForChild(FOLDER_NAME, CLIENT_WAIT_TIMEOUT)
		assert(folder, "[Net] Folder Remotes tidak ditemukan (server belum init?)")
	end

	local remote = if RunService:IsServer()
		then (folder :: Instance):FindFirstChild(name)
		else (folder :: Instance):WaitForChild(name, CLIENT_WAIT_TIMEOUT)
	assert(remote, `[Net] Remote "{name}" tidak dibuat di Place ini`)
	return remote :: Instance
end

function Net.initServer(placeName: Definitions.PlaceName)
	assert(RunService:IsServer(), "[Net] initServer hanya boleh dipanggil di server")
	assert(not ReplicatedStorage:FindFirstChild(FOLDER_NAME), "[Net] initServer dipanggil dua kali")

	local folder = Instance.new("Folder")
	folder.Name = FOLDER_NAME

	for name, definition in Definitions do
		if table.find(definition.Places, placeName) then
			local className = if definition.Kind == "Event"
				then "RemoteEvent"
				elseif definition.Kind == "UnreliableEvent" then "UnreliableRemoteEvent"
				else "RemoteFunction"
			local remote = Instance.new(className)
			remote.Name = name
			remote.Parent = folder
		end
	end

	folder.Parent = ReplicatedStorage
end

function Net.event(name: string): RemoteEvent
	local definition = getDefinition(name)
	assert(definition.Kind == "Event", `[Net] "{name}" bukan Event`)
	return getRemote(name) :: RemoteEvent
end

function Net.unreliableEvent(name: string): UnreliableRemoteEvent
	local definition = getDefinition(name)
	assert(definition.Kind == "UnreliableEvent", `[Net] "{name}" bukan UnreliableEvent`)
	return getRemote(name) :: UnreliableRemoteEvent
end

function Net.func(name: string): RemoteFunction
	local definition = getDefinition(name)
	assert(definition.Kind == "Function", `[Net] "{name}" bukan Function`)
	return getRemote(name) :: RemoteFunction
end

return Net
