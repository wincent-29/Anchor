--!strict
-- Data yang dibaca semua tampilan Play Menu: daftar kru dari server, pilihan host sebelum membuat kru, dan
-- halaman yang sedang dibuka. Tidak ada aturan main di sini; semua divalidasi CrewService.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local StatsSummary = require(ReplicatedStorage.Shared.Utils.StatsSummary)
local Types = require(ReplicatedStorage.Shared.Types)

local CrewConfig = Config.Crew
local localPlayer = Players.LocalPlayer

-- Ship Crew AI (vault Design/Entities_and_AI). Sistemnya belum ada, jadi daftar ini kosong; saat inventory AI
-- dibuat, isi `State.AiCrew` dan tampilan slot + Quick Stats langsung memakainya.
export type AiInfo = {
	Id: string,
	Name: string,
	Role: string,
	RoleText: string,
	BaseStat: string,
	Placement: string,
}

export type Side = {
	Page: "Crews" | "Stats" | "Fill",
	UserId: number?,
	AiId: string?,
	Tab: ("Invite" | "Ai")?,
}

local State = {
	Crews = {} :: { Types.CrewInfo },
	Profile = nil :: Types.PlayerProfile?,
	AiCrew = {} :: { AiInfo },
	Draft = {
		Mode = CrewConfig.DefaultMode :: string,
		Visibility = CrewConfig.DefaultVisibility :: string,
		MaxPlayers = CrewConfig.DefaultMaxPlayers :: number,
	},
	Side = { Page = "Crews" } :: Side,
	Tab = "Voyage", -- tab HP: Voyage | Crew | Crews
	Compact = false,
}

function State.mine(): Types.CrewInfo?
	for _, crew in State.Crews do
		for _, member in crew.Members do
			if member.UserId == localPlayer.UserId then
				return crew
			end
		end
	end
	return nil
end

function State.isHost(): boolean
	local mine = State.mine()
	return mine ~= nil and mine.HostUserId == localPlayer.UserId
end

-- Pengaturan bisa diubah sebelum punya kru, atau oleh host.
function State.canEdit(): boolean
	return State.mine() == nil or State.isHost()
end

-- Pengaturan yang tampil: milik kru bila sudah punya, selain itu pilihan sementara.
function State.settings(): { Mode: string, Visibility: string, MaxPlayers: number }
	return (State.mine() or State.Draft) :: any
end

function State.isModeLocked(mode: string): boolean
	local info = (Config.Modes.Modes :: any)[mode]
	return info.RequiresLateGame == true and not (State.Profile ~= nil and State.Profile.UnlockedLateGame)
end

-- Diri sendiri sebagai anggota (dipakai sebelum punya kru, dan agar statistik sendiri selalu terbaru).
local function selfInfo(): Types.CrewMemberInfo
	local profile = State.Profile
	return {
		UserId = localPlayer.UserId,
		Name = localPlayer.DisplayName,
		Class = if profile then profile.Classes.Equipped else Config.Classes.DefaultClass,
		Stats = if profile then StatsSummary.of(profile.Stats) else nil,
	}
end

-- Kapten selalu di slot pertama; yang lain mengikuti urutan masuk.
function State.members(): { Types.CrewMemberInfo }
	local mine = State.mine()
	if not mine then
		return { selfInfo() }
	end
	local list = {}
	for _, member in mine.Members do
		local info = if member.UserId == localPlayer.UserId then selfInfo() else member
		if member.UserId == mine.HostUserId then
			table.insert(list, 1, info)
		else
			table.insert(list, info)
		end
	end
	return list
end

function State.hasRequest(userId: number?): boolean
	local mine = State.mine()
	for _, requester in if mine then mine.PendingRequests else {} do
		if requester.UserId == userId then
			return true
		end
	end
	return false
end

function State.findMember(userId: number?): Types.CrewMemberInfo?
	for _, member in State.members() do
		if member.UserId == userId then
			return member
		end
	end
	return nil
end

function State.findAi(id: string?): AiInfo?
	for _, ai in State.AiCrew do
		if ai.Id == id then
			return ai
		end
	end
	return nil
end

function State.ownedClasses(): { string }
	local owned = {}
	for _, classId in Config.Classes.Order do
		if State.Profile and State.Profile.Classes.Owned[classId] then
			table.insert(owned, classId)
		end
	end
	return if #owned > 0 then owned else { Config.Classes.DefaultClass }
end

-- Pemain Lobby yang belum berada di kru mana pun.
function State.invitable(): { Player }
	local inCrew: { [number]: boolean } = { [localPlayer.UserId] = true }
	for _, crew in State.Crews do
		for _, member in crew.Members do
			inCrew[member.UserId] = true
		end
	end
	local list = {}
	for _, player in Players:GetPlayers() do
		if not inCrew[player.UserId] then
			table.insert(list, player)
		end
	end
	return list
end

return State
