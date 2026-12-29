--!strict
-- Flintlock (ranged, Tier dasar 1): satu peluru lurus, langsung kena. Skill: Ricochet Shot (user 2026-12-29). Tipe: Config/Moves/init.
-- Waktu = BEATS di assets/animations/stage/clips/Pistol/FlintlockShoot_v1.py &
-- FlintlockRicochetShot_v1.py. Damage & jangkauan: ToolsConfig (Ranged).

local Weapons = require(script.Parent.Parent.Balancing.Weapons)
local GunBlast = require(script.Parent.Parent.GunBlast)

local SHOT_HEIGHT = 1 -- peluru berangkat setinggi ini di atas pusat badan (studs)

-- Kemiringan senjata di genggaman (derajat): 0 = tegak lurus lengan bawah, 90 = meneruskan lengan. Tetap selama bermain karena
-- pergelangan tidak dianimasikan. Mengubahnya = jalankan ulang assets/animations/source/no_wrist.py & unggah klipnya.
local TILT = 80

return {
	Grip = CFrame.new(0, -0.158, 0) * CFrame.Angles(math.rad(-TILT), 0, 0),
	Idle = "rbxassetid://94994759291950",
	Walk = "rbxassetid://78315185037255",
	Sprint = "rbxassetid://70930072433023",
	Air = "rbxassetid://75321332651706",
	Aim = "rbxassetid://87752709629587", -- membidik sambil berdiri: seluruh badan menyamping (stance duelis)
	AimWalk = "rbxassetid://109030975276632", -- membidik sambil melangkah: hanya badan atas
	Combo = { "Shoot" },
	ComboReset = 1,
	ShotHeight = SHOT_HEIGHT,

	Skill = {
		DisplayName = "Ricochet Shot",
		Move = "RicochetShot",
		Cooldown = Weapons.Flintlock.Skill.Cooldown,
		Damage = Weapons.Flintlock.Skill.Damage,
		FreeAmmo = true,
	},
	Extra = {
		Bounces = 2, -- musuh tambahan
		BounceRange = 25, -- studs dari musuh yang baru kena
		BounceDamage = Weapons.Flintlock.Skill.BounceDamage, -- bagian damage sasaran utama
		BounceDelay = 0.08, -- dtk antar pantulan, supaya urutannya terbaca
		BounceStagger = 0.3,
	},

	Moves = {
		Shoot = {
			Animation = "rbxassetid://139203777588815",
			Length = 1.3,
			FadeIn = 0.04,
			Walk = true,
			Spread = 0.82, -- kaki terbuka lebar (stance dari gambar user)
			LockAt = 1.3, -- badan terus mengikuti bidikan selama mengisi ulang
			CancelAt = 1.1, -- jeda antar tembakan
			LegsFreeAt = 0.45,
			AimAt = 0.87, -- isi ulang selesai
			Motion = {},
			Hits = {
				{
					From = 0.06,
					To = 0.08,
					Shape = "Shot",
					Range = 90,
					Width = 1.5, -- meleset sedekat ini (studs) tetap kena, menutup latensi
					MaxTargets = 1,
					Push = 0.3,
					PushTime = 0.1,
					Stagger = 0.15,
				},
			},
		},
		-- Bidik sebentar (pistol diangkat, diturunkan, ditahan), lalu satu tembakan kuat.
		RicochetShot = {
			Animation = "rbxassetid://118022222537354",
			Length = 1.3,
			FadeIn = 0.1,
			Walk = true,
			Spread = 0.82,
			LockAt = 1.3,
			CancelAt = 1.05,
			LegsFreeAt = 0.95,
			AimAt = 0.9,
			Motion = {},
			Hits = {
				{
					From = 0.57,
					To = 0.59,
					Shape = "Shot",
					Range = 90,
					Width = 2,
					MaxTargets = 1,
					Push = 4,
					PushTime = 0.2,
					Stagger = 0.6,
				},
			},
		},
	},

	Effects = {
		Times = {
			Shoot = { Pan = 0.01, Fire = 0.06, Shake = 0.06, Wisp = 0.2, Reload = 0.45 },
			RicochetShot = { Ready = 0.12, Glint = 0.36, Pan = 0.53, Fire = 0.57, Shake = 0.57, Wisp = 0.75 },
		},
		Color = GunBlast.Orange, -- lampu & cap cahaya
		Shots = {
			Shoot = {
				Layers = GunBlast.layers(0.6, 9, { Core = 1, Flame = 7, Smoke = 7, Pellets = 4 }),
				Light = 2,
				Glow = { Size = 4, Life = 0.15 },
				Shake = { 0.06, 0.1 },
				Sound = "Fire",
				Range = 180, -- jarak dengar (studs)
				Tracer = { Height = SHOT_HEIGHT, Range = 90, Width = 0.12, Life = 0.09 }, -- garis peluru
			},
			RicochetShot = {
				Layers = GunBlast.layers(1.05, 10, { Core = 2, Flame = 12, Smoke = 12, Pellets = 8 }),
				Light = 3,
				Glow = { Size = 7, Life = 0.25 },
				Shake = { 0.16, 0.18 },
				Fov = { 3, 0.18 },
				Sound = "Strong",
				Range = 240,
				Tracer = { Height = SHOT_HEIGHT, Range = 90, Width = 0.22, Life = 0.22 },
			},
		},
		LightLift = 0.6, -- lampu di atas & di depan moncong (studs), supaya badan & tanah ikut terang
		LightAhead = 1,
		MuzzleFallback = 3, -- jarak titik efek di depan badan bila model belum punya "Muzzle"
		Pan = GunBlast.Pan,
		Wisp = GunBlast.Wisp,
		Glint = GunBlast.Glint,
		Bounce = { Width = 0.2, Life = 0.25, Sparks = 8, Light = 1 }, -- garis & percikan tiap pantulan
		HitSparks = { Shoot = 5, RicochetShot = 10 },
		HitSounds = 3,
		HitRange = 90,
		ReloadRange = 40,
		Pitch = 0.06,
		Sounds = {
			Fire = {
				{ Asset = "rbxassetid://94210157896411", Volume = 0.7 },
				{ Asset = "rbxassetid://104519087391426", Volume = 0.7 },
				{ Asset = "rbxassetid://82301403430194", Volume = 0.7 },
			},
			Strong = {
				{ Asset = "rbxassetid://127573588354988", Volume = 0.9 },
				{ Asset = "rbxassetid://108177793884436", Volume = 0.9 },
			},
			Ready = { { Asset = "rbxassetid://126898755796629", Volume = 0.6 } },
			Ping = {
				{ Asset = "rbxassetid://110374321667536", Volume = 0.6 },
				{ Asset = "rbxassetid://82816550292786", Volume = 0.6 },
				{ Asset = "rbxassetid://113711731628767", Volume = 0.6 },
			},
			Reload = { { Asset = "rbxassetid://99869355993425", Volume = 0.6 } },
			Hit = {
				{ Asset = "rbxassetid://72445939859526", Volume = 0.6 },
				{ Asset = "rbxassetid://139872280195877", Volume = 0.6 },
			},
		},
	},
}
