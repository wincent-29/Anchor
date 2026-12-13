--!strict
-- Semua teks pemain untuk Bag, Hotbar, stok kapal, map, peta harta, dan Merchant (bahasa Inggris).

return {
	Panel = {
		Backpack = "Backpack",
		GiveTo = "Give to %s",
		TakeAll = "Take All",
		StoreAll = "Store All",
		GiveAll = "Give All",
		GiveGold = "%d Gold",
	},
	TopBar = {
		Crew = "Crew %d/%d",
		Speed = "%d kn",
		SpeedChanging = "%d > %d kn",
		Gold = "%d Gold",
	},
	Merchant = {
		Sell = "Sell Treasure",
		Buy = "Buy Supplies",
		SellOne = "Sell",
		SellAll = "Sell All",
		BuyAmount = "x%d",
		Treasure = "%s\n%d Gold",
		Carried = "%s (carried)",
		TreasureSplit = "%s\n%d Gold (%d each)",
		Title = "%s   %d Gold", -- nama merchant, Gold milik sendiri
		Good = "%s\n%d Gold  (%d left)",
		GoodSoldOut = "%s\nSold out",
		Restock = "New stock in %d:%02d",
		NoTreasure = "Your crew has no treasure yet.",
		ShipAway = "Bring your ship close or carry it here.",
	},
	Map = {
		Title = "Sea Chart",
		Close = "Close",
		Legend = "X  Treasure     Gold ring  Beacon lit     Arrow  You",
		Fort = "Fort",
	},
	Hull = {
		Hole = "Hole  Level %d",
		Repair = "Repair (%d Wood)", -- Wood cukup untuk menutup lubang sepenuhnya
		Partial = "Patch (%d of %d Wood)", -- punya sebagian: lubang mengecil
		NoWood = "Needs %d Wood",
		Leaking = "Leaks: %d",
		Recovering = "Recovering",
	},
	Cannon = {
		Use = "Use Cannon",
		NeedsAmmo = "Needs a Cannonball",
		Empty = "Out of cannonballs",
		Fire = "Fire",
		Leave = "Leave",
		Reloading = "Reloading...",
		Hint = "Aim with the mouse   Click: fire   E / Space: leave",
		TouchHint = "Tap the sea to aim",
		Ammo = "Cannonballs: %d",
		Zones = { Miss = "Missed!", Normal = "Fired!", Perfect = "Perfect!" } :: { [string]: string },
	},
	Weapon = {
		Attack = "Attack",
		Shoot = "Shoot",
		Ammo = "%d",
	},
	Enemy = {
		Gold = "%s defeated! +%d Gold each",
	},
	Dig = "Dig %d/%d",
	Place = "Place",
	ToolTier = "T%d",
	PlaceKey = "Place (G)",

	Feed = {
		Received = "%s gave you %d %s",
		MapFound = "%s found a treasure map! Follow the X.",
		MapFoundMany = "%s found a treasure map! %d X marks revealed.",
		ToolFound = "You picked up %s!",
		TreasureSecured = "%s secured aboard! (%d Gold)",
		ChestFound = "%s dug up a treasure!",
		TreasureSoldOne = "%s sold a treasure! +%d Gold for everyone",
		TreasureSold = "%s sold %d treasures! +%d Gold for everyone",
		GoodBought = "+%d %s (-%d Gold)",
		GoldReceived = "%s gave you %d Gold",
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
		NotEnoughGold = "You don't have enough Gold.",
		SoldOut = "That's sold out. Come back later.",
		ShipAway = "Bring your ship close, or carry the treasure here.",
		HolderAway = "Someone is carrying that treasure elsewhere.",
		NoTreasure = "There's no treasure to sell.",
		AlreadyOwned = "You already have one that's just as good.",
		HotbarFull = "Your hotbar is full.",
		NoGround = "You can't place it here.",
		NoCannonball = "You need a Cannonball in your backpack.",
		Busy = "Finish what you're doing first.",
		NoAmmo = "You're out of bullets.",
		NoWood = "You need Wood to repair that.",
	} :: { [string]: string },
}
