--!strict
-- Penyambung HUD mata uang (Design Backlog LB-05 & LB-06). Tampilan adalah objek nyata di StarterGui;
-- kode hanya mengisi angka dari server (ProfileChanged) dengan pemisah ribuan dan memasang animasi.
-- Kontrak nama: ScreenGui "CurrencyHud" > Frame "Container" > Frame "Items" >
--   Frame "PearlCard" > TextLabel "PearlLabel"
--   Frame "BlackPearlCard" > TextLabel "BlackPearlLabel", ImageButton "BuyButton"

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)
local Net = require(ReplicatedStorage.Shared.Net)
local Types = require(ReplicatedStorage.Shared.Types)

local LobbyHudController = require(script.Parent.LobbyHudController)

local CurrencyHudController = {}

local TEXT = {
	ShopTitle = "Black Pearls",
	ShopBody = "The Black Pearl shop opens soon.",
	PearlTooltip = "Pearls",
	BlackPearlTooltip = "Black Pearls",
	BuyTooltip = "Get Black Pearls",
}

local labels: { [Types.CurrencyName]: TextLabel } = {}
local badges: { [Types.CurrencyName]: GuiObject } = {}
local lastProfile: Types.PlayerProfile? = nil

local function formatAmount(amount: number): string
	local rounded = math.floor(amount + 0.5)
	local sign = if rounded < 0 then "-" else ""
	local digits = tostring(math.abs(rounded))
	local formatted = digits:reverse():gsub("(%d%d%d)", "%1,"):reverse():gsub("^,", "")
	return sign .. formatted
end

local function render(profile: Types.PlayerProfile)
	local previous = lastProfile
	lastProfile = profile
	for currency, label in labels do
		local amount = profile.Currencies[currency] or 0
		local before = if previous then previous.Currencies[currency] or 0 else amount
		-- Bertambah: hitung naik + pop pada angka & badge ikon (umpan balik hadiah). Berkurang/sama:
		-- langsung (countTo juga membatalkan hitungan yang masih berjalan).
		local increased = amount > before
		HudMotion.countTo(label, if increased then before else amount, amount, formatAmount)
		if increased then
			HudMotion.pop(label)
			local badge = badges[currency]
			if badge then
				HudMotion.pop(badge)
			end
		end
	end
end

function CurrencyHudController:Start()
	-- Sambung event dulu agar profil yang datang sebelum GUI siap tidak hilang.
	Net.event("ProfileChanged").OnClientEvent:Connect(render)

	local gui = Players.LocalPlayer:WaitForChild("PlayerGui"):WaitForChild("CurrencyHud")
	local container = gui:WaitForChild("Container") :: GuiObject
	local items = container:WaitForChild("Items")
	local pearlCard = items:WaitForChild("PearlCard") :: GuiObject
	local blackPearlCard = items:WaitForChild("BlackPearlCard") :: GuiObject

	labels.Pearl = pearlCard:WaitForChild("PearlLabel") :: TextLabel
	labels.BlackPearl = blackPearlCard:WaitForChild("BlackPearlLabel") :: TextLabel

	local pearlBadge = pearlCard:FindFirstChild("Badge")
	if pearlBadge and pearlBadge:IsA("GuiObject") then
		badges.Pearl = pearlBadge
	end
	local blackPearlBadge = blackPearlCard:FindFirstChild("Badge")
	if blackPearlBadge and blackPearlBadge:IsA("GuiObject") then
		badges.BlackPearl = blackPearlBadge
	end

	HudMotion.bindHover(pearlCard, TEXT.PearlTooltip)
	HudMotion.bindHover(blackPearlCard, TEXT.BlackPearlTooltip)

	-- Beli Black Pearl (Robux) — toko belum ada, tampilkan info.
	local buy = blackPearlCard:WaitForChild("BuyButton") :: GuiButton
	buy.Activated:Connect(function()
		LobbyHudController.showInfo(TEXT.ShopTitle, TEXT.ShopBody)
	end)
	HudMotion.bindButton(buy, TEXT.BuyTooltip)

	HudMotion.autoScale(container)
	HudMotion.register(container, "Top")
	if lastProfile then
		render(lastProfile)
	end
end

return CurrencyHudController
