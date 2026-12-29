--!strict
-- Gambar ikon per jenis resource, tool, dan peran kru. Tool = render model 3D berwarna (assets/ui/renders/tool_icons.py);
-- sisanya siluet putih yang diwarnai ImageColor3 objeknya (render_hud_icons.py -> glyphs.py).
-- ID juga dicatat di vault Asset_Pipeline.

local ContentProvider = game:GetService("ContentProvider")
local StarterGui = game:GetService("StarterGui")

local function asset(id: string): string
	return `rbxassetid://{id}`
end

local IMAGES: { [string]: string } = {
	-- Resource
	Wood = asset("99017801338005"),
	Food = asset("101653651176269"),
	Cannonball = asset("79400461345609"),
	Bullet = asset("133661093777587"),
	-- Tool (Kind di ToolsConfig)
	Shovel = asset("97970239644419"),
	Flintlock = asset("116410174267467"),
	Cutlass = asset("129966655918172"),
	Blunderbuss = asset("117242366218039"),
	BoardingAxe = asset("134407584863611"),
	BoardingPike = asset("136149926119939"),
	CaptainsGreatsword = asset("78662056030399"),
	DualDagger = asset("100514554844472"),
	-- Peran kru AI (AICrewConfig.Roles)
	Deckhand = asset("86216989212304"),
	Boarder = asset("72060097193872"),
	Cannoneer = asset("104479707298012"),
	Repair = asset("75321370143035"),
	-- Peta (assets/ui/renders/chart_icons.py)
	ChartShip = asset("138297955864271"),
	ChartTreasure = asset("138545489177529"),
	ChartMark = asset("100415074885546"),
	ChartBeacon = asset("116974287360555"),
	ChartBeaconLit = asset("136666208973529"),
	ChartPlayer = asset("99790361110275"),
	ChartSea = asset("111287743956716"),
	ChartFog = asset("127358828242644"),
}

-- Pendar putih mengikuti bentuk tool, diwarnai sesuai tier (assets/ui/renders/frame_kit.py).
local AURAS: { [string]: string } = {
	Shovel = asset("97819896693839"),
	Flintlock = asset("107578320936944"),
	Cutlass = asset("119448545542182"),
	Blunderbuss = asset("70805866188512"),
	BoardingAxe = asset("77953165177366"),
	BoardingPike = asset("130034314368521"),
	CaptainsGreatsword = asset("101640964676460"),
	DualDagger = asset("74192832939738"),
}

local Icons = {}

-- Jenis yang belum punya gambar = kosong (tidak error).
function Icons.image(kind: string?): string
	return if kind then IMAGES[kind] or "" else ""
end

function Icons.aura(kind: string?): string
	return if kind then AURAS[kind] or "" else ""
end

-- Muat semua gambar di awal supaya ikon & latar panel tidak kosong saat pertama kali muncul.
function Icons.preload()
	local images: { Instance } = { StarterGui }
	for _, list in { IMAGES, AURAS } do
		for _, id in list do
			local image = Instance.new("ImageLabel")
			image.Image = id
			table.insert(images, image)
		end
	end
	ContentProvider:PreloadAsync(images)
end

return Icons
