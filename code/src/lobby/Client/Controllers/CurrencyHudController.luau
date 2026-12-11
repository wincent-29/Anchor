--!strict
-- Penyambung HUD mata uang (Design Backlog LB-05). Tampilan adalah objek di StarterGui (diatur di Studio);
-- kode hanya mengisi angka dari server (ProfileChanged) dan memasang animasi.
-- Kontrak nama: ScreenGui "CurrencyHud" > Frame "Container" > Frame "Items" > TextLabel "PearlLabel" &
-- "BlackPearlLabel", ImageButton "BuyButton".

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Net = require(ReplicatedStorage.Shared.Net)
local Types = require(ReplicatedStorage.Shared.Types)

local LobbyHudController = require(script.Parent.LobbyHudController)

local CurrencyHudController = {}

local labels: { [Types.CurrencyName]: TextLabel } = {}
local lastProfile: Types.PlayerProfile? = nil

local FORMATS: { [Types.CurrencyName]: (number) -> string } = {
	Pearl = function(amount)
		return `⚪ {amount}`
	end,
	BlackPearl = function(amount)
		return `⚫ {amount}`
	end,
}

local function render(profile: Types.PlayerProfile)
	local previous = lastProfile
	lastProfile = profile
	for currency, label in labels do
		local amount = profile.Currencies[currency] or 0
		local before = if previous then previous.Currencies[currency] or 0 else amount
		-- Bertambah: hitung naik + pop (umpan balik hadiah). Berkurang/sama: langsung (countTo juga
		-- membatalkan hitungan yang masih berjalan).
		local increased = amount > before
		HudMotion.countTo(label, if increased then before else amount, amount, FORMATS[currency])
		if increased then
			HudMotion.pop(label)
		end
	end
end

function CurrencyHudController:Start()
	-- Sambung event dulu agar profil yang datang sebelum GUI siap tidak hilang.
	Net.event("ProfileChanged").OnClientEvent:Connect(render)

	local gui = Players.LocalPlayer:WaitForChild("PlayerGui"):WaitForChild("CurrencyHud")
	local container = gui:WaitForChild("Container") :: GuiObject
	local items = container:WaitForChild("Items")
	labels.Pearl = items:WaitForChild("PearlLabel") :: TextLabel
	labels.BlackPearl = items:WaitForChild("BlackPearlLabel") :: TextLabel

	-- Beli Black Pearl (Robux) — toko belum ada, tampilkan info.
	local buy = items:WaitForChild("BuyButton") :: GuiButton
	buy.Activated:Connect(function()
		LobbyHudController.showInfo("Black Pearls", "The Black Pearl shop opens soon.")
	end)
	HudMotion.bindButton(buy, "Get Black Pearls")

	HudMotion.autoScale(container)
	HudMotion.register(container, "Top")
	if lastProfile then
		render(lastProfile)
	end
end

return CurrencyHudController
