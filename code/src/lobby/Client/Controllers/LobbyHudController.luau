--!strict
-- Penyambung HUD Lobby v2 (Design Backlog LB-10..LB-14). TAMPILAN TIDAK DIBANGUN DI SINI: HUD adalah objek
-- nyata di StarterGui (diimpor dari Figma, diatur langsung di Studio, tersimpan di file place). Kode ini hanya
-- mencari elemen berdasarkan NAMA lalu memasang klik, animasi (Shared/Ui/HudMotion), dan data.
-- Kontrak nama (jangan diganti tanpa mengubah kode):
--   ScreenGui "LobbyHud"
--     Frame "TopLeftMenu" > ImageButton "LogbookButton"
--     Frame "LeftMenu" > ImageButton "ShopButton", "ClassesButton", "InventoryButton"
--       (tiap tombol punya ImageLabel "NotificationDot")
--     Frame "RightMenu" > ImageButton "QuestTracker"; Frame "InviteGroup" > ImageButton "InviteButton",
--       Frame "InviteBenefit" > TextLabel "InviteBenefitLabel"
--     Frame "LogbookMenu" > ImageButton "CloseButton"; Frame "StaggerList" > ImageButton per baris
--       (ProfileRow, CodesRow, SettingsRow, UpdatesRow, HelpRow; teks di TextLabel "Content")
--     Frame "BottomBar" > ImageButton "PlayButton" (disambung oleh PlayMenuController)
--   ScreenGui "LobbyModals" > CanvasGroup "InfoModal" > TextLabel "Title", "Body"; ImageButton "CloseButton",
--     "OkButton"

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SocialService = game:GetService("SocialService")

local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)

local localPlayer = Players.LocalPlayer

local LobbyHudController = {}

local logbookMenu: GuiObject
local infoModal: GuiObject
local infoTitle: TextLabel
local infoBody: TextLabel
local badges: { [string]: GuiObject } = {}
-- Aksi tombol menu yang didaftarkan controller lain (mis. ShopController). Tanpa aksi = info "segera hadir".
local menuActions: { [string]: () -> () } = {}

local function find(parent: Instance, name: string): any
	return parent:WaitForChild(name)
end

-- ===== Modal info (placeholder fitur yang belum ada) =====

-- Tampilkan modal info (dipakai controller lain untuk fitur yang belum dibangun).
-- `stack` = tampil di atas layar lain yang sedang terbuka (mis. Shop) tanpa menutupnya.
function LobbyHudController.showInfo(title: string, body: string, stack: boolean?)
	if not infoModal then
		return
	end
	HudMotion.hidePopover(logbookMenu)
	infoTitle.Text = title
	infoBody.Text = body
	HudMotion.openModal(infoModal, stack)
end

-- Daftarkan aksi tombol menu (nama tombol di MENU_BUTTONS, mis. "ShopButton"). Boleh dipanggil saat Init.
function LobbyHudController.setMenuAction(buttonName: string, action: () -> ())
	menuActions[buttonName] = action
end

local function comingSoon(title: string): () -> ()
	return function()
		LobbyHudController.showInfo(title, "This part of the ship is still being built. Check back soon, sailor!")
	end
end

function LobbyHudController.setBadge(buttonName: string, visible: boolean)
	local dot = badges[buttonName]
	if dot then
		dot.Visible = visible
	end
end

local function promptInvite()
	local ok, canSend = pcall(function()
		return SocialService:CanSendGameInviteAsync(localPlayer)
	end)
	if ok and canSend then
		pcall(function()
			SocialService:PromptGameInvite(localPlayer)
		end)
	else
		LobbyHudController.showInfo("Invite Friends", "Invites are not available right now. Try again later.")
	end
end

-- ===== Wiring =====

local MENU_BUTTONS = {
	{ "TopLeftMenu", "LogbookButton", "Logbook" },
	{ "LeftMenu", "ShopButton", "Shop" },
	{ "LeftMenu", "ClassesButton", "Classes" },
	{ "LeftMenu", "InventoryButton", "Inventory" },
}

local function wireModals(playerGui: Instance)
	local gui = find(playerGui, "LobbyModals")
	infoModal = find(gui, "InfoModal")
	infoTitle = find(infoModal, "Title")
	infoBody = find(infoModal, "Body")
	for _, name in { "CloseButton", "OkButton" } do
		local button = find(infoModal, name)
		button.Activated:Connect(function()
			HudMotion.closeModal(infoModal)
		end)
		HudMotion.bindButton(button)
	end
end

local function wireHud(playerGui: Instance)
	local hud = find(playerGui, "LobbyHud")

	-- Kontainer tepi: skala otomatis + ikut 4-Way HUD Retraction.
	for name, edge in { TopLeftMenu = "Top", LeftMenu = "Left", RightMenu = "Right" } :: { [string]: HudMotion.Edge } do
		local frame = find(hud, name)
		HudMotion.autoScale(frame)
		HudMotion.register(frame, edge)
	end

	-- Logbook (popover).
	logbookMenu = find(hud, "LogbookMenu")
	HudMotion.autoScale(logbookMenu)
	local close = find(logbookMenu, "CloseButton")
	close.Activated:Connect(function()
		HudMotion.hidePopover(logbookMenu)
	end)
	HudMotion.bindButton(close)
	for _, row in find(logbookMenu, "StaggerList"):GetChildren() do
		if row:IsA("GuiButton") then
			local content = row:FindFirstChild("Content") :: TextLabel?
			row.Activated:Connect(comingSoon(if content then content.Text else row.Name))
			HudMotion.bindButton(row)
		end
	end

	-- Tombol medallion.
	for _, entry in MENU_BUTTONS do
		local button = find(find(hud, entry[1]), entry[2])
		badges[entry[2]] = find(button, "NotificationDot")
		HudMotion.bindButton(button, entry[3])
		if entry[2] == "LogbookButton" then
			button.Activated:Connect(function()
				HudMotion.togglePopover(logbookMenu)
			end)
		else
			local fallback = comingSoon(entry[3])
			button.Activated:Connect(function()
				local action = menuActions[entry[2]]
				if action then
					action()
				else
					fallback()
				end
			end)
		end
	end

	-- Kanan: Quest Tracker + Invite.
	local right = find(hud, "RightMenu")
	local tracker = find(right, "QuestTracker")
	tracker.Activated:Connect(comingSoon("Quests"))
	HudMotion.bindButton(tracker, "Open quests")
	local inviteParent = right:FindFirstChild("InviteGroup") or right
	local invite = find(inviteParent, "InviteButton")
	invite.Activated:Connect(promptInvite)
	HudMotion.bindButton(invite)
end

function LobbyHudController:Start()
	local playerGui = localPlayer:WaitForChild("PlayerGui")
	wireModals(playerGui)
	wireHud(playerGui)
	-- Contoh badge agar segel notifikasi terlihat (nanti diisi data quest/shop).
	LobbyHudController.setBadge("LogbookButton", true)
end

return LobbyHudController
