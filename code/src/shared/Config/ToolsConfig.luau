--!strict
-- Tools di Hotbar (vault Design/Systems_and_UX bagian 1, Content_Lists/Ship_Components_and_Tools bagian 6).
-- Satu entri `Weapons` = satu tool dengan 4 tier. `BaseTier` = tier saat belum di-upgrade; tiap tier di atasnya
--   menambah +1 di namanya: Cutlass (T1), Cutlass +1 (T2), ... Tool dengan BaseTier 3 mulai dari ungu dan mentok di +1.
-- ToolId = "<Weapon>T<tier>" (mis. "CutlassT2"), dibuat otomatis ke `Tools` di bawah.
-- Model final: ServerStorage.Assets.Tools.<Weapon> (satu model untuk semua tier); bila belum ada dipakai greybox
--   dari Server/World/ToolFactory.

export type MeleeInfo = { Damage: number, Range: number } -- bisa memukul musuh
export type RangedInfo = {
	Damage: number,
	Range: number, -- studs
	Ammo: string, -- resource yang dipakai dari Backpack
	AmmoPerShot: number,
	PickupAmmo: number, -- amunisi bonus saat pertama diambil, supaya langsung bisa dipakai
}
-- Isi satu tier.
export type TierInfo = {
	DigPower: number?, -- khusus Shovel: kemajuan per galian
	Melee: MeleeInfo?,
	Ranged: RangedInfo?,
}
export type Weapon = {
	DisplayName: string,
	Kind: string, -- menentukan bentuk & ikon ("Shovel" juga bisa menggali tanda X)
	BaseTier: number,
	FoundFrom: number?, -- tier terendah yang bisa ditemukan di pulau; kosong = BaseTier
	UseCooldown: number, -- detik antar pemakaian
	Skill: string?, -- Active Skill (ToolSkillsConfig), ada sejak tool didapat
	Moves: string?, -- serangan & skill berbasis data (Config.Moves.<nama>); menggantikan Skill & UseCooldown
	Tiers: { [number]: TierInfo }, -- wajib lengkap dari BaseTier sampai MAX_TIER
}
-- Satu tool pada satu tier, bentuk yang dipakai seluruh kode.
export type ToolInfo = {
	Weapon: string,
	DisplayName: string, -- sudah termasuk +N
	Kind: string,
	Tier: number,
	Upgrades: number, -- N pada +N
	UseCooldown: number,
	Skill: string?,
	Moves: string?,
	DigPower: number?,
	Melee: MeleeInfo?,
	Ranged: RangedInfo?,
}

local MAX_TIER = 4

local function flintlock(damage: number): TierInfo
	return { Ranged = { Damage = damage, Range = 150, Ammo = "Bullet", AmmoPerShot = 1, PickupAmmo = 8 } }
end

local WEAPONS: { [string]: Weapon } = {
	-- Tool bawaan, utility: hanya menggali tanda X, tidak bisa menyerang (keputusan user 2026-12-22).
	Shovel = {
		DisplayName = "Shovel",
		Kind = "Shovel",
		BaseTier = 1,
		FoundFrom = 2, -- semua pemain sudah punya yang T1
		UseCooldown = 0.6,
		Tiers = {
			[1] = { DigPower = 1 },
			[2] = { DigPower = 2 },
			[3] = { DigPower = 3 },
			[4] = { DigPower = 5 },
		},
	},
	Flintlock = {
		DisplayName = "Flintlock",
		Kind = "Flintlock",
		BaseTier = 1,
		UseCooldown = 1.1,
		Tiers = { [1] = flintlock(35), [2] = flintlock(46), [3] = flintlock(60), [4] = flintlock(78) },
	},
	-- Senjata bawaan semua pemain.
	Cutlass = {
		DisplayName = "Cutlass",
		Kind = "Cutlass",
		BaseTier = 1,
		FoundFrom = 2, -- semua pemain sudah punya yang T1
		UseCooldown = 0.5,
		Skill = "SlashDash",
		Tiers = {
			[1] = { Melee = { Damage = 18, Range = 9 } },
			[2] = { Melee = { Damage = 24, Range = 9 } },
			[3] = { Melee = { Damage = 31, Range = 9 } },
			[4] = { Melee = { Damage = 40, Range = 9 } },
		},
	},
}

local WEAPON_ORDER = { "Shovel", "Flintlock", "Cutlass" }

-- { [ToolId] = ToolInfo } + urutan ToolId (tool, lalu tier).
local function expand(): ({ [string]: ToolInfo }, { string })
	local tools: { [string]: ToolInfo } = {}
	local order: { string } = {}
	for _, name in WEAPON_ORDER do
		local weapon = WEAPONS[name]
		for tier = weapon.BaseTier, MAX_TIER do
			local stats = weapon.Tiers[tier]
			assert(stats, `[ToolsConfig] {name} belum punya isi Tier {tier}`)
			local upgrades = tier - weapon.BaseTier
			local toolId = `{name}T{tier}`
			tools[toolId] = {
				Weapon = name,
				DisplayName = if upgrades > 0 then `{weapon.DisplayName} +{upgrades}` else weapon.DisplayName,
				Kind = weapon.Kind,
				Tier = tier,
				Upgrades = upgrades,
				UseCooldown = weapon.UseCooldown,
				Skill = weapon.Skill,
				Moves = weapon.Moves,
				DigPower = stats.DigPower,
				Melee = stats.Melee,
				Ranged = stats.Ranged,
			}
			table.insert(order, toolId)
		end
	end
	return tools, order
end

local tools, order = expand()

return {
	HotbarSlots = 4,
	MaxTier = MAX_TIER,

	-- Warna = kekuatan (tier), sama di Hotbar, papan nama di pulau, dan pesan.
	TierColors = {
		[1] = Color3.fromRGB(255, 255, 255),
		[2] = Color3.fromRGB(96, 170, 255),
		[3] = Color3.fromRGB(190, 120, 255),
		[4] = Color3.fromRGB(255, 200, 60),
	} :: { [number]: Color3 },

	-- Tool yang tergeletak di pulau (jumlah, jenis, & peluang tier: IslandContentConfig).
	Pickup = { HoldDuration = 0.35, ActivationDistance = 8 },
	-- Pemain terputus: tool hasil temuannya jatuh di tempatnya berdiri supaya bisa diambil kru (keputusan user
	-- 2026-12-22). Tool bawaan tidak ikut jatuh. Tidak ada pijakan (di laut) = jatuh di dek kapal.
	Drop = {
		Spacing = 2.5, -- jarak antar tool yang tergeletak bersamaan (studs)
		SearchDown = 12, -- jarak maksimum mencari pijakan di bawah pemain (studs)
	},

	-- Dimiliki semua pemain sejak masuk & tidak hilang saat mati.
	StarterTools = { "CutlassT1", "ShovelT1" },

	Weapons = WEAPONS,
	WeaponOrder = WEAPON_ORDER,
	Tools = tools,
	Order = order, -- urutan tombol di panel developer
}
