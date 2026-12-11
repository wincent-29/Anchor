--!strict
-- Mode permainan. Kuota pulau & Global Timer per mode masih menunggu keputusan (vault/Logs/Inbox.md).

return {
	Order = { "Easy", "Medium", "Hard", "Extreme" },
	Modes = {
		Easy = { LayerCount = 3 },
		Medium = { LayerCount = 3 },
		Hard = { LayerCount = 4, UnlocksLateGameOnWin = true },
		Extreme = { LayerCount = 4, RequiresLateGame = true },
	},
}
