--!strict
-- Bar di tengah atas: jumlah kru, Gold, dan keadaan kapal, plus peringatan di bawahnya. Tiap controller mengisi bagiannya.
-- Kontrak UI: ScreenGui "TopBar" > Frame "Bar" > TextLabel "Crew", "Gold", "Ship"; TextLabel "Warning".

local Hud = require(script.Parent.Hud)

export type Part = "Crew" | "Gold" | "Ship"

local TopBar = {}

local function setLabel(path: string, text: string)
	local label = Hud.find(Hud.screen("TopBar"), path) :: TextLabel
	if label.Text ~= text then
		label.Text = text
	end
end

function TopBar.set(part: Part, text: string)
	setLabel(`Bar.{part}`, text)
end

function TopBar.setWarning(text: string)
	setLabel("Warning", text)
end

return TopBar
