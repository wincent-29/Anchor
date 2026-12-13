--!strict
-- Menunggu keputusan server (Player Attribute "DevAccess", lihat Server/DevAccess) sebelum panel alat developer dibuat.

local Players = game:GetService("Players")

local DevGate = {}

function DevGate.waitForAccess(): boolean
	local player = Players.LocalPlayer
	while player:GetAttribute("DevAccess") == nil do
		player:GetAttributeChangedSignal("DevAccess"):Wait()
	end
	return player:GetAttribute("DevAccess") == true
end

return DevGate
