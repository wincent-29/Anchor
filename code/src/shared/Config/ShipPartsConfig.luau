--!strict
-- Set komponen kapal (vault Content_Lists/Ship_Components_and_Tools 5.1). Satu set = Sail + Cannon + Helm + Figurehead,
-- boleh dicampur. Baru tampilan: bonus stat belum ada.
-- Model: ServerStorage.Assets.ShipComponents.<Id> (dirakit assets/generators/ShipSet.luau).
-- Livery = cat & ornamen lambung, tampilan saja; terbuka setelah semua komponen lain di set itu dimiliki (kode koleksi belum
-- ada). Tiap Livery wajib punya model untuk SEMUA kapal di ShipsConfig.Stats (vault Ship_and_Fortress 1.4).
-- Slot tanpa isi = bawaan kapalnya (layar & kemudi di cetakan kapal, tanpa Figurehead, CannonId di ShipsConfig).

export type Parts = { Sail: string?, Cannon: string?, Helm: string?, Figurehead: string?, Livery: string? }
export type Set = { DisplayName: string, Parts: Parts }

return {
	SetOrder = {
		"Starter",
		"Ironbound",
		"NavalBrass",
		"Gilded",
		"Marlin",
		"Ironshell",
		"Ramhorn",
		"Reefshark",
		"SeaEagle",
		"Lionheart",
		"LanternMaiden",
		"EmberBull",
	},

	Sets = {
		Starter = { DisplayName = "Starter Set", Parts = {} },
		Ironbound = {
			DisplayName = "Ironbound (B1)",
			Parts = {
				Sail = "ReinforcedSail",
				Cannon = "IronboundCannon",
				Helm = "IronboundHelm",
				Livery = "IronboundLivery",
			},
		},
		NavalBrass = {
			DisplayName = "Naval Brass (B2)",
			Parts = {
				Sail = "NavalSail",
				Cannon = "NavalBrassCannon",
				Helm = "NavalBrassHelm",
				Livery = "NavalBrassLivery",
			},
		},
		Gilded = {
			DisplayName = "Gilded (B3)",
			Parts = {
				Sail = "GildedSail",
				Cannon = "GildedCannon",
				Helm = "GildedHelm",
				Livery = "GildedLivery",
			},
		},
		Marlin = {
			DisplayName = "Marlin Set",
			Parts = {
				Sail = "MarlinSail",
				Cannon = "MarlinCannon",
				Helm = "MarlinWheel",
				Figurehead = "MarlinFigurehead",
				Livery = "MarlinLivery",
			},
		},
		Ironshell = {
			DisplayName = "Ironshell Set",
			Parts = {
				Sail = "IronshellSail",
				Cannon = "IronshellCannon",
				Helm = "IronshellWheel",
				Figurehead = "IronshellFigurehead",
				Livery = "IronshellLivery",
			},
		},
		Ramhorn = {
			DisplayName = "Ramhorn Set",
			Parts = {
				Sail = "RamhornSail",
				Cannon = "RamhornCannon",
				Helm = "RamhornWheel",
				Figurehead = "RamhornFigurehead",
				Livery = "RamhornLivery",
			},
		},
		Reefshark = {
			DisplayName = "Reefshark Set",
			Parts = {
				Sail = "ReefsharkSail",
				Cannon = "ReefsharkCannon",
				Helm = "ReefsharkWheel",
				Figurehead = "ReefsharkFigurehead",
				Livery = "ReefsharkLivery",
			},
		},
		SeaEagle = {
			DisplayName = "Sea Eagle Set",
			Parts = {
				Sail = "SeaEagleSail",
				Cannon = "SeaEagleCannon",
				Helm = "SeaEagleWheel",
				Figurehead = "SeaEagleFigurehead",
				Livery = "SeaEagleLivery",
			},
		},
		Lionheart = {
			DisplayName = "Lionheart Set",
			Parts = {
				Sail = "LionheartSail",
				Cannon = "LionheartCannon",
				Helm = "LionheartWheel",
				Figurehead = "LionheartFigurehead",
				Livery = "LionheartLivery",
			},
		},
		LanternMaiden = {
			DisplayName = "Lantern Maiden Set",
			Parts = {
				Sail = "LanternMaidenSail",
				Cannon = "LanternMaidenCannon",
				Helm = "LanternMaidenWheel",
				Figurehead = "LanternMaidenFigurehead",
				Livery = "LanternMaidenLivery",
			},
		},
		EmberBull = {
			DisplayName = "Ember Bull Set",
			Parts = {
				Sail = "EmberBullSail",
				Cannon = "EmberBullCannon",
				Helm = "EmberBullWheel",
				Figurehead = "EmberBullFigurehead",
				Livery = "EmberBullLivery",
			},
		},
	} :: { [string]: Set },
}
