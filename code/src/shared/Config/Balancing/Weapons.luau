--!strict
-- SENJATA PEMAIN: damage, jangkauan, dan skill. Gerak, tempo pukulan, & jangkauan tebasan ada di Config/Moves/<Tool>, karena
-- menempel pada waktu animasinya. Crew AI & guard memakai senjata yang sama, damage-nya dikali angka di Balancing/Team.
--
-- Damage = per pukulan / tembakan untuk { T1, T2, T3, T4 } | Cooldown = dtk
-- Range = studs untuk Crew AI & guard, serta bantuan bidik; jangkauan pukulan & peluru pemain: Hits di Moves
-- NpcCooldown = dtk antar serangan Crew AI & guard; tidak berpengaruh ke pemain
-- Patokan (keputusan user 2026-12-29): musuh d1 (60 HP) tumbang oleh 6-8 pukulan T1; skill = +-3x pukulan biasa.

return {
	Cutlass = {
		Damage = { 13, 17, 21, 25 },
		Range = 6,
		NpcCooldown = 0.42,
		Skill = { Damage = { 24, 32, 41, 53 }, Cooldown = 8 }, -- Slash Dash; ke tiap musuh, sekali per dash
	},
	BoardingAxe = {
		Damage = { 15, 19, 23, 27 },
		Range = 6,
		NpcCooldown = 0.55,
		-- Cleave Down: satu sasaran utama kena penuh, musuh lain di dalam Radius kena AreaDamage (bagian dari Damage).
		-- Radius = studs per tier senjata, dari titik kapak jatuh; lingkaran efeknya ikut angka ini.
		-- Knockback = studs terpental untuk musuh { d1, d2, d3 }, sama untuk semua faksi; d4 tidak bergeming.
		Skill = {
			Damage = { 27, 36, 46, 60 },
			Cooldown = 8,
			Radius = { 6, 7.5, 9, 11 },
			AreaDamage = 0.5,
			Knockback = { 9, 7, 5 },
		},
	},
	BoardingPike = {
		Damage = { 14, 17, 22, 26 },
		Range = 8.5,
		NpcCooldown = 0.85,
		Skill = { Damage = { 23, 32, 40, 50 }, Cooldown = 10 }, -- Charge Forth
	},
	DualDagger = {
		Damage = { 11, 14, 18, 21 },
		Range = 5,
		NpcCooldown = 0.37,
		Skill = { Damage = { 21, 26, 32, 41 }, Cooldown = 9 }, -- Crosscut Vault: Pounce penuh; tebas silang setengahnya
	},
	CaptainsGreatsword = {
		Damage = { 10, 13, 17, 22 },
		Range = 7,
		NpcCooldown = 1.05,
		Skill = { Damage = { 30, 40, 51, 66 }, Cooldown = 10 }, -- Lion Leap: bantingan; sapuannya memakai pengali di Moves
	},

	-- Senjata api. AmmoPerShot = peluru sekali tembak | PickupAmmo = peluru bonus saat pertama diambil.
	Flintlock = {
		Damage = { 14, 16, 18, 20 },
		Range = 90,
		NpcCooldown = 1.1,
		AmmoPerShot = 1,
		PickupAmmo = 8,
		-- Ricochet Shot. BounceDamage = bagian damage sasaran utama untuk pantulannya.
		Skill = { Damage = { 24, 27, 30, 36 }, Cooldown = 10, BounceDamage = 0.6 },
	},
	Blunderbuss = {
		Damage = { 17, 21, 30, 40 },
		Range = 25,
		NpcCooldown = 1.4,
		AmmoPerShot = 2,
		PickupAmmo = 12,
		Skill = { Damage = { 30, 39, 51, 66 }, Cooldown = 10, Stacks = { 1, 1, 1, 2 } }, -- Powder Kick; Stacks per tier (Mastery)
	},

	-- Hanya menggali tanda X. DigPower = kemajuan per galian per tier (yang dibutuhkan: Balancing/LootAndEconomy.DigRequired).
	Shovel = { DigPower = { 1, 2, 3, 5 }, Cooldown = 0.6 },

	-- ===== Berlaku untuk semua senjata =====
	-- Kecepatan jalan selama menyerang (1 = tidak melambat, 0 = berhenti).
	AttackWalkScale = 0.24, -- senjata jarak dekat
	AttackBackScale = 1, -- pengali tambahan khusus arah mundur (user 2026-12-29)
	AimWalkScale = 0.2, -- senjata api: selama membidik & menembak (user 2026-12-29)
	-- Bantuan bidik (derajat): makin besar makin mudah kena.
	TouchAssistDegrees = 22, -- layar sentuh & gamepad
	MouseAssistDegrees = 2,
}
