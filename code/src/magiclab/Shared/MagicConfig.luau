--!strict
-- Item pamer "Arcane Staff" (magiclab.project.json, tidak ikut Main Game). Semua angka jurus ada di sini.
-- `Beat` (detik sejak tombol ditekan) dibaca juga oleh skrip animasi & suara di `code/assets`, jadi ketiganya selalu serempak.
-- Mengubah Beat = jalankan ulang `assets/animations/source/magic_moves.py` dan `assets/audio/magic/source/magic_mix.py`.

return {
	ToolName = "Arcane Staff",
	ToolTag = "MagicStaff",
	DummyTag = "MagicDummy",
	ArenaCenter = Vector3.new(0, 60, 1600), -- jauh dari Fortress
	FullScreenFlash = true, -- kilat hitam-putih satu layar (Thunder Sphere); false = diganti kilat bola saja
	ShakeScale = 1, -- pengali semua getar kamera
	DebrisScale = 1, -- pengali jumlah puing
	SoundVolume = 1,
	SoundRange = 400,
	DummyRespawn = 2.5,
	DummyHealth = 200,
	DummyKnockback = 55, -- studs/detik
	ArenaSize = 520,
	RemoteBurst = 4, -- jumlah permintaan sekaligus sebelum dianggap spam
	RemoteRefill = 3, -- permintaan per detik

	Order = { "Burst", "Orb", "Dive", "Pillar", "Sphere" },
	Moves = {
		Burst = {
			Title = "Butterfly Burst",
			Beat = { Flash = 0.35, Blast = 1.05, End = 2.1 },
			Range = 0,
			Cooldown = 2.2,
			Radius = 24,
			Damage = 35,
			HitAt = "Blast",
			Animation = "rbxassetid://85488006064590",
			Sound = "rbxassetid://114032344179381",
		},
		Orb = {
			Title = "Cursed Orb",
			Beat = { Star = 0.35, Burst = 0.45, Smoke = 0.85, End = 2.1 },
			Range = 18,
			Fixed = true, -- selalu tepat di depan pemain, sejauh Range
			Cooldown = 2.6,
			Radius = 15,
			Damage = 45,
			HitAt = "Burst",
			Animation = "rbxassetid://119684887635338",
			Sound = "rbxassetid://99991101595208",
		},
		Dive = {
			Title = "Crimson Dive",
			Beat = { Star = 0.5, Dash = 0.6, Hit = 1.1, Blast = 1.3, Dark = 1.5, Clear = 2.1, End = 2.7 },
			Range = 60,
			MinRange = 18,
			LeapHeight = 16,
			Cooldown = 3,
			Radius = 16,
			Damage = 60,
			HitAt = "Blast",
			Animation = "rbxassetid://70443927197801",
			Sound = "rbxassetid://117699386879644",
		},
		Pillar = {
			Title = "Cursed Pillar",
			Beat = { Mark = 0.35, Erupt = 0.5, Fade = 2.4, End = 3.2 },
			Range = 70,
			MinRange = 12,
			Cooldown = 3.6,
			Radius = 13,
			Damage = 70,
			HitAt = "Erupt",
			Animation = "rbxassetid://91810528426651",
			Sound = "rbxassetid://124687556633874",
		},
		Sphere = {
			Title = "Thunder Sphere",
			Beat = {
				Cast = 0.1,
				Strike = 3.35,
				Return = 3.83,
				Land = 4.65,
				Detonate = 6.72,
				Aftershock = 7.15,
				End = 8.8,
			},
			Range = 90,
			MinRange = 45,
			Cooldown = 9.5,
			Height = 24, -- tinggi bola saat mengisi, di atas pemain
			Radius = 34,
			Damage = 100,
			HitAt = "Detonate",
			Animation = "rbxassetid://105468363855824",
			Sound = "rbxassetid://83307642794767",
		},
	},

	Texture = {
		Glow = "rbxassetid://82636111450478",
		EnergyBurst = "rbxassetid://96479207530348",
		RingBreak = "rbxassetid://98187098183446",
		Butterfly = "rbxassetid://132625658316877",
		LightningArcs = "rbxassetid://79091143289084",
		SpikedCore = "rbxassetid://109000262839657",
		SpikeBurst = "rbxassetid://127379294972150",
		StripedSphere = "rbxassetid://78604446065110",
		GroundNet = "rbxassetid://102150866622693",
		StarFlare = "rbxassetid://93486866353065",
		SmokeA = "rbxassetid://91552796351207",
		SmokePuff = "rbxassetid://72265815723751",
		Shard = "rbxassetid://122826201510636",
		BrushStreak = "rbxassetid://102543018178246",
		Wisp = "rbxassetid://104428012535233",
		GroundCrack = "rbxassetid://89658343698981",
		ImpactStar = "rbxassetid://82170813554344",
		ImpactInk = "rbxassetid://130367086596683",
		ImpactRing = "rbxassetid://133176970253306",
	},
}
