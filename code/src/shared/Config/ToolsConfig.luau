--!strict
-- Tools di Hotbar (vault Design/Systems_and_UX bagian 1, Content_Lists/Ship_Components_and_Tools bagian 6).
-- Model final: ServerStorage.Assets.Tools.<ToolId>; bila belum ada dipakai greybox dari Server/World/ToolFactory.

export type ToolInfo = {
	DisplayName: string,
	ShortName: string, -- teks di slot Hotbar
	Kind: string, -- menentukan model & ikon ("Shovel" juga bisa menggali tanda X)
	Tier: number,
	UseCooldown: number, -- detik antar pemakaian
	DigPower: number?, -- khusus Shovel: kemajuan per galian
	Melee: { Damage: number, Range: number }?, -- bisa memukul musuh (Shovel = alat gali sekaligus senjata)
	Ranged: RangedInfo?,
}

export type RangedInfo = {
	Damage: number,
	Range: number, -- studs
	Ammo: string, -- resource yang dipakai dari Backpack
	AmmoPerShot: number,
	PickupAmmo: number, -- amunisi bonus saat pertama diambil, supaya langsung bisa dipakai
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
			Melee = { Damage = 15, Range = 8 },
		},
		ShovelT2 = {
			DisplayName = "Iron Shovel",
			ShortName = "Shovel II",
			Kind = "Shovel",
			Tier = 2,
			UseCooldown = 0.6,
			DigPower = 2,
			Melee = { Damage = 22, Range = 8 },
		},
		FlintlockT1 = {
			DisplayName = "Flintlock",
			ShortName = "Flintlock",
			Kind = "Flintlock",
			Tier = 1,
			UseCooldown = 1.1,
			Ranged = { Damage = 35, Range = 150, Ammo = "Bullet", AmmoPerShot = 1, PickupAmmo = 8 },
		},
	} :: { [string]: ToolInfo },

	Order = { "ShovelT1", "ShovelT2", "FlintlockT1" }, -- urutan tombol di panel developer
}
