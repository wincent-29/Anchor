--!strict
-- Alat uji "Full Resource" di panel DEV, BERSAMA (server & klien): semua biaya resource dan Gold gratis tanpa batas.
-- Kontrak: Player > Attribute "DevFreeResources" (bool), hanya ditulis DevService.
-- Isi Backpack & saldo Gold asli tidak berubah; yang berubah hanya jumlah yang dianggap bisa dipakai membayar.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)

local Unlimited = Config.Dev.Unlimited

local FreeResources = {}

FreeResources.Attribute = "DevFreeResources"

function FreeResources.isOn(player: Player): boolean
	return player:GetAttribute(FreeResources.Attribute) == true
end

-- Jumlah resource yang bisa dipakai membayar; `held` = isi Backpack sebenarnya.
function FreeResources.amount(player: Player, held: number): number
	return if FreeResources.isOn(player) then Unlimited.Resource else held
end

-- Gold yang bisa dibelanjakan; `balance` = saldo sebenarnya.
function FreeResources.gold(player: Player, balance: number): number
	return if FreeResources.isOn(player) then Unlimited.Gold else balance
end

-- Sama seperti `amount`, dibaca dari salinan Attribute (klien & simulasi).
function FreeResources.inBag(player: Player, resource: string): number
	return FreeResources.amount(player, (player:GetAttribute(`Bag_{resource}`) or 0) :: number)
end

-- Sama seperti `gold`, dibaca dari salinan Attribute (klien).
function FreeResources.inPurse(player: Player): number
	return FreeResources.gold(player, (player:GetAttribute("Gold") or 0) :: number)
end

return FreeResources
