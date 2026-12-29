--!strict
-- Tools di Hotbar (vault Design/Systems_and_UX bagian 1, Content_Lists/Ship_Components_and_Tools bagian 6).
-- Satu entri `Weapons` = satu tool dengan 4 tier. `BaseTier` = tier saat belum di-upgrade; tiap tier di atasnya
--   menambah +1 di namanya: Cutlass (T1), Cutlass +1 (T2), ... Tool dengan BaseTier 3 mulai dari ungu dan mentok di +1.
-- ToolId = "<Weapon>T<tier>" (mis. "CutlassT2"), dibuat otomatis ke `Tools` di bawah.
-- Model final: ServerStorage.Assets.Tools.<Weapon> (satu model untuk semua tier); bila belum ada dipakai greybox
--   dari Server/World/ToolFactory.
-- `Archetype` = kerangka serangan biasanya (ArchetypesConfig); salah isi = game berhenti saat dimuat dengan pesan jelas.

local Archetypes = require(script.Parent.ArchetypesConfig)
local Weapons = require(script.Parent.Balancing.Weapons)
local MoveSets = require(script.Parent.Moves)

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
	Archetype: string?, -- ArchetypesConfig; kosong = tidak menyerang, atau senjata yang berdiri sendiri
	OwnCombo: boolean?, -- true = urutan pukulannya sengaja berbeda dari archetype-nya
	BaseTier: number,
	FoundFrom: number?, -- tier terendah yang bisa ditemukan di pulau; kosong = BaseTier
	UseCooldown: number, -- detik antar pemakaian; senjata: hanya NPC, pemain mengikuti CancelAt di Moves
	Skill: string?, -- Active Skill (ToolSkillsConfig), ada sejak tool didapat
	Moves: string?, -- serangan & skill berbasis data (Config.Moves.<nama>); menggantikan UseCooldown, dan Skill bila set-nya punya skill sendiri
	Tiers: { [number]: TierInfo }, -- wajib lengkap dari BaseTier sampai MAX_TIER
	Draft: boolean?, -- true = disimpan tapi belum ada di game: tidak punya ToolId, jadi jangan dipakai di loot & hadiah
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

-- Isi keempat tier dari Balancing/Weapons.
local function melee(stats: { Damage: { number }, Range: number }): { [number]: TierInfo }
	local tiers = {}
	for tier, amount in stats.Damage do
		tiers[tier] = { Melee = { Damage = amount, Range = stats.Range } }
	end
	return tiers
end

local function ranged(
	stats: { Damage: { number }, Range: number, AmmoPerShot: number, PickupAmmo: number }
): { [number]: TierInfo }
	local tiers = {}
	for tier, amount in stats.Damage do
		tiers[tier] = {
			Ranged = {
				Damage = amount,
				Range = stats.Range,
				Ammo = "Bullet",
				AmmoPerShot = stats.AmmoPerShot,
				PickupAmmo = stats.PickupAmmo,
			},
		}
	end
	return tiers
end

local function digging(power: { number }): { [number]: TierInfo }
	local tiers = {}
	for tier, amount in power do
		tiers[tier] = { DigPower = amount }
	end
	return tiers
end

-- Pukulan biasa hanya mengenai 1 musuh, skill boleh banyak (keputusan user 2026-12-29).
local WEAPONS: { [string]: Weapon } = {
	-- Tool bawaan, utility: hanya menggali tanda X, tidak bisa menyerang (keputusan user 2026-12-22).
	Shovel = {
		DisplayName = "Shovel",
		Kind = "Shovel",
		BaseTier = 1,
		FoundFrom = 2, -- semua pemain sudah punya yang T1
		UseCooldown = Weapons.Shovel.Cooldown,
		Tiers = digging(Weapons.Shovel.DigPower),
	},
	Flintlock = {
		DisplayName = "Flintlock",
		Kind = "Flintlock",
		Archetype = "Pistol",
		BaseTier = 1,
		UseCooldown = Weapons.Flintlock.NpcCooldown,
		Moves = "Flintlock",
		Tiers = ranged(Weapons.Flintlock),
	},
	-- Senjata bawaan semua pemain.
	Cutlass = {
		DisplayName = "Cutlass",
		Kind = "Cutlass",
		Archetype = "Blade",
		BaseTier = 1,
		FoundFrom = 2, -- semua pemain sudah punya yang T1
		UseCooldown = Weapons.Cutlass.NpcCooldown,
		Skill = "SlashDash",
		Moves = "Cutlass",
		Tiers = melee(Weapons.Cutlass),
	},
	-- Gerak, skill, dan efeknya di Config/Moves/<nama>. Range di sini hanya untuk bantuan bidik; jangkauan asli di Hits.
	BoardingAxe = {
		DisplayName = "Boarding Axe",
		Kind = "BoardingAxe",
		Archetype = "Heavy",
		BaseTier = 1,
		UseCooldown = Weapons.BoardingAxe.NpcCooldown,
		Moves = "BoardingAxe",
		Tiers = melee(Weapons.BoardingAxe),
	},
	BoardingPike = {
		DisplayName = "Boarding Pike",
		Kind = "BoardingPike",
		Archetype = "Spear",
		OwnCombo = true, -- satu tusukan diulang (keputusan user 2026-12-23)
		BaseTier = 1,
		UseCooldown = Weapons.BoardingPike.NpcCooldown,
		Moves = "BoardingPike",
		Tiers = melee(Weapons.BoardingPike),
	},
	Blunderbuss = {
		DisplayName = "Blunderbuss",
		Kind = "Blunderbuss",
		Archetype = "LongGun",
		BaseTier = 1,
		UseCooldown = Weapons.Blunderbuss.NpcCooldown,
		Moves = "Blunderbuss",
		Tiers = ranged(Weapons.Blunderbuss),
	},
	-- Draft (user 2026-12-29). Mengaktifkan lagi: hapus Draft, isi bobotnya di Balancing/LootAndEconomy.
	CaptainsGreatsword = {
		Draft = true,
		DisplayName = "Captain's Greatsword",
		Kind = "CaptainsGreatsword",
		Archetype = "Heavy",
		BaseTier = 1,
		UseCooldown = Weapons.CaptainsGreatsword.NpcCooldown,
		Moves = "CaptainsGreatsword",
		Tiers = melee(Weapons.CaptainsGreatsword),
	},
	DualDagger = {
		DisplayName = "Dual Dagger",
		Kind = "DualDagger",
		Archetype = "TwinBlades",
		OwnCombo = true, -- dua tebasan diulang (keputusan user 2026-12-23)
		BaseTier = 1,
		UseCooldown = Weapons.DualDagger.NpcCooldown,
		Moves = "DualDagger",
		Tiers = melee(Weapons.DualDagger),
	},
}

local WEAPON_ORDER = {
	"Shovel",
	"Flintlock",
	"Cutlass",
	"BoardingAxe",
	"BoardingPike",
	"DualDagger",
	"CaptainsGreatsword",
	"Blunderbuss",
}

-- Senjata harus cocok dengan archetype-nya: jenisnya, dan jumlah pukulan combo-nya (kecuali OwnCombo).
local function checkArchetype(name: string, weapon: Weapon)
	if not weapon.Archetype then
		return
	end
	local archetype = Archetypes[weapon.Archetype]
	assert(archetype, `[ToolsConfig] {name}: archetype "{weapon.Archetype}" tidak ada di ArchetypesConfig`)
	local stats = weapon.Tiers[weapon.BaseTier]
	local fits = if archetype.Kind == "Melee" then stats.Melee else stats.Ranged
	assert(fits, `[ToolsConfig] {name}: archetype {weapon.Archetype} hanya untuk senjata {archetype.Kind}`)
	local set = if weapon.Moves then MoveSets[weapon.Moves] else nil
	if set and not weapon.OwnCombo then
		assert(
			#set.Combo == #archetype.Swings,
			`[ToolsConfig] {name}: combo {#set.Combo} pukulan, archetype {weapon.Archetype} {#archetype.Swings}`
		)
	end
end

-- { [ToolId] = ToolInfo } + urutan ToolId (tool, lalu tier).
local function expand(): ({ [string]: ToolInfo }, { string })
	local tools: { [string]: ToolInfo } = {}
	local order: { string } = {}
	for _, name in WEAPON_ORDER do
		local weapon = WEAPONS[name]
		if weapon.Draft then
			continue
		end
		checkArchetype(name, weapon)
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
	Pickup = { HoldDuration = 0.35, ActivationDistance = 5 },
	-- Pemain terputus: tool hasil temuannya jatuh di tempatnya berdiri supaya bisa diambil kru (keputusan user
	-- 2026-12-22). Tool bawaan tidak ikut jatuh. Tidak ada pijakan (di laut) = jatuh di dek kapal.
	Drop = {
		Spacing = 2.5, -- jarak antar tool yang tergeletak bersamaan (studs)
		SearchDown = 12, -- jarak maksimum mencari pijakan di bawah pemain (studs)
		-- Dijatuhkan sendiri (ditarik keluar dari Hotbar).
		Ahead = 3, -- jatuh sejauh ini di depan pemain (studs)
		MaxStep = 4, -- pijakan di depan lebih tinggi / rendah dari ini = jatuh di kaki pemain (studs)
	},

	-- Dimiliki semua pemain sejak masuk & tidak hilang saat mati.
	StarterTools = { "CutlassT1", "ShovelT1" },

	Weapons = WEAPONS,
	WeaponOrder = WEAPON_ORDER,
	Tools = tools,
	Order = order, -- urutan tombol di panel developer
}
