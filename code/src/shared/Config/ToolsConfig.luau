--!strict
-- Tools di Hotbar (vault Design/Systems_and_UX bagian 1, Content_Lists/Ship_Components_and_Tools bagian 6).
-- Model final: ServerStorage.Assets.Tools.<ToolId>; bila belum ada dipakai greybox dari Server/World/ToolFactory.

export type ToolInfo = {
	DisplayName: string,
	ShortName: string, -- teks di slot Hotbar
	Kind: string, -- menentukan aksi saat dipakai ("Shovel" = menggali tanda X)
	Tier: number,
	UseCooldown: number, -- detik antar pemakaian
	DigPower: number?, -- khusus Shovel: kemajuan per galian
}

return {
	HotbarSlots = 4,

	-- Tool yang tergeletak di pulau (jumlah & peluang jenisnya: IslandContentConfig).
	Pickup = { HoldDuration = 0.35, ActivationDistance = 8 },

	-- Dimiliki semua pemain sejak masuk & tidak hilang saat mati.
	StarterTools = { "ShovelT1" },

	Tools = {
		ShovelT1 = {
			DisplayName = "Old Shovel",
			ShortName = "Shovel",
			Kind = "Shovel",
			Tier = 1,
			UseCooldown = 0.6,
			DigPower = 1,
		},
		ShovelT2 = {
			DisplayName = "Iron Shovel",
			ShortName = "Shovel II",
			Kind = "Shovel",
			Tier = 2,
			UseCooldown = 0.6,
			DigPower = 2,
		},
	} :: { [string]: ToolInfo },
}
