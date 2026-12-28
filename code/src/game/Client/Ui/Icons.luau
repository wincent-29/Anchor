--!strict
-- Gambar ikon per jenis resource, tool, dan peran kru: siluet putih, warnanya dari ImageColor3 objeknya (builders/GameHud).
-- Sumber: assets/ui/renders/render_hud_icons.py -> glyphs.py; ID juga dicatat di vault Asset_Pipeline.

local ContentProvider = game:GetService("ContentProvider")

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
	Shovel = asset("71272263426583"),
	Flintlock = asset("117784685731848"),
	Cutlass = asset("72060097193872"),
	Blunderbuss = asset("114497397987767"),
	BoardingAxe = asset("92259234979216"),
	BoardingPike = asset("98666640943531"),
	CaptainsGreatsword = asset("134875730989606"),
	DualDagger = asset("75512007757475"),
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

local Icons = {}

-- Jenis yang belum punya gambar = kosong (tidak error).
function Icons.image(kind: string?): string
	return if kind then IMAGES[kind] or "" else ""
end

-- Muat semua gambar di awal supaya ikon tidak kosong saat pertama kali muncul.
function Icons.preload()
	local images: { Instance } = {}
	for _, id in IMAGES do
		local image = Instance.new("ImageLabel")
		image.Image = id
		table.insert(images, image)
	end
	ContentProvider:PreloadAsync(images)
end

return Icons
