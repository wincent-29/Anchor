--!strict
-- Helper kecil untuk objek PlayMenu yang dirakit di Studio: cari nama, klon template, potret, tombol mati.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = require(ReplicatedStorage.Shared.Config)
local HudMotion = require(ReplicatedStorage.Shared.Ui.HudMotion)

local MenuConfig = Config.Ui.PlayMenu

-- Yang dipegang tiap tampilan untuk berbicara dengan controller.
export type Context = {
	Gui: ScreenGui,
	-- Kirim aksi ke server; true bila diterima. `quiet` = jangan tampilkan pesan gagal.
	Send: (action: string, payload: { [string]: any }?, quiet: boolean?) -> boolean,
	Toast: (message: string) -> (),
	Render: () -> (),
	OpenSide: (side: any) -> (),
}

local Kit = {}

local disabled: { [GuiButton]: boolean } = setmetatable({} :: any, { __mode = "k" })

function Kit.find(parent: Instance, name: string): any
	return parent:WaitForChild(name)
end

function Kit.clone(gui: ScreenGui, template: string, parent: Instance, order: number): any
	local object = Kit.find(Kit.find(gui, "Templates"), template):Clone()
	object.LayoutOrder = order
	object.Parent = parent
	return object
end

function Kit.clearRows(list: Instance)
	for _, child in list:GetChildren() do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
end

function Kit.setPortrait(image: ImageLabel, userId: number?)
	-- Pemain uji Studio memakai UserId negatif dan tidak punya foto.
	image.Image = if userId and userId > 0 then `rbxthumb://type=AvatarHeadShot&id={userId}&w=150&h=150` else ""
	image.Visible = userId ~= nil
end

-- Redupkan gambar tombol tanpa mematikan kliknya.
function Kit.setDimmed(button: GuiButton, dimmed: boolean)
	local art = button:FindFirstChild("Art")
	if art and art:IsA("ImageLabel") then
		art.ImageColor3 = if dimmed then MenuConfig.DisabledTint else Color3.new(1, 1, 1)
	end
end

function Kit.setEnabled(button: GuiButton, enabled: boolean)
	disabled[button] = if enabled then nil else true
	Kit.setDimmed(button, not enabled)
end

-- Gaya teks segmen/tab: krem bergaris saat terpilih, cokelat polos saat tidak.
function Kit.setSegment(button: any, selected: boolean)
	button.Label.TextColor3 = if selected then MenuConfig.SegmentSelected else MenuConfig.SegmentIdle
	button.Label.Outline.Enabled = selected
end

-- Klik + animasi + tooltip dalam satu langkah. Tombol mati tetap punya tooltip (menjelaskan alasannya).
function Kit.onClick(button: GuiButton, tooltip: HudMotion.Tooltip?, action: () -> ())
	HudMotion.bindButton(button, tooltip)
	button.Activated:Connect(function()
		if not disabled[button] then
			action()
		end
	end)
end

function Kit.tip(lines: { string }): string
	return HudMotion.tip(table.unpack(lines))
end

function Kit.className(classId: string?): string
	local class = (Config.Classes.Classes :: any)[classId or Config.Classes.DefaultClass]
	return if class then class.DisplayName else "?"
end

return Kit
