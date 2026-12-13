--!strict
-- Semua teks pemain untuk Bag, Hotbar, stok kapal, map, dan peta harta (bahasa Inggris).

return {
	Panel = {
		Backpack = "Backpack",
		GiveTo = "Give to %s",
		TakeAll = "Take All",
		StoreAll = "Store All",
		GiveAll = "Give All",
	},
	TopBar = {
		Crew = "Crew %d/%d",
		Speed = "%d kn",
		SpeedChanging = "%d > %d kn",
	},
	Map = {
		Title = "Sea Chart",
		Close = "Close",
		Legend = "X  Treasure     Gold ring  Beacon lit     Arrow  You",
		Fort = "Fort",
	},
	Dig = "Dig %d/%d",
	Place = "Place",
	PlaceKey = "Place (G)",

	Feed = {
		Received = "%s gave you %d %s",
		MapFound = "%s found a treasure map! Follow the X.",
		TreasureSecured = "%s secured aboard! (%d Gold)",
		ChestFound = "%s dug up a treasure!",
	},

	-- Kode Error dari server. Kode yang tidak terdaftar (mis. Cooldown) tidak ditampilkan.
	Errors = {
		TooFar = "You're too far away.",
		Empty = "There's nothing left.",
		BagFull = "Your backpack can't hold any more of that.",
		TargetFull = "There's no room for that.",
		NothingToStore = "Your backpack is empty.",
		FullHealth = "You're already at full health.",
		HandsFull = "Your hands are full.",
		NoGround = "You can't place it here.",
	} :: { [string]: string },
}
