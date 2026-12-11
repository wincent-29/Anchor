--!strict
-- Ekonomi: mata uang, batas saldo, dan harga Robux.

return {
	Currencies = {
		Pearl = { StartingAmount = 0 },
		BlackPearl = { StartingAmount = 0 },
	},
	-- Batas atas saldo apa pun (anti overflow / nilai tak wajar); jauh di bawah 2^53 (batas integer presisi double).
	MaxCurrencyBalance = 1e12,
	InstantReviveRobux = 10,
}
