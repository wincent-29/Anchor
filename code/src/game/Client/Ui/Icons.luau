--!strict
-- Gambar ikon per jenis resource, tool, dan peran kru (sumber: assets/ui/hud, ID di vault Asset_Pipeline).

local ContentProvider = game:GetService("ContentProvider")

local function asset(id: string): string
	return `rbxassetid://{id}`
end

local IMAGES: { [string]: string } = {
	-- Resource
	Wood = asset("98451669660824"),
	Food = asset("89667612808383"),
	Cannonball = asset("135078445126792"),
	Bullet = asset("94899538491866"),
	-- Tool (Kind di ToolsConfig)
	Shovel = asset("95128223560362"),
	Flintlock = asset("75981749977002"),
	Cutlass = asset("140206726859158"),
	Blunderbuss = asset("74035769490344"),
	BoardingAxe = asset("104431362504807"),
	BoardingPike = asset("102651854038151"),
	CaptainsGreatsword = asset("134946439844075"),
	DualDagger = asset("122976632868350"),
	-- Peran kru AI (AICrewConfig.Roles)
	Deckhand = asset("77365848103703"),
	Boarder = asset("140206726859158"),
	Cannoneer = asset("129269340468515"),
	Repair = asset("130239775872696"),
	-- Peta
	ShipArrow = asset("133105088020419"),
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
