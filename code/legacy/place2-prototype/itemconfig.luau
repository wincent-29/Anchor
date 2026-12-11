-- ARSIP (ReplicatedStorage.itemconfig, Place 2 prototipe). Referensi saja, jangan di-require.
local ItemConfig = {}

-- 1. Klasifikasi Tipe Item
ItemConfig.ItemTypes = {
	-- Raw Materials (Masuk ke Bag, tidak di-equip ke tangan)
	Wood = "Material",
	Food = "Material",
	Cannonball = "Material",
	FlintlockAmmo = "Material",

	-- Tools (Masuk ke Hotbar, dipegang di tangan)
	Flintlock = "Tool",
	Compass = "Tool",
	Map = "Tool",
	QuestKey = "Tool",
}

-- 2. Batas Maksimal Stack Bawaan di Backpack Player
ItemConfig.PlayerMaxStacks = {
	Wood = 10,
	Food = 5,
	Cannonball = 6,
	FlintlockAmmo = 15,
}

-- 3. Batas Maksimal Stack di dalam Container (Barrel / Box)
ItemConfig.BarrelMaxStacks = {
	Wood = 100,
	Food = 100,
	Cannonball = 100,
	FlintlockAmmo = 100,
}

-- 4. Bonus Kapasitas Berdasarkan Role (sekarang: Class)
ItemConfig.RoleBonuses = {
	Repairman = {
		Wood = 5, -- Total Wood jadi: 5 + 10 = 15
	},
	Gunner = {
		Cannonball = 6, -- Total Cannonball jadi: 12 + 12 = 24
		FlintlockAmmo = 20,
	},
	Cook = {
		Food = 15, -- Total Food jadi: 10 + 15 = 25
	},
	Default = {},
}

return ItemConfig
