--!strict
-- Panel simulasi balancing (hanya hidup di Roblox Studio). Nilai awal & batas input; tidak memengaruhi game.
-- Angka game yang dicoba di panel dibaca dari Config aslinya masing-masing.

export type Limits = { Default: number, Min: number, Max: number }

return {
	Seed = 1000, -- tetap, supaya hasil hanya berubah karena angkanya diubah
	YieldEvery = 10, -- jeda tiap sekian peta supaya server tidak tersendat
	RerunDelay = 0.3, -- detik setelah angka diubah sebelum dihitung ulang
	LowPercentile = 0.1, -- rentang hasil: 80% peta berada di antara Low dan High
	HighPercentile = 0.9,

	Inputs = {
		Maps = { Default = 200, Min = 20, Max = 1000 },
		Layer = { Default = 2, Min = 2, Max = 4 },
		Players = { Default = 4, Min = 1, Max = 8 },
		TreasureGold = { Default = 300, Min = 0, Max = 10000 },
		Supplies = { Default = 10, Min = 0, Max = 1000 },
		Cannonballs = { Default = 30, Min = 0, Max = 1000 },
		AngleDegrees = { Default = 0, Min = 0, Max = 180 },
		Speed = { Default = 30, Min = 0, Max = 100 },
		CourseSeconds = { Default = 8, Min = 0, Max = 120 },
		TurnAwaySeconds = { Default = 0, Min = 0, Max = 120 },
		Chasing = { Default = 0, Min = 0, Max = 10 },
		HealthPercent = { Default = 100, Min = 1, Max = 100 },
		EnemyDistance = { Default = 15, Min = 0, Max = 1000 },
		DownedDistance = { Default = 20, Min = 0, Max = 200 },
		DownedSeconds = { Default = 25, Min = 0, Max = 30 },
		DownedEnemyDistance = { Default = 8, Min = 0, Max = 1000 },
	} :: { [string]: Limits },
}
