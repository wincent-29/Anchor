--!strict
-- TIM KITA: Ship Crew AI, guard Fortress, dan kapal sekutu.

return {
	-- ===== Ship Crew AI =====
	CrewAi = {
		MaxCrew = 7, -- batas kru AI per sesi (8 kursi dikurangi 1 pemain)
		-- Sama untuk semua Role.
		Stats = {
			MaxHealth = 100,
			WalkSpeed = 16,
			RepairSeconds = 3, -- waktu menambal satu tingkat lubang
		},
		-- Damage AI dibanding pemain dengan tool yang sama. Di atas 1 karena damage pemain dikecilkan (user 2026-12-29)
		-- sedangkan kekuatan AI dijaga tetap: +-9 per pukulan, 17,5 per tembakan.
		ToolDamageRatio = { Melee = 1.125, Ranged = 2.1875 },

		-- Ability Role. Yang tidak disebut sebuah Role memakai nilai netral ini.
		NeutralAbility = {
			ExtraBagSlots = 0,
			FreeCannonballChance = 0, -- peluang tembakan meriam tidak memakai Cannonball
			RepairSpeed = 1, -- pengali kecepatan menambal
			HeavyHitChance = 0, -- peluang pukulan keras (HeavyHitMultiplier)
		},
		HeavyHitMultiplier = 2,
		Abilities = {
			Deckhand = { ExtraBagSlots = 2 },
			Boarder = { HeavyHitChance = 0.2 },
			Cannoneer = { FreeCannonballChance = 0.25 },
			Repair = { RepairSpeed = 2 },
		},

		-- Menembakkan meriam kapal ke kapal musuh yang sudah menyerang.
		Cannon = {
			Range = 200, -- studs
			AimSeconds = 1.5, -- membidik, ditambah waktu isi ulang meriam
			Spread = 7, -- bidikan meleset paling jauh sekian studs
			DamageRatio = 0.75, -- tengah zona Normal timing bar; pemain yang jago tetap lebih kuat
			HeldBonus = 60, -- studs; supaya tidak bolak-balik antar meriam
		},

		Life = {
			DownedSeconds = 30,
			RespawnSeconds = 25, -- setelah itu muncul lagi di kapal
			ReviveHealthRatio = 0.5,
			ProtectSeconds = 2,
			RegenDelay = 10, -- dtk sejak terakhir menyerang atau kena serangan
			FullRegenSeconds = 300, -- HP 0 -> 100% dalam 5 menit, sama untuk semua AI (keputusan user)
			HungryHealthRatio = 0.5, -- HP di bawah ini: sesekali minta diberi makan
			HungrySeconds = 45, -- dtk antar permintaan itu
		},
		LowHealthRatio = 0.3, -- HP di bawah ini = mundur bila ada musuh dekat
		Bag = { Slots = 6 },
	},

	-- ===== Guard Fortress =====
	-- Damage ikut naik dari Barracks (Balancing/Fortress).
	Guards = {
		MaxHealth = 120,
		WalkSpeed = 15,
		DamageRatio = 1.125, -- dibanding pemain dengan tool yang sama (+-9 per pukulan)
		Life = {
			DownedSeconds = 30,
			RespawnSeconds = 60, -- tidak ditolong: kembali berjaga setelah ini
			ReviveHealthRatio = 0.5,
			ProtectSeconds = 2,
			RegenDelay = 10, -- dtk sejak terakhir bertarung
			FullRegenSeconds = 120,
		},
	},

	-- ===== Bertarung berkelompok (Crew AI & guard) =====
	-- Tim kita per musuh. Pemain yang baru memukul musuh itu ikut dihitung.
	Squad = { Attackers = 2, Cooldown = 1, Shooters = 0, Lead = 0, PlayerHitSeconds = 3 },

	-- ===== Kapal sekutu =====
	AllyShips = {
		MaxShips = 2,
		Health = 700,
		Damage = 36, -- 60% meriam pemain
		ReloadTime = 4,
		Spread = 12,
		FireRange = 190,
		PreferredRange = 115,
		PatrolSpeed = 18,
		ChaseSpeed = 56,
		TurnSpeed = 0.65,
		RetreatHealthRatio = 0.25,
		ReturnHealthRatio = 0.6,
		GoldPerHealth = 0.1, -- 700 HP = 70 Gold
	},
}
