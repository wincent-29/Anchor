--!strict
-- Blunderbuss (ranged, Tier dasar 1). Tembakan kerucut: makin jauh makin lebar & makin lemah. Tipe: Config/Moves/init.
-- Waktu = kunci SHOOT & KICK di assets/animations/source/blunderbuss_moves.py. Damage tembakan biasa: ToolsConfig (Ranged.Damage).
-- Mastery (Tier 4) = 2 stack Powder Kick. Semua angka usulan *(AI)*.

local Weapons = require(script.Parent.Parent.Balancing.Weapons)
local GunBlast = require(script.Parent.Parent.GunBlast)

local SMOKE_LIFE = NumberRange.new(0.35, 0.6) -- asap cepat pergi supaya musuh terlihat lagi

local kickLayers = GunBlast.layers(1.55, 28, { Core = 2, Flame = 18, Smoke = 16 }, SMOKE_LIFE)
-- Khusus jurus: bara yang jatuh paling lama hilang.
table.insert(
	kickLayers,
	{
		Count = 10,
		Props = {
			Texture = GunBlast.Spark,
			Color = ColorSequence.new(GunBlast.Orange, GunBlast.Ember),
			Size = GunBlast.keys({ { 0, 0.32 }, { 1, 0 } }),
			Lifetime = NumberRange.new(0.5, 1),
			Speed = NumberRange.new(14, 34),
			SpreadAngle = Vector2.new(34, 34),
			Acceleration = Vector3.new(0, -34, 0),
			Drag = 2.5,
			LightEmission = 0.6,
			LightInfluence = 0,
		},
	} :: any
)

return {
	FreeWeapon = true,
	Idle = "rbxassetid://90004530061176",
	Walk = "rbxassetid://134268917207132",
	Sprint = "rbxassetid://103077190914516",
	Air = "rbxassetid://122880929602611",
	Aim = "rbxassetid://71204377498447", -- membidik sambil berdiri: seluruh badan, bahu kiri maju
	AimWalk = "rbxassetid://122785181053614", -- membidik saat terangkat (melompat): hanya badan atas
	Combo = { "Shoot" },
	ComboReset = 1,

	Skill = {
		DisplayName = "Powder Kick",
		Move = "PowderKick",
		Cooldown = Weapons.Blunderbuss.Skill.Cooldown,
		Damage = Weapons.Blunderbuss.Skill.Damage,
		Stacks = Weapons.Blunderbuss.Skill.Stacks,
		FreeAmmo = true,
	},

	Moves = {
		-- Kaki terkunci selama menembak & hentakan, lalu boleh melangkah lagi sambil mengisi ulang.
		Shoot = {
			Animation = "rbxassetid://109028914851949",
			Length = 1.5,
			FadeIn = 0.04,
			Walk = true,
			LockAt = 1.5, -- badan terus mengikuti bidikan selama mengisi ulang
			CancelAt = 1.4,
			LegsFreeAt = 0.55,
			AimAt = 1.15, -- isi ulang selesai: kembali membidik bila tombolnya ditahan
			Spread = 0.7, -- kaki terbuka selama membidik & menembak
			SkillCancelAt = 0.38, -- Powder Kick boleh memotong isi ulang
			Motion = {},
			Hits = {
				{
					From = 0.06,
					To = 0.1,
					Shape = "Cone",
					Range = 25,
					Degrees = 16,
					MaxTargets = 1, -- kerucut hanya memudahkan bidikan
					Pitched = true,
					Falloff = {
						{ At = 10, Scale = 1 },
						{ At = 18, Scale = 0.7 },
						{ At = 25, Scale = 0.5 },
					},
				},
			},
		},
		PowderKick = {
			Animation = "rbxassetid://84826204474549",
			Length = 1.35,
			FadeIn = 0.05,
			Walk = false,
			LockAt = 0.24,
			CancelAt = 1.1,
			SkillCancelAt = 0.94, -- stack kedua boleh menyusul begitu berhenti meluncur
			Motion = {
				{ From = 0.34, To = 0.94, Distance = -12, Ease = 2 },
			},
			Hits = {
				{
					From = 0.34,
					To = 0.42,
					Shape = "Cone",
					Range = 18,
					Degrees = 30,
					Pitched = true,
					Push = 16,
					PushTime = 0.55,
					Lift = 26,
					Stagger = 1,
				},
			},
		},
	},

	Effects = {
		Times = {
			Shoot = { Pan = 0.01, Fire = 0.06, Shake = 0.13, Wisp = 0.2, Reload = 0.6 },
			PowderKick = {
				Dig = 0.12,
				Pan = 0.26,
				Fire = 0.34,
				Shake = 0.42,
				Wisp = 0.5,
				Land = 0.94,
				Drag = { 0.46, 0.58, 0.7, 0.82 },
			},
		},
		Color = GunBlast.Orange, -- lampu & cap cahaya
		Shots = {
			Shoot = {
				Layers = GunBlast.layers(1, 15, { Core = 1, Flame = 10, Smoke = 8 }, SMOKE_LIFE),
				Pellets = GunBlast.pellets({ -- 10 butir
					{ Count = 1, Radius = 0 },
					{ Count = 3, Radius = 0.42 },
					{ Count = 6, Radius = 0.9 },
				}, 0.22),
				Light = 2,
				Glow = { Size = 6, Life = 0.2 },
				Shake = { 0.09, 0.14 },
				Sound = "Fire",
				Range = 220, -- jarak dengar (studs)
			},
			PowderKick = {
				Layers = kickLayers,
				Pellets = GunBlast.pellets({ -- 18 butir
					{ Count = 1, Radius = 0 },
					{ Count = 6, Radius = 0.45 },
					{ Count = 11, Radius = 0.92 },
				}, 0.26),
				Light = 3,
				Glow = { Size = 11, Life = 0.35 },
				Shake = { 0.28, 0.25 },
				Fov = { 6, 0.22 },
				Sound = "Kick",
				Range = 300,
			},
		},
		LightLift = 0.8, -- lampu di atas & di depan moncong (studs), supaya badan & tanah ikut terang
		LightAhead = 1.2,
		MuzzleFallback = 3.4, -- jarak titik efek di depan badan bila model belum punya "Muzzle"
		Pan = GunBlast.Pan,
		Wisp = GunBlast.Wisp,
		-- Debu kaki Powder Kick.
		Dust = {
			Dig = { Count = 5, Speed = 5, Size = 1.6 },
			Fire = { Count = 12, Speed = 14, Size = 3 },
			Drag = { Count = 4, Speed = 6, Size = 1.8 }, -- kaki yang terseret
			Land = { Count = 10, Speed = 8, Size = 2.2 },
		},
		HitSparks = { Shoot = 6, PowderKick = 12 },
		HitSounds = 2, -- musuh yang berbunyi per tembakan
		HitRange = 90,
		ReloadRange = 45,
		Pitch = 0.06,
		Sounds = {
			Fire = {
				{ Asset = "rbxassetid://71812341855722", Volume = 0.8 },
				{ Asset = "rbxassetid://88024575845286", Volume = 0.8 },
				{ Asset = "rbxassetid://121368218950093", Volume = 0.8 },
			},
			Kick = {
				{ Asset = "rbxassetid://79213152698232", Volume = 1 },
				{ Asset = "rbxassetid://110068643020347", Volume = 1 },
			},
			Reload = { { Asset = "rbxassetid://88532310389498", Volume = 0.6 } },
			Hit = {
				{ Asset = "rbxassetid://137770120639367", Volume = 0.55 },
				{ Asset = "rbxassetid://86337476824754", Volume = 0.55 },
			},
		},
	},
}
