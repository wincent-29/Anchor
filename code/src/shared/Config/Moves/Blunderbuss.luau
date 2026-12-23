--!strict
-- Blunderbuss (ranged, Tier dasar 1). Tembakan kerucut: makin jauh makin lebar & makin lemah. Tipe: Config/Moves/init.
-- Waktu = BEAT di assets/animations/stage/clips/Blunderbuss*_v6.py. Damage tembakan biasa: ToolsConfig (Ranged.Damage).
-- Mastery (Tier 4) = 2 stack Powder Kick. Semua angka usulan *(AI)*.

local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"

local PALE = Color3.fromRGB(255, 240, 200)
local ORANGE = Color3.fromRGB(255, 166, 84)
local EMBER = Color3.fromRGB(196, 96, 44)
local SMOKE_WARM = Color3.fromRGB(120, 96, 76)
local SMOKE_COLD = Color3.fromRGB(150, 141, 130)

local function keys(points: { { number } }): NumberSequence
	local list = {}
	for _, point in points do
		table.insert(list, NumberSequenceKeypoint.new(point[1], point[2]))
	end
	return NumberSequence.new(list)
end

local FIRE_COLOR = ColorSequence.new({
	ColorSequenceKeypoint.new(0, PALE),
	ColorSequenceKeypoint.new(0.4, ORANGE),
	ColorSequenceKeypoint.new(1, EMBER),
})

-- Lapisan semburan di moncong, searah bidikan. `power` membesarkan motif yang sama untuk jurus.
local function blast(power: number, spread: number, counts: { [string]: number })
	return {
		-- Inti: kilat pendek yang bentuknya tetap terlihat.
		{
			Count = counts.Core,
			Props = {
				Texture = SPARK,
				Color = ColorSequence.new(PALE),
				Size = keys({ { 0, 0.9 * power }, { 0.3, 1.8 * power }, { 1, 0.5 * power } }),
				Transparency = keys({ { 0, 0.25 }, { 1, 0.8 } }),
				Lifetime = NumberRange.new(0.07),
				Speed = NumberRange.new(4),
				Rotation = NumberRange.new(0, 360),
				LightEmission = 0.6,
				LightInfluence = 0,
			},
		},
		-- Badan: lidah api yang cepat padam.
		{
			Count = counts.Flame,
			Props = {
				Texture = SMOKE,
				Color = FIRE_COLOR,
				Size = keys({ { 0, 0.4 * power }, { 0.5, 1.15 * power }, { 1, 0.5 * power } }),
				Transparency = keys({ { 0, 0.1 }, { 0.6, 0.35 }, { 1, 1 } }),
				Lifetime = NumberRange.new(0.09, 0.2),
				Speed = NumberRange.new(22 * power, 58 * power),
				SpreadAngle = Vector2.new(spread * 0.6, spread * 0.6),
				Rotation = NumberRange.new(0, 360),
				Drag = 7,
				Brightness = 1.6,
				LightEmission = 0.5,
				LightInfluence = 0,
			},
		},
		-- Sisa: asap mesiu cokelat yang menggulung, ikut diterangi lampu.
		{
			Count = counts.Smoke,
			Props = {
				Texture = SMOKE,
				Color = ColorSequence.new(SMOKE_WARM, SMOKE_COLD),
				Size = keys({ { 0, 0.7 * power }, { 0.25, 2.4 * power }, { 1, 4.2 * power } }),
				Transparency = keys({ { 0, 0.45 }, { 0.3, 0.58 }, { 1, 1 } }),
				Lifetime = NumberRange.new(0.6, 1.3),
				Speed = NumberRange.new(9 * power, 34 * power),
				SpreadAngle = Vector2.new(spread * 0.8, spread * 0.8),
				Rotation = NumberRange.new(0, 360),
				RotSpeed = NumberRange.new(-70, 70),
				Acceleration = Vector3.new(0, 2.2, 0),
				Drag = 4.5,
				LightEmission = 0,
				LightInfluence = 1,
			},
		},
		-- Serpihan: garis tipis yang memperlihatkan lebar kerucut.
		{
			Count = counts.Pellets,
			Props = {
				Texture = SPARK,
				Color = ColorSequence.new(PALE, ORANGE),
				Size = keys({ { 0, 0.55 }, { 1, 0.1 } }),
				Squash = NumberSequence.new(2),
				Orientation = Enum.ParticleOrientation.VelocityParallel,
				Transparency = keys({ { 0, 0.1 }, { 0.7, 0.4 }, { 1, 1 } }),
				Lifetime = NumberRange.new(0.14, 0.28),
				Speed = NumberRange.new(90, 150),
				SpreadAngle = Vector2.new(spread, spread),
				Drag = 1,
				LightEmission = 0.6,
				LightInfluence = 0,
			},
		},
	}
end

local kickLayers = blast(1.55, 28, { Core = 2, Flame = 18, Smoke = 20, Pellets = 24 })
-- Khusus jurus: bara yang jatuh paling lama hilang.
table.insert(
	kickLayers,
	{
		Count = 10,
		Props = {
			Texture = SPARK,
			Color = ColorSequence.new(ORANGE, EMBER),
			Size = keys({ { 0, 0.32 }, { 1, 0 } }),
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
	Idle = "rbxassetid://91830471344160",
	Walk = "rbxassetid://103350956560231",
	Sprint = "rbxassetid://102300253795091",
	Stride = "rbxassetid://140339260415682",
	Air = "rbxassetid://91357210896470",
	Aim = "rbxassetid://71813410524767", -- lengan saja: selama membidik (tombol Aim)
	Combo = { "Shoot" },
	ComboReset = 1,

	Skill = {
		DisplayName = "Powder Kick",
		Move = "PowderKick",
		Cooldown = 10,
		Damage = { [1] = 45, [2] = 59, [3] = 77, [4] = 100 },
		Stacks = { [1] = 1, [2] = 1, [3] = 1, [4] = 2 }, -- Mastery
		FreeAmmo = true,
	},

	Moves = {
		-- Kaki terkunci selama menembak & hentakan, lalu boleh melangkah lagi sambil mengisi ulang.
		Shoot = {
			Animation = "rbxassetid://75835091595707",
			Length = 1.5,
			FadeIn = 0.04,
			Walk = true,
			LockAt = 1.5, -- badan terus mengikuti bidikan selama mengisi ulang
			CancelAt = 1.4,
			LegsFreeAt = 0.55,
			SkillCancelAt = 0.38, -- Powder Kick boleh memotong isi ulang
			Motion = {},
			Hits = {
				{
					From = 0.06,
					To = 0.1,
					Shape = "Cone",
					Range = 45,
					Degrees = 16,
					Pitched = true,
					Falloff = {
						{ At = 10, Scale = 1 },
						{ At = 20, Scale = 0.7 },
						{ At = 32, Scale = 0.42 },
						{ At = 45, Scale = 0.25 },
					},
					Push = 2,
					PushTime = 0.15,
					Stagger = 0.25,
				},
			},
		},
		PowderKick = {
			Animation = "rbxassetid://139110097163660",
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
			PowderKick = { Dig = 0.12, Pan = 0.26, Fire = 0.34, Shake = 0.42, Wisp = 0.5, Land = 0.9 },
		},
		Color = ORANGE, -- lampu & cap cahaya
		Shots = {
			Shoot = {
				Layers = blast(1, 15, { Core = 1, Flame = 10, Smoke = 11, Pellets = 15 }),
				Light = 2,
				Glow = { Size = 6, Life = 0.2 },
				Shake = { 0.09, 0.14 },
				Sound = "Fire",
				Range = 220, -- jarak dengar (studs)
			},
			PowderKick = {
				Layers = kickLayers,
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
		-- Mesiu di mangkuk menyala sesaat sebelum tembakan.
		Pan = {
			Count = 4,
			Props = {
				Texture = SMOKE,
				Color = ColorSequence.new(PALE, SMOKE_WARM),
				Size = keys({ { 0, 0.15 }, { 1, 0.7 } }),
				Transparency = keys({ { 0, 0.2 }, { 1, 1 } }),
				Lifetime = NumberRange.new(0.12, 0.35),
				Speed = NumberRange.new(2, 6),
				SpreadAngle = Vector2.new(35, 35),
				EmissionDirection = Enum.NormalId.Top,
				Drag = 3,
				LightEmission = 0.4,
				LightInfluence = 0.3,
			},
		},
		-- Asap tipis yang masih keluar dari moncong.
		Wisp = {
			Count = 4,
			Props = {
				Texture = SMOKE,
				Color = ColorSequence.new(SMOKE_COLD),
				Size = keys({ { 0, 0.3 }, { 1, 1.6 } }),
				Transparency = keys({ { 0, 0.6 }, { 1, 1 } }),
				Lifetime = NumberRange.new(0.7, 1.2),
				Speed = NumberRange.new(1, 3),
				SpreadAngle = Vector2.new(25, 25),
				EmissionDirection = Enum.NormalId.Top,
				Rotation = NumberRange.new(0, 360),
				LightInfluence = 1,
			},
		},
		-- Debu kaki Powder Kick.
		Dust = {
			Dig = { Count = 5, Speed = 5, Size = 1.6 },
			Fire = { Count = 12, Speed = 14, Size = 3 },
			Land = { Count = 14, Speed = 10, Size = 2.6 },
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
